"""CI location adapter; original UIKit acceptance functions stay byte-identical."""
from pathlib import Path
import hashlib, importlib.util, json, os, shutil, subprocess, time
from ci_support import context, verify_ci, sha, save, journal, process_identity, group_members, qualified_group, now, DEVELOPER, SOURCE_SHA

HERE = Path(__file__).resolve().parent
ORIGINAL_RUNNER_SHA = "52fb264b4329cacbe5ab311c9c67b48bed0b83ca78bfb58dfccb3589704f12b8"
ORIGINAL_MANIFEST_SHA = "18ec84f2d3797d33429333e87b1c91cf878c1d18f1826bd5a239766fb3ab2961"
EXPECTED_SHA = "cf958b7651272c2d93a0cf8f597b033cf41791f1d0dca922ba96e9bdf27741cb"

def stage_source(root, source):
    manifest_path = HERE / "original-source-manifest.json"
    assert sha(manifest_path) == ORIGINAL_MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    assert manifest["notebookSHA"] == SOURCE_SHA and len(manifest["files"]) == 446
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
    shutil.copyfile(manifest_path, root / "SOURCE-MANIFEST-RELOAD-XCUI01.json")
    shutil.copyfile(HERE / "EXPECTED-UIKIT-RELOAD3.json",
                    root / "native-uikit-reload-ui01/EXPECTED-UIKIT-RELOAD3.json")

def bind(root, phase):
    c = context(root)
    verify_ci(root)
    path = HERE / "original_uikit.py"
    assert sha(path) == ORIGINAL_RUNNER_SHA
    spec = importlib.util.spec_from_file_location("original_uikit", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT = root
    m.CONTROL = root / "native-uikit-reload-ui01"
    m.BASELINE = root / "source/Packages/NotebookKit/Package.resolved"
    m.PROJECT = root / "source/Packages/NotebookKit/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj"
    m.PROJECT_LOCK = m.PROJECT / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    m.PHASE = phase
    m.EV = root / ("uikit-" + phase)
    m.MANIFEST = json.loads((root / "SOURCE-MANIFEST-RELOAD-XCUI01.json").read_text())
    env = m.original_environment()
    env["DEVELOPER_DIR"] = DEVELOPER
    assert m.metadata(["/usr/bin/xcodebuild", "-version"], env) == "Xcode 27.0\nBuild version 27A266a"
    assert m.metadata(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"], env) == "27.0"
    source = m.verify_source()
    expected = m.expected_ledger()
    plan = json.loads((root / "storage-plan.json").read_text())
    assert plan["workspace"] == str(root / "source")
    assert all(Path(plan[k]) == root / k for k in ("derived", "sources", "packages"))
    # Preserve the original process runner. Its supported identity callback also
    # journals the same owned child in the proven CI physical-closure mechanism.
    original_run = m.run_owned
    def run_owned(command, cwd, child_env, timeout=600, identify=m.process_identity, phase=None):
        actual_phase = phase or m.PHASE
        recorded = {}
        def identified(pid):
            identity = identify(pid)
            if identity is not None and identity["pid"] == identity["pgid"] == pid and identity["ppid"] == os.getpid() and pid not in recorded:
                leader = process_identity(pid)
                assert leader["pid"] == leader["pgid"] == pid and leader["uid"] == os.getuid()
                row = {"kind": "started", "pid": pid, "pgid": pid, "privateSession": True,
                       "phase": "uikit-" + actual_phase, "command": command,
                       "startedAt": now(), "scopeID": "uikit-" + actual_phase + ":" + str(pid) + ":" + leader["lstart"],
                       "parentPID": os.getpid(), "leaderIdentity": leader,
                       "identityQualified": True, "originalDarwinIdentity": identity}
                recorded[pid] = row
                journal(root, row)
            return identity
        try:
            return original_run(command, cwd, child_env, timeout, identify=identified, phase=actual_phase)
        finally:
            for pid, row in recorded.items():
                closure_path = m.EV / ("OWNED-PHASE-EXIT-" + actual_phase + ".json")
                closure = json.loads(closure_path.read_text()) if closure_path.exists() else {}
                remaining = group_members(pid)
                known = remaining if qualified_group(remaining, [row["leaderIdentity"]]) else []
                exited = dict(row)
                exited.update(kind="exited", returnCode=closure.get("returncode"),
                              reaped=closure.get("childReaped", False), at=now(),
                              originalClosure=str(closure_path),
                              remainingGroupIdentities=known,
                              unqualifiedRemainingGroup=remaining if remaining and not known else [])
                journal(root, exited)
    m.run_owned = run_owned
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
                  "iPhone" in row["deviceTypeIdentifier"]]
    assert candidates, "An existing available shutdown iPhone simulator is required"
    selected = sorted(candidates, key=lambda row: (row["name"], row["udid"]))[0]
    owner = {"sourceSHA": SOURCE_SHA, "rootAgentID": m.ROOT_AGENT, "workspaceRoot": str(m.ROOT),
             "exclusiveDeviceConfirmed": True, "shutdownOnExit": True, "observedAtEpoch": time.time(),
             "ownershipEvidence": "This single standard GitHub-hosted VM is allocated to the exact Actions run/attempt recorded in CI-CONTEXT; no shared Mac device or old authority is inherited",
             "udid": selected["udid"], "runtime": runtime, "name": selected["name"],
             "deviceTypeIdentifier": selected["deviceTypeIdentifier"], "initialState": "Shutdown"}
    m.save("SIMULATOR-OWNERSHIP.json", owner)
    m.save("CI-RUNTIME-CAPABILITY.json", {"runtimes": runtimes, "selected": selected,
            "permissionMutations": [], "noTCCPatch": True, "noNewSimulator": True,
            "authorizationClaim": "Only actual supported XCTest UI execution can qualify this host; no shared-Mac authorization receipt is reused"})
    return owner
