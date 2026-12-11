#!/usr/bin/env python3
"""Exercise real SwiftPM declarations against two original SDK installations.

These six cases validate consumer root selection only. They do not resolve,
build, activate AI, or replace native product acceptance.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import signal
import subprocess
import time

parser = argparse.ArgumentParser()
for name in ("package", "sdk", "legacy-sdk", "scratch", "evidence"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
package, sdk, legacy = (p.resolve(strict=True) for p in
                        (args.package, args.sdk, args.legacy_sdk))
assert sdk != legacy, "Conflict cases require distinct original checkouts"
evidence = args.evidence
evidence.mkdir(parents=True, exist_ok=False)
started = time.monotonic()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

inputs = [package / "Package.swift"]
for root in (sdk, legacy):
    inputs += [root / "Package.swift", root / ".hanlin-sdk/installation.json",
               root / "Packages/HanlinMiniAppsBridge/Package.swift",
               root / "Packages/HanlinPresentationSDK/Package.swift"]
before = {str(p): sha(p) for p in inputs}
receipt = json.loads((sdk / ".hanlin-sdk/installation.json").read_text())
assert receipt["state"] == "installed"
required = {"HanlinMiniAppsBridge", "HanlinMiniAppsPicker", "HanlinPresentationKit",
            "HanlinRichUI", "HanlinChatUI"}
assert required <= set(receipt["products"])
assert receipt["binaryTargets"] == [] and receipt["managedNativeTargets"] == []
assert json.loads((legacy / ".hanlin-sdk/installation.json").read_text())["revision"] == receipt["revision"]
root_key = "NOTEBOOK_HANLIN_SDK_ROOT"
bridge_key = "NOTEBOOK_HANLIN_BRIDGE_PACKAGE"
presentation_key = "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE"
nested = lambda root: {
    bridge_key: str(root / "Packages/HanlinMiniAppsBridge"),
    presentation_key: str(root / "Packages/HanlinPresentationSDK"),
}
missing = sdk / "not-a-sdk-root"
assert not missing.exists()
cases = [
    ("standalone_original", nested(legacy), False, None),
    ("unified_original", {root_key: str(sdk)}, True, None),
    ("matching_explicit_roots", {root_key: str(sdk), **nested(sdk)}, True, None),
    ("conflicting_bridge", {root_key: str(sdk), bridge_key: nested(legacy)[bridge_key]},
     True, bridge_key + " must refer to the same"),
    ("conflicting_presentation",
     {root_key: str(sdk), presentation_key: nested(legacy)[presentation_key]},
     True, presentation_key + " must refer to the same"),
    ("invalid_explicit_sdk", {root_key: str(missing), **nested(legacy)},
     True, root_key + " must name the verified original"),
]
results = []
try:
    for name, selection, unified, expected_error in cases:
        env = {k: v for k, v in os.environ.items()
               if k not in (root_key, bridge_key, presentation_key,
                            "NOTEBOOK_UNIFIED_DOCUMENTS_ROOT")}
        env.update(selection)
        command = ["/usr/bin/swift", "package", "--package-path", str(package),
                   "--scratch-path", str(args.scratch), "dump-package"]
        child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, start_new_session=True)
        (evidence / (name + "-PROCESS.json")).write_text(json.dumps({
            "pid": child.pid, "pgid": child.pid, "command": command,
            "environmentSelection": selection, "limitSeconds": 25}) + "\n")
        try:
            stdout, stderr = child.communicate(timeout=25)
        except BaseException:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait(timeout=5)
            raise
        (evidence / (name + ".stdout")).write_bytes(stdout)
        (evidence / (name + ".stderr")).write_bytes(stderr)
        dependencies = None
        if expected_error:
            assert child.returncode != 0 and expected_error.encode() in stderr, stderr.decode(errors="replace")
        else:
            assert child.returncode == 0, stderr.decode(errors="replace")
            dump = json.loads(stdout)
            dependencies = [entry for dependency in dump["dependencies"]
                            for entry in dependency.get("fileSystem", [])]
            hanlin = {entry["nameForTargetDependencyResolutionOnly"]: entry["path"]
                      for entry in dependencies
                      if entry.get("nameForTargetDependencyResolutionOnly", "").startswith("Hanlin")}
            expected = {"HanlinSDK": str(sdk)} if unified else {
                "HanlinMiniAppsBridge": nested(legacy)[bridge_key],
                "HanlinPresentationSDK": nested(legacy)[presentation_key],
            }
            assert hanlin == expected, hanlin
            declared = set()
            for target in dump["targets"]:
                for dependency in target["dependencies"]:
                    product = dependency.get("product")
                    if product and product[0] in required:
                        expected_owner = "HanlinSDK" if unified else (
                            "HanlinMiniAppsBridge" if product[0] in
                            {"HanlinMiniAppsBridge", "HanlinMiniAppsPicker"}
                            else "HanlinPresentationSDK")
                        assert product[1] == expected_owner, (target["name"], product)
                        declared.add(product[0])
            assert declared == required
        results.append({"name": name, "status": "PASS", "exitCode": child.returncode,
                        "dependencies": dependencies,
                        "stdoutSHA256": hashlib.sha256(stdout).hexdigest(),
                        "stderrSHA256": hashlib.sha256(stderr).hexdigest()})
    assert {str(p): sha(p) for p in inputs} == before
    result = {"status": "PASS_ORIGINAL_ROOT_SELECTION6", "cases": results,
              "nativeCasesExecuted": 0, "resolvedOrBuiltSDK": False,
              "inputsUnchanged": True, "inputSHA256": before,
              "sdkRevision": receipt["revision"], "seconds": time.monotonic() - started}
except BaseException as error:
    result = {"status": "FAILED", "error": str(error), "cases": results,
              "nativeCasesExecuted": 0, "seconds": time.monotonic() - started}
    raise
finally:
    (evidence / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result))
