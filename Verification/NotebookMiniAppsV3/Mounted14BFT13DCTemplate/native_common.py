"""Operational receipts for the unchanged original mounted14 fixture.
Derived from the preserved original C11/native Torah runners; no test or SDK replacement.
"""
from pathlib import Path
import subprocess, json, hashlib, os, time, datetime, shutil, signal, traceback, fcntl

ROOT = Path("/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c")
SRC = ROOT / "source"
PROJECT = SRC / "Verification/NotebookCurrentMountedMiniApps13DCV3/NotebookMountedMiniAppsNativeHost.xcodeproj"
LOCK = PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
SCHEME = "NotebookMountedMiniAppsNativeHost"
TARGET = "NotebookMountedMiniAppsNativeTests"
NOTEBOOK_SHA = "a84def779c90a5d6f1009c2e44ef8959e2757a15"
HANLIN_SHA = "13dcbbf42c4d30126716c17632b8866a6dc2ccee"
LOCK_SHA = "1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108"
MANIFEST_SHA = "9eabcbc11b6d9d0c0728dfcc3684fab198b295bbba6f089ba4795cf61124420d"
assert hashlib.sha256((ROOT / "RESOLVE-STORAGE-PLAN.json").read_bytes()).hexdigest() == '15606ce4b11a557d9aa36f5c2a804c44f74db8b54766990c26c74239f8d911e6'
PLAN = json.loads((ROOT / "RESOLVE-STORAGE-PLAN.json").read_text())
DERIVED, SOURCES, PACKAGES = (Path(PLAN[x]) for x in ("derived", "sources", "packages"))
assert PLAN["job_key"] == "4cf105aaefd46276d4e14471"
assert PLAN["package_key"] == "384e31e70e439aa2cde56b91"
ENV = dict(os.environ, DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer")
SDK = Path("/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6/Vendor/HanlinSDK")
SDK_OPERATION = SDK.parent.parent / "operation.lock"
ENV["NOTEBOOK_HANLIN_SDK_ROOT"] = str(SDK)
# The selected original union20 graph has no legacy UIM transport override.
for key in ("NOTEBOOK_HANLIN_BRIDGE_PACKAGE", "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE", "SWIFTPM_MIRROR_CONFIG"):
    ENV.pop(key, None)
ENV["GIT_OPTIONAL_LOCKS"] = "0"
ALLOCATION = ["--workspace", str(SRC), "--project", "NotebookMountedMiniApps",
              "--profile", "ios-mounted14-sdk-13dc-xcode27.0-yoav3ebed39c",
              "--dependency-file", str(LOCK)]
STRICT = ["-project", str(PROJECT), "-scheme", SCHEME, "-configuration", "Debug",
          "-destination", "generic/platform=iOS Simulator", "-skipPackageUpdates",
          "-disableAutomaticPackageResolution", "-onlyUsePackageVersionsFromResolvedFile",
          "-jobs", "2", "ARCHS=arm64", "ONLY_ACTIVE_ARCH=YES"]

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(ev, name, data):
    (ev / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n")

def verify_inputs():
    assert sha(ROOT / "SOURCE-MANIFEST.json") == MANIFEST_SHA
    manifest = json.loads((ROOT / "SOURCE-MANIFEST.json").read_text())
    assert manifest["sourceCommit"] == NOTEBOOK_SHA
    changed = []
    for row in manifest["files"]:
        p = ROOT / row["path"]
        if not p.is_file() or p.is_symlink():
            changed.append(row["path"])
            continue
        data = p.read_bytes()
        blob = hashlib.sha1(("blob " + str(len(data)) + "\0").encode() + data).hexdigest()
        if (blob != row["gitBlob"] or hashlib.sha256(data).hexdigest() != row["sha256"]
                or (p.stat().st_mode & 0o777) != int(row["mode"][-3:], 8)):
            changed.append(row["path"])
    assert len(manifest["files"]) == 466
    selected_path = ROOT / "SELECTED-SOURCE-736.json"
    assert sha(selected_path) == "c2701b9f0f54aad51554be159bc7e1583d80f9e37963f7b8c2569af9fee472c6"
    selected = json.loads(selected_path.read_text())
    assert selected["revision"] == HANLIN_SHA and len(selected["records"]) == 736
    expected_paths = {row["path"] for row in selected["records"]}
    actual_paths = {str(p.relative_to(SDK)) for prefix in selected["sourcePaths"]
                    for p in (SDK / prefix).rglob("*") if p.is_file() or p.is_symlink()}
    if actual_paths != expected_paths:
        changed.append({"sdkSourceSet": {"missing": sorted(expected_paths - actual_paths),
                                         "extra": sorted(actual_paths - expected_paths)}})
    for row in selected["records"]:
        p = SDK / row["path"]
        if not p.is_file() or p.is_symlink():
            changed.append("SDK/" + row["path"])
            continue
        data = p.read_bytes()
        blob = hashlib.sha1(("blob " + str(len(data)) + "\0").encode() + data).hexdigest()
        if (blob != row["gitBlob"] or sha(p) != row["sha256"]
                or (p.stat().st_mode & 0o777) != row["mode"]):
            changed.append("SDK/" + row["path"])
    fixed = {
        SDK.parent.parent / "union-profile-13dc-v3-01/source-inputs/HanlinSDK13DC.lock.json": "a8d121e6433b11f220aa82d55b3702c72eea4f836cb0041590ce4ad14e74e4be",
        SDK / ".hanlin-sdk/installation.json": "ec423f7e3fac45a505b261b6bea5fa0b9909c638881f10341de31df9fb6fcdc4",
        SDK / "Package.swift": "8e7b2c94dd8d4a32baaba1148bc570f028fffe23a2c866d6eba7fa97b3d6bc52",
        SDK / "docs/agent-sdk/unified-package-manifest.json": "927bedfe188e7b74e41c5ac348dbde584f477c77b58f103d32fc7d33bf7bc64f",
        PROJECT.parent / "INPUTS.json": "baf50e2bbd918d30a802698e5a2cbd865ccb1d34d0622e46ac9d53f1e5958d43",
        PROJECT.parent / "EXPECTED.json": "c05a256253b91885467869fd64e838303f244b25ad3b5d73d3eeb7a4136141af",
        PROJECT / "project.pbxproj": "f94e2eb4bdd348f035566faa50aaccadc86e3ae274fd7fc5f08cd72ea9bfa351",
        PROJECT / "xcshareddata/xcschemes/NotebookMountedMiniAppsNativeHost.xcscheme": "95e585df1d5d2b190afa54d206c4d8c3c1838fa0f5554c3abd9887e5dbea146d",
    }
    for path, expected in fixed.items():
        if not path.is_file() or path.is_symlink() or sha(path) != expected:
            changed.append(str(path))
    return {"files": len(manifest["files"]), "selectedSDKFiles": len(selected["records"]),
            "generatedBindings": len(fixed), "changed": changed}

def verify_test_contract():
    expected = json.loads((PROJECT.parent / "EXPECTED.json").read_text())
    assert expected["target"] == TARGET and expected["declared_methods"] == 14
    assert [(x["id"], len(x["methods"])) for x in expected["suites"]] == [
        ("original_adapter_11", 11), ("mounted_editor_3", 3)]
    for suite in expected["suites"]:
        assert sha(SRC / suite["source"]) == suite["sha256"]
    assert sha(SRC / expected["suites"][0]["source"]) == "74182c6ff5ee00bd7b0af0d93eb1fc329167ba1756af7f1cbeb8bdec04f3df76"
    assert sha(SRC / expected["suites"][1]["source"]) == "0000a9f2ca1332c8c659b8d9b529b44ded60519874cb12452d7e43a9f74fc631"
    return expected

def preflight(ev, need_gib, margin_gib):
    before = verify_inputs()
    assert not before["changed"], before
    expected = verify_test_contract()
    assert sha(LOCK) == LOCK_SHA
    assert len(json.loads(LOCK.read_text())["pins"]) == 20
    assert os.getuid() == 501
    manager = subprocess.check_output(["/bin/launchctl", "managername"], text=True, timeout=10).strip()
    manager_uid = subprocess.check_output(["/bin/launchctl", "manageruid"], text=True, timeout=10).strip()
    assert manager == "Aqua" and manager_uid == "501", (manager, manager_uid)
    version = subprocess.check_output(["/usr/bin/xcodebuild", "-version"], env=ENV, text=True, timeout=10).strip()
    assert version == "Xcode 27.0\nBuild version 27A266a", version
    live_plan = subprocess.run(["/Users/m1/.local/bin/mac-storage", "plan", *ALLOCATION],
                               capture_output=True, text=True, env=ENV, timeout=20)
    assert live_plan.returncode == 0 and json.loads(live_plan.stdout) == PLAN, live_plan.stderr
    free = shutil.disk_usage(ROOT).free
    pressure = subprocess.run(["/usr/bin/memory_pressure", "-Q"], text=True,
                              capture_output=True, timeout=10)
    assert pressure.returncode == 0, pressure.stderr
    native = []
    for line in subprocess.check_output(["/bin/ps", "-axo", "pid,ppid,comm,args"], text=True, timeout=10).splitlines()[1:]:
        fields = line.strip().split(None, 3)
        if len(fields) == 4 and Path(fields[2]).name in {"xcodebuild", "swift", "swift-frontend", "swiftc", "xctest", "clang"}:
            native.append(dict(zip(("pid", "ppid", "comm", "arguments"), fields)))
    record = {"at": utc(), "source": before, "declaredMethods": expected["declared_methods"],
              "freeBytes": free, "incrementalNeedGiB": need_gib, "marginGiB": margin_gib,
              "memoryPressure": pressure.stdout, "activeNativeProcesses": native,
              "manager": manager, "managerUID": manager_uid, "toolchain": version,
              "environment": {k: ENV[k] for k in ("DEVELOPER_DIR", "NOTEBOOK_HANLIN_SDK_ROOT")},
              "capacityRule": "Fresh physical free bytes and coordinated remaining growth; no process-count rule",
              "workspace": str(SRC), "storagePlan": PLAN, "nativeTests": "NOT_RUN"}
    save(ev, "PREFLIGHT.json", record)
    assert free >= int((need_gib + margin_gib) * 1024**3), record
    return record

def wrapper(need_gib, margin_gib):
    private_helper = ROOT / "managed-storage-no-maintenance13dc"
    for name, expected in {'mac_storage612.original.py': '612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9', 'mac_storage_no_maintenance.py': 'a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495', 'storage_pressure_v4.py': '6444822d29833c700ef25d8cc73c9afc474d589a6b66851bee5d1f237f3218c3', 'storage_retire_v4.py': '7119ab0db1026d2537d855b16d807d01a6b8705549080dd605ef530ec33eb15a'}.items():
        assert sha(private_helper / name) == expected, name
    return ["/opt/homebrew/bin/python3.12", "-B", str(private_helper / "mac_storage_no_maintenance.py"),
            "build", *ALLOCATION, "--need-gib", str(need_gib), "--margin-gib", str(margin_gib),
            "--", "/usr/bin/xcodebuild"]

def phase(ev, name, command, timeout):
    started = time.monotonic()
    receipt = {"phase": name, "command": list(map(str, command)), "startedAt": utc(),
               "timeoutSeconds": timeout, "runnerPID": os.getpid()}
    save(ev, "RUN-" + name + ".json", receipt)
    with (ev / (name + ".log")).open("wb") as output:
        proc = subprocess.Popen(list(map(str, command)), cwd=SRC, env=ENV,
                                stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        save(ev, "PROCESS-" + name + ".json",
             {"pid": proc.pid, "processGroup": proc.pid, "runnerPID": os.getpid(), "startedAt": utc()})
        timed_out = False
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                code = proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                code = proc.wait(timeout=15)
    receipt.update(exitCode=code, timedOut=timed_out, finishedAt=utc(),
                   elapsedSeconds=round(time.monotonic() - started, 3),
                   logSHA256=sha(ev / (name + ".log")), logBytes=(ev / (name + ".log")).stat().st_size)
    save(ev, "RESULT-" + name + ".json", receipt)
    print(json.dumps({"phase": name, "exitCode": code, "timedOut": timed_out,
                      "elapsedSeconds": receipt["elapsedSeconds"]}), flush=True)
    return receipt

def checkouts():
    pins = {p["identity"]: p for p in json.loads(LOCK.read_text())["pins"]}
    state = SOURCES / "workspace-state.json"
    rows = []
    if state.exists():
        for dep in json.loads(state.read_text())["object"]["dependencies"]:
            if dep["state"]["name"] != "sourceControlCheckout":
                continue
            identity = dep["packageRef"]["identity"]
            path = SOURCES / "checkouts" / dep["subpath"]
            head = subprocess.check_output(["/usr/bin/git", "--no-optional-locks", "-C", str(path),
                                            "rev-parse", "HEAD"], text=True, env=ENV, timeout=10).strip()
            dirty = subprocess.check_output(["/usr/bin/git", "--no-optional-locks", "-C", str(path),
                                             "status", "--porcelain=v1"], text=True, env=ENV, timeout=(60 if identity == "maktabah" else 10)).splitlines()
            wanted = pins.get(identity, {}).get("state", {}).get("revision")
            rows.append({"identity": identity, "path": str(path), "head": head,
                         "expected": wanted, "dirty": dirty, "matches": head == wanted and not dirty})
    return rows
