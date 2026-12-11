"""Operational receipts for the unchanged original mounted14 fixture.
Derived from the preserved original C11/native Torah runners; no test or SDK replacement.
"""
from pathlib import Path
import subprocess, json, hashlib, os, time, datetime, shutil, signal, traceback

ROOT = Path("/Users/m1/builds/notebook-mounted-miniapps-010da439")
SRC = ROOT / "source"
PROJECT = SRC / "Verification/NotebookMountedMiniAppsNativeHost/NotebookMountedMiniAppsNativeHost.xcodeproj"
LOCK = PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
SCHEME = "NotebookMountedMiniAppsNativeHost"
TARGET = "NotebookMountedMiniAppsNativeTests"
NOTEBOOK_SHA = "c2236bc60c754a4c05504dbbbe76b267183c763e"
HANLIN_SHA = "4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0"
LOCK_SHA = "819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f"
MANIFEST_SHA = "aad0ab718b2722192f5827fe1ebfea5c2d069436b5a88650570c0080ffd8cfd3"
PLAN = json.loads((ROOT / "STORAGE-PLAN.json").read_text())
DERIVED, SOURCES, PACKAGES = (Path(PLAN[x]) for x in ("derived", "sources", "packages"))
assert PLAN["job_key"] == "91db0a2c7ff408daa5c8f9bd"
assert PLAN["package_key"] == "0d8553e3f611e977a72ded6a"
ENV = dict(os.environ, DEVELOPER_DIR="/Applications/Xcode_27.2.app/Contents/Developer")
ENV["NOTEBOOK_HANLIN_BRIDGE_PACKAGE"] = str(SRC / "Vendor/Hanlin/Packages/HanlinMiniAppsBridge")
ENV["NOTEBOOK_HANLIN_PRESENTATION_PACKAGE"] = str(SRC / "Vendor/Hanlin/Packages/HanlinPresentationSDK")
ENV["SWIFTPM_MIRROR_CONFIG"] = str(ROOT / "inputs/mirrors.json")
ENV["GIT_OPTIONAL_LOCKS"] = "0"
ALLOCATION = ["--workspace", str(SRC), "--project", "NotebookMountedMiniApps",
              "--profile", "ios-mounted14-xcode27.2-010da439",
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
    assert manifest["notebookSHA"] == NOTEBOOK_SHA and manifest["hanlinSHA"] == HANLIN_SHA
    changed = []
    for row in manifest["files"]:
        p = ROOT / row["path"]
        if not p.is_file() or p.is_symlink():
            changed.append(row["path"])
            continue
        data = p.read_bytes()
        blob = hashlib.sha1(("blob " + str(len(data)) + "\0").encode() + data).hexdigest()
        if (blob != row["gitBlob"] or hashlib.sha256(data).hexdigest() != row["sha256"]
                or (p.stat().st_mode & 0o777) != int(row["gitMode"][-3:], 8)):
            changed.append(row["path"])
    assert len(manifest["files"]) == 2144
    return {"files": len(manifest["files"]), "changed": changed}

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
    assert len(json.loads(LOCK.read_text())["pins"]) == 24
    assert os.getuid() == 501
    manager = subprocess.check_output(["/bin/launchctl", "managername"], text=True).strip()
    manager_uid = subprocess.check_output(["/bin/launchctl", "manageruid"], text=True).strip()
    assert manager == "Aqua" and manager_uid == "501", (manager, manager_uid)
    version = subprocess.check_output(["/usr/bin/xcodebuild", "-version"], env=ENV, text=True).strip()
    assert version.startswith("Xcode 27.2\n"), version
    live_plan = subprocess.run(["/Users/m1/.local/bin/mac-storage", "plan", *ALLOCATION],
                               capture_output=True, text=True, env=ENV, timeout=20)
    assert live_plan.returncode == 0 and json.loads(live_plan.stdout) == PLAN, live_plan.stderr
    assert (ROOT / "inputs/mirrors.json").is_file()
    free = shutil.disk_usage(ROOT).free
    pressure = subprocess.run(["/usr/bin/memory_pressure", "-Q"], text=True,
                              capture_output=True, timeout=10)
    assert pressure.returncode == 0, pressure.stderr
    native = []
    for line in subprocess.check_output(["/bin/ps", "-axo", "pid,ppid,comm,args"], text=True).splitlines()[1:]:
        fields = line.strip().split(None, 3)
        if len(fields) == 4 and Path(fields[2]).name in {"xcodebuild", "swift", "swift-frontend", "swiftc", "xctest", "clang"}:
            native.append(dict(zip(("pid", "ppid", "comm", "arguments"), fields)))
    record = {"at": utc(), "source": before, "declaredMethods": expected["declared_methods"],
              "freeBytes": free, "incrementalNeedGiB": need_gib, "marginGiB": margin_gib,
              "memoryPressure": pressure.stdout, "activeNativeProcesses": native,
              "manager": manager, "managerUID": manager_uid, "toolchain": version,
              "environment": {k: ENV[k] for k in ("DEVELOPER_DIR", "NOTEBOOK_HANLIN_BRIDGE_PACKAGE",
                                                 "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE", "SWIFTPM_MIRROR_CONFIG")},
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
                                            "rev-parse", "HEAD"], text=True, env=ENV).strip()
            dirty = subprocess.check_output(["/usr/bin/git", "--no-optional-locks", "-C", str(path),
                                             "status", "--porcelain=v1"], text=True, env=ENV).splitlines()
            wanted = pins.get(identity, {}).get("state", {}).get("revision")
            rows.append({"identity": identity, "path": str(path), "head": head,
                         "expected": wanted, "dirty": dirty, "matches": head == wanted and not dirty})
    return rows
