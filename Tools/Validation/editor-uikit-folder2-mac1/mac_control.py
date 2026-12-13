"""Submit once, observe original lifetime, and independently close an owned phase."""
from pathlib import Path
import argparse, fcntl, json, os, plistlib, signal, subprocess, sys, time
from mac_support import (ROOT, HERE, SOURCE_SHA, AGENT, bind, phase_path, label_for,
                         gui_state, atomic, sha, process_witnesses, absent_sample,
                         protected_device_check)
OUTER_DEADLINE = {"resolve": 600, "build": 1440, "test": 1020}

def submit(phase, attempt, resolver_attempt, build_attempt):
    folder = phase_path(phase, attempt)
    m, env, plan, contract = bind(phase, attempt)
    assert not (folder / "SUBMITTED.json").exists() and not (folder / "RESULT.json").exists()
    label = label_for(phase, attempt)
    assert not gui_state(label)["present"]
    program = ["/usr/bin/python3", "-B", str(HERE / "mac_phase.py"), phase,
               "--attempt", str(attempt), "--resolver-attempt", str(resolver_attempt),
               "--build-attempt", str(build_attempt)]
    plist = folder / "worker.plist"
    assert not plist.exists()
    plist.write_bytes(plistlib.dumps({"Label": label, "ProgramArguments": program,
        "WorkingDirectory": str(ROOT), "RunAtLoad": True, "KeepAlive": False,
        "StandardOutPath": str(folder / "worker.stdout"),
        "StandardErrorPath": str(folder / "worker.stderr"),
        "EnvironmentVariables": {"PYTHONDONTWRITEBYTECODE": "1",
                                 "DEVELOPER_DIR": "/Applications/Xcode.app/Contents/Developer"}}))
    started = time.monotonic()
    r = subprocess.run(["/bin/launchctl", "bootstrap", "gui/501", str(plist)],
                       capture_output=True, text=True, timeout=20)
    atomic(folder / "SUBMITTED.json", {"sourceSHA": SOURCE_SHA, "rootAgentID": AGENT,
        "phase": phase, "attempt": attempt, "label": label, "program": program,
        "plistSHA256": sha(plist), "exitCode": r.returncode, "stdout": r.stdout,
        "stderr": r.stderr, "at": m.utc(), "outerDeadlineSeconds": OUTER_DEADLINE[phase]})
    assert r.returncode == 0, r.stderr
    # No blocking launchctl/ps callback is attached to any native child.
    # The terminal receipt is read only after its original Darwin birth disappears.
    worker = None
    while time.monotonic() - started < OUTER_DEADLINE[phase]:
        p = folder / "WORKER.json"
        if p.is_file() and worker is None:
            worker = json.loads(p.read_text())
            assert worker["sourceSHA"] == SOURCE_SHA and worker["phase"] == phase
        if worker is not None:
            identity = worker["identity"]
            current = m.process_identity(identity["pid"])
            if current is None or not m.same_process(current, identity):
                terminal = gui_state(label)
                assert terminal["present"] and terminal["pid"] is None
                result = json.loads((folder / "RESULT.json").read_text())
                assert terminal["lastExitCode"] == result["plannedExitCode"]
                atomic(folder / "WORKER-TERMINAL.json", {"at": m.utc(), "sourceSHA": SOURCE_SHA,
                    "worker": worker, "currentIdentity": current, "gui": terminal,
                    "resultSHA256": sha(folder / "RESULT.json"),
                    "workerBirthAbsent": True, "actualExitCode": terminal["lastExitCode"]})
                return terminal["lastExitCode"]
        time.sleep(0.5)
    # Do not signal an unidentified or reused worker/group. The complete native
    # timeout has its own original run_owned handler. A late outer timeout remains
    # unresolved and requires the same known worker identity to be closed.
    atomic(folder / "OUTER-TIMEOUT.json", {"at": m.utc(), "sourceSHA": SOURCE_SHA,
          "worker": worker, "seconds": time.monotonic()-started,
          "signalsSent": [], "physicalClosure": "NOT_PROVEN"})
    raise TimeoutError("Owned GUI worker did not produce a qualified terminal exit")

def close(phase, attempt):
    folder = phase_path(phase, attempt)
    m, env, plan, contract = bind(phase, attempt, toolchain=False)
    out = folder / "PHYSICAL-CLOSURE.json"
    assert not out.exists()
    result_path = folder / "RESULT.json"
    result = json.loads(result_path.read_text())
    terminal = json.loads((folder / "WORKER-TERMINAL.json").read_text())
    assert terminal["sourceSHA"] == result["sourceSHA"] == SOURCE_SHA
    assert terminal["resultSHA256"] == sha(result_path) and terminal["workerBirthAbsent"]
    assert terminal["actualExitCode"] == result["plannedExitCode"]
    witnesses = process_witnesses(m, folder)
    receipt = {"schema": 1, "rootAgentID": AGENT, "sourceSHA": SOURCE_SHA,
               "phase": phase, "attempt": attempt, "closed": False,
               "resultSHA256": sha(result_path), "startedAt": m.utc(),
               "scope": "Only this private Mac1 phase, not other Notebook/Hanlin work"}
    try:
        receipt["absenceBefore"] = [absent_sample(m, witnesses)]
        time.sleep(0.25)
        receipt["absenceBefore"].append(absent_sample(m, witnesses))
        label = label_for(phase, attempt)
        state = gui_state(label)
        if state["present"]:
            assert state["pid"] is None and state["lastExitCode"] == terminal["actualExitCode"]
            r = subprocess.run(["/bin/launchctl", "bootout", "gui/501/" + label],
                               capture_output=True, text=True, timeout=20)
            receipt["bootout"] = {"exitCode": r.returncode, "stdout": r.stdout, "stderr": r.stderr}
            assert r.returncode == 0
        receipt["guiAfter"] = gui_state(label)
        assert not receipt["guiAfter"]["present"]
        owner_path = folder / "SIMULATOR-OWNERSHIP.json"
        if phase == "test" and owner_path.is_file():
            owner = json.loads(owner_path.read_text())
            protected_device_check(owner)
            data = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "devices", "-j"], env))
            rows = [d for runtime, ds in data["devices"].items() if runtime == owner["runtime"]
                    for d in ds if d["udid"] == owner["udid"]]
            assert len(rows) == 1 and rows[0]["name"] == owner["name"] and rows[0]["isAvailable"]
            receipt["ownedSimulator"] = rows[0]
            assert rows[0]["state"] == "Shutdown", "Original test shutdown is not physically proven"
        receipt["source"] = m.verify_source()
        assert receipt["source"]["mismatches"] == []
        receipt["lockSHA256"] = m.sha(m.BASELINE)
        assert receipt["lockSHA256"] == m.sha(m.PROJECT_LOCK) == m.LOCK_SHA
        locks = []
        try:
            for name in ("native-operation.lock", "private-package-cache.lock"):
                lock = (ROOT / name).open("a+b")
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                locks.append(lock)
            receipt["ownLocksAvailable"] = True
        finally:
            for lock in reversed(locks):
                lock.close()
        receipt["absenceAfter"] = [absent_sample(m, witnesses)]
        time.sleep(0.25)
        receipt["absenceAfter"].append(absent_sample(m, witnesses))
        receipt["closed"] = True
        receipt["futureRAMBytes"] = receipt["futureNewBytes"] = 0
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["endedAt"] = m.utc()
        atomic(out, receipt)
    return 0

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["submit", "close"])
    p.add_argument("phase", choices=["resolve", "build", "test"])
    p.add_argument("--attempt", type=int, default=1)
    p.add_argument("--resolver-attempt", type=int, default=1)
    p.add_argument("--build-attempt", type=int, default=1)
    a = p.parse_args()
    if a.action == "submit":
        raise SystemExit(submit(a.phase, a.attempt, a.resolver_attempt, a.build_attempt))
    raise SystemExit(close(a.phase, a.attempt))
