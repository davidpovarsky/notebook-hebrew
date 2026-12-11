#!/usr/bin/env python3
"""Verify consumer declarations with SwiftPM, without resolving or building SDKs.

Fixture receipts are inputs to the Notebook manifest parser only. Full-source
Package.swift bytes come from the original SDK commit; the installed bridge
case uses its unchanged real receipt. These cases are not native SDK acceptance.
"""
from pathlib import Path
import argparse, hashlib, json, os, signal, subprocess, time

parser = argparse.ArgumentParser()
parser.add_argument("--package", required=True)
parser.add_argument("--sdk", required=True)
parser.add_argument("--scratch", required=True)
parser.add_argument("--evidence", required=True)
args = parser.parse_args()
package, sdk, scratch, evidence = map(Path, (args.package, args.sdk, args.scratch, args.evidence))
evidence.mkdir(parents=True, exist_ok=True)
assert not (evidence / "RESULT.json").exists()
started = time.monotonic()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

inputs = [package / "Package.swift", package / "Package.resolved",
          sdk / "Package.swift", sdk / ".hanlin-sdk/installation.json"]
before = {str(p): sha(p) for p in inputs}
receipt = json.loads(inputs[-1].read_text())
assert receipt["state"] == "installed" and "HanlinApplication" not in receipt["products"]
full_manifest = subprocess.check_output(["git", "--no-optional-locks", "-C", str(sdk),
                                         "show", "HEAD:Package.swift"], timeout=10)
assert b'"HanlinApplication"' in full_manifest
with_application = dict(receipt, products=receipt["products"] + ["HanlinApplication"])
invalid = dict(receipt, state="preparing")
cases = [
    ("installed_bridge", receipt, sdk.joinpath("Package.swift").read_bytes(), False, False),
    ("installed_application", with_application, full_manifest, True, False),
    ("full_source", None, full_manifest, True, False),
    ("invalid_receipt", invalid, full_manifest, False, True),
]
results = []
try:
    for name, fixture_receipt, manifest, expected_application, expected_failure in cases:
        fixture = evidence / "fixtures" / name
        fixture.mkdir(parents=True)
        (fixture / "Package.swift").write_bytes(manifest)
        if fixture_receipt is not None:
            path = fixture / ".hanlin-sdk"
            path.mkdir()
            (path / "installation.json").write_text(json.dumps(fixture_receipt) + "\n")
        env = dict(os.environ, DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",
                   NOTEBOOK_HANLIN_SDK_ROOT=str(fixture))
        command = ["/usr/bin/swift", "package", "--package-path", str(package),
                   "--scratch-path", str(scratch), "dump-package"]
        child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 start_new_session=True)
        (evidence / (name + "-PROCESS.json")).write_text(json.dumps({
            "pid": child.pid, "pgid": child.pid, "command": command, "limitSeconds": 25}) + "\n")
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
        if expected_failure:
            assert child.returncode != 0 and b"installation receipt is invalid" in stderr
            declaration = None
        else:
            assert child.returncode == 0, stderr.decode(errors="replace")
            manifest_dump = json.loads(stdout)
            target = next(t for t in manifest_dump["targets"] if t["name"] == "NotebookHanlinIntegration")
            products = [d["product"] for d in target["dependencies"] if "product" in d]
            applications = [d for d in products if d[0] == "HanlinApplication"]
            assert len(applications) == int(expected_application), products
            assert {"NotebookKit", "NotebookTorahIntegration", "TorahInspectorCore",
                    "TorahInspectorUI", "HanlinExternalBridge", "HanlinExternalBridgeUI"} <= {d[0] for d in products}
            declaration = applications[0] if applications else None
            if declaration:
                assert declaration[1] == "HanlinSDK" and declaration[-1]["platformNames"] == ["ios"], declaration
        results.append({"name": name, "status": "PASS", "exitCode": child.returncode,
                        "applicationDeclaration": declaration,
                        "stdoutSHA256": hashlib.sha256(stdout).hexdigest(),
                        "stderrSHA256": hashlib.sha256(stderr).hexdigest()})
    assert {str(p): sha(p) for p in inputs} == before
    output = {"status": "PASS_MANIFEST_CONTRACT4", "cases": results,
              "nativeCasesExecuted": 0, "resolvedOrBuiltSDK": False,
              "inputsUnchanged": True, "inputSHA256": before,
              "seconds": time.monotonic() - started}
    (evidence / "RESULT.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output))
except BaseException as error:
    output = {"status": "FAILED", "error": str(error), "cases": results,
              "nativeCasesExecuted": 0, "seconds": time.monotonic() - started}
    (evidence / "RESULT.json").write_text(json.dumps(output, indent=2) + "\n")
    raise
