#!/usr/bin/env python3
"""Independent factual binding of the accepted Session15 physical-return protocol.
The historical FULLaebd receipt is provenance for the protocol, not a claimed
historical hash of this adapter. This script never launches tests or sends signals.
"""
from pathlib import Path
import datetime, fcntl, hashlib, json, os, plistlib, re, subprocess, time
import importlib.util, sys

# Same original public libproc identity and group-existence helpers already
# qualified in the strict resolver. Global ps hangs on this host; do not weaken
# the full original result/source/locks/terminal-GUI return protocol.
sys.dont_write_bytecode = True
original_process_path = Path("/Users/m1/builds/notebook-torah-final-010da439/evidence-sefaria2-resolve01/resolve_sefaria2.py")
assert hashlib.sha256(original_process_path.read_bytes()).hexdigest() == "34e76e2160338da30d40a8d532cab55bfa74236588c3edda45557b3ef2742b5a"
original_process_spec = importlib.util.spec_from_file_location("sefaria2_original_process", original_process_path)
original_process = importlib.util.module_from_spec(original_process_spec)
original_process_spec.loader.exec_module(original_process)

root = Path("/Users/m1/builds/notebook-torah-final-010da439")
ev = root / "native-sefaria2-01"
source_sha = "5c08d365419bbd25ba9ca5c65edaff0907f5f422"
manifest_sha = "b25138c192c4a7b6174edbc6f776914e13f6744026f74dab07bc86554b1f28f1"
runner_sha = "24a553dd67fdc6627b49c8412bb28889df9492058b69c8ab4d4ff99e0b85a942"
dispatcher_sha = "2f7585d7fea6a53273a2bf188a9b11716e65b8322b91e2d82e905fba12d9d31c"
job = "sefaria2-5d1c1ec6-01"
label = "com.notebook.qa.1e6." + job
deadline = time.monotonic() + 60
output = ev / "PHYSICAL-CLOSURE-LIBPROC.json"
assert not output.exists()
record = {"schema": 1, "sourceSHA": source_sha, "state": "CLOSURE_NOT_PROVEN",
          "nativeAcceptance": "NOT_QUALIFIED_BY_CLOSER",
          "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
locks = []

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify():
    changed = []
    for row in manifest["files"]:
        p = root / row["path"]
        if row["gitMode"] == "120000":
            okay = p.is_symlink() and p.resolve().is_relative_to(root)
            body = os.readlink(p).encode() if p.is_symlink() else b""
        else:
            okay = p.is_file() and not p.is_symlink() and \
                (p.stat().st_mode & 0o777) == int(row["gitMode"][-3:], 8)
            body = p.read_bytes() if p.is_file() and not p.is_symlink() else b""
        blob = hashlib.sha1(("blob " + str(len(body)) + "\0").encode() + body).hexdigest()
        if not okay or hashlib.sha256(body).hexdigest() != row["sha256"] or blob != row["gitBlob"]:
            changed.append(row["path"])
    return changed

def command(argv, timeout=10):
    remaining = deadline - time.monotonic()
    assert remaining > 1, "Physical-return deadline exhausted"
    return subprocess.run(argv, capture_output=True, text=True,
                          timeout=min(timeout, remaining))

def read(name):
    path = ev / name
    assert path.is_file() and not path.is_symlink(), name
    return json.loads(path.read_bytes())

try:
    assert os.getuid() == 501
    assert digest(ev / "run_sefaria2.py") == runner_sha
    assert digest(ev / "root_dispatch.py") == dispatcher_sha
    assert digest(ev / "SOURCE-MANIFEST.json") == manifest_sha
    manifest = read("SOURCE-MANIFEST.json")
    assert manifest["notebookSHA"] == source_sha and len(manifest["files"]) == 594
    result = read("RESULT.json")
    assert result["sourceSHA"] == source_sha and result["expectedTests"] == 2
    admission = read("ROOT-LOCK-ADMISSION.json")
    wrapper = read("ROOT-WRAPPER-EXIT.json")
    pid, group = admission["pid"], admission["pgid"]
    record["wrapperIdentity"] = {"pid": pid, "pgid": group}
    record["resultSHA256"] = digest(ev / "RESULT.json")
    assert isinstance(pid, int) and pid > 1 and group == pid
    assert wrapper["pid"] == pid and wrapper["locksReleased"] is True
    assert wrapper["exitCode"] == (0 if result["outcome"] == "PASSED" else 1)
    pids, groups = {pid}, {group}
    processes, exits = {}, {}
    for phase in ("build", "discovery", "test"):
        process_path = ev / ("PROCESS-" + phase + ".json")
        exit_path = ev / ("OWNED-PHASE-EXIT-" + phase + ".json")
        if process_path.exists():
            item = read(process_path.name)
            assert item["phase"] == phase
            assert isinstance(item["pid"], int) and item["pid"] > 1
            assert item["processGroup"] == item["pid"]
            assert item["command"][0] == "/usr/bin/swift"
            assert str(root / "source/Packages/NotebookTorahIntegration") in item["command"]
            processes[phase] = item
        if exit_path.exists():
            exits[phase] = read(exit_path.name)
    record["originalProcessReceipts"] = processes
    record["originalExitReceipts"] = exits
    # No started child recorded by either original receipt may disappear from
    # custody. Unqualified or partial started-child records fail closed.
    assert set(processes) == set(exits)
    for phase, item in processes.items():
        ended = exits[phase]
        assert ended["pid"] == item["pid"] and ended["childReaped"] is True
        assert isinstance(ended["returncode"], int)
        pids.add(item["pid"]); groups.add(item["processGroup"])
    for name, values in (("PROCESS.json", processes.values()),
                         ("OWNED-PHASE-EXIT.json", exits.values())):
        if (ev / name).exists():
            actual = read(name)
            assert any(actual == item for item in values), name
    if result["phase"] in ("build", "discovery", "test"):
        assert result["phase"] in processes, "Possible unrecorded original phase child"
    if result["outcome"] == "PASSED":
        assert set(processes) == {"build", "discovery", "test"}
        assert result["testCountPassed"] == 2 and result["nativeExitCode"] == 0
        assert not result["missingOrFailed"] and not result["unexpectedCases"]
        assert not result["sourceMismatches"]
        assert len(result["dependenciesBefore"]) == len(result["dependenciesAfter"]) == 7
        assert result["dependenciesBefore"] == result["dependenciesAfter"]
        assert all(v == ["passed"] for v in result["caseResults"].values())
        assert len(result["caseResults"]) == 2
        record["nativeAcceptance"] = "ORIGINAL_RESULT_REPORTS_TWO_PASSED"
    lock_names = ["d23e592e545e6b56021efaf3.workspace.lock",
                  "531d350288f23d256d9f2e49.packages.lock"]
    expected_locks = [str(Path("/Users/m1/.local/state/mac-storage/locks") / n)
                      for n in lock_names]
    assert admission["locks"] == expected_locks
    for path in [Path(x) for x in expected_locks] + [ev / ".run.lock"]:
        assert path.is_file() and not path.is_symlink(), str(path)
        fd = path.open("rb")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            fd.close()
            raise
        locks.append(fd)
    plist_path = ev / "GUI" / (job + ".plist")
    assert plist_path.is_file() and not plist_path.is_symlink()
    plist = plistlib.loads(plist_path.read_bytes())
    assert plist["Label"] == label
    assert plist["ProgramArguments"] == ["/usr/bin/python3", str(ev / "root_dispatch.py")]
    before = command(["/bin/launchctl", "print", "gui/501/" + label])
    if before.returncode == 0:
        assert not re.search(r"(?m)^\s*pid = [1-9][0-9]*\s*$", before.stdout)
        assert re.search(r"(?m)^\s*state = not running\s*$", before.stdout)
        removed = command(["/bin/launchctl", "bootout", "gui/501/" + label])
        assert removed.returncode == 0, removed.stderr
        after = command(["/bin/launchctl", "print", "gui/501/" + label])
    else:
        after = before
    assert after.returncode != 0
    assert "Could not find service" in (after.stdout + after.stderr)
    record["gui"] = {"label": label, "state": "ABSENT_AFTER_OWNED_TERMINAL_CHECK"}
    samples = []
    record["samples"] = samples
    for index in range(2):
        found = []
        for seen_pid in sorted(pids):
            identity = original_process.process_identity(seen_pid)
            if identity is not None:
                found.append({"pid": seen_pid, "identity": identity})
        for seen_group in sorted(groups):
            if original_process.group_exists(seen_group):
                found.append({"pgid": seen_group, "groupExists": True})
        samples.append({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        "matched": found})
        assert not found, found
        if index == 0:
            assert deadline - time.monotonic() > 2
            time.sleep(1)
    mismatches = verify()
    actual_lock = digest(root / "source/Packages/NotebookTorahIntegration/Package.resolved")
    source_qualified = not mismatches and actual_lock == \
        "b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189"
    assert time.monotonic() < deadline
    # Physical return and source qualification are distinct facts. An input
    # mismatch cannot turn into a test pass or an imaginary active reservation.
    if not source_qualified:
        record["nativeAcceptance"] = "NOT_QUALIFIED_INPUT_MISMATCH"
    record.update(state="PHYSICALLY_CLOSED",
                  pids=sorted(pids), processGroups=sorted(groups),
                  originalPhaseNames=sorted(processes), sourceMismatches=mismatches,
                  sourceInputCount=594, currentSourceQualified=source_qualified,
                  currentLockSHA256=actual_lock, allNormalLocksAvailable=True,
                  nextPhaseAllocation=0)
except BaseException as error:
    record["error"] = repr(error)
finally:
    for fd in reversed(locks):
        fd.close()
    record["normalLocksReleased"] = True
    record["endedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with output.open("x") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record), flush=True)
raise SystemExit(0 if record["state"] == "PHYSICALLY_CLOSED" else 1)
