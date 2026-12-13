"""Prepare the seven original bare repositories for the retained Sefaria route.
This source-only phase invokes no Swift resolver, compiler, test, or cache maintenance.
The original Session15 resolver and the Sefaria2 native controls remain unmodified.
"""
from pathlib import Path
import datetime, fcntl, hashlib, importlib.util, json, math, os, re, signal, subprocess, sys, time, traceback

ROOT = Path("/Users/m1/builds/notebook-torah-final-010da439")
EV = ROOT / "sefaria2-cold-cache-source-gilad-01"
ORIGINAL = ROOT / "evidence-session15-resolve01/resolve_session15.py"
ORIGINAL_SHA = "1259d842d38bf347f02b2cee18d4961b0c0dd24218b40deac7f781c68c2768f0"
MANIFEST = ROOT / "sefaria2-source-cache-stage-01/inputs/SOURCE-MANIFEST.json"
MANIFEST_SHA = "b25138c192c4a7b6174edbc6f776914e13f6744026f74dab07bc86554b1f28f1"
CACHE_RECORD = ROOT / "evidence-session15-resolve01/CACHE-BEFORE.json"
CACHE_RECORD_SHA = "d0760362cbb086f10e100fc0544db589b32d11ab5c1aa3a3c367b6ad75231f2e"
PLAN_PATH = ROOT / "sefaria2-source-cache-stage-01/inputs/STORAGE-PLAN.json"
PLAN_SHA = "49403c3bafddb3be2846f70abc3e1a5c60c818f3c03f3b1735793ec58d41ce31"
BASELINE = ROOT / "source/Packages/NotebookTorahIntegration/Package.resolved"
BASELINE_SHA = "b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189"
AGENT = "agent-84692119a8ba45c7bc5b4f066c54a93d"
GIB = 1024 ** 3

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def save(name, value):
    path = EV / name
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2) + "\n")

def check_capacity(forecast, original, env):
    # Same public metric used by original1259. Current OS/peer floors are higher.
    assert forecast["agentID"] == AGENT and forecast["phase"] == "sefaria2-cold-cache-source"
    assert forecast["workspaceOwnershipConfirmed"] is True and forecast["packageCacheLaneOwnershipConfirmed"] is True
    assert 0 <= time.time() - forecast["observedAtEpoch"] < 180
    assert forecast["hostname"] == "109bcd84-6a7a-475f-9c53-0cf427912d04"
    keys = ("ownRAMGiB", "peerRAMGiB", "osRAMGiB", "ownNEWGiB", "peerNEWGiB", "osNEWGiB")
    assert all(type(forecast[k]) in (int, float) and math.isfinite(forecast[k]) and forecast[k] >= 0 for k in keys)
    assert forecast["ownRAMGiB"] >= 1 and forecast["ownNEWGiB"] >= 2
    assert forecast["peerRAMGiB"] >= .5 and forecast["peerNEWGiB"] >= .5
    assert forecast["osRAMGiB"] >= 2.5 and forecast["osNEWGiB"] >= 4
    assert isinstance(forecast["peerJoinEvidence"], list) and forecast["peerJoinEvidence"]
    physical = int(original.metadata(["/usr/sbin/sysctl", "-n", "hw.memsize"], env))
    pressure = int(original.metadata(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"], env))
    report = original.metadata(["/usr/bin/memory_pressure", "-Q"], env)
    matched = re.search(r"System-wide memory free percentage:\s*(\d+)%", report)
    assert matched
    available = physical * int(matched.group(1)) // 100
    st = os.statvfs("/System/Volumes/Data")
    free = st.f_bavail * st.f_frsize
    required_ram = int(sum(forecast[k] for k in keys[:3]) * GIB)
    required_disk = int(sum(forecast[k] for k in keys[3:]) * GIB)
    value = {"at": now(), "forecast": forecast, "availableMemoryBytes": available,
             "memoryReport": report, "pressure": pressure, "freeDiskBytes": free,
             "requiredMemoryBytes": required_ram, "requiredDiskBytes": required_disk,
             "continuousLimitClaim": False}
    assert pressure < 4 and available >= required_ram and free >= required_disk, value
    return value

def main():
    assert os.getuid() == 501 and Path(__file__).resolve().parent == EV
    assert EV.is_dir() and not (EV / "RESULT.json").exists()
    for path, expected in [(ORIGINAL, ORIGINAL_SHA), (MANIFEST, MANIFEST_SHA),
                           (CACHE_RECORD, CACHE_RECORD_SHA), (PLAN_PATH, PLAN_SHA),
                           (BASELINE, BASELINE_SHA)]:
        assert digest(path) == expected, str(path)
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retained_original_resolver", ORIGINAL)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)  # Original main is not invoked.
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["DEVELOPER_DIR"] = "/Applications/Xcode.app/Contents/Developer"
    env["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"] = str(ROOT / "original-b849")
    assert original.metadata(["/bin/hostname"], env) == "109bcd84-6a7a-475f-9c53-0cf427912d04"
    plan = json.loads(PLAN_PATH.read_text())
    pins_list = json.loads(BASELINE.read_text())["pins"]
    pins = {p["identity"]: p for p in pins_list}
    record = json.loads(CACHE_RECORD.read_text())
    manifest = json.loads(MANIFEST.read_text())
    assert len(pins) == len(pins_list) == len(record) == 7
    assert manifest["notebookSHA"] == "5c08d365419bbd25ba9ca5c65edaff0907f5f422"
    assert manifest["providerSHA"] == "b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599"
    assert len(manifest["files"]) == 594
    assert plan["packages"] == "/Users/m1/caches/managed/packages/531d350288f23d256d9f2e49"
    assert plan["workspace"] == str(ROOT / "source")
    destination = Path(plan["packages"])
    assert destination.parent.resolve() == destination.parent and destination.parent.is_dir()
    assert not destination.exists() and not destination.is_symlink()
    locks = []
    outcome = {"at": now(), "status": "FAILED", "sourceSHA": manifest["notebookSHA"],
               "providerSHA": manifest["providerSHA"], "resolverInvocations": 0,
               "compilerInvocations": 0, "nativeTests": "NOT_RUN", "commands": []}
    original.EV = EV
    outcome["controllerIdentity"] = original.process_identity(os.getpid())
    budget_end = time.monotonic() + 600
    def deadline(signum, frame):
        raise TimeoutError("Source-only cold-cache aggregate600s expired")
    prior_alarm = signal.signal(signal.SIGALRM, deadline)
    def interrupted(signum, frame):
        raise InterruptedError("Owned source-cache controller interrupted")
    prior_interrupts = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    signal.setitimer(signal.ITIMER_REAL, 600)
    try:
        for name in [plan["workspace_lock_key"], plan["package_key"] + ".packages.lock"]:
            path = Path("/Users/m1/.local/state/mac-storage/locks") / name
            assert path.exists()
            lock = path.open("a")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            locks.append(lock)
        own = (EV / ".run.lock").open("a")
        fcntl.flock(own, fcntl.LOCK_EX | fcntl.LOCK_NB)
        locks.append(own)
        before = original.source_snapshot(ROOT, manifest)
        save("SOURCE-BEFORE.json", before)
        assert before["entryCount"] == 594 and not before["mismatches"]
        actual_plan = json.loads(original.metadata([
            "/Users/m1/.local/bin/mac-storage", "plan", "--workspace", str(ROOT / "source"),
            "--project", "NotebookTorahIntegration", "--profile", "macOS-TorahSession15-Final-010da439",
            "--dependency-file", str(BASELINE)], env))
        assert actual_plan == plan
        forecast = json.loads((EV / "PHASE-FORECAST.json").read_text())
        save("CAPACITY-ENTRY.json", check_capacity(forecast, original, env))
        save("ENTRY.json", {"at": now(), "identity": outcome["controllerIdentity"],
             "plan": plan, "sourceInputs": 594, "sourceManifestSHA256": MANIFEST_SHA,
             "originalHelperSHA256": ORIGINAL_SHA, "originalCacheRecordSHA256": CACHE_RECORD_SHA,
             "ownership": "Explicit PRO-01 transfer; original workspace and normal package locks held",
             "scope": "Canonical bare Git source acquisition only; no SwiftPM/compile/Native/maintenance",
             "aggregateSeconds": 600, "forecast": forecast})
        stage = EV / "staged-cache"
        stage.mkdir()
        repos = stage / "repositories"
        repos.mkdir()
        for index, (identity, pin) in enumerate(sorted(pins.items())):
            previous = record[identity]
            assert previous["location"] == pin["location"]
            assert previous["revisionObjectPresent"] == pin["state"]["revision"]
            prior_path = Path(previous["path"])
            assert prior_path.parent == destination / "repositories"
            assert pin["location"].startswith("https://github.com/")
            target = repos / prior_path.name
            phase = EV / ("clone-%02d-%s" % (index, identity))
            phase.mkdir()
            original.EV = phase
            remaining = budget_end - time.monotonic()
            assert remaining > 30
            command = ["/usr/bin/git", "-c", "pack.threads=1", "clone", "--mirror",
                       pin["location"], str(target)]
            rc, closure = original.run_owned(command, ROOT, env, min(180, remaining - 20))
            outcome["commands"].append({"identity": identity, "command": command, "exitCode": rc,
                                        "phase": str(phase), "closure": closure})
            assert rc == 0, identity
            assert not (target / "objects/info/alternates").exists()
            assert not target.is_symlink()
        original.EV = EV
        qualified = original.cache_snapshot({**plan, "packages": str(stage)}, pins, env)
        save("STAGED-CACHE-QUALIFICATION.json", qualified)
        assert len(qualified) == 7
        after = original.source_snapshot(ROOT, manifest)
        save("SOURCE-AFTER.json", after)
        assert not after["mismatches"] and digest(BASELINE) == BASELINE_SHA
        assert not destination.exists() and not destination.is_symlink()
        save("PUBLISH-INTENT.json", {"at": now(), "from": str(stage), "to": str(destination),
                                   "kind": "Atomic publish of new original seven-pin bare source cache"})
        os.rename(stage, destination)
        outcome["cachePublished"] = True
        final = original.cache_snapshot(plan, pins, env)
        save("CANONICAL-CACHE-QUALIFICATION.json", final)
        assert digest(ORIGINAL) == ORIGINAL_SHA and digest(MANIFEST) == MANIFEST_SHA
        outcome.update(status="ORIGINAL_SEVEN_BARE_REPOSITORIES_PREPARED",
                       dependencies=final, compilerWarmth="NOT_ESTABLISHED")
    except BaseException as error:
        outcome["error"] = repr(error)
        (EV / "EXCEPTION.txt").write_text(traceback.format_exc())
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, prior_alarm)
        for sig, previous in prior_interrupts.items():
            signal.signal(sig, previous)
        for lock in reversed(locks):
            lock.close()
        outcome.update(finishedAt=now(), normalLocksReleased=True,
                       independentPhysicalReturn="PENDING_ROOT_OBSERVATION")
        save("RESULT.json", outcome)
        print(json.dumps({k: v for k, v in outcome.items() if k not in ["commands", "dependencies"]}), flush=True)
    return 0 if outcome["status"] == "ORIGINAL_SEVEN_BARE_REPOSITORIES_PREPARED" else 1

if __name__ == "__main__":
    sys.exit(main())
