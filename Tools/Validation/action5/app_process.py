"""Observe and close only this run's real AppKit host and birth-bound descendants.

The PROC_PIDTBSDINFO structure and lifetime functions below are byte-identical
to original_uikit.py 52fb264b. The AppKit path selector/observer is explicit new
orchestration; it does not change or activate the application under test.
"""
from pathlib import Path
import ctypes, errno, json, os, signal, sys, threading, time
from ci_support import context, now, save

class ProcBSDInfo(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in (
        'flags', 'status', 'xstatus', 'pid', 'ppid', 'uid', 'gid', 'ruid', 'rgid', 'svuid', 'svgid', 'rfu')]
    _fields_ += [('comm', ctypes.c_char * 16), ('name', ctypes.c_char * 32)]
    _fields_ += [(name, ctypes.c_uint32) for name in ('nfiles', 'pgid', 'jobc', 'tdev', 'tpgid')]
    _fields_ += [('nice', ctypes.c_int32), ('start_sec', ctypes.c_uint64), ('start_usec', ctypes.c_uint64)]

def process_identity(pid):
    # Same public PROC_PIDTBSDINFO layout already checked against the installed Apple SDK.
    assert sys.platform == 'darwin' and ctypes.sizeof(ProcBSDInfo) == 136
    lib = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    if count == 0 and ctypes.get_errno() == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError('Unable to identify owned process: pid=%s bytes=%s errno=%s' % (pid, count, ctypes.get_errno()))
    return {'pid': int(value.pid), 'ppid': int(value.ppid), 'pgid': int(value.pgid),
            'birth': [int(value.start_sec), int(value.start_usec)]}

def same_process(first, second):
    return first is not None and second is not None and all(first[key] == second[key] for key in ('pid', 'pgid', 'birth'))

HOST_NAME = "NotebookMiniAppsActionNativeHost"

def expected_executable(root):
    root = Path(root).resolve(strict=True)
    return (root / "derived/Build/Products/Debug" / (HOST_NAME + ".app") /
            "Contents/MacOS" / HOST_NAME).resolve()

def process_path(pid):
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    lib.proc_pidpath.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    lib.proc_pidpath.restype = ctypes.c_int
    buffer = ctypes.create_string_buffer(4096)
    count = lib.proc_pidpath(pid, buffer, len(buffer))
    if count <= 0:
        return None
    return os.path.realpath(os.fsdecode(buffer.value))

def process_details(pid):
    # This function is called only after a path, lifetime or live-parent witness
    # selected our scope. EPERM is unqualified metadata, never proof of absence.
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    ctypes.set_errno(0)
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    error = ctypes.get_errno()
    if count == 0 and error == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError(("Unqualified owned process metadata", pid, count, error))
    row = {"pid": int(value.pid), "ppid": int(value.ppid), "pgid": int(value.pgid),
           "birth": [int(value.start_sec), int(value.start_usec)], "uid": int(value.uid)}
    path = process_path(pid)
    after = process_identity(pid)
    if after is None:
        return None
    assert same_process(row, after), ("Process changed during observation", row, after)
    if path is None:
        raise RuntimeError(("Owned executable metadata unavailable", row))
    row["executable"] = path
    return row

def process_ids():
    assert sys.platform == "darwin"
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    lib.proc_listallpids.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.proc_listallpids.restype = ctypes.c_int
    count = lib.proc_listallpids(None, 0)
    assert 0 < count < 32768, count
    values = (ctypes.c_int * (count + 512))()
    actual = lib.proc_listallpids(values, ctypes.sizeof(values))
    assert 0 < actual < len(values), ("Truncated process inventory", actual, len(values))
    return sorted({int(values[i]) for i in range(actual) if values[i] > 0})

def basic_info(pid, require_known=False):
    # Foreign inventory may be inaccessible. A previously witnessed PID must
    # instead have a real absence or readable replacement-lifetime observation.
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    ctypes.set_errno(0)
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    error = ctypes.get_errno()
    if count == 0 and error == errno.ESRCH:
        return None
    if count == 0 and error == errno.EPERM and not require_known:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError(("Incomplete process inventory", pid, count, error, require_known))
    return {"pid":int(value.pid),"ppid":int(value.ppid),"pgid":int(value.pgid),
            "birth":[int(value.start_sec),int(value.start_usec)],"uid":int(value.uid)}

def scan(root, known=()):
    c = context(root)
    wanted = str(expected_executable(root))
    assert wanted.startswith(str(Path(root).resolve()) + "/derived/")
    rows = []
    known_pids = {old["pid"] for old in known}
    for pid in sorted(set(process_ids()) | known_pids):
        row = basic_info(pid, require_known=pid in known_pids)
        if row is None:
            continue
        for old in known:
            if row["pid"] == old["pid"] and row["birth"] == old["birth"]:
                # A changed group/UID is not disappearance of the same lifetime.
                assert same_process(row, old) and row["uid"] == c["uid"], (
                    "Known lifetime identity changed; closure unqualified", old, row)
        if row["uid"] == c["uid"]:
            rows.append(row)
    found = []
    for row in rows:
        known_lifetime = any(same_process(row, old) for old in known)
        exact_path = process_path(row["pid"]) == wanted
        if not known_lifetime and not exact_path:
            continue
        stable = process_details(row["pid"])
        if stable is None or not same_process(row,stable):
            continue
        assert stable["uid"] == c["uid"]
        if not known_lifetime:
            assert stable["executable"] == wanted
        stable["selection"] = ("exact-private-host-executable" if stable["executable"]==wanted
                               else "birth-bound-owned-descendant")
        found.append(stable)
    # Establish new descendants only while the parent's original birth identity
    # is present both before and after the child's stable metadata read.
    while True:
        added = []
        for row in rows:
            parent = next((p for p in found if p["pid"]==row["ppid"]),None)
            if parent is None or any(same_process(row,old) for old in found):
                continue
            before = process_identity(parent["pid"])
            if not same_process(parent,before):
                continue
            stable = process_details(row["pid"])
            after = process_identity(parent["pid"])
            if (stable is not None and same_process(row,stable) and same_process(parent,after) and
                    stable["ppid"]==parent["pid"] and stable["uid"]==c["uid"]):
                stable["selection"]="birth-bound-owned-descendant"
                stable["parentWitness"]=parent
                added.append(stable)
        if not added:
            break
        found.extend(added)
    assert len(found)<=128,"Unexpectedly large host process family"
    return found

class AppHostMonitor:
    def __init__(self, root):
        self.root = Path(root)
        self.done = threading.Event()
        self.thread = None
        self.rows = []
        self.error = None
        self.result = {"schema": 1, "startedAt": now(), "hostExecutable": str(expected_executable(root)),
                       "observed": [], "samples": 0, "activationMutations": []}
    def persist(self):
        self.result.update(observed=self.rows, error=self.error, lastObservedAt=now())
        save(self.root, "APP-HOST-OBSERVATION.json", self.result)
    def __enter__(self):
        assert not (self.root / "APP-HOST-OBSERVATION.json").exists()
        assert expected_executable(self.root).is_file()
        before = scan(self.root)
        self.result["before"] = before
        assert not before, ("App already running before this test", before)
        self.persist()
        self.thread = threading.Thread(target=self.observe, name="owned-app-host-observer", daemon=True)
        self.thread.start()
        return self
    def observe(self):
        try:
            while not self.done.is_set():
                current = scan(self.root, self.rows)
                changed = False
                for row in current:
                    old = next((x for x in self.rows if same_process(row, x)), None)
                    if old is None:
                        row["firstObservedAt"] = now()
                        self.rows.append(row); changed = True
                    else:
                        assert old["uid"] == row["uid"]
                        if old["selection"] == "exact-private-host-executable":
                            assert old["executable"] == row["executable"]
                        elif old["executable"] != row["executable"]:
                            old.setdefault("execHistory", []).append({"at":now(), "from":old["executable"], "to":row["executable"]})
                            old["executable"] = row["executable"]
                        old["lastObservedAt"] = now()
                self.result["samples"] += 1
                if changed or self.result["samples"] % 4 == 0:
                    self.persist()
                self.done.wait(0.25)
        except BaseException as error:
            self.error = repr(error)
            self.persist()
    def __exit__(self, kind, value, traceback):
        self.done.set()
        self.thread.join(timeout=5)
        assert not self.thread.is_alive(), "Owned app observer did not return"
        self.result["endedAt"] = now()
        self.persist()
        if self.error:
            raise RuntimeError("App observer failed: " + self.error)

def close_apps(root):
    root = Path(root)
    path = root / "APP-HOST-OBSERVATION.json"
    observed = json.loads(path.read_text()) if path.exists() else {"observed": []}
    known = observed["observed"]
    c = context(root)
    for previous in sorted(root.glob("APP-HOST-CLOSURE-WITNESSES-*.json")):
        record = json.loads(previous.read_text())
        assert record["sourceSHA"] == c["sourceSHA"] and record["ciCommit"] == c["ciCommit"]
        for row in record["identities"]:
            if not any(same_process(row, old) for old in known):
                known.append(row)
    assert all(r["uid"] == c["uid"] for r in known)
    events = []
    witness_files = []
    witness_number = 0
    suffix = str(os.getpid()) + "-" + str(time.time_ns())

    def retain(current, stage, force=False):
        nonlocal witness_number
        changed = False
        # Every scan, including wait and final samples, retains newly witnessed
        # descendants before a parent can disappear or the child be reparented.
        for row in current:
            if not any(same_process(row, old) for old in known):
                assert (row["executable"] == str(expected_executable(root)) or
                        any(parent["pid"] == row["ppid"] for parent in current)), row
                known.append(row)
                changed = True
        if changed or force:
            witness_number += 1
            witness_name = ("APP-HOST-CLOSURE-WITNESSES-" + suffix + "-" +
                            str(witness_number) + ".json")
            save(root, witness_name, {"at": now(), "sourceSHA":c["sourceSHA"],
                 "ciCommit":c["ciCommit"], "stage":stage, "identities":known})
            witness_files.append(witness_name)
        return current

    for sig in (signal.SIGTERM, signal.SIGKILL):
        current = retain(scan(root, known), "before-signal-" + str(int(sig)), force=True)
        for row in reversed(current):
            fresh = process_details(row["pid"])
            if fresh is None:
                continue
            assert (same_process(row, fresh) and fresh["uid"] == c["uid"] and
                    row["executable"] == fresh["executable"]), (row, fresh)
            assert row["pid"] != os.getpid()
            try:
                os.kill(row["pid"], sig)
                events.append({"at": now(), "signal": int(sig), "identity": row})
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + 10
        while current and time.monotonic() < deadline:
            time.sleep(0.2)
            current = retain(scan(root, known), "wait-after-signal-" + str(int(sig)))
        if not current:
            break
    samples = []
    for number in (1, 2):
        current = retain(scan(root, known), "final-sample-" + str(number))
        samples.append({"at": now(), "sample": number, "matched": current})
        if number == 1:
            time.sleep(1)
    result = {"schema": 1, "observerPID": os.getpid(), "at": now(), "hostExecutable": str(expected_executable(root)),
              "knownIdentities": known, "signals": events, "samples": samples,
              "status": "CLOSED" if all(not x["matched"] for x in samples) else "NOT_CLOSED"}
    result["witnessFiles"] = witness_files
    result["receipt"] = "APP-HOST-CLOSURE-" + suffix + ".json"
    save(root, result["receipt"], result)
    assert result["status"] == "CLOSED", result
    return result
