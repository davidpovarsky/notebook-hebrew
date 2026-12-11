#!/usr/bin/env python3
"""Run the unchanged four original Notebook/P3 bridge controls on native macOS.

Uses the accepted Session15 SwiftPM build/list/test route. This observer supplies
no host authority, SDK implementation, replacement manifest, or test substitute.
The explicit dependency resolve is a separate phase; native commands freeze its
actual qualified lock. Parent coordination supplies each fresh finite forecast.
"""
from pathlib import Path
import argparse, datetime, fcntl, hashlib, json, os, re, signal, subprocess, sys, time, traceback

p = argparse.ArgumentParser()
p.add_argument("--root", required=True)
p.add_argument("--evidence", required=True)
p.add_argument("--phase", choices=("resolve", "native"), required=True)
args = p.parse_args()
root = Path(args.root).resolve()
ev = Path(args.evidence).resolve()
assert ev.is_relative_to(root) and ev.is_dir()
assert not (ev / "RESULT.json").exists(), "Preserve every completed attempt"
source = root / "source"
package = source / "Packages/NotebookHanlinIntegration"
sdk = root / "Vendor/HanlinSDK"
manifest_file = root / "control/NOTEBOOK-BRIDGE4-SOURCE-MANIFEST.json"
profile_file = source / "Bridge4-OriginalProfile.json"
plan_file = root / "control/STORAGE-PLAN.json"
profile = json.loads(profile_file.read_text())
plan = json.loads(plan_file.read_text())
forecast = json.loads((ev / "PHASE-FORECAST.json").read_text())
result = {"schema": 1, "phase": args.phase, "status": "FAILED",
          "sourceSHA": "1e1239b2533c5a8882702e1669ce77bb7e7a163c",
          "baseSourceSHA": "0e9d25695cf784a193430e249d9b6714ce7d616c",
          "sdkSHA": "26c0541c1504760f64ffed58d8a1dbc3bff033ef",
          "expectedTests": 4, "commands": [], "nativeCasesExecuted": 0}
locks = []
known = {}
phase_members = {}
started = time.monotonic()
overall = 180 if args.phase == "resolve" else 1500

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name, data):
    (ev / name).write_text(json.dumps(data, indent=2) + "\n")

def read(cmd, timeout=20):
    remaining = overall - 15 - (time.monotonic() - started)
    assert remaining > 0, "Finite operation metadata deadline reached"
    return subprocess.check_output(cmd, env=env, text=True, timeout=min(timeout, remaining))

def available_disk():
    st = os.statvfs(root)
    return st.f_bavail * st.f_frsize

def verify_source():
    original_root = Path(profile["originalManifestRoot"])
    original_manifest = original_root / "SOURCE-MANIFEST.json"
    assert digest(original_manifest) == "bd5beedc0fdcec5838067778e26f0eedc772c0ff72ad44ca6c4ba1748da646e0"
    retained = json.loads(original_manifest.read_text())
    assert retained["notebookSHA"] == result["baseSourceSHA"]
    assert retained["providerSHA"] == "b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599"
    assert len(retained["files"]) == 600
    for entry in retained["files"]:
        path = original_root / entry["path"]
        if entry["gitMode"] == "120000":
            assert path.is_symlink() and path.resolve().is_relative_to(original_root)
            body = os.readlink(path).encode()
        else:
            assert path.is_file() and not path.is_symlink()
            assert path.stat().st_mode & 0o777 == int(entry["gitMode"][-3:], 8)
            body = path.read_bytes()
        assert hashlib.sha256(body).hexdigest() == entry["sha256"], entry["path"]
    actual = json.loads(manifest_file.read_text())
    assert digest(manifest_file) == "f4a8a14c6601c8dd4260ffc808323e9d7d24a586b99734a8138a740b9a263e77"
    baseline_file = root / "control/ORIGINAL-NOTEBOOK-BRIDGE4-SOURCE-MANIFEST.json"
    assert digest(baseline_file) == "48ab7988fff8fb3918d371363a76e30df56ccb27701323146a2f135ed237f77f"
    baseline = json.loads(baseline_file.read_text())
    assert baseline["sourceSHA"] == actual["baseSourceSHA"] == profile["sourceSHA"] == result["baseSourceSHA"]
    before = {entry["path"]: entry for entry in baseline["files"]}
    after = {entry["path"]: entry for entry in actual["files"]}
    assert set(before) == set(after) and len(before) == 473
    changed = [path for path in before if before[path] != after[path]]
    assert changed == ["Packages/NotebookHanlinIntegration/Package.swift"], changed
    assert actual["changes"] == [{
        "path": changed[0],
        "beforeSHA256": "5a06653ab68be3ff540b6c9ed9ca88b131b874a5ce1ee152e8af7f2d485d6d66",
        "afterSHA256": "544c7cfa26685ffb819c6ac8e06f9232b08c6a3626d2fecb8b9112fc615e8b05",
    }]
    assert digest(package / "Tests/NotebookHanlinIntegrationTests/NotebookBridgeRootReplacementTests.swift") == "bc8f4d489f848cf6e6fa979cc0f6fa712fb7d80c9b54b4c0537c510cadd8570e"
    assert actual["sourceSHA"] == result["sourceSHA"] and len(actual["files"]) == 473
    mismatches = [f["path"] for f in actual["files"]
                  if not (source / f["path"]).is_file()
                  or (source / f["path"]).is_symlink()
                  or digest(source / f["path"]) != f["sha256"]]
    assert not mismatches, ("Original source changed", mismatches)
    receipt = json.loads((sdk / ".hanlin-sdk/installation.json").read_text())
    assert receipt["revision"] == result["sdkSHA"] and receipt["state"] == "installed"
    assert receipt["products"] == profile["selectedProducts"]
    assert receipt["binaryTargets"] == [] and receipt["managedNativeTargets"] == []
    assert read(["git", "--no-optional-locks", "-C", str(sdk), "rev-parse", "HEAD"]).strip() == result["sdkSHA"]
    for rel, sha in receipt["generatedSHA256"].items():
        assert digest(sdk / rel) == sha
    status = read(["git", "--no-optional-locks", "-C", str(sdk), "status", "--porcelain=v1",
                   "--untracked-files=all"], 60).splitlines()
    assert sorted(status) == [" M Package.swift", " M docs/agent-sdk/unified-package-manifest.json"], status
    return {"notebookFiles": 473, "sdkHEAD": result["sdkSHA"],
            "generatedHashes": receipt["generatedSHA256"]}

def graph():
    lock = package / "Package.resolved"
    pins = {x["identity"]: x for x in json.loads(lock.read_text())["pins"]}
    candidates = {x["identity"]: x for x in profile["allowedOriginalPins"]}
    required = set(profile["requiredPinIdentities"])
    assert required <= set(pins) <= set(candidates), ("Unexpected dependency closure", sorted(pins))
    assert all(pins[k] == candidates[k] for k in pins), "Original dependency pin drift"
    states = {}
    checkouts = Path(plan["derived"]) / "checkouts"
    for checkout in sorted(checkouts.iterdir()):
        if not checkout.is_dir():
            continue
        identity = checkout.name.lower()
        assert identity in pins, ("Unexpected checkout", identity)
        head = read(["git", "--no-optional-locks", "-C", str(checkout), "rev-parse", "HEAD"]).strip()
        status = read(["git", "--no-optional-locks", "-C", str(checkout), "status",
                       "--porcelain=v1", "--untracked-files=all"], 60)
        assert head == pins[identity]["state"]["revision"] and not status, (identity, head, status)
        states[identity] = {"revision": head, "clean": True}
    assert set(states) == set(pins)
    return {"lockSHA256": digest(lock), "pins": pins, "checkouts": states}

def snapshot(child):
    rows = []
    for line in read(["ps", "-axo", "pid=,ppid=,pgid=,rss=,lstart=,comm="], 10).splitlines():
        parts = line.strip().split(None, 9)
        if len(parts) == 10:
            try:
                rows.append((int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3]), " ".join(parts[4:9]), parts[9]))
            except ValueError:
                pass
    descendants = {child.pid}
    while True:
        changed = descendants | {r[0] for r in rows if r[1] in descendants}
        if changed == descendants:
            break
        descendants = changed
    owned = [r for r in rows if r[0] in descendants or r[2] == child.pid]
    for r in owned:
        identity = {"pid": r[0], "ppid": r[1], "pgid": r[2], "startIdentity": r[4], "commandName": r[5]}
        known[r[0]] = identity
        phase_members[r[0]] = identity
    return sum(r[3] * 1024 for r in owned)

def stop_owned(child):
    # Verify the current process birth identity before each group signal.
    # Historical PIDs from a completed phase never grant shutdown authority.
    for sig, wait in [(signal.SIGTERM, 8), (signal.SIGKILL, 5)]:
        groups = set()
        # A live unreaped Popen child cannot have had its PID reused. Retain
        # direct group ownership even if the first census itself failed.
        if child.poll() is None:
            try:
                if os.getpgid(child.pid) == child.pid:
                    groups.add(child.pid)
            except ProcessLookupError:
                pass
        for line in subprocess.check_output(["ps", "-axo", "pid=,pgid=,lstart=,comm="], env=env, text=True, timeout=5).splitlines():
            fields = line.strip().split(None, 7)
            if len(fields) != 8:
                continue
            pid, pgid = int(fields[0]), int(fields[1])
            before = phase_members.get(pid)
            if before and before["pgid"] == pgid and before["startIdentity"] == " ".join(fields[2:7]):
                groups.add(pgid)
        for group in groups:
            if group > 1 and group != os.getpgrp():
                try:
                    os.killpg(group, sig)
                except ProcessLookupError:
                    pass
        try:
            child.wait(timeout=wait)
            return
        except subprocess.TimeoutExpired:
            pass
    raise RuntimeError("Owned child did not close after bounded cleanup")

def run(command, name, seconds):
    phase_members.clear()
    result["currentStep"] = name
    phase_start = time.monotonic()
    log = ev / (name + ".log")
    with log.open("wb") as output:
        child = subprocess.Popen(command, cwd=source, env=env, stdout=output,
                                 stderr=subprocess.STDOUT, start_new_session=True)
        save("PROCESS-" + name + ".json", {"at": utc(), "pid": child.pid,
             "pgid": child.pid, "command": command, "limitSeconds": seconds})
        peak = 0
        reason = None
        try:
            while child.poll() is None:
                peak = max(peak, snapshot(child))
                if peak > forecast["ownRAMNeedGiB"] * 1024 ** 3:
                    reason = "OWN_RSS_BUDGET_EXCEEDED"
                elif initial_free - available_disk() > (forecast["ownNeedGiB"] + forecast["foreignMarginGiB"]) * 1024 ** 3:
                    reason = "AGGREGATE_DECLARED_NEW_DISK_BUDGET_EXCEEDED"
                elif available_disk() < forecast["osMarginGiB"] * 1024 ** 3:
                    reason = "OS_DISK_MARGIN_REACHED"
                elif time.monotonic() - phase_start > seconds:
                    reason = "ORIGINAL_PHASE_TIMEOUT"
                elif time.monotonic() - started > overall - 15:
                    reason = "FINITE_OPERATION_TIMEOUT"
                if reason:
                    stop_owned(child)
                    break
                time.sleep(1)
        except BaseException as error:
            reason = "OBSERVER_MONITOR_FAILURE: " + type(error).__name__ + ": " + str(error)
            # Keep locks and record a failed phase. A census exception is never
            # permission to leave the original child running without its owner.
            if child.poll() is None:
                stop_owned(child)

        child.wait()
    entry = {"command": command, "log": log.name, "exitCode": child.returncode,
             "seconds": time.monotonic() - phase_start, "sha256": digest(log),
             "peakOwnedRSSBytes": peak, "reason": reason}
    result["commands"].append(entry)
    save("OWNED-PHASE-EXIT-" + name + ".json", {**entry, "pid": child.pid,
         "childReaped": True, "globalPhysicalClosure": "INDEPENDENT_VERIFICATION_REQUIRED"})
    if reason:
        raise RuntimeError(reason)
    assert child.returncode == 0, ("Original command failed", name, child.returncode)
    return log.read_text(errors="replace")

env = dict(os.environ)
env["DEVELOPER_DIR"] = "/Applications/Xcode.app/Contents/Developer"
env["NOTEBOOK_HANLIN_SDK_ROOT"] = str(sdk)
env["NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"] = profile["originalProviderRoot"]
env["GIT_TERMINAL_PROMPT"] = "0"
try:
    result["startedAt"] = utc()
    assert os.getuid() == 501
    assert read(["launchctl", "managername"], 10).strip() == "Aqua"
    assert read(["launchctl", "manageruid"], 10).strip() == "501"
    result["hostname"] = read(["hostname"], 10).strip()
    assert result["hostname"] == forecast["hostname"]
    result["xcode"] = read(["xcodebuild", "-version"], 20).strip()
    assert result["xcode"] == "Xcode 27.0\nBuild version 27A266a"
    result["swift"] = read(["swift", "--version"], 20).strip()
    assert not any(k.startswith("PINKHA_") or k.startswith("OTZARIA_")
                   or k in ("TORAH_INSPECTOR_KIT_ROOT", "OTEL_ENABLE_SWIFTLINT") for k in env)
    assert 0 <= time.time() - forecast["observedAtEpoch"] < 180
    assert forecast["ownNeedGiB"] > 0 and forecast["ownRAMNeedGiB"] > 0
    assert forecast["osMarginGiB"] >= 1 and forecast["osRAMMarginGiB"] >= 1
    initial_free = available_disk()
    required_disk = sum(forecast[k] for k in ("ownNeedGiB", "foreignMarginGiB", "osMarginGiB")) * 1024 ** 3
    size = int(read(["sysctl", "-n", "hw.memsize"], 10))
    memory = read(["memory_pressure", "-Q"], 10)
    percent = int(re.search(r"System-wide memory free percentage:\s*(\d+)%", memory).group(1))
    required_ram = sum(forecast[k] for k in ("ownRAMNeedGiB", "foreignRAMMarginGiB", "osRAMMarginGiB")) * 1024 ** 3
    pressure = int(read(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"], 10))
    result["admission"] = {"freeBytes": initial_free, "requiredDiskBytes": required_disk,
        "availableRAMBytes": size * percent // 100, "requiredRAMBytes": required_ram,
        "pressure": pressure, "forecast": forecast}
    assert initial_free >= required_disk and size * percent // 100 >= required_ram and pressure < 4
    allocation = ["--workspace", str(source), "--project", "NotebookHanlinIntegration",
                  "--profile", "macOS-Bridge4-26c-5d1c1ec6",
                  "--dependency-file", str(profile_file)]
    actual = json.loads(read(["/Users/m1/.local/bin/mac-storage", "plan", *allocation], 20))
    assert actual == plan and plan["workspace"] == str(source)
    for item in [root / "operation.lock",
                 Path("/Users/m1/.local/state/mac-storage/locks") / plan["workspace_lock_key"],
                 Path("/Users/m1/.local/state/mac-storage/locks") / (plan["package_key"] + ".packages.lock")]:
        handle = item.open("a")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            handle.close()
            raise
        locks.append(handle)
    save("LOCK-ADMISSION.json", {"at": utc(), "pid": os.getpid(), "pgid": os.getpgrp(),
         "locks": [h.name for h in locks], "forecastSHA256": digest(ev / "PHASE-FORECAST.json")})
    result["sourceBefore"] = verify_source()
    common = ["--jobs", "2", "--package-path", str(package),
              "--scratch-path", plan["derived"], "--cache-path", plan["packages"], "--skip-update"]
    if args.phase == "resolve":
        run(["/usr/bin/swift", "package", *common, "resolve"], "resolve", 150)
        result["graphAfter"] = graph()
        save("QUALIFIED-GRAPH.json", result["graphAfter"])
        result["status"] = "PASS_ORIGINAL_GRAPH"
    else:
        baseline = json.loads((root / "control/QUALIFIED-GRAPH.json").read_text())
        result["graphBefore"] = graph()
        assert result["graphBefore"] == baseline, "Qualified original graph changed"
        common += ["--disable-automatic-resolution"]
        run(["/usr/bin/swift", "build", *common, "--build-tests"], "build", 900)
        listed = run(["/usr/bin/swift", "test", *common, "list", "--skip-build"], "discovery", 60)
        expected = [
            "emptySourceWorkspaceReplacementWaitsForOriginalDrain",
            "failedDrainRemainsAcrossConfigurationGenerations",
            "obsoleteCompletionAndDisappearanceCannotReplaceLatestWorkspace",
            "delayedSourceCompletionUsesCurrentBackgroundWitness",
        ]
        selected = [line.strip() for line in listed.splitlines()
                    if "NotebookBridgeRootReplacementTests/" in line]
        assert len(selected) == 4 and all(sum(name + "(" in s or s.endswith("/" + name) for s in selected) == 1 for name in expected), selected
        save("SELECTED-TESTS.json", selected)
        output = run(["/usr/bin/swift", "test", *common, "--skip-build", "--filter",
                      "NotebookBridgeRootReplacementTests"], "native", 300)
        cases = {}
        for name, outcome in re.findall(r"Test\s+([A-Za-z0-9_]+)\(\)\s+(passed|failed|skipped)\b", output):
            cases.setdefault(name, []).append(outcome)
        assert set(cases) == set(expected), cases
        assert all(cases[name] == ["passed"] for name in expected), cases
        assert re.search(r"Test run with 4 tests(?: in [0-9]+ suites?)? passed", output), output[-2000:]
        result["caseResults"] = cases
        result["nativeCasesExecuted"] = 4
        result["graphAfter"] = graph()
        assert result["graphAfter"] == baseline
        result["status"] = "PASS_NATIVE4"
    result["sourceAfter"] = verify_source()
    assert result["sourceAfter"] == result["sourceBefore"]
    result["inputsUnchanged"] = True
except BaseException as error:
    result["error"] = str(error)
    (ev / "EXCEPTION.txt").write_text(traceback.format_exc())
finally:
    result["endedAt"] = utc()
    result["seconds"] = time.monotonic() - started
    result["freeBytesAfter"] = available_disk()
    result["ownedProcesses"] = list(known.values())
    save("RESULT.json", result)
    for handle in reversed(locks):
        handle.close()
    save("WRAPPER-EXIT.json", {"at": utc(), "pid": os.getpid(), "pgid": os.getpgrp(),
                             "locksReleased": True, "status": result["status"]})
    print(json.dumps({k: v for k, v in result.items() if k not in
          ("ownedProcesses", "commands", "graphBefore", "graphAfter")}), flush=True)
sys.exit(0 if result["status"].startswith("PASS_") else 1)
