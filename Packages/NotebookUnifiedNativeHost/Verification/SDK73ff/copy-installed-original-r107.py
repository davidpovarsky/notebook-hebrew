#!/usr/bin/env python3
"""Copy an already-installed original SDK; never rewrite its admission marker."""
from pathlib import Path
import datetime, hashlib, importlib.util, json, os, resource, shutil, stat, subprocess, sys, time

ROOT = Path("/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c")
SOURCE = Path("/Users/m1/builds/pinkha-testflight-20261211-r107-owner/source/Dependencies/Hanlin")
DESTINATION = ROOT / "source/Dependencies/Hanlin"
MARKER = ".hanlin-sdk/pinkha-application-source.json.zst"
MARKER_SHA = "83a77f5082293494ff000d5e46126dda330b4dbb8e8dbf22d94ab2c1f395cb9b"
HELPER_SHA = "f014ab627b7cd96036032d82394c14abcfd1dbbb794650e7e0d3c921b61502d7"
REVISION = "73ff7415a09fa4884ac7dc7447e9a76a6b5c8548"
GIB = 1024 ** 3
STARTED = time.time()
DEADLINE = STARTED + 360

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")

def identity(path):
    s = path.lstat()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def check_budget():
    assert time.time() < DEADLINE, "Original private-copy deadline reached"
    assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss <= GIB // 2, "Copy RSS ceiling"
    assert shutil.disk_usage(ROOT).free >= 5 * GIB, "Copy remaining-volume reserve"

def copy_entry(source, destination):
    check_budget()
    before = identity(source)
    if stat.S_ISDIR(before[2]):
        destination.mkdir()
        os.chmod(destination, stat.S_IMODE(before[2]))
    elif stat.S_ISLNK(before[2]):
        target = os.readlink(source)
        assert not os.path.isabs(target)
        assert (source.parent / target).resolve().is_relative_to(SOURCE)
        os.symlink(target, destination)
    else:
        assert stat.S_ISREG(before[2])
        shutil.copy2(source, destination)
        assert destination.stat().st_nlink == 1
    assert identity(source) == before, "Source identity changed during read-only copy"

def main():
    assert sys.platform == "darwin" and os.getuid() == 501
    assert ROOT.resolve(strict=True) == ROOT
    assert SOURCE.resolve(strict=True) == SOURCE and not DESTINATION.exists()
    assert sha(SOURCE / MARKER) == MARKER_SHA
    helper_path = ROOT / "tools/application_source.original.py"
    assert sha(helper_path) == HELPER_SHA
    assert not (SOURCE / ".git/objects/info/alternates").exists()
    keys = subprocess.run(["git", "-C", str(SOURCE), "config", "--local", "--name-only", "--list"],
                          capture_output=True, text=True, check=True, timeout=5).stdout.splitlines()
    assert not any("credential" in k.lower() or "extraheader" in k.lower() for k in keys)
    revision = subprocess.run(["git", "-C", str(SOURCE), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True, timeout=5).stdout.strip()
    assert revision == REVISION
    assert shutil.disk_usage(ROOT).free >= 7 * GIB
    compressed_marker = subprocess.run(
        ["/opt/homebrew/bin/zstd", "-d", "-q", "-c", str(SOURCE / MARKER)],
        capture_output=True, check=True, timeout=15).stdout
    assert hashlib.sha256(compressed_marker).hexdigest() == "99bafba91bb7a8461dd29fdf6319d3d62eecd32b87b1d3e5418d4fc69ca77c3b"
    descriptor = json.loads(compressed_marker)
    assert descriptor["revision"] == REVISION
    assert descriptor["contractSHA256"] == "1f82db26ad279ca24f4ae99c09f4ab939ae829f520e41c8b50deadb2c707dbc6"
    assert len(descriptor["products"]) == 16
    loader = importlib.util.spec_from_file_location("original_application_source", helper_path)
    original = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(original)
    save(ROOT / "copy-attempt02/ENTRY.json", {
        "startedUTC": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pid": os.getpid(), "ppid": os.getppid(), "processGroup": os.getpgrp(),
        "birth": subprocess.run(["ps", "-p", str(os.getpid()), "-o", "lstart="],
                               capture_output=True, text=True, timeout=5).stdout.strip(),
        "source": str(SOURCE), "destination": str(DESTINATION),
        "revision": REVISION, "markerSHA256": MARKER_SHA,
        "originalInventoryHelperSHA256": HELPER_SHA,
        "ownRAMBytes": GIB // 2, "forecastNewBytes": 2 * GIB,
        "deadlineUnix": DEADLINE, "nativeOrBuildEntry": False,
    })
    before = original.installed_inventory(SOURCE)
    assert before == descriptor["inventory"], "Donor differs from original physical inventory"
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.mkdir()
    for name, row in sorted(before.items()):
        assert name and not Path(name).is_absolute() and ".." not in Path(name).parts
        copy_entry(SOURCE / name, DESTINATION / name)
    for metadata in (".git", ".hanlin-sdk"):
        copy_entry(SOURCE / metadata, DESTINATION / metadata)
        for directory, names, files in os.walk(SOURCE / metadata, followlinks=False):
            for name in sorted(names + files):
                item = Path(directory) / name
                copy_entry(item, DESTINATION / item.relative_to(SOURCE))
    copied = original.installed_inventory(DESTINATION)
    after = original.installed_inventory(SOURCE)
    assert copied == before == after == descriptor["inventory"]
    assert sha(SOURCE / MARKER) == sha(DESTINATION / MARKER) == MARKER_SHA
    assert subprocess.run(["git", "-C", str(DESTINATION), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True, timeout=5).stdout.strip() == REVISION
    save(ROOT / "copy-attempt02/RESULT.json", {
        "status": "EXACT_INSTALLED_SDK_PRIVATE_COPY",
        "completedUTC": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "elapsedSeconds": time.time() - STARTED, "source": str(SOURCE),
        "destination": str(DESTINATION), "revision": REVISION,
        "originalInventoryCount": len(before),
        "originalInventoryFileBytes": sum(row.get("bytes", 0) for row in before.values()),
        "originalInventoryBeforeAfterEqual": True, "privateCopyInventoryEqual": True,
        "sourceAndCopyCompressedMarkerSHA256": MARKER_SHA,
        "originalExpandedMarkerSHA256": "99bafba91bb7a8461dd29fdf6319d3d62eecd32b87b1d3e5418d4fc69ca77c3b",
        "markerRewritten": False, "applicationV1RelocationAdmission": "NOT_ESTABLISHED",
        "originalInstallerCheck": "NOT_RUN", "appleTypecheck": "NOT_RUN", "nativeTests": "NOT_RUN",
        "maxRSSBytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "remainingDiskFreeBytes": shutil.disk_usage(ROOT).free,
    })

if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        save(ROOT / "copy-attempt02/FAILURE.json", {
            "status": "COPY_FAILED", "errorType": type(error).__name__,
            "message": str(error), "elapsedSeconds": time.time() - STARTED,
            "nativeOrBuildEntry": False, "partialCopyPreserved": True,
        })
        raise
