"""Submit one explicitly admitted private Aqua501 job. No global process inventory."""
from pathlib import Path
import json, os, plistlib, re, signal, sys, time
from worker import (ROOT, SOURCE_ROOT, PHASE, CONTROL, SOURCE, LABEL, OWNER,
                    contract, fresh_entry, original, private_directory, save, now,
                    WindowDeadline, MIN_WORKER_WINDOW_SECONDS, OWNED_CLEANUP_SECONDS)

def main(submit):
    assert submit, "Explicit --submit is required; preparation alone does not run on Mac"
    c = contract()
    fresh_entry(c, launcher=True)
    window = WindowDeadline(c)
    assert not PHASE.exists() and not (ROOT / "launcher01").exists()
    for name in ["derived", "packages"]:
        private_directory(ROOT / name)
    PHASE.mkdir(mode=0o700)
    evidence = ROOT / "launcher01"
    evidence.mkdir(mode=0o700)
    module = original()
    module.EV = evidence
    env = module.original_environment()
    save(evidence / "ENTRY.json", {"at": now(), "identity": module.process_identity(os.getpid()),
         "sourceSHA": SOURCE, "controlSHA": c["controlSHA"], "owner": OWNER, "label": LABEL,
         "submitRequested": submit, "globalPhysicalClosure": "CALLER_MUST_OBSERVE_LAUNCHER_RETURN"})
    label_path = ROOT / "worker.plist"
    assert not label_path.exists()
    program = [c["python"], "-B", str(SOURCE_ROOT / CONTROL / "worker.py")]
    assert Path(program[2]).is_file()
    payload = {"Label": LABEL, "ProgramArguments": program, "RunAtLoad": True, "KeepAlive": False,
               "WorkingDirectory": str(SOURCE_ROOT), "LimitLoadToSessionType": "Aqua",
               "StandardOutPath": str(PHASE / "worker.stdout"), "StandardErrorPath": str(PHASE / "worker.stderr"),
               "EnvironmentVariables": {"DEVELOPER_DIR": "/Applications/Xcode.app/Contents/Developer",
                    "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1"}}
    with label_path.open("xb") as stream:
        stream.write(plistlib.dumps(payload))
    reread = plistlib.loads(label_path.read_bytes())
    assert reread["Label"] == LABEL and reread["ProgramArguments"] == program
    result = {"at": now(), "sourceSHA": SOURCE, "controlSHA": c["controlSHA"], "label": LABEL,
              "program": program, "plist": str(label_path), "submitted": False,
              "status": "PREPARED_NOT_SUBMITTED", "native": "NOT_RUN"}
    save(evidence / "RESULT.json", result)
    try:
        window.arm(MIN_WORKER_WINDOW_SECONDS + OWNED_CLEANUP_SECONDS)
        if submit:
            window.require(MIN_WORKER_WINDOW_SECONDS + 40 + OWNED_CLEANUP_SECONDS, "label-before")
            code, closure = module.run_owned(["/bin/launchctl", "print", "gui/501/" + LABEL],
                                             ROOT, env, 20, phase="label-before")
            output = (evidence / "label-before.log").read_text(errors="replace")
            assert code != 0 and "Could not find service" in output and LABEL in output, output
            result["absenceBefore"] = {"exitCode": code, "closure": closure}
            save(evidence / "RESULT.json", result)
            window.require(MIN_WORKER_WINDOW_SECONDS + 20 + OWNED_CLEANUP_SECONDS, "bootstrap")
            result["bootstrapAttempted"] = True
            result["status"] = "BOOTSTRAP_ATTEMPTED_WORKER_ENTRY_MUST_BE_JOINED"
            save(evidence / "RESULT.json", result)
            try:
                code, closure = module.run_owned(["/bin/launchctl", "bootstrap", "gui/501", str(label_path)],
                                                 ROOT, env, 20, phase="bootstrap")
                result["bootstrap"] = {"exitCode": code, "closure": closure}
                result["submitted"] = code == 0
                result["status"] = "SUBMITTED_NATIVE_RESULT_PENDING" if code == 0 else "BOOTSTRAP_FAILED"
                assert code == 0, "The private launch job did not bootstrap"
            except BaseException as error:
                result["bootstrapError"] = repr(error)
                result["workerEntryRequiredEvenOnLauncherFailure"] = True
                raise
            finally:
                result["window"] = window.record()
                save(evidence / "RESULT.json", result)
    finally:
        result["window"] = window.record()
        save(evidence / "RESULT.json", result)
        window.disarm()
    print(json.dumps(result))
    return 0

if __name__ == "__main__":
    assert sys.argv[1:] == ["--submit"], "Explicit --submit is required"
    def cancelled(signum, frame):
        raise KeyboardInterrupt("Owned launcher interrupted by signal " + str(signum))
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, cancelled)
    raise SystemExit(main(True))
