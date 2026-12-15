#!/usr/bin/env python3
"""Build the original Notebook iOS app in one disposable GitHub runner."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import signal
import stat
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
APP_LOCK = Path("Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved")
APP_LOCK_SHA = "1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108"
SOURCE_ROOTS = [
    "Notebook", "NotebookWidgets", "NotebookShare", "NotebookQuickLook",
    "NotebookThumbnail", "Notebook.xcodeproj", "Packages", "Config",
    "Tools/Hanlin", "Tools/Validation/NotebookApp",
    ".github/workflows/notebook-app-build.yml", ".gitmodules",
]


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git(*arguments):
    return subprocess.check_output(
        ["git", *arguments], cwd=ROOT, timeout=30, text=True).strip()


def snapshot():
    rows = {}
    listing = subprocess.check_output(
        ["git", "ls-tree", "-rz", "HEAD", "--", *SOURCE_ROOTS], cwd=ROOT, timeout=30)
    for record in listing.split(b"\0"):
        if not record:
            continue
        metadata, raw_name = record.split(b"\t", 1)
        name = os.fsdecode(raw_name)
        mode, kind, object_id = metadata.decode("ascii").split()
        if name == APP_LOCK.as_posix():
            continue
        row = {"mode": mode, "gitObject": object_id, "kind": kind}
        if kind == "blob":
            path = ROOT / name
            row["actualMode"] = stat.S_IMODE(path.lstat().st_mode)
            if mode == "120000":
                row["symlinkTarget"] = os.readlink(path)
            else:
                row["bytes"] = path.stat().st_size
                row["sha256"] = sha(path)
        rows[name] = row
    return rows


def pins(path):
    document = json.loads(Path(path).read_bytes())
    records = document.get("pins", document.get("object", {}).get("pins", []))
    result = {}
    for row in records:
        identity = (row.get("identity") or row.get("package") or "").lower()
        revision = row["state"].get("revision")
        if not identity or not re.fullmatch(r"[0-9a-f]{40}", revision or ""):
            raise ValueError("Original resolved dependency identity/revision is missing")
        if identity in result:
            raise ValueError("Duplicate resolved dependency: " + identity)
        result[identity] = revision
    if not result:
        raise ValueError("No resolved dependencies")
    return result


def group_exists(process_group):
    try:
        os.killpg(process_group, 0)
        return True
    except ProcessLookupError:
        return False


def save(output, name, value):
    (output / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def command(output, result, name, arguments, timeout, environment):
    log = output / (name + ".log")
    started = time.monotonic()
    row = {"name": name, "command": arguments, "startedAt": now(),
           "timeoutSeconds": timeout, "signals": []}
    with log.open("xb") as stream:
        process = subprocess.Popen(arguments, cwd=ROOT, env=environment,
                                   stdout=stream, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        row["pid"] = process.pid
        row["processGroup"] = process.pid
        row["timedOut"] = False
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            row["timedOut"] = True
            for sig, wait_seconds in ((signal.SIGINT, 10), (signal.SIGTERM, 10),
                                      (signal.SIGKILL, 5)):
                process.poll()  # Reap the parent independently of its descendants.
                if not group_exists(process.pid):
                    break
                try:
                    os.killpg(process.pid, sig)
                    row["signals"].append(sig.name)
                except ProcessLookupError:
                    pass
                signal_deadline = time.monotonic() + wait_seconds
                while group_exists(process.pid) and time.monotonic() < signal_deadline:
                    process.poll()
                    time.sleep(0.1)
            code = process.wait(timeout=5)
    row.update(exitCode=code, childReaped=process.returncode is not None,
               endedAt=now(), seconds=time.monotonic() - started,
               logBytes=log.stat().st_size, logSHA256=sha(log))
    return_deadline = time.monotonic() + 10
    while group_exists(process.pid) and time.monotonic() < return_deadline:
        time.sleep(0.25)
    observations = []
    for sample in range(2):
        observations.append({"at": now(), "groupExists": group_exists(process.pid)})
        if sample == 0:
            time.sleep(0.3)
    row["groupObservations"] = observations
    row["ownGroupAbsent"] = not any(item["groupExists"] for item in observations)
    result["commands"].append(row)
    save(output, "RESULT.json", result)
    print(json.dumps({"phase": name, "exitCode": code, "timedOut": row["timedOut"],
                      "ownGroupAbsent": row["ownGroupAbsent"]}), flush=True)
    if code != 0 or row["timedOut"] or not row["ownGroupAbsent"]:
        raise RuntimeError("Original command did not qualify: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Exact checked-out GitHub source commit")
    parser.add_argument("--output", type=Path, required=True, help="New directory under RUNNER_TEMP")
    args = parser.parse_args()
    if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("This controller is scoped to a disposable GitHub runner")
    if os.environ.get("GITHUB_REPOSITORY") != "davidpovarsky/notebook-hebrew":
        raise RuntimeError("Unexpected repository")
    if not re.fullmatch(r"[0-9a-f]{40}", args.source):
        raise ValueError("An exact source commit is required")
    if git("rev-parse", "HEAD") != args.source or os.environ.get("GITHUB_SHA") != args.source:
        raise RuntimeError("Source revision differs from the current Actions run")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("The original source checkout is modified")
    output = args.output.resolve()
    if output.parent != Path(os.environ["RUNNER_TEMP"]).resolve():
        raise ValueError("Output must be a fresh direct child of RUNNER_TEMP")
    output.mkdir(mode=0o700)
    result = {
        "schema": 1, "status": "ENTERED", "startedAt": now(),
        "sourceSHA": args.source, "runID": os.environ["GITHUB_RUN_ID"],
        "runAttempt": os.environ["GITHUB_RUN_ATTEMPT"], "commands": [],
        "scope": "Original full Notebook app simulator build only",
        "nativeUITests": "NOT_RUN", "physicalDevice": "NOT_RUN",
        "signingOrReleaseInvoked": False,
    }
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                       GIT_OPTIONAL_LOCKS="0")
    for override in ("NOTEBOOK_HANLIN_SDK_ROOT", "NOTEBOOK_UNIFIED_DOCUMENTS_ROOT"):
        if environment.get(override):
            raise RuntimeError("Default original application dependency roots are required")
    before = None
    try:
        if sha(ROOT / APP_LOCK) != APP_LOCK_SHA:
            raise RuntimeError("The original application20 lock changed")
        original_pins = pins(ROOT / APP_LOCK)
        if len(original_pins) != 20:
            raise RuntimeError("The original application20 dependency set is required")
        before = snapshot()
        save(output, "SOURCE-BEFORE.json", before)
        save(output, "ORIGINAL-PINS.json", original_pins)
        prepare = [sys.executable, "-B", str(ROOT / "Tools/Hanlin/prepare-app.py")]
        command(output, result, "prepare-original-dependencies", prepare, 1200, environment)
        command(output, result, "check-original-dependencies", prepare + ["--check"], 180, environment)
        command(output, result, "xcode-version", ["/usr/bin/xcodebuild", "-version"], 20, environment)
        command(output, result, "sdk-version",
                ["/usr/bin/xcrun", "--sdk", "iphonesimulator", "--show-sdk-version"], 20, environment)
        base = [
            "/usr/bin/xcodebuild", "-project", "Notebook.xcodeproj", "-scheme", "Notebook",
            "-configuration", "Debug", "-sdk", "iphonesimulator",
            "-destination", "generic/platform=iOS Simulator",
            "-derivedDataPath", str(output / "DerivedData"),
            "-clonedSourcePackagesDirPath", str(output / "SourcePackages"),
            "-jobs", "1", "CODE_SIGNING_ALLOWED=NO", "CODE_SIGNING_REQUIRED=NO",
            "CODE_SIGN_IDENTITY=",
        ]
        command(output, result, "resolve-original-app",
                base + ["-resolvePackageDependencies"], 900, environment)
        resolved = pins(ROOT / APP_LOCK)
        mismatches = {name: {"expected": revision, "actual": resolved.get(name)}
                      for name, revision in original_pins.items()
                      if resolved.get(name) != revision}
        save(output, "RESOLVED-PINS.json", {"pins": resolved, "originalPinMismatches": mismatches})
        if mismatches:
            raise RuntimeError("Original app pins changed during dependency resolution")
        (output / "Package.resolved").write_bytes((ROOT / APP_LOCK).read_bytes())
        command(output, result, "build-original-app",
                base + ["-disableAutomaticPackageResolution",
                        "-onlyUsePackageVersionsFromResolvedFile",
                        "-resultBundlePath", str(output / "NotebookBuild.xcresult"), "build"],
                2400, environment)
        if pins(ROOT / APP_LOCK) != resolved:
            raise RuntimeError("Dependency pins changed during the original build")
        command(output, result, "check-original-dependencies-after", prepare + ["--check"], 180, environment)
        after = snapshot()
        save(output, "SOURCE-AFTER.json", after)
        if before != after:
            raise RuntimeError("Original source or dependency preparation inputs changed")
        app = output / "DerivedData/Build/Products/Debug-iphonesimulator/Notebook.app"
        info = plistlib.loads((app / "Info.plist").read_bytes())
        executable = app / info["CFBundleExecutable"]
        if not executable.is_file() or executable.stat().st_size == 0:
            raise RuntimeError("Original Notebook app executable is absent")
        save(output, "APP-BUNDLE.json", {
            "bundleIdentifier": info.get("CFBundleIdentifier"),
            "version": info.get("CFBundleShortVersionString"),
            "build": info.get("CFBundleVersion"),
            "executableBytes": executable.stat().st_size,
            "executableSHA256": sha(executable),
            "sourceInputs": len(before), "resolvedDependencies": len(resolved),
        })
        command(output, result, "retain-original-app",
                ["/usr/bin/ditto", "-c", "-k", "--keepParent", str(app),
                 str(output / "Notebook.app.zip")], 240, environment)
        result.update(status="ORIGINAL_APP_BUILD_PASSED",
                      appArchiveBytes=(output / "Notebook.app.zip").stat().st_size,
                      appArchiveSHA256=sha(output / "Notebook.app.zip"))
    except Exception as error:
        result.update(status="FAILED", error=repr(error))
    finally:
        try:
            observed_after = snapshot()
            save(output, "SOURCE-AFTER.json", observed_after)
            result["sourceAfterObserved"] = True
            if before is not None:
                result["sourceUnchanged"] = before == observed_after
                if before != observed_after:
                    result["status"] = "FAILED"
                    result.setdefault("error", "Original source changed during execution")
        except Exception as observation_error:
            result["sourceAfterObserved"] = False
            result["sourceObservationError"] = repr(observation_error)
            if result["status"] == "ORIGINAL_APP_BUILD_PASSED":
                result["status"] = "FAILED"
                result.setdefault("error", "Final source observation did not qualify")
        result["endedAt"] = now()
        save(output, "RESULT.json", result)
    return 0 if result["status"] == "ORIGINAL_APP_BUILD_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
