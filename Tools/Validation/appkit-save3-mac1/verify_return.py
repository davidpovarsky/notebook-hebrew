"""Independent source/process/GUI return for one original AppKit worker. No fresh SDK admission."""
from pathlib import Path
import fcntl, json, os, re, signal, time, traceback
from worker import (ROOT, SOURCE_ROOT, PHASE, CONTROL, SOURCE, LABEL, OWNER, EXPECTED,
                    contract, original, private_directory, save, now, sha)

def lifetime_absent(initial, current):
    # A known birth remains live even if that same process changed its group.
    assert initial is not None and initial["pid"] > 0
    if current is None:
        return True
    assert current["pid"] == initial["pid"]
    return current["birth"] != initial["birth"]

def main():
    c = contract()  # Immutable source/namespace binding only; do not refresh native SDK or entry capacity here.
    private_directory(PHASE)
    result = json.loads((PHASE / "RESULT.json").read_text())
    entry = json.loads((PHASE / "WORKER-ENTRY.json").read_text())
    launch = json.loads((ROOT / "launcher01/RESULT.json").read_text())
    launcher_entry = json.loads((ROOT / "launcher01/ENTRY.json").read_text())
    assert result["source"] == entry["sourceSHA"] == launch["sourceSHA"] == SOURCE
    assert entry["controlSHA"] == launch["controlSHA"] == launcher_entry["controlSHA"] == c["controlSHA"]
    assert launcher_entry["sourceSHA"] == SOURCE and launcher_entry["owner"] == OWNER
    assert entry["label"] == launch["label"] == launcher_entry["label"] == LABEL and launch.get("bootstrapAttempted")
    assert result["phase"] == "complete" and result["outcome"] in ("PASS", "FAIL")
    evidence = ROOT / "return01"
    assert not evidence.exists()
    evidence.mkdir(mode=0o700)
    module = original()
    module.EV = evidence
    env = module.original_environment()
    observer = module.process_identity(os.getpid())
    save(evidence / "ENTRY.json", {"at": now(), "identity": observer, "sourceSHA": SOURCE,
         "owner": OWNER, "globalPhysicalClosure": "CALLER_MUST_OBSERVE_RETURN_READER_EXIT"})
    receipts = []
    for directory in [PHASE, ROOT / "launcher01"]:
        receipts += [(str(path.relative_to(ROOT)), json.loads(path.read_text()))
                     for path in sorted(directory.glob("OWNED-PHASE-EXIT-*.json"))]
    assert receipts
    samples = []
    def sample():
        current = module.process_identity(entry["identity"]["pid"])
        assert lifetime_absent(entry["identity"], current), "The original GUI worker lifetime is still present"
        launcher_now = module.process_identity(launcher_entry["identity"]["pid"])
        assert lifetime_absent(launcher_entry["identity"], launcher_now), "The original launcher lifetime is still present"
        scopes = []
        for path, receipt in receipts:
            pid = receipt["pid"]
            if pid is None:
                assert receipt["identity"] is None and not receipt["childReaped"]
                scopes.append({"receipt": path, "childNeverStarted": True})
                continue
            assert isinstance(pid, int) and pid > 0 and receipt["childReaped"]
            observed = module.process_identity(pid)
            assert lifetime_absent(receipt["identity"], observed), (path, observed)
            present = module.group_exists(pid)
            assert present is False, ("An owned original process group remains; no unqualified signal is issued", path)
            scopes.append({"receipt": path, "originalIdentity": receipt["identity"],
                           "identityNow": observed, "groupPresent": present})
        return {"at": now(), "workerNow": current, "launcherNow": launcher_now, "ownedScopes": scopes}
    samples.append(sample())
    time.sleep(0.25)
    samples.append(sample())
    code, closure = module.run_owned(["/bin/launchctl", "print", "gui/501/" + LABEL],
                                     ROOT, env, 20, phase="gui-before-return")
    output = (evidence / "gui-before-return.log").read_text(errors="replace")
    gui = {"label": LABEL, "exitCode": code, "closure": closure}
    if code == 0:
        expected_program = launch["program"]
        assert all(value in output for value in expected_program)
        assert re.search(r"^\s*state = (not running|exited)\s*$", output, re.M), output
        assert not re.search(r"^\s*pid = [1-9][0-9]*\s*$", output, re.M), output
        runs = re.search(r"^\s*runs = ([0-9]+)\s*$", output, re.M)
        assert runs and int(runs.group(1)) == 1, "Exactly one private worker run is required"
        code, bootout = module.run_owned(["/bin/launchctl", "bootout", "gui/501/" + LABEL],
                                         ROOT, env, 20, phase="gui-bootout")
        assert code == 0
        gui["bootout"] = bootout
    else:
        assert "Could not find service" in output and LABEL in output, output
        gui["alreadyAbsent"] = True
    code, closure = module.run_owned(["/bin/launchctl", "print", "gui/501/" + LABEL],
                                     ROOT, env, 20, phase="gui-after-return")
    output = (evidence / "gui-after-return.log").read_text(errors="replace")
    assert code != 0 and "Could not find service" in output and LABEL in output, output
    gui["absenceAfter"] = {"exitCode": code, "closure": closure}
    manifest = json.loads((SOURCE_ROOT / CONTROL / "source-manifest.json").read_text())
    source = module.source_snapshot(ROOT, manifest)
    assert source["entryCount"] == 451 and not source["mismatches"]
    expected = json.loads((SOURCE_ROOT / CONTROL / "EXPECTED.json").read_text())
    assert sha(SOURCE_ROOT / "Packages/NotebookKit/Package.resolved") == expected["lockSHA256"]
    with (ROOT / ".native.lock").open("r+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_free = True
        fcntl.flock(lock, fcntl.LOCK_UN)
    receipts += [(str(path.relative_to(ROOT)), json.loads(path.read_text()))
                 for path in sorted(evidence.glob("OWNED-PHASE-EXIT-*.json"))]
    samples_after = [sample()]
    time.sleep(0.25)
    samples_after.append(sample())
    record = {"at": now(), "status": "OWNED_NATIVE_WORKER_AND_CHILDREN_RETURNED",
              "sourceSHA": SOURCE, "controlSHA": c["controlSHA"], "source": source,
              "resultSHA256": sha(PHASE / "RESULT.json"), "nativeOutcome": result["outcome"],
              "nativeTests": result["tests"], "samplesBefore": samples, "samplesAfter": samples_after,
              "gui": gui, "lockFree": lock_free, "returnReaderIdentity": observer,
              "globalPhysicalClosure": "AWAITING_CALLER_OBSERVATION_OF_THIS_READER_EXIT",
              "retainedSourceCachesAndProductsDeleted": False}
    save(evidence / "RETURN.json", record)
    print(json.dumps({"status": record["status"], "path": str(evidence / "RETURN.json"),
                      "sha256": sha(evidence / "RETURN.json"), "native": result["tests"],
                      "returnReaderIdentity": observer}))
    return 0

if __name__ == "__main__":
    def cancelled(signum, frame):
        raise KeyboardInterrupt("Owned return reader interrupted by signal " + str(signum))
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, cancelled)
    try:
        code = main()
    except BaseException as error:
        evidence = ROOT / "return01"
        if evidence.is_dir() and not evidence.is_symlink():
            save(evidence / "RETURN-ERROR.json", {"at": now(), "status": "CLOSURE_NOT_PROVEN",
                 "error": repr(error), "traceback": traceback.format_exc(),
                 "globalPhysicalClosure": "CALLER_MUST_OBSERVE_RETURN_READER_EXIT"})
        raise
    raise SystemExit(code)
