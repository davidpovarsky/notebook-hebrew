"""Operational receipts for the unchanged original mounted14 fixture.
Derived from the preserved original C11/native Torah runners; no test or SDK replacement.
"""
from pathlib import Path
import subprocess, json, hashlib, os, time, datetime, shutil, signal, traceback, fcntl

ROOT = Path("/Users/m1/builds/notebook-current-mounted-miniapps-5d1c1ec6")
SRC = ROOT / "source"
PROJECT = SRC / "Verification/NotebookCurrentMountedMiniAppsB318/NotebookMountedMiniAppsNativeHost.xcodeproj"
LOCK = PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
SCHEME = "NotebookMountedMiniAppsNativeHost"
TARGET = "NotebookMountedMiniAppsNativeTests"
NOTEBOOK_SHA = "0d3892b1ff5149685481bbb9155431460bf29cf0"
HANLIN_SHA = "b3184a0beeb9af105ab4f574cb175165d9bf9e92"
LOCK_SHA = "1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108"
MANIFEST_SHA = "5012ed25e82ae7f96e983c136d590b880cd9c38deb992ed7fceefdf9321220f6"
assert hashlib.sha256((ROOT / "RESOLVE-STORAGE-PLAN.json").read_bytes()).hexdigest() == 'b68736322c73633b3d0a197b33c3050dd695b70600b1b644362bdf3e8862665e'
PLAN = json.loads((ROOT / "RESOLVE-STORAGE-PLAN.json").read_text())
DERIVED, SOURCES, PACKAGES = (Path(PLAN[x]) for x in ("derived", "sources", "packages"))
assert PLAN["job_key"] == "f333882f629eaa5eba964509"
assert PLAN["package_key"] == "384e31e70e439aa2cde56b91"
ENV = dict(os.environ, DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer")
SDK = Path("/Users/m1/builds/notebook-hanlin-appb318-5d1c1ec6/Vendor/HanlinSDK")
SDK_OPERATION = SDK.parent.parent / "operation.lock"
ENV["NOTEBOOK_HANLIN_SDK_ROOT"] = str(SDK)
# The selected original union20 graph has no legacy UIM transport override.
for key in ("NOTEBOOK_HANLIN_BRIDGE_PACKAGE", "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE", "SWIFTPM_MIRROR_CONFIG"):
    ENV.pop(key, None)
ENV["GIT_OPTIONAL_LOCKS"] = "0"
ALLOCATION = ["--workspace", str(SRC), "--project", "NotebookMountedMiniApps",
              "--profile", "ios-mounted14-sdk-b318-xcode27.0-5d1c1ec6",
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
    assert sha(selected_path) == "4a7e499edd2e2cd37f38781204ee8882a792313bb9f8a9ef169af4faaecc332f"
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
        SDK.parent.parent / "HanlinSDK.lock.json": "407178ca68c7afaec62d505ce52cdcc0ccad8264ddf3be9fd041f99654d40725",
        SDK / ".hanlin-sdk/installation.json": "bcbcd0a26a7acf2a65e1c9df90a853ae3f18b05b3ead7ace5e23b5e60d2fcd99",
        SDK / "Package.swift": "8e7b2c94dd8d4a32baaba1148bc570f028fffe23a2c866d6eba7fa97b3d6bc52",
        SDK / "docs/agent-sdk/unified-package-manifest.json": "927bedfe188e7b74e41c5ac348dbde584f477c77b58f103d32fc7d33bf7bc64f",
        PROJECT.parent / "INPUTS.json": "4ab2900aa2be4e7e9dc4b15e22527274a312f03e7612311d55612bdd556e9fc1",
        PROJECT.parent / "EXPECTED.json": "c05a256253b91885467869fd64e838303f244b25ad3b5d73d3eeb7a4136141af",
        PROJECT / "project.pbxproj": "75389dcea065b77a163cdb5d75d8652736e82bc3c048362d562857abe7f857a4",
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
    return ["/Users/m1/.local/bin/mac-storage", "build", *ALLOCATION,
            "--need-gib", str(need_gib), "--margin-gib", str(margin_gib),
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
