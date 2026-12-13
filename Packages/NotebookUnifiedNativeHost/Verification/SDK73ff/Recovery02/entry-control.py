#!/usr/bin/env python3
"""Run only the unchanged original SDK installer/check in a new owned systemd unit."""
from pathlib import Path
import datetime, hashlib, json, os, pwd, shutil, subprocess, sys, time

ROOT = Path("/mnt/development/projects/notebook-native-ud73ff-daniel-3ebed39c-recovery02")
AGENT = "agent-c46aa53883d943cba57c7588e09e625b"
REVISION = "73ff7415a09fa4884ac7dc7447e9a76a6b5c8548"
INSTALLER_SHA = "783e10837e4203056b0505104fae75d2debb77fc793ae4a538a419bb6a321076"
LOCK_SHA = "2fec78366077ca5f4c9071ac9789e1f72d8679f21bf08eb104d633e63fc40b54"
UNIT_PREFIX = "notebook-native73ff-daniel-3ebed39c-recovery02"
GIB = 1024 ** 3

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")

def status(unit):
    process = subprocess.run(["systemctl", "show", unit, "--no-pager",
        "--property=LoadState,ActiveState,SubState,Result,InvocationID,MainPID,ExecMainPID,ExecMainCode,ExecMainStatus,ControlGroup,MemoryCurrent,MemoryPeak,ExecMainStartTimestampMonotonic,ExecMainExitTimestampMonotonic"],
        capture_output=True, text=True, timeout=8)
    return {"returncode": process.returncode, "properties": dict(
        line.split("=", 1) for line in process.stdout.splitlines() if "=" in line),
        "stderr": process.stderr}

def main():
    assert os.getuid() == 0, "Dispatcher requires systemd management; actual installer is UID999."
    phase = sys.argv[1]
    assert phase in ("install", "check")
    assert ROOT.resolve(strict=True) == ROOT and ROOT.stat().st_uid == 999
    owner = json.loads((ROOT / "SOURCE-OWNER.json").read_text())
    assert owner["operator"] == AGENT and owner["revision"] == REVISION
    assert sha(Path(__file__)) == owner["controllerSHA256"]
    assert sha(ROOT / "install-original73ff.py") == INSTALLER_SHA
    assert sha(ROOT / "HanlinSDK.lock.json") == LOCK_SHA
    lock = json.loads((ROOT / "HanlinSDK.lock.json").read_text())
    assert lock["revision"] == REVISION and len(lock["products"]) == 16
    assert sha(ROOT / "source/Tools/Hanlin/prepare_sdk.py") == owner["prepareSHA256"]
    assert sha(ROOT / "source/Tools/Hanlin/application_source.py") == owner["applicationSourceSHA256"]
    assert sha(ROOT / "source/Tools/Hanlin/application-source.json") == owner["contractSHA256"]
    source = ROOT / "source"
    current = subprocess.run(["git", "rev-parse", "HEAD"], cwd=source, check=True, capture_output=True, text=True).stdout.strip()
    assert current == owner["anytypeRevision"]
    assert json.loads((source / "Tools/Hanlin/application-source.json").read_text())["products"] == lock["products"]
    account = pwd.getpwuid(999)
    unit = UNIT_PREFIX + "-" + phase + "01.service"
    before = status(unit)
    assert before["properties"].get("LoadState") == "not-found", before
    ev = ROOT / (phase + "-attempt01")
    assert not ev.exists()
    now = time.time()
    meminfo = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    available = int(meminfo["MemAvailable"].split()[0]) * 1024
    free = shutil.disk_usage(ROOT).free
    assert available >= 81 * GIB // 8 and free >= 16 * GIB, (available, free)
    if phase == "install":
        assembly = json.loads((ROOT / "source-assembly01/RESULT.json").read_text())
        assert assembly["status"] == "ORIGINAL_SOURCE_OBJECTS_RECOVERED"
        assert assembly["donorContentAndModesUnchanged"] is True
        assert assembly["sdkHasAlternates"] is False
        assert assembly["heads"]["sdk"] == REVISION
        sdk = ROOT / "source/Dependencies/Hanlin"
        assert sdk.is_dir() and not (sdk / ".git/objects/info/alternates").exists()
        assert not (sdk / ".hanlin-sdk/pinkha-application-source.json").exists()
        assert subprocess.run(["git", "rev-parse", "HEAD"], cwd=sdk,
            check=True, capture_output=True, text=True).stdout.strip() == REVISION
        assert not (ROOT / "ALLOCATION.json").exists()
        allocation = dict(createdAtUnix=now, wholeDeadlineUnix=now + 900,
            ownRAMBytes=3 * GIB, unitMemoryMaxBytes=11 * GIB // 4,
            outsideAllowanceBytes=GIB // 4, forecastNewBytes=4 * GIB,
            peerReserveRAMBytes=41 * GIB // 8, peerReserveDiskBytes=8 * GIB,
            OSReserveRAMBytes=2 * GIB, OSReserveDiskBytes=4 * GIB,
            forecastNotDiskQuota=True, revision=REVISION, agent=AGENT)
        save(ROOT / "ALLOCATION.json", allocation)
    else:
        allocation = json.loads((ROOT / "ALLOCATION.json").read_text())
        assert allocation["revision"] == REVISION
        closed = json.loads((ROOT / "install-attempt01/CLOSURE.json").read_text())
        assert closed["originalExitStatus"] == 0 and closed["allOwnedProcessesAbsentTwice"] is True
    remaining = allocation["wholeDeadlineUnix"] - time.time()
    runtime = min(720 if phase == "install" else 120, int(remaining - 30))
    assert runtime >= 30, "No remaining original allocation for this phase"
    ev.mkdir()
    os.chown(ev, 999, account.pw_gid)
    for name in ("native-cache", "tmp", "cache", "module-cache", "clang-module-cache"):
        directory = ROOT / name
        directory.mkdir(exist_ok=True)
        assert directory.is_dir() and not directory.is_symlink()
        os.chown(directory, 999, account.pw_gid)
    original = ["/usr/bin/python3", str(ROOT / "source/Tools/Hanlin/prepare_sdk.py"),
        "--mode", "application-v1", "--source", "/mnt/development/projects/hanlin-notebook-media-010da439",
        "--application-cache", str(ROOT / "native-cache")]
    if phase == "check":
        original.append("--check")
    environment = {
        "PATH": "/mnt/development/tools/swift-6.4.3-RELEASE-ubuntu24.04/usr/bin:/usr/local/bin:/usr/bin:/bin",
        "PYTHONDONTWRITEBYTECODE": "1",
        "TMPDIR": str(ROOT / "tmp"),
        "XDG_CACHE_HOME": str(ROOT / "cache"),
        "SWIFTPM_MODULECACHE_OVERRIDE": str(ROOT / "module-cache"),
        "CLANG_MODULE_CACHE_PATH": str(ROOT / "clang-module-cache")
    }
    command = ["systemd-run", "--quiet", "--no-block", "--unit=" + unit,
        "--property=User=999", "--property=Group=" + str(account.pw_gid),
        "--property=WorkingDirectory=" + str(ROOT),
        "--property=MemoryMax=" + str(allocation["unitMemoryMaxBytes"]),
        "--property=MemorySwapMax=0", "--property=CPUQuota=200%",
        "--property=KillMode=control-group", "--property=TimeoutStopSec=30",
        "--property=RemainAfterExit=yes", "--property=RuntimeMaxSec=" + str(runtime),
        "--property=StandardOutput=append:" + str(ev / "stdout.log"),
        "--property=StandardError=append:" + str(ev / "stderr.log")]
    command.extend("--setenv=" + key + "=" + value for key, value in environment.items())
    command.extend(original)
    entry = dict(atUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        atUnix=time.time(), phase=phase, unit=unit, sourceRevision=REVISION,
        installerSHA256=INSTALLER_SHA, lockSHA256=LOCK_SHA, command=command,
        originalCommand=original, environment=environment, runtimeMaxSeconds=runtime,
        memoryAvailableBytes=available, diskFreeBytes=free, priorUnit=before,
        allocation=allocation, appleBuildInvoked=False, testsInvoked=False)
    save(ev / "ENTRY.json", entry)
    process = subprocess.run(command, capture_output=True, text=True, timeout=12)
    save(ev / "DISPATCH.json", dict(returncode=process.returncode,
        stdout=process.stdout, stderr=process.stderr))
    observed = status(unit)
    for _ in range(20):
        if observed["properties"].get("InvocationID") or process.returncode:
            break
        time.sleep(0.1)
        observed = status(unit)
    save(ev / "UNIT-START.json", observed)
    print(json.dumps({"phase": phase, "unit": unit, "dispatch": process.returncode,
        "unitState": observed, "evidence": str(ev)}, ensure_ascii=False))
    assert process.returncode == 0, process.stderr

if __name__ == "__main__":
    main()
