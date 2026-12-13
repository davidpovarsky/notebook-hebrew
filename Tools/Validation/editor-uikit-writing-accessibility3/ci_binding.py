"""CI location adapter; original UIKit acceptance functions stay byte-identical."""
from pathlib import Path
import hashlib, importlib.util, json, os, shutil, subprocess, time
from ci_support import context, verify_ci, sha, save, now, DEVELOPER, SOURCE_SHA

HERE = Path(__file__).resolve().parent
ORIGINAL_RUNNER_SHA = "ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4"
ORIGINAL_MANIFEST_SHA = "02a995ad75a00ed7d87886c58c334d77ff45602151aabac941a74fce9038172a"
EXPECTED_SHA = "d16b75f663c6e4029e9912add1d41d5e1fa9594896f8f392104a86ecfc11d0af"

def stage_source(root, source):
    manifest_path = HERE / "original-source-manifest.json"
    assert sha(manifest_path) == ORIGINAL_MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    assert manifest["notebookSHA"] == SOURCE_SHA and len(manifest["files"]) == 450
    for row in manifest["files"]:
        rel = Path(row["path"])
        assert rel.parts[0] == "source" and ".." not in rel.parts
        original = source / Path(*rel.parts[1:])
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        assert original.is_file() and not original.is_symlink()
        with target.open("xb") as stream:
            stream.write(original.read_bytes())
        target.chmod(int(row["gitMode"][-3:], 8))
        assert sha(target) == row["sha256"]
    shutil.copyfile(manifest_path, root / "SOURCE-MANIFEST-WRITING-ACCESSIBILITY3.json")
    shutil.copyfile(HERE / "EXPECTED-UIKIT-WRITING-ACCESSIBILITY3.json",
                    root / "native-uikit-writing-accessibility3/EXPECTED-UIKIT-WRITING-ACCESSIBILITY3.json")

def bind(root, phase, validate_toolchain=True):
    c = context(root)
    verify_ci(root)
    path = HERE / "original_uikit.py"
    assert sha(path) == ORIGINAL_RUNNER_SHA
    spec = importlib.util.spec_from_file_location("original_uikit", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT = root
    m.SOURCE_SHA = SOURCE_SHA
    m.ROOT_AGENT = "agent-db3356d141b44b78906bb6faac263da6"
    m.PROFILE = "ios27-Debug-NotebookUIKitWritingAccessibility3-3ebed39c"
    m.CONTROL = root / "native-uikit-writing-accessibility3"
    m.BASELINE = root / "source/Packages/NotebookKit/Package.resolved"
    m.PROJECT = root / "source/Packages/NotebookKit/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj"
    m.PROJECT_LOCK = m.PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    m.PHASE = phase
    m.EV = root / ("uikit-" + phase)
    m.MANIFEST = json.loads((root / "SOURCE-MANIFEST-WRITING-ACCESSIBILITY3.json").read_text())
    from unit_acceptance import verify_source, expected_ledger, execute_test
    m.verify_source = lambda: verify_source(m, ORIGINAL_MANIFEST_SHA)
    m.expected_ledger = lambda: expected_ledger(m, EXPECTED_SHA)
    m.execute_test = lambda plan, bft, folder, expected, env: execute_test(m, plan, bft, folder, expected, env)
    env = m.original_environment()
    env["DEVELOPER_DIR"] = DEVELOPER
    if validate_toolchain:
        assert m.metadata(["/usr/bin/xcodebuild", "-version"], env) == "Xcode 27.0\nBuild version 27A266a"
        assert m.metadata(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"], env) == "27.0"
    source = m.verify_source()
    expected = m.expected_ledger()
    plan = json.loads((root / "storage-plan.json").read_text())
    assert plan["workspace"] == str(root / "source")
    assert all(Path(plan[k]) == root / k for k in ("derived", "sources", "packages"))
    # The original runner already persists each PROC_PIDTBSDINFO birth identity
    # and reaped child/group-exit receipt. The outer coordinator reads those
    # receipts directly; no supplementary ps query may interrupt a native child.
    return m, env, plan, source, expected

def xcode_command(m, plan, action):
    # Exact inner original managed command; only its storage locations and
    # serial CI compiler job count differ from the shared-Mac command.
    frozen = m.strict_command(plan, {"foreignMarginGiB": 0.5, "osMarginGiB": 4.0, "ownNeedGiB": 3.0}, action)
    command = frozen[frozen.index("--") + 1:]
    if action == "build":
        index = command.index("-jobs") + 1
        assert command[index] == "2"
        command[index] = "1"
    command += ["-derivedDataPath", plan["derived"],
                "-clonedSourcePackagesDirPath", plan["sources"],
                "-packageCachePath", plan["packages"]]
    return command

def graph(m, plan, env, required):
    rows = json.loads(m.BASELINE.read_text())["pins"]
    pins = {row["identity"]: row for row in rows}
    assert len(rows) == len(pins) == 4
    checkouts = m.checkout_snapshot(plan, pins, env, required)
    cache = m.cache_snapshot(plan, pins, env) if required else {"state": "fresh empty CI cache; no historical custody claim"}
    return {"lockSHA256": m.LOCK_SHA, "pins": rows, "checkouts": checkouts, "cache": cache}

def choose_existing_simulator(m, env):
    runtimes = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "runtimes", "-j"], env))
    runtime = "com.apple.CoreSimulator.SimRuntime.iOS-27-0"
    actual = [row for row in runtimes["runtimes"] if row["identifier"] == runtime and row["isAvailable"]]
    assert len(actual) == 1, "The existing iOS27 runtime is required; none is installed by this wrapper"
    devices = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "devices", "-j"], env))
    candidates = [row for row in devices["devices"].get(runtime, [])
                  if row["isAvailable"] and row["state"] == "Shutdown" and
                  "iPad" in row["deviceTypeIdentifier"]]
    assert candidates, "An existing available shutdown iPad simulator is required"
    selected = sorted(candidates, key=lambda row: (row["name"], row["udid"]))[0]
    owner = {"sourceSHA": SOURCE_SHA, "rootAgentID": m.ROOT_AGENT, "workspaceRoot": str(m.ROOT),
             "exclusiveDeviceConfirmed": True, "shutdownOnExit": True, "observedAtEpoch": time.time(),
             "ownershipEvidence": "This single standard GitHub-hosted VM is allocated to the exact Actions run/attempt recorded in CI-CONTEXT; no shared Mac device or old authority is inherited",
             "udid": selected["udid"], "runtime": runtime, "name": selected["name"],
             "deviceTypeIdentifier": selected["deviceTypeIdentifier"], "initialState": "Shutdown"}
    m.save("SIMULATOR-OWNERSHIP.json", owner)
    m.save("CI-RUNTIME-CAPABILITY.json", {"runtimes": runtimes, "selected": selected,
            "permissionMutations": [], "noTCCPatch": True, "noNewSimulator": True,
            "authorizationClaim": "Only actual original unit XCTest execution qualifies these three original writing accessibility UIKit methods; this is not UI automation acceptance"})
    return owner
