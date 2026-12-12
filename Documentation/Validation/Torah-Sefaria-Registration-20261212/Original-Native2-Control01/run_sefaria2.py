from pathlib import Path
import os, sys, subprocess, json, hashlib, time, datetime, re, signal, traceback, fcntl

# Adapted from the accepted original NotebookKit native31 runner:
# 5f30bd2f70b5854749e49848c6d1a1c8f6803eaf94265bd2d37dbf3b5fba03da.
# Same Swift build/discovery/test route and jobs2; root owns admission/launch.
root = Path("/Users/m1/builds/notebook-torah-final-010da439")
ev = root / "native-sefaria2-01"
source = root / "source"
source_sha = "5c08d365419bbd25ba9ca5c65edaff0907f5f422"
manifest_sha = "b25138c192c4a7b6174edbc6f776914e13f6744026f74dab07bc86554b1f28f1"
expected_lock_sha = "b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189"
result = {"schema": 1, "sourceSHA": source_sha, "outcome": "FAILED",
          "phase": "preflight", "expectedTests": 2,
          "startedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()}
ev.mkdir(exist_ok=True)
lock = (ev / ".run.lock").open("a")
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
assert not (ev / "RESULT.json").exists(), "Preserve existing attempt; use a separately reviewed attempt path"
env = os.environ.copy()
env["DEVELOPER_DIR"] = "/Applications/Xcode.app/Contents/Developer"
env["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"] = str(root / "original-b849")

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def save(name, data):
    (ev / name).write_text(json.dumps(data, indent=2) + "\n")

def save_phase(name, data):
    save(name, data)
    path = Path(name)
    save(path.stem + "-" + result["phase"] + path.suffix, data)

def free():
    st = os.statvfs("/System/Volumes/Data")
    return st.f_bavail * st.f_frsize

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

def dependencies():
    folder = Path(plan["derived"]) / "checkouts"
    found = {}
    for checkout in sorted(folder.iterdir()):
        if not checkout.is_dir():
            continue
        identity = checkout.name.lower()
        assert identity in expected_pins, ("Unexpected original graph checkout", identity)
        head = subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(checkout), "rev-parse", "HEAD"],
            text=True, timeout=15).strip()
        status = subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(checkout), "status", "--porcelain", "--untracked-files=normal"],
            text=True, timeout=20)
        found[identity] = {"path": str(checkout), "head": head, "status": status}
        assert head == expected_pins[identity]["state"]["revision"] and not status, found[identity]
    assert set(found) == set(expected_pins), (list(found), list(expected_pins))
    actual = json.loads(baseline.read_text())["pins"]
    assert {p["identity"]: p for p in actual} == expected_pins
    assert digest(baseline) == expected_lock_sha
    return found

def run(cmd, name, timeout):
    log = ev / name
    start = time.monotonic()
    with log.open("wb") as output:
        child = subprocess.Popen(cmd, cwd=source, env=env, stdout=output,
                                 stderr=subprocess.STDOUT, start_new_session=True)
        save_phase("PROCESS.json", {"pid": child.pid, "processGroup": child.pid,
             "phase": result["phase"], "command": cmd,
             "startedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()})
        try:
            rc = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
            save_phase("OWNED-PHASE-EXIT.json", {"pid": child.pid, "returncode": child.returncode,
                 "timedOut": True, "childReaped": True, "globalPhysicalClosure": "NOT_CLAIMED"})
            raise RuntimeError("Owned phase timed out: " + name)
    result.setdefault("commands", []).append({"command": cmd, "log": name, "exitCode": rc,
        "seconds": time.monotonic() - start, "sha256": digest(log)})
    save_phase("OWNED-PHASE-EXIT.json", {"pid": child.pid, "returncode": rc,
         "timedOut": False, "childReaped": True, "globalPhysicalClosure": "ROOT_VERIFIES"})
    return rc, log.read_text(errors="replace")

try:
    assert digest(ev / "SOURCE-MANIFEST.json") == manifest_sha
    manifest = json.loads((ev / "SOURCE-MANIFEST.json").read_text())
    assert manifest["notebookSHA"] == source_sha and len(manifest["files"]) == 594
    assert manifest["providerSHA"] == "b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599"
    assert not verify(), "Frozen source mismatch"
    expected = json.loads((ev / "EXPECTED-TESTS.json").read_text())
    assert expected["source"] == source_sha and expected["sessionCount"] == 2
    expected_names = sorted(expected["sessionCaseNames"])
    assert len(expected_names) == len(set(expected_names)) == 2
    assert not any(k.startswith("PINKHA_") or k.startswith("OTZARIA_") or
                   k == "TORAH_INSPECTOR_KIT_ROOT" for k in env)
    manager = subprocess.check_output(["/bin/launchctl", "managername"], text=True, timeout=10).strip()
    manageruid = subprocess.check_output(["/bin/launchctl", "manageruid"], text=True, timeout=10).strip()
    assert manager == "Aqua" and manageruid == "501" and os.getuid() == 501
    result["bootstrap"] = {"manager": manager, "managerUID": manageruid, "uid": os.getuid()}
    result["hostname"] = subprocess.check_output(["/bin/hostname"], text=True, timeout=10).strip()
    assert result["hostname"] in {
        "109bcd84-6a7a-475f-9c53-0cf427912d04",
        "b9c3396a-d75c-4700-870e-9cb7387c97ae"}
    result["toolchain"] = subprocess.check_output(["/usr/bin/swift", "--version"], env=env, text=True, timeout=20)
    result["xcode"] = subprocess.check_output(["/usr/bin/xcodebuild", "-version"], env=env, text=True, timeout=20)
    assert result["xcode"].strip() == "Xcode 27.0\nBuild version 27A266a"
    baseline = source / "Packages/NotebookTorahIntegration/Package.resolved"
    assert digest(baseline) == expected_lock_sha
    expected_pins = {p["identity"]: p for p in json.loads(baseline.read_text())["pins"]}
    assert len(expected_pins) == 7
    plan = json.loads((ev / "STORAGE-PLAN.json").read_text())
    helper = "/Users/m1/.local/bin/mac-storage"
    allocation = ["--workspace", str(source), "--project", "NotebookTorahIntegration",
                  "--profile", "macOS-TorahSession15-Final-010da439", "--dependency-file", str(baseline)]
    actual_plan = json.loads(subprocess.check_output([helper, "plan", *allocation], env=env, text=True, timeout=20))
    assert plan == actual_plan
    assert plan["workspace"] == str(source)
    result["plan"] = plan
    result["dependenciesBefore"] = dependencies()
    forecast = json.loads((ev / "PHASE-FORECAST.json").read_text())
    assert 0 <= time.time() - forecast["observedAtEpoch"] < 180
    assert forecast["ownNeedGiB"] > 0 and forecast["osMarginGiB"] >= 4 and forecast["foreignMarginGiB"] >= 0.5
    result["capacityForecast"] = forecast
    result["freeBytesBefore"] = free()
    required = int(sum(forecast[k] for k in ["ownNeedGiB", "osMarginGiB", "foreignMarginGiB"]) * 1024 ** 3)
    assert result["freeBytesBefore"] >= required
    result["memoryPressure"] = subprocess.check_output(
        ["/usr/sbin/sysctl", "kern.memorystatus_vm_pressure_level", "vm.swapusage"], text=True, timeout=10)
    common = ["--jobs", "2", "--package-path", str(source / "Packages/NotebookTorahIntegration"),
              "--scratch-path", plan["derived"], "--cache-path", plan["packages"],
              "--disable-automatic-resolution", "--skip-update"]
    result["phase"] = "build"
    rc, _ = run(["/usr/bin/swift", "build", *common, "--build-tests"], "build.log", 900)
    if rc:
        raise RuntimeError("Original native test build failed")
    result["phase"] = "discovery"
    rc, listed = run(["/usr/bin/swift", "test", *common, "list", "--skip-build"], "test-list.log", 60)
    if rc:
        raise RuntimeError("Original test discovery failed")
    selected = sorted(set(re.findall(
        r"^(NotebookTorahIntegrationTests\.NotebookSefariaSourceOwnerTests/test[^\s]+)$", listed, re.M)))
    assert selected == expected_names, (selected, expected_names)
    result["selectedTests"] = selected
    save("SELECTED-TESTS.json", selected)
    result["phase"] = "test"
    rc, output = run(["/usr/bin/swift", "test", *common, "--skip-build", "--filter",
                      "NotebookSefariaSourceOwnerTests"], "native.log", 300)
    cases = {}
    for cls, name, status in re.findall(
            r"Test Case '-\[([^\s]+) ([^\]]+)\]' (passed|failed|skipped)", output):
        cases.setdefault(cls + "/" + name, []).append(status)
    result["caseResults"] = {name: cases.get(name, []) for name in selected}
    result["missingOrFailed"] = [name for name in selected if cases.get(name) != ["passed"]]
    result["unexpectedCases"] = sorted(set(cases) - set(selected))
    result["nativeExitCode"] = rc
    result["testCountPassed"] = sum(cases.get(name) == ["passed"] for name in selected)
    result["summaries"] = [line for line in output.splitlines() if "Executed " in line]
    result["sourceMismatches"] = verify()
    result["dependenciesAfter"] = dependencies()
    result["nativeLogSHA256"] = digest(ev / "native.log")
    if rc or result["missingOrFailed"] or result["unexpectedCases"] or result["sourceMismatches"]:
        raise RuntimeError("Original native Sefaria2 gate did not qualify")
    result["outcome"] = "PASSED"
    result["phase"] = "complete"
except BaseException as error:
    result["error"] = str(error)
    (ev / "EXCEPTION.txt").write_text(traceback.format_exc())
finally:
    result["endedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    result["freeBytesAfter"] = free()
    save("RESULT.json", result)
    print(json.dumps({k: v for k, v in result.items() if k not in
        ["commands", "caseResults", "selectedTests", "dependenciesBefore", "dependenciesAfter"]}), flush=True)
    lock.close()
sys.exit(0 if result["outcome"] == "PASSED" else 1)
