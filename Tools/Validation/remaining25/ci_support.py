"""Small CI binding for the original close11 build/list/test drivers."""
from pathlib import Path
import datetime, hashlib, json, os, re, signal, subprocess, time

SOURCE_SHA = "9a2a7bf01c66c597f3f6b7e3293199571227973b"
MANIFEST_SHA = "480d390f1ffa24223eb6079a4f9b04a2f1131bb3fc82f0159f922fc66972c930"
BRANCH = "refs/heads/test/notebook-miniapps-remaining25-reuse02-yoav-20261213-3ebed39c"
DEVELOPER = "/Applications/Xcode_27.0.app/Contents/Developer"
GIB = 1024 ** 3
SOURCE_PARENT_SHA = "dce965bcdb26c13cdae14708fbf801f844c4694f"
CI_RAM_PROFILE = "isolated-github-vm-serial-2gib-work-512mib-reserve"
PRODUCER_SHA = "621ab8ce82f122063c0c879219cfa1b1d93fd229"
PRODUCER_PARENT_SHA = "5e95475217ff1531d1c7017c6c909a1fb1d1cbdc"
PACKAGE_PATH = "Packages/NotebookHanlinMiniApps"

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(root, name, value):
    target = Path(root) / name
    temporary = target.with_name(target.name + ".writing-" + str(os.getpid()))
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    os.replace(temporary, target)

def context(root):
    root = Path(root).resolve(strict=True)
    value = json.loads((root / "CI-CONTEXT.json").read_text())
    assert value["evidenceDirectory"] == str(root)
    assert root.stat().st_uid == os.getuid() == value["uid"]
    assert value["sourceSHA"] == SOURCE_SHA and value["githubRef"] == BRANCH
    assert value["developerDir"] == DEVELOPER
    assert root.parent == Path(value["runnerTemp"])
    return value

def checked_output(command, timeout=20):
    return subprocess.check_output(command, text=True, timeout=timeout)

def process_rows():
    text = checked_output(["/bin/ps", "-axo", "pid=,ppid=,pgid=,uid=,lstart=,command="], timeout=8)
    rows = []
    for line in text.splitlines():
        fields = line.strip().split(None, 9)
        if len(fields) == 10:
            rows.append({"pid": int(fields[0]), "ppid": int(fields[1]),
                         "pgid": int(fields[2]), "uid": int(fields[3]),
                         "lstart": " ".join(fields[4:9]), "command": fields[9]})
    return rows

def same_process(left, right):
    # lstart binds a process lifetime; retain command as evidence because exec can change it.
    return all(left.get(k) == right.get(k) for k in ("pid", "pgid", "uid", "lstart"))

def process_identity(pid):
    rows = [r for r in process_rows() if r["pid"] == pid]
    assert len(rows) == 1, ("Started process identity unavailable", pid)
    return rows[0]

def group_members(pgid):
    return [r for r in process_rows() if r["pgid"] == pgid]

def qualified_group(rows, witnesses):
    return not rows or any(same_process(row, witness) for row in rows for witness in witnesses)

def verify_ci(root):
    c = context(root)
    source = Path(c["source"])
    manifest_path = source / "Tools/Validation/remaining25/manifest.json"
    assert sha(manifest_path) == MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    assert manifest["sourceSHA"] == SOURCE_SHA
    assert manifest["sourceFileCount"] == len(manifest["files"]) == 2145
    assert manifest["expectedTests"] == len(set(manifest["testNames"])) == 25
    assert checked_output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD"]).strip() == c["ciCommit"]
    producer = source / "original-hanlin"
    assert c["producerSource"] == str(producer.resolve(strict=True))
    assert manifest["producerSHA"] == c["producerSHA"] == PRODUCER_SHA
    assert checked_output(["/usr/bin/git", "-C", str(producer), "rev-parse", "HEAD"]).strip() == PRODUCER_SHA
    assert checked_output(["/usr/bin/git", "-C", str(producer), "rev-parse", "HEAD^"]).strip() == PRODUCER_PARENT_SHA
    assert not checked_output(["/usr/bin/git", "-C", str(producer), "status", "--porcelain",
                               "--untracked-files=all", "--", *manifest["producerSourceRoots"]]).strip()
    assert "NOTEBOOK_HANLIN_SDK_ROOT" not in os.environ, "Unified SDK is not this original nested route"
    for name, expected in c["controlFiles"].items():
        assert sha(source / name) == expected, ("CI control changed", name)
    changed = checked_output(["/usr/bin/git", "-C", str(source), "diff", "--name-only",
                              SOURCE_SHA, "HEAD", "--", *manifest["sourceRoots"]]).splitlines()
    assert not changed, ("CI commit changed product or tests", changed)
    for row in manifest["files"]:
        path = source / row["path"]
        assert path.is_file() and not path.is_symlink(), row["path"]
        assert sha(path) == row["sha256"], row["path"]
        assert (path.stat().st_mode & 0o777) == int(row["mode"], 8), row["path"]
    return manifest

def capacity(root, allocation, *, enforce=True):
    c = context(root)
    assert c["runnerEnvironment"] == "github-hosted" and c["resourceProfile"] == CI_RAM_PROFILE
    assert c["ciParentSHA"] == SOURCE_SHA and c["host"] == os.uname().nodename
    assert allocation["standardUniqueVM"] and allocation["resourceProfile"] == CI_RAM_PROFILE
    assert allocation["workRAMBytes"] == 2 * GIB and allocation["osRAMMarginBytes"] == GIB // 2
    assert allocation["swiftJobs"] == 1 and allocation["peerRemainingBytes"] == 0
    fact = {"at": now(), "resourceProfile": CI_RAM_PROFILE,
            "hostKind": "standard unique GitHub-hosted VM", "sharedMacScope": False,
            "observation": "admission" if enforce else "phase return",
            "raw": {}, "measurementComplete": False,
            "workRAMBytes": allocation["workRAMBytes"],
            "additionalRAMReserveBytes": allocation["osRAMMarginBytes"],
            "swiftJobs": 1, "hardRSSCapEnforced": False, "processPeakMeasured": False}
    try:
        fact["raw"]["sysctl"] = checked_output([
            "/usr/sbin/sysctl", "kern.memorystatus_vm_pressure_level", "hw.memsize", "vm.swapusage"])
        fact["raw"]["vmStat"] = checked_output(["/usr/bin/vm_stat"])
        system = dict(line.split(": ", 1) for line in fact["raw"]["sysctl"].splitlines())
        vm = fact["raw"]["vmStat"]
        page = int(re.search(r"page size of (\d+) bytes", vm).group(1))
        pages = {m.group(1): int(m.group(2))
                 for m in re.finditer(r"(?m)^([^:]+):\s+(\d+)\.", vm)}
        queues = ("Pages free", "Pages inactive", "Pages speculative")
        available = page * sum(pages[k] for k in queues)
        fs = os.statvfs("/System/Volumes/Data")
        fact.update(pageSizeBytes=page, vmStatCounters=pages,
                    availabilityQueues=list(queues), availableRAMBytes=available,
                    physicalMemoryBytes=int(system["hw.memsize"]),
                    RAMRequiredBytes=allocation["workRAMBytes"] + allocation["osRAMMarginBytes"],
                    pressure=int(system["kern.memorystatus_vm_pressure_level"]),
                    swapUsage=system["vm.swapusage"],
                    freeBytes=fs.f_bavail * fs.f_frsize,
                    diskRequiredBytes=sum(allocation[k] for k in (
                        "ownIncrementalBytes", "ownTransientBytes", "freshDependencyFetchBytes",
                        "peerRemainingBytes", "operatingSystemMarginBytes", "ordinaryMarginBytes")),
                    measurementComplete=True)
    except BaseException as error:
        fact["measurementError"] = repr(error)
        raise
    finally:
        # Both coordinator and GUI child persist their own raw sample before any refusal.
        kind = "-ADMISSION-" if enforce else "-RETURN-"
        save(root, allocation["phase"].upper() + kind + str(os.getpid()) + ".json", fact)
    if enforce:
        assert fact["pressure"] == 1, fact
        assert fact["availableRAMBytes"] >= fact["RAMRequiredBytes"], fact
        assert fact["freeBytes"] > fact["diskRequiredBytes"], fact
    return fact

def journal(root, row):
    data = (json.dumps(row, separators=(",", ":")) + "\n").encode()
    fd = os.open(str(Path(root) / "OWNED-CHILDREN.jsonl"), os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    try:
        assert os.write(fd, data) == len(data)
        os.fsync(fd)
    finally:
        os.close(fd)

def terminate_group(child, witnesses):
    # One TERM10/KILL10 interval. Reused numeric IDs cannot authorize a signal.
    previous = {q: signal.getsignal(q) for q in (signal.SIGINT, signal.SIGTERM)}
    for q in previous:
        signal.signal(q, signal.SIG_IGN)
    try:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            rows = group_members(child.pid)
            if not rows:
                child.wait(timeout=10)
                return
            direct = child.returncode is None and any(
                r["pid"] == child.pid and r["ppid"] == os.getpid() and r["uid"] == os.getuid()
                for r in rows)
            assert direct or qualified_group(rows, witnesses), ("Unqualified live group", rows)
            witnesses = rows
            try:
                os.killpg(child.pid, sig)
            except ProcessLookupError:
                child.wait(timeout=10)
                return
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                current = group_members(child.pid)
                if not current:
                    child.wait(timeout=max(0.1, deadline-time.monotonic()))
                    return
                assert qualified_group(current, witnesses), ("Private group identity changed", current)
                witnesses = current
                child.poll()
                time.sleep(0.1)
        raise RuntimeError("Owned private group did not return: " + str(child.pid))
    finally:
        for q, handler in previous.items():
            signal.signal(q, handler)

def run_owned(root, source, command, name, timeout, result, process_file):
    phase = result["phase"]
    log = Path(root) / name
    started = time.monotonic()
    child = None
    failure = None
    row = None
    witnesses = []
    try:
        with log.open("wb") as output:
            child = subprocess.Popen(command, cwd=source, stdout=output,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            started_at = now()
            row = {"kind": "started", "pid": child.pid, "pgid": child.pid,
                   "privateSession": True, "phase": phase,
                   "command": command, "startedAt": started_at,
                   "scopeID": phase + ":" + str(child.pid) + ":" + started_at,
                   "parentPID": os.getpid(), "leaderIdentity": None, "identityQualified": False}
            leader = process_identity(child.pid)
            assert leader["pgid"] == child.pid and leader["uid"] == os.getuid()
            assert leader["ppid"] == os.getpid()
            row["leaderIdentity"] = leader
            row["identityQualified"] = True
            witnesses = group_members(child.pid)
            assert qualified_group(witnesses, [leader])
            # Print first as well: a receipt-write failure must not hide a live child.
            print("PRESERVATION10_CHILD_STARTED " + json.dumps(row), flush=True)
            journal(root, row)
            save(root, process_file, row)
            rc = child.wait(timeout=timeout)
    except BaseException as error:
        failure = failure or repr(error)
        if child is not None:
            # Covers cancellation and receipt failures after the successful spawn.
            terminate_group(child, witnesses)
        raise
    finally:
        if child is not None:
            remaining = group_members(child.pid)
            known = remaining if qualified_group(remaining, witnesses) else []
            exited = dict(row or {
                "pid": child.pid, "pgid": child.pid, "privateSession": True,
                "phase": phase, "command": command,
                "scopeID": "unqualified:" + str(child.pid),
                "identityQualified": False, "leaderIdentity": None})
            exited.update(kind="exited", returnCode=child.poll(),
                          reaped=child.returncode is not None, error=failure, at=now(),
                          remainingGroupIdentities=known,
                          unqualifiedRemainingGroup=remaining if remaining and not known else [])
            journal(root, exited)
            result.setdefault("commands", []).append({
                "command": command, "log": name, "exitCode": child.returncode,
                "seconds": time.monotonic() - started, "sha256": sha(log),
                "pid": child.pid, "processGroup": child.pid, "error": failure})
    return rc, log.read_text(errors="replace")

def worker_entry(root, phase):
    if os.getpgrp() != os.getpid():
        os.setsid()
    assert os.getpgrp() == os.getpid()
    c = context(root)
    save(root, phase.upper() + "-WORKER.json",
         {"phase": phase, "pid": os.getpid(), "pgid": os.getpgrp(),
          "uid": os.getuid(), "host": os.uname().nodename, "startedAt": now(),
          "leaderIdentity": process_identity(os.getpid()),
          "sourceSHA": SOURCE_SHA, "ciCommit": c["ciCommit"]})
    def stopped(signum, frame):
        raise InterruptedError("Owned CI phase interrupted by signal " + str(signum))
    signal.signal(signal.SIGINT, stopped)
    signal.signal(signal.SIGTERM, stopped)
    return c

def original_pin_resolution_command(source, plan):
    # A local dependency's Package.resolved is not the root package's lock.
    # Ask the original resolver to apply its existing SwiftMath version after
    # the ordinary resolve has created managed dependency state.
    pins = json.loads((Path(source) / "Packages/NotebookKit/Package.resolved").read_text())["pins"]
    pin = next(p for p in pins if p["identity"] == "swiftmath")
    assert pin["state"] == {
        "revision": "fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7", "version": "1.7.3"}
    return ["/usr/bin/swift", "package",
            "--package-path", str(Path(source) / PACKAGE_PATH),
            "--scratch-path", plan["derived"], "--cache-path", plan["packages"],
            "--skip-update", "resolve", "swiftmath", "--version", pin["state"]["version"]]

def verify_dependencies(root, source, plan):
    lock = Path(source) / PACKAGE_PATH / "Package.resolved"
    lock_bytes = lock.read_bytes()
    pins = json.loads(lock_bytes)["pins"]
    expected = {pin["identity"]: pin for pin in pins}
    assert len(expected) == len(pins)
    # The original four Notebook pins remain required; this is not a synthetic union lock.
    original = json.loads((Path(source) / "Packages/NotebookKit/Package.resolved").read_text())["pins"]
    for pin in original:
        actual = expected[pin["identity"]]
        assert actual["state"]["revision"] == pin["state"]["revision"], pin["identity"]
        if "version" in pin["state"]:
            assert actual["state"].get("version") == pin["state"]["version"], pin["identity"]
    frozen = Path(root) / "RESOLVE-RESULT.json"
    if frozen.exists():
        assert sha(lock) == json.loads(frozen.read_text())["lockSHA256"], "Natural lock changed"
    state_path = Path(plan["derived"]) / "workspace-state.json"
    state = json.loads(state_path.read_text())
    rows = [row for row in state["object"]["dependencies"]
            if row["state"]["name"] == "sourceControlCheckout"]
    assert len(rows) == len(pins)
    assert {row["packageRef"]["identity"] for row in rows} == set(expected)
    checkout_root = (Path(plan["derived"]) / "checkouts").resolve(strict=True)
    dependencies = []
    for row in rows:
        ref = row["packageRef"]
        pin = expected[ref["identity"]]
        assert ref["kind"] == "remoteSourceControl"
        assert ref["location"] == pin["location"]
        assert row["state"]["checkoutState"]["revision"] == pin["state"]["revision"]
        path = (checkout_root / row["subpath"]).resolve(strict=True)
        assert path.parent == checkout_root, "Checkout escaped the original isolated scratch path"
        revision = checked_output(["/usr/bin/git", "-C", str(path), "rev-parse", "HEAD"]).strip()
        status = checked_output(["/usr/bin/git", "-C", str(path), "status",
                                 "--porcelain", "--untracked-files=all"])
        assert revision == pin["state"]["revision"] and not status, (ref["identity"], revision, status)
        dependencies.append({"identity": ref["identity"], "location": ref["location"],
                             "name": row["subpath"], "revision": revision, "status": status})
    assert {p.name for p in checkout_root.iterdir()} == {row["subpath"] for row in rows}
    return sorted(dependencies, key=lambda row: row["identity"])


def growth(root, limit):
    text = checked_output(["/usr/bin/du", "-sk", str(root)], timeout=30)
    allocated = int(text.split()[0]) * 1024
    fact = {"at": now(), "allocatedOwnedBytes": allocated, "allowedOwnedBytes": limit,
            "peakGrowthMeasured": False, "includesFreshDependencyCache": True}
    assert allocated <= limit, fact
    return fact
