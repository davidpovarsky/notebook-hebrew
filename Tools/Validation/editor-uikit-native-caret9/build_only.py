"""Build the unchanged original iOS target; no XCTest case is executed here."""
from pathlib import Path
import fcntl, json, os, sys, traceback
from ci_support import SOURCE_SHA, context, verify_ci, worker_entry, capacity, save, sha, now
from ci_binding import bind, xcode_command, graph

def main(root):
    result = {"schema": 1, "sourceSHA": SOURCE_SHA, "outcome": "FAILED",
              "status": "FAILED", "nativeTestsRun": False, "startedAt": now()}
    m = env = plan = None
    resolved = False
    try:
        c = worker_entry(root, "build")
        assert os.getuid() == 501
        with (root / ".run.lock").open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            m, env, plan, source, expected = bind(root, "build")
            assert m.metadata(["/bin/launchctl", "managername"], env) == "Aqua"
            assert m.metadata(["/bin/launchctl", "manageruid"], env) == "501"
            result["plan"] = plan
            m.save("SOURCE-BEFORE.json", source)
            m.save("EXPECTED-TESTS.json", expected)
            allocation = json.loads((root / "BUILD-ALLOCATION.json").read_text())
            capacity(root, allocation)
            m.save("DEPENDENCIES-BEFORE.json", graph(m, plan, env, False))
            command = xcode_command(m, plan, "resolve")
            m.save("RESOLVE-COMMAND.json", {"command": command, "timeoutSeconds": 240, "freshFourPinGraph": True})
            code, closure = m.run_owned(command, root / "source", env, 240, phase="resolve")
            result["resolveExitCode"] = code
            assert code == 0
            resolved = True
            m.save("RESOLVED-GRAPH.json", graph(m, plan, env, True))
            m.save("SOURCE-AFTER-RESOLVE.json", m.verify_source())
            capacity(root, allocation)
            command = xcode_command(m, plan, "build")
            m.save("BUILD-COMMAND.json", {"command": command, "timeoutSeconds": 900, "jobs": 1,
                    "resourceProfile": c["resourceProfile"], "originalSharedMacJobs": 2})
            code, closure = m.run_owned(command, root / "source", env, 900, phase="build")
            result["exitCode"] = code
            result["ownedPhaseClosure"] = closure
            assert code == 0
            result.update(m.verify_built_host(plan, env))
            result["status"] = "PASS_BFT_SIGNATURES_RESOURCES"
            result["outcome"] = "BUILD_PASSED_TESTS_NOT_RUN"
    except BaseException as error:
        result["error"] = repr(error)
        result["traceback"] = traceback.format_exc()
    finally:
        if m is not None:
            try:
                m.save("SOURCE-AFTER.json", m.verify_source())
                m.save("DEPENDENCIES-AFTER.json", graph(m, plan, env, resolved))
            except BaseException as error:
                result["postflightError"] = repr(error)
                result["outcome"] = result["status"] = "FAILED"
        result["endedAt"] = now()
        save(root, "BUILD-RESULT.json", result)
        print(json.dumps(result), flush=True)
    return 0 if result["outcome"] == "BUILD_PASSED_TESTS_NOT_RUN" else 1

if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
