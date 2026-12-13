"""Explicit shared-Mac binding of the unchanged original UIKit unit driver."""
from pathlib import Path
import importlib.util, json, os, re, subprocess, time, hashlib

ROOT = Path("/Users/m1/builds/notebook-folder2-uikit-v3-3ebed39c")
HERE = Path(__file__).resolve().parent
SOURCE_SHA = "4f4f78264a4e5a831940639667d08613e3c0cb5f"
SOURCE_PARENT = "e75ea5f3fa7925ea4698ef3cb8a60a34d1853cbe"
AGENT = "agent-db3356d141b44b78906bb6faac263da6"
HOST = "109bcd84-6a7a-475f-9c53-0cf427912d04"
PROFILE = "ios27-Debug-FolderUIKit2-3ebed39c"
GIB = 1024 ** 3
MINIMUMS = {
    "resolve": {"ownNeedGiB": 1.0, "ownRAMNeedGiB": 1.0},
    "build": {"ownNeedGiB": 3.0, "ownRAMNeedGiB": 3.0},
    "test": {"ownNeedGiB": 2.0, "ownRAMNeedGiB": 2.125},
}
PROTECTED_DEVICES = {
    "5E188B6E-A82B-4A88-B513-FA2A853867D3", "C12FD94D-353A-4E28-A69F-BE1A96E63674",
    "45C573B6-802D-40A3-A331-A86E775527F0", "8428DAA1-63AF-4C56-AEF8-D2D35C63A445",
    "FB14DCAE-983C-4B1D-9C9F-8B66089B7554", "93C7C9C9-ABE9-4FF7-A646-BD761C8881A3",
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def atomic(path, value):
    path = Path(path)
    temp = path.with_name(path.name + ".writing-" + str(os.getpid()))
    temp.write_text(json.dumps(value, indent=2) + "\n")
    os.replace(temp, path)

def phase_path(phase, attempt):
    assert phase in MINIMUMS and isinstance(attempt, int) and attempt > 0
    return ROOT / ("native-folder2-" + phase + "-" + format(attempt, "02d"))

def label_for(phase, attempt):
    return "com.notebook.qa.folder2.3ebed39c." + phase + "-" + format(attempt, "02d")

def private_plan():
    return {"workspace": str(ROOT / "source"), "project": "NotebookEditorSDK",
            "profile": PROFILE, "derived": str(ROOT / "derived"),
            "sources": str(ROOT / "sources"), "packages": str(ROOT / "packages"),
            "cacheOwnership": "Ilan private lane; no shared managed-cache writer",
            "automaticMaintenance": False}

def bind(phase, attempt, *, toolchain=False):
    assert os.getuid() == 501 and os.uname().nodename == HOST
    assert ROOT.is_dir() and not ROOT.is_symlink()
    assert HERE == ROOT / "source/Tools/Validation/editor-uikit-folder2-mac1"
    assert (ROOT / ".storage-keep").is_file()
    contract = json.loads((HERE / "MAC-CONTRACT.json").read_text())
    assert contract["sourceSHA"] == SOURCE_SHA and contract["sourceParent"] == SOURCE_PARENT
    for name, expected in contract["controlSHA256"].items():
        assert sha(HERE / name) == expected, ("Control changed", name)
    spec = importlib.util.spec_from_file_location("original_uikit", HERE / "original_uikit.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT = ROOT; m.CONTROL = HERE; m.SOURCE_SHA = SOURCE_SHA; m.ROOT_AGENT = AGENT
    m.PROFILE = PROFILE; m.PHASE = phase; m.EV = phase_path(phase, attempt)
    m.BASELINE = ROOT / "source/Packages/NotebookKit/Package.resolved"
    m.PROJECT = ROOT / "source/Packages/NotebookKit/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj"
    m.PROJECT_LOCK = m.PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    m.MANIFEST = json.loads((ROOT / "SOURCE-MANIFEST-FOLDER2.json").read_text())
    m.phase_path = phase_path
    from unit_acceptance import verify_source, expected_ledger, execute_test
    m.verify_source = lambda: verify_source(m, contract["originalManifestSHA256"])
    m.expected_ledger = lambda: expected_ledger(m, contract["expectedSHA256"])
    m.execute_test = lambda plan, bft, folder, expected, env: execute_test(m, plan, bft, folder, expected, env)
    env = m.original_environment()
    if toolchain:
        assert m.metadata(["/usr/bin/xcodebuild", "-version"], env) == "Xcode 27.0\nBuild version 27A266a"
        assert m.metadata(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"], env) == "27.0"
    assert m.EV.is_dir() and not m.EV.is_symlink()
    assert json.loads((ROOT / "PRIVATE-STORAGE-PLAN.json").read_text()) == private_plan()
    for name in ("derived", "sources", "packages"):
        p = ROOT / name
        assert p.is_dir() and not p.is_symlink() and p.parent == ROOT
    return m, env, private_plan(), contract

def admit(m, env, phase, attempt):
    forecast = json.loads((phase_path(phase, attempt) / "PHASE-FORECAST.json").read_text())
    assert forecast["sourceSHA"] == SOURCE_SHA and forecast["workspaceRoot"] == str(ROOT)
    assert forecast["hostname"] == HOST
    assert forecast["rootAgentID"] == AGENT and forecast["phase"] == "uikit3-" + phase
    assert forecast["osMarginGiB"] >= 1.5 and forecast["osRAMMarginGiB"] >= 1.0
    for key, minimum in MINIMUMS[phase].items():
        assert forecast[key] >= minimum, (key, forecast[key], minimum)
    assert forecast["peerForecastsQualified"] is True
    assert isinstance(forecast["peerEvidence"], list) and forecast["peerEvidence"]
    fact = m.capacity(forecast, env)  # Original shared-Mac freshness and resource admission.
    m.save("RESOURCE-ADMISSION.json", fact)
    return forecast

def original_command(m, plan, forecast, phase):
    wrapped = m.strict_command(plan, forecast, phase)
    command = wrapped[wrapped.index("--") + 1:]
    assert command[0] == "/usr/bin/xcodebuild"
    if phase == "build":
        i = command.index("-jobs") + 1
        assert command[i] == "2"
        command[i] = "1"
    command += ["-derivedDataPath", plan["derived"], "-clonedSourcePackagesDirPath",
                plan["sources"], "-packageCachePath", plan["packages"]]
    return command

def protected_device_check(owner):
    assert owner["udid"].upper() not in PROTECTED_DEVICES
    assert not owner["name"].startswith("Hanlin-OpenUI-TLS-")
    assert owner["rootAgentID"] == AGENT and owner["sourceSHA"] == SOURCE_SHA
    assert owner["workspaceRoot"] == str(ROOT)
    assert owner["exclusiveDeviceConfirmed"] is True and owner["shutdownOnExit"] is True
    assert owner["ownershipEvidence"].strip()

def gui_state(label):
    assert re.fullmatch(r"com\.notebook\.qa\.folder2\.3ebed39c\.(resolve|build|test)-[0-9]+", label)
    p = subprocess.run(["/bin/launchctl", "print", "gui/501/" + label],
                       text=True, capture_output=True, timeout=20)
    if p.returncode:
        assert p.returncode in (113, 3) and ("Could not find service" in p.stderr or
               "Could not find specified service" in p.stderr or "No such process" in p.stderr), p.stderr
        return {"present": False, "exitCode": p.returncode, "stderr": p.stderr}
    pid = re.search(r"(?m)^\s*pid = ([0-9]+)\s*$", p.stdout)
    code = re.search(r"(?m)^\s*last exit code = ([0-9]+)\s*$", p.stdout)
    return {"present": True, "pid": int(pid.group(1)) if pid else None,
            "lastExitCode": int(code.group(1)) if code else None, "raw": p.stdout}

def process_witnesses(m, folder):
    witnesses = []
    worker = json.loads((folder / "WORKER.json").read_text())
    witnesses.append(worker["identity"])
    for path in sorted(folder.glob("PROCESS-*.json")):
        value = json.loads(path.read_text())
        identity = value.get("identity") or value.get("processIdentity") or value.get("leaderIdentity")
        # The immutable original driver writes the birth identity at the top level.
        if identity is None and "birth" in value and "pid" in value:
            identity = value
        assert identity is not None and "birth" in identity, ("Unrecognized original process receipt", str(path), value)
        witnesses.append(identity)
    unique = {}
    for row in witnesses:
        key = (row["pid"], tuple(row["birth"]))
        unique[key] = row
    return list(unique.values())

def absent_sample(m, witnesses):
    facts = []
    for row in witnesses:
        current = m.process_identity(row["pid"])
        same = current is not None and m.same_process(current, row)
        group_live = m.group_exists(row["pgid"])
        facts.append({"expected": row, "current": current,
                      "originalLifetimePresent": same, "processGroupExists": group_live})
        assert not same and not group_live, facts[-1]
    return {"at": m.utc(), "facts": facts}
