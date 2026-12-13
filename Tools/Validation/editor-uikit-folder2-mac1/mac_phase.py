"""One original UIKit phase in a private shared-Mac namespace; no maintenance."""
from pathlib import Path
import argparse, fcntl, json, os, signal, sys, traceback
from mac_support import (ROOT, SOURCE_SHA, AGENT, bind, admit, phase_path,
                         original_command, protected_device_check, atomic, sha)
from startup_diagnostic import start_diagnostic, stop_diagnostic

def main(phase, attempt, resolver_attempt, build_attempt):
    folder = phase_path(phase, attempt)
    m, env, plan, contract = bind(phase, attempt)
    assert not (folder / "RESULT.json").exists()
    if os.getpgrp() != os.getpid():
        os.setsid()
    assert os.getpgrp() == os.getpid()
    atomic(folder / "WORKER.json", {"sourceSHA": SOURCE_SHA, "phase": phase, "attempt": attempt,
           "identity": m.process_identity(os.getpid()), "at": m.utc(), "rootAgentID": AGENT,
           "command": sys.argv, "privateProcessGroup": True})
    result = {"schema": 1, "sourceSHA": SOURCE_SHA, "phase": phase, "attempt": attempt,
              "startedAt": m.utc(), "status": "FAILED", "plan": plan,
              "executionRoute": "shared Mac1 original unit host; private cache; no maintenance",
              "executedCases": 0, "globalPhysicalClosure": "NOT_CLAIMED; independent close required"}
    locks = []
    pins = None
    def interrupted(number, frame):
        raise InterruptedError("Owned Mac UIKit phase interrupted: " + str(number))
    previous = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        for name in ("native-operation.lock", "private-package-cache.lock"):
            lock = (ROOT / name).open("a+b")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            locks.append(lock)
        assert m.metadata(["/bin/launchctl", "managername"], env) == "Aqua"
        assert m.metadata(["/bin/launchctl", "manageruid"], env) == "501"
        assert m.metadata(["/usr/bin/xcodebuild", "-version"], env) == "Xcode 27.0\nBuild version 27A266a"
        assert m.metadata(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"], env) == "27.0"
        m.save("SOURCE-BEFORE.json", m.verify_source())
        expected = m.expected_ledger()
        m.save("EXPECTED-TESTS.json", expected)
        rows = json.loads(m.BASELINE.read_text())["pins"]
        pins = {row["identity"]: row for row in rows}
        assert len(rows) == len(pins) == 4
        m.save("ORIGINAL-PINS.json", {"lockSHA256": m.LOCK_SHA, "pins": rows})
        m.save("CACHE-BEFORE.json", m.cache_snapshot(plan, pins, env))
        m.save("CHECKOUTS-BEFORE.json", m.checkout_snapshot(plan, pins, env, phase != "resolve"))
        if phase in ("build", "test"):
            resolved, receipt = m.prerequisite("resolve", resolver_attempt, "PASS_STRICT_GRAPH")
            assert resolved["plan"] == plan
            m.save("RESOLVER-ADMISSION.json", receipt)
        bft = None
        if phase == "test":
            bft, receipt = m.prerequisite("build", build_attempt, "PASS_BFT_SIGNATURES_RESOURCES")
            assert bft["plan"] == plan
            m.save("BFT-ADMISSION.json", receipt)
            owner = json.loads((folder / "SIMULATOR-OWNERSHIP.json").read_text())
            protected_device_check(owner)
        forecast = admit(m, env, phase, attempt)
        if phase in ("resolve", "build"):
            command = original_command(m, plan, forecast, phase)
            m.save("RUN.json", {"sourceSHA": SOURCE_SHA, "phase": phase, "command": command,
                               "originalStrictInnerCommand": True, "managedHelperInvoked": False,
                               "cacheLane": "private", "nativeTestsRun": False})
            code, closure = m.run_owned(command, ROOT / "source", env,
                                       240 if phase == "resolve" else 900, phase=phase)
            result.update(exitCode=code, ownedPhaseClosure=closure)
            assert code == 0
            if phase == "build":
                result.update(m.verify_built_host(plan, env))
                result["status"] = "PASS_BFT_SIGNATURES_RESOURCES"
            else:
                result["status"] = "PASS_STRICT_GRAPH"
        else:
            diagnostic = start_diagnostic(m, env)
            try:
                result.update(m.execute_test(plan, bft, phase_path("build", build_attempt), expected, env))
            finally:
                stop_diagnostic(diagnostic)
            assert result["status"] == "NATIVE2_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE"
            assert result["executedCases"] == result["qualification"]["exactCaseCount"] == 2
    except BaseException as error:
        result["error"] = repr(error)
        result["traceback"] = traceback.format_exc()
        result["status"] = "FAILED"
        for name in ("TEST-OBSERVATION.json", "TEST-OBSERVATION-PRE-CLOSURE.json"):
            p = folder / name
            if p.is_file():
                observed = json.loads(p.read_text())
                result.update(nativeObservation=observed, executedCases=observed.get("executedCases", 0))
                break
    finally:
        try:
            m.save("SOURCE-AFTER.json", m.verify_source())
            if pins is not None:
                m.save("CACHE-AFTER.json", m.cache_snapshot(plan, pins, env))
                m.save("CHECKOUTS-AFTER.json", m.checkout_snapshot(plan, pins, env, True))
            result["inputsUnchanged"] = True
        except BaseException as error:
            result["postflightError"] = repr(error)
            result["status"] = "FAILED"
        result["endedAt"] = m.utc()
        result["plannedExitCode"] = 0 if result["status"] in {
            "PASS_STRICT_GRAPH", "PASS_BFT_SIGNATURES_RESOURCES",
            "NATIVE2_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE"} else 1
        atomic(folder / "RESULT.json", result)
        for lock in reversed(locks):
            lock.close()
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    return result["plannedExitCode"]

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["resolve", "build", "test"])
    p.add_argument("--attempt", type=int, default=1)
    p.add_argument("--resolver-attempt", type=int, default=1)
    p.add_argument("--build-attempt", type=int, default=1)
    a = p.parse_args()
    raise SystemExit(main(a.phase, a.attempt, a.resolver_attempt, a.build_attempt))
