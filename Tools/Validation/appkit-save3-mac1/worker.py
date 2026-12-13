"""Original SwiftPM SaveRequest3 adapter. Source preparation does not authorize a Mac entry."""
from pathlib import Path
import datetime, fcntl, hashlib, importlib.util, json, os, platform, re, signal, stat, sys, time, traceback, shutil

SOURCE = "00bbf358cfa5ea62ce10aeeb3e7e46bf3834c8d5"
PARENT = "b7d5a7fa98dda27c34873b32fb8e011323bdb8d2"
ROOT = Path("/Users/m1/builds/notebook-appkit-save3-ilan-3ebed39c")
HERE = Path(__file__).resolve().parent
SOURCE_ROOT = ROOT / "source"
PHASE = ROOT / "native01"
CONTROL = "Tools/Validation/appkit-save3-mac1"
OWNER = "agent-db3356d141b44b78906bb6faac263da6"
CONVERSATION = "conv-3ebed39c804c4c5e8b9c540ddfb68003"
LABEL = "com.notebook.qa.appkit-save3-ilan-3ebed39c-native01"
HOST = "109bcd84-6a7a-475f-9c53-0cf427912d04"
ORIGINAL = "ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4"
MANIFEST = "0d5bed6c8b8da72f39e1b7c8eb7a62a798ef8571b416a497ac63203a85860e1c"
EXPECTED = "e6906481956bfaa8098e41be074594c53e83d33cff09ef71fee534954317f7ce"
GIB = 1024 ** 3

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def save(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".writing-" + str(os.getpid()))
    with temporary.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)

def private_directory(path):
    path = Path(path)
    assert path.is_dir() and not path.is_symlink()
    assert path.resolve(strict=True) == path and path.stat().st_uid == 501
    assert path == ROOT or path.is_relative_to(ROOT)
    for item in [path, *path.parents]:
        if item == ROOT.parent:
            break
        assert not item.is_symlink(), str(item)

def original():
    assert sha(HERE / "original_uikit.py") == ORIGINAL
    spec = importlib.util.spec_from_file_location("save3_original_uikit", HERE / "original_uikit.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = ROOT
    module.PHASE = "native"
    module.EV = PHASE
    return module

def contract():
    assert platform.system() == "Darwin" and platform.machine() == "arm64" and os.getuid() == 501
    assert platform.node() == HOST
    private_directory(ROOT)
    private_directory(SOURCE_ROOT)
    assert HERE == SOURCE_ROOT / CONTROL
    value = json.loads((ROOT / "ADMISSION.json").read_text())
    assert value["schema"] == 1 and value["status"] == "READY_FOR_THIS_SINGLE_ENTRY"
    assert value["sourceSHA"] == SOURCE and value["sourceParentSHA"] == PARENT
    assert value["owner"] == OWNER and value["conversation"] == CONVERSATION
    assert value["root"] == str(ROOT) and value["host"] == HOST and value["uid"] == 501
    assert value["label"] == LABEL
    assert Path(value["python"]).resolve(strict=True) == Path(sys.executable).resolve(strict=True)
    assert value["workRAMBytes"] == 2 * GIB and value["additionalRAMReserveBytes"] == GIB
    assert value["forecastNewDiskBytes"] == 4 * GIB and value["retainedDiskReserveBytes"] == 4 * GIB
    assert value["deadlines"] == {"build": 900, "discovery": 60, "test": 180, "metadataTotal": 120}
    assert value["sharedMacExecutionReviewed"] is True
    assert value["phase"] == "save-request3-native01"
    for name in ["peerForecasts", "cacheCustody"]:
        record = value[name]
        path = ROOT / record["path"]
        assert path.is_relative_to(ROOT) and ".." not in Path(record["path"]).parts
        assert path.is_file() and not path.is_symlink() and sha(path) == record["sha256"]
    peers = json.loads((ROOT / value["peerForecasts"]["path"]).read_text())
    assert peers["scope"] == "Mac1" and peers["status"] == "NAMED_CURRENT_SCOPES_RECONCILED"
    assert isinstance(peers["remainingRAMBytes"], int) and peers["remainingRAMBytes"] >= 0
    assert isinstance(peers["remainingNEWBytes"], int) and peers["remainingNEWBytes"] >= 0
    assert isinstance(peers["owners"], list) and peers["evidence"]
    assert value["peerRAMBytes"] == peers["remainingRAMBytes"]
    assert value["peerNEWBytes"] == peers["remainingNEWBytes"]
    for name, digest in value["controlFiles"].items():
        path = SOURCE_ROOT / name
        assert name.startswith(CONTROL + "/") and ".." not in Path(name).parts
        assert path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path and sha(path) == digest
    required = {CONTROL + "/" + name for name in ["worker.py", "verify_return.py", "make_launcher.py",
                "original_uikit.py", "original_swiftpm_worker.py", "source-manifest.json", "EXPECTED.json"]}
    assert required <= set(value["controlFiles"])
    assert sha(HERE / "source-manifest.json") == MANIFEST
    assert sha(HERE / "EXPECTED.json") == EXPECTED
    return value

def fresh_entry(value):
    epoch = time.time()
    assert 0 <= epoch - value["createdAtEpoch"] <= 90, "Fresh actual admission is required"
    assert 1140 <= value["windowEndsAtEpoch"] - epoch <= 1500
    assert value["reviewReceipt"], "Concrete source/control and resource review must be recorded"

def inputs(module, metadata, env):
    manifest = json.loads((HERE / "source-manifest.json").read_text())
    assert manifest["sourceSHA"] == SOURCE and manifest["sourceParentSHA"] == PARENT
    assert len(manifest["files"]) == manifest["sourceFileCount"] == 451
    # Refuse unbounded/aliased inputs before the unchanged original snapshot reads them.
    for row in manifest["files"]:
        path = ROOT / row["path"]
        assert path.resolve(strict=True) == path, ("Aliased source input", str(path))
        info = path.lstat()
        assert stat.S_ISREG(info.st_mode) and not path.is_symlink()
        assert info.st_size == row["bytes"] and info.st_uid == 501
    result = module.source_snapshot(ROOT, manifest)
    assert result["entryCount"] == 451 and not result["mismatches"], result["mismatches"]
    assert metadata(["/usr/bin/git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD^"], env) == SOURCE
    assert metadata(["/usr/bin/git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD^^"], env) == PARENT
    assert metadata(["/usr/bin/git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD"], env) == contract()["controlSHA"]
    assert not metadata(["/usr/bin/git", "-C", str(SOURCE_ROOT), "status", "--porcelain"], env)
    changed = metadata(["/usr/bin/git", "-C", str(SOURCE_ROOT), "diff", "--name-only", SOURCE, "HEAD"], env).splitlines()
    assert changed and all(path.startswith(CONTROL + "/") for path in changed)
    return result

def capacity(value, metadata, env):
    vm = metadata(["/usr/bin/vm_stat"], env)
    page = int(re.search(r"page size of (\d+) bytes", vm).group(1))
    available = sum(int(re.search(r"^" + re.escape(key) + r":\s*(\d+)", vm, re.M).group(1))
                    for key in ["Pages free", "Pages inactive", "Pages speculative"]) * page
    pressure = int(metadata(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"], env))
    free = shutil.disk_usage(ROOT).free
    required_ram = value["workRAMBytes"] + value["additionalRAMReserveBytes"] + value["peerRAMBytes"]
    required_disk = value["forecastNewDiskBytes"] + value["retainedDiskReserveBytes"] + value["peerNEWBytes"]
    result = {"at": now(), "availableRAMBytes": available, "pressure": pressure, "freeBytes": free,
              "requiredRAMBytes": required_ram, "requiredDiskBytes": required_disk, "vmStat": vm,
              "originalNative01MinimaUnchanged": True, "peerRAMBytes": value["peerRAMBytes"],
              "peerNEWBytes": value["peerNEWBytes"], "peakRAMMeasured": False, "hardRSSCapEnforced": False}
    assert pressure == 1 and available >= required_ram and free > required_disk, result
    assert time.time() < value["windowEndsAtEpoch"], "The admitted window has ended"
    return result

def qualify(log, code, expected):
    cases, started = {}, {}
    for cls, name, status in re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (started|passed|failed|skipped)", log):
        key = cls + "/" + name
        (started if status == "started" else cases).setdefault(key, []).append(status)
    return {"expected": expected, "caseResults": cases, "startedCases": started, "nativeReturncode": code,
            "actualStartedCases": sum(len(v) for v in started.values()),
            "actualPassedCases": sum(v.count("passed") for v in cases.values()),
            "tests": "PASS" if code == 0 and set(cases) == set(started) == set(expected)
                and all(cases.get(x) == ["passed"] and started.get(x) == ["started"] for x in expected) else "FAIL"}

def main():
    value = contract()
    fresh_entry(value)
    private_directory(PHASE)
    for name in ("derived", "packages"):
        private_directory(ROOT / name)
    assert not (PHASE / "WORKER-ENTRY.json").exists() and not (PHASE / "RESULT.json").exists()
    module = original()
    identity = module.process_identity(os.getpid())
    assert identity is not None and identity["pid"] == os.getpid()
    entry = {"at": now(), "identity": identity, "uid": os.getuid(),
             "sourceSHA": SOURCE, "controlSHA": value["controlSHA"], "label": LABEL}
    save(PHASE / "WORKER-ENTRY.json", entry)
    result = {"schema": 1, "source": SOURCE, "owner": OWNER, "conversation": CONVERSATION,
              "startedAt": now(), "commands": [], "tests": "NOT_RUN", "outcome": "RUNNING",
              "globalPhysicalClosure": "AWAITING_INDEPENDENT_RETURN", "admissionSHA256": sha(ROOT / "ADMISSION.json")}
    metadata_used, serial = 0.0, 0
    env = module.original_environment()
    plan, pins, lock_path, lock_sha = None, None, None, None
    def metadata(command, command_env, timeout=20):
        nonlocal metadata_used, serial
        serial += 1
        name = "metadata-%03d" % serial
        remaining = 120 - metadata_used
        assert remaining > 0, "Original native deadlines do not borrow metadata time"
        began = time.monotonic()
        try:
            code, closure = module.run_owned(command, SOURCE_ROOT, command_env, min(timeout, remaining), phase=name)
        finally:
            metadata_used += time.monotonic() - began
        result["commands"].append({"phase": name, "command": command, "closure": closure})
        assert code == 0, ("Metadata command failed", command, code)
        return (PHASE / (name + ".log")).read_text().strip()
    module.metadata = metadata
    lock = None
    try:
        lock = (ROOT / ".native.lock").open("a+b")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert metadata(["/bin/launchctl", "managername"], env) == "Aqua"
        assert metadata(["/bin/launchctl", "manageruid"], env) == "501"
        result["bootstrap"] = {"manager": "Aqua", "managerUID": "501", "uid": os.getuid(), "pid": os.getpid()}
        result["toolchain"] = metadata(["/usr/bin/swift", "--version"], env)
        result["xcode"] = metadata(["/usr/bin/xcodebuild", "-version"], env)
        assert result["xcode"] == "Xcode 27.0\nBuild version 27A266a"
        result["sourceBefore"] = inputs(module, metadata, env)
        lock_path = SOURCE_ROOT / "Packages/NotebookKit/Package.resolved"
        lock_sha = sha(lock_path)
        assert lock_sha == json.loads((HERE / "EXPECTED.json").read_text())["lockSHA256"]
        pins = {pin["identity"]: pin for pin in json.loads(lock_path.read_text())["pins"]}
        assert len(pins) == 4
        plan = {"sources": str(ROOT / "derived"), "packages": str(ROOT / "packages")}
        result["dependenciesBefore"] = {"pins": list(pins.values()),
            "bare": module.cache_snapshot(plan, pins, env),
            "checkouts": module.checkout_snapshot(plan, pins, env, False)}
        result["capacityBefore"] = capacity(value, metadata, env)
        save(PHASE / "SOURCE-MANIFEST.json", json.loads((HERE / "source-manifest.json").read_text()))
        common = ["--jobs", "1", "--package-path", str(SOURCE_ROOT / "Packages/NotebookKit"),
                  "--scratch-path", str(ROOT / "derived"), "--cache-path", str(ROOT / "packages"),
                  "--disable-automatic-resolution", "--skip-update"]
        expected = json.loads((HERE / "EXPECTED.json").read_text())["caseIdentifiers"]
        assert len(expected) == len(set(expected)) == 3
        phases = [
            ("build", ["/usr/bin/swift", "build", *common, "--build-tests"], 900),
            ("discovery", ["/usr/bin/swift", "test", *common, "list", "--skip-build"], 60),
            ("test", ["/usr/bin/swift", "test", *common, "--skip-build", "--filter",
                      "NotebookKitTests.NoteExporterSaveRequestTests"], 180),
        ]
        for name, command, deadline in phases:
            if name == "test":
                result["capacityBeforeTest"] = capacity(value, metadata, env)
            result["phase"] = name
            save(PHASE / "RESULT.json", result)
            code, closure = module.run_owned(command, SOURCE_ROOT, env, deadline, phase=name)
            log = (PHASE / (name + ".log")).read_text(errors="replace")
            result["commands"].append({"phase": name, "command": command, "deadline": deadline,
                                      "closure": closure, "logSHA256": sha(PHASE / (name + ".log"))})
            if name == "build":
                assert code == 0, "Native build failed"
                result["dependenciesAfterBuild"] = module.checkout_snapshot(plan, pins, env, True)
                assert sha(lock_path) == lock_sha
            elif name == "discovery":
                assert code == 0, "Original test discovery failed"
                selected = sorted(set(re.findall(r"^(NotebookKitTests\.NoteExporterSaveRequestTests/test[^\s]+)$", log, re.M)))
                result["expected"], result["discovered"] = sorted(expected), selected
                assert selected == sorted(expected), selected
            else:
                result.update(qualify(log, code, expected))
                assert result["tests"] == "PASS", "The exact three original AppKit cases did not pass exactly once"
        result["outcome"] = "PASS"
    except BaseException as error:
        result["outcome"] = "FAIL"
        result["error"] = repr(error)
        (PHASE / "EXCEPTION.txt").write_text(traceback.format_exc())
    finally:
        # Capture actual zero/partial execution even if the original run_owned raised on its deadline.
        path = PHASE / "test.log"
        if path.exists() and result.get("tests") != "PASS":
            observed = qualify(path.read_text(errors="replace"), -1,
                               json.loads((HERE / "EXPECTED.json").read_text())["caseIdentifiers"])
            result["nativeObservation"] = observed
            result["tests"] = "NOT_RUN" if observed["actualStartedCases"] == 0 else "FAIL_OR_UNQUALIFIED"
        try:
            result["sourceAfter"] = inputs(module, metadata, env)
            assert plan is not None and pins is not None and lock_path is not None, "Dependency admission did not complete"
            result["dependenciesAfter"] = {"bare": module.cache_snapshot(plan, pins, env),
                                          "checkouts": module.checkout_snapshot(plan, pins, env, True)}
            assert sha(lock_path) == lock_sha
        except BaseException as error:
            result["postflightError"] = repr(error)
            result["outcome"] = "FAIL"
        exits = [json.loads(p.read_text()) for p in sorted(PHASE.glob("OWNED-PHASE-EXIT-*.json"))]
        result["phaseExits"] = exits
        result["ownedGroupsClosed"] = True
        for receipt in exits:
            try:
                okay = (receipt.get("childReaped") and receipt.get("ownedGroupClosed")
                        and not module.group_exists(receipt["pid"]))
                if not okay:
                    result["ownedGroupsClosed"] = False
            except BaseException as error:
                result.setdefault("groupReadErrors", []).append(repr(error))
                result["ownedGroupsClosed"] = False
        if not result["ownedGroupsClosed"]:
            result["outcome"] = "FAIL"
        result["metadataSeconds"] = metadata_used
        result["finishedAt"] = now()
        result["phase"] = "complete"
        save(PHASE / "RESULT.json", result)
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()
    return 0 if result["outcome"] == "PASS" else 1

if __name__ == "__main__":
    def cancelled(signum, frame):
        raise KeyboardInterrupt("Owned worker interrupted by signal " + str(signum))
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, cancelled)
    raise SystemExit(main())
