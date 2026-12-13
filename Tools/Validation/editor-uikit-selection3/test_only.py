"""Execute exactly the three original UIKit selection oracle tests with additive geometry diagnostics."""
from pathlib import Path
import fcntl, json, os, sys, traceback
from ci_support import SOURCE_SHA, worker_entry, capacity, save, sha, now
from ci_binding import bind, graph, choose_existing_simulator
from startup_diagnostic import start_diagnostic, stop_diagnostic

def main(root):
    result = {"schema": 1, "sourceSHA": SOURCE_SHA, "outcome": "FAILED",
              "status": "FAILED", "testCountPassed": 0, "missingOrFailed": [],
              "unexpectedCases": [], "executedCases": 0, "startedAt": now()}
    m = env = plan = None
    try:
        c = worker_entry(root, "test")
        assert os.getuid() == 501
        with (root / ".run.lock").open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            m, env, plan, source, expected = bind(root, "test")
            assert m.metadata(["/bin/launchctl", "managername"], env) == "Aqua"
            assert m.metadata(["/bin/launchctl", "manageruid"], env) == "501"
            result["plan"] = plan
            bft_path = root / "BUILD-RESULT.json"
            bft = json.loads(bft_path.read_text())
            assert bft["sourceSHA"] == SOURCE_SHA and bft["outcome"] == "RETAINED_BUILD_QUALIFIED_TESTS_NOT_RUN"
            assert bft["status"] == "PASS_RETAINED_BFT_SIGNATURES_RESOURCES" and bft["plan"] == plan
            assert bft["compileInvoked"] is False and bft["retainedBuildRunID"] == 49150539650
            assert sha(root / "REUSED-BUILD-ADMISSION.json") == bft["reusedBuildAdmissionSHA256"]
            m.save("BFT-ADMISSION.json", {"path": str(bft_path), "sha256": sha(bft_path),
                    "scope": "Immutable BFT from run49150539650 revalidated in this run; no recompilation. Current admission worker physically closed"})
            m.save("SOURCE-BEFORE.json", source)
            m.save("DEPENDENCIES-BEFORE.json", graph(m, plan, env, True))
            m.save("EXPECTED-TESTS.json", expected)
            capacity(root, json.loads((root / "TEST-ALLOCATION.json").read_text()))
            choose_existing_simulator(m, env)
            diagnostic = start_diagnostic(m, env)
            try:
                result.update(m.execute_test(plan, bft, root / "uikit-build", expected, env))
            finally:
                stop_diagnostic(diagnostic)
            assert result["status"] == "NATIVE3_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE"
            assert result["qualification"]["exactCaseCount"] == 3 and result["executedCases"] == 3
            result["testCountPassed"] = 3
            result["outcome"] = "PASSED"
    except BaseException as error:
        result["error"] = repr(error)
        result["traceback"] = traceback.format_exc()
        if m is not None:
            for name in ("TEST-OBSERVATION.json", "TEST-OBSERVATION-PRE-CLOSURE.json"):
                path = m.EV / name
                if path.exists():
                    observed = json.loads(path.read_text())
                    result["nativeObservation"] = observed
                    result["executedCases"] = observed.get("executedCases", 0)
                    break
    finally:
        if m is not None:
            try:
                m.save("SOURCE-AFTER.json", m.verify_source())
                m.save("DEPENDENCIES-AFTER.json", graph(m, plan, env, True))
            except BaseException as error:
                result["postflightError"] = repr(error)
                result["outcome"] = "FAILED"
        result["endedAt"] = now()
        save(root, "RESULT.json", result)
        print(json.dumps(result), flush=True)
    return 0 if result["outcome"] == "PASSED" else 1

if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
