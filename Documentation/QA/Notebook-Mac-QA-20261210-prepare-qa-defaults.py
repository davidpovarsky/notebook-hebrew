#!/usr/bin/env python3
"""Prepare fresh, isolated Notebook QA preferences before first normal Mac launch.
This does not launch the app, a shortcut, Notes or any synchronization.
Run only within the separately allocated Mac1 runtime phase, as Aqua user m1.
"""
from pathlib import Path
import datetime, hashlib, json, os, plistlib, subprocess, sys

SOURCE_SHA = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
SCOPE = "edd324e7-2d29-453a-8f02-740d0aff92e7"
ROOT = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
FIXTURES = ROOT / ("fixtures/mac-qa-" + SCOPE)
LIBRARY = FIXTURES / "library"
APP_EVIDENCE = FIXTURES / "app-evidence"
HOME_PATH = Path("/Users/m1")
PREFERENCES = HOME_PATH / ("Library/Preferences/" + BUNDLE + ".plist")
LEDGER = HOME_PATH / ("Library/Application Support/AppleNotesSync/" + SCOPE)
MANAGED = HOME_PATH / ("Library/Application Support/" + BUNDLE + "/Imported Notes")
CONTAINER = HOME_PATH / ("Library/Containers/" + BUNDLE)

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def command(args, limit=10):
    return subprocess.run(args, text=True, capture_output=True, timeout=limit)

def main():
    assert os.getuid() == 501, "Run as the allocated Aqua user, not root"
    assert os.uname().nodename == "109bcd84-6a7a-475f-9c53-0cf427912d04", "This is the allocated Mac1 fixture scope"
    assert len(sys.argv) == 3, "Arguments: exact transferred Notebook.app, transferred ARTIFACT-CHECKS.json"
    app = Path(sys.argv[1]).resolve()
    checks_path = Path(sys.argv[2]).resolve()
    assert app.is_relative_to(ROOT) and app.name == "Notebook.app"
    assert checks_path.is_relative_to(ROOT)
    checks = json.loads(checks_path.read_text())
    assert checks["sourceSHA"] == SOURCE_SHA and checks["qaBundleIdentifier"] == BUNDLE
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    assert info["CFBundleIdentifier"] == BUNDLE
    assert info["CFBundleShortVersionString"] == "1.5.2" and str(info["CFBundleVersion"]) == "2026120702"
    signed = command(["/usr/bin/codesign", "--verify", "--deep", "--strict", "--verbose=4", str(app)], 30)
    assert signed.returncode == 0, signed.stderr[-1000:]
    ent = command(["/usr/bin/codesign", "--display", "--entitlements", "-", str(app)])
    assert ent.returncode == 0
    assert "group.com.davidpovarsky.NotebookHebrew" not in ent.stdout + ent.stderr
    assert "com.apple.developer.icloud" not in ent.stdout + ent.stderr
    assert "com.apple.security.app-sandbox" not in ent.stdout + ent.stderr, "Expected the unchanged normal Debug app entitlement configuration"
    ps = command(["/bin/ps", "-axo", "pid=,args="], 5)
    assert ps.returncode == 0
    assert not any(str(app / "Contents/MacOS/Notebook") in line for line in ps.stdout.splitlines()), "QA app already running; preserve and inspect"
    baseline = command(["/usr/bin/defaults", "export", BUNDLE, "-"])
    existing = plistlib.loads(baseline.stdout.encode()) if baseline.returncode == 0 else None
    assert existing in ({}, None), "Existing QA defaults must be reviewed, never overwritten"
    absence = command(["/usr/bin/defaults", "read", BUNDLE])
    absence_message = absence.stdout + absence.stderr
    assert absence.returncode == 1 and BUNDLE in absence_message and ("not found" in absence_message.lower() or "does not exist" in absence_message.lower()), "QA domain absence was not established by defaults read"
    unexpected = [str(p) for p in (PREFERENCES, LEDGER, LEDGER.with_name(SCOPE.upper()), MANAGED, CONTAINER, LIBRARY) if p.exists()]
    assert not unexpected, "Preserve unexpected existing QA data: " + repr(unexpected)
    assert not (APP_EVIDENCE / "PREFERENCES-SETUP.json").exists()
    APP_EVIDENCE.mkdir(parents=True, exist_ok=True)
    record = {"at": now(), "sourceSHA": SOURCE_SHA, "qaBundleIdentifier": BUNDLE,
              "configurationUUID": SCOPE, "appPath": str(app),
              "artifactChecksSHA256": hashlib.sha256(checks_path.read_bytes()).hexdigest(),
              "initialQADataAbsent": True, "appLaunched": False, "shortcutExecuted": False,
              "originalProductPreferencesTouched": False, "outcome": "PREPARING"}
    (APP_EVIDENCE / "PREFERENCES-BASELINE.json").write_text(json.dumps(record, indent=2) + "\n")
    LIBRARY.mkdir()
    (FIXTURES / "commands").mkdir(exist_ok=True)
    configuration = {"identifier": SCOPE, "destinationName": "", "sourceName": "", "automatically": False}
    config_bytes = json.dumps(configuration, separators=(",", ":")).encode()
    entries = [
        ("AppleNotesSync.configuration.v1", "-data", config_bytes.hex()),
        ("AppleNotesSync.direction.v2", "-string", "importOnly"),
        ("AppleNotesSync.batchSize.v2", "-int", "1"),
        ("NotebookLibrary", "-string", str(LIBRARY)),
        ("NotebookLibraryName", "-string", "Notebook Synthetic QA edd324e7"),
        ("NotebookDemo", "-bool", "NO"),
        ("NotebookDemoExport", "-string", "NO"),
    ]
    for key, kind, value in entries:
        q = command(["/usr/bin/defaults", "write", BUNDLE, key, kind, value])
        assert q.returncode == 0, (key, q.stderr)
    exported = command(["/usr/bin/defaults", "export", BUNDLE, "-"])
    assert exported.returncode == 0, exported.stderr
    actual = plistlib.loads(exported.stdout.encode())
    assert type(actual["AppleNotesSync.configuration.v1"]) is bytes
    assert json.loads(actual["AppleNotesSync.configuration.v1"]) == configuration
    assert actual["AppleNotesSync.direction.v2"] == "importOnly"
    assert type(actual["AppleNotesSync.batchSize.v2"]) is int and actual["AppleNotesSync.batchSize.v2"] == 1
    assert actual["NotebookLibrary"] == str(LIBRARY)
    assert actual["NotebookDemo"] is False and actual["NotebookDemoExport"] == "NO"
    assert not LEDGER.exists() and not MANAGED.exists(), "No sync should have been executed"
    record.update({"endedAt": now(), "outcome": "PASS",
                   "readbackConfiguration": configuration,
                   "readbackDirection": actual["AppleNotesSync.direction.v2"],
                   "readbackBatchSize": actual["AppleNotesSync.batchSize.v2"],
                   "typedConfiguration": "NSData containing JSON, verified as plist data",
                   "library": str(LIBRARY), "ledger": str(LEDGER), "managedDestination": str(MANAGED),
                   "runtimeAcceptance": "NOT_RUN"})
    output = APP_EVIDENCE / "PREFERENCES-SETUP.json"
    output.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"receipt": str(output), "sha256": hashlib.sha256(output.read_bytes()).hexdigest(), **record}))

if __name__ == "__main__":
    main()
