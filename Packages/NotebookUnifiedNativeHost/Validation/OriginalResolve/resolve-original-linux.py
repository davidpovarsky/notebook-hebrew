#!/usr/bin/env python3
"""Resolve the original frozen consumer graph; this does not compile Apple code."""
from pathlib import Path
import datetime, hashlib, json, os, pwd, shutil, subprocess, sys, time

GIB = 1024 ** 3
CONFIG = Path(sys.argv[1])
C = json.loads(CONFIG.read_text())
ROOT, EV = Path(C["root"]), Path(C["evidence"])
UNIT = C["unit"]

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()

def save(name, value):
    path = EV / name
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")

def status():
    result = subprocess.run(["systemctl", "show", UNIT, "--no-pager",
        "--property=LoadState,ActiveState,SubState,Result,InvocationID,MainPID,ExecMainPID,ExecMainCode,ExecMainStatus,ControlGroup,MemoryCurrent,MemoryPeak"],
        capture_output=True, text=True, timeout=8)
    assert result.returncode in (0, 1), result.stderr
    return dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)

def identity(pid):
    try:
        raw = Path("/proc", str(pid), "stat").read_text()
        end = raw.rfind(")")
        fields = raw[end + 2:].split()
        return {"pid": int(pid), "birth": fields[19], "ppid": int(fields[1]), "pgid": int(fields[2])}
    except FileNotFoundError:
        return None

def members(state):
    group = state.get("ControlGroup")
    if not group:
        return []
    assert group == "/system.slice/" + UNIT, group
    base = Path("/sys/fs/cgroup") / group.lstrip("/")
    ids = set()
    if base.exists():
        for path in base.rglob("cgroup.procs"):
            try:
                ids.update(int(x) for x in path.read_text().split())
            except FileNotFoundError:
                pass
    return [row for pid in sorted(ids) if (row := identity(pid)) is not None]

def bytes_owned():
    total = 0
    for base, dirs, files in os.walk(EV):
        for name in files:
            try:
                s = (Path(base) / name).lstat()
                total += s.st_blocks * 512
            except FileNotFoundError:
                pass
    return total

def main():
    assert os.getuid() == 0
    assert C["agent"] == "agent-c46aa53883d943cba57c7588e09e625b"
    assert UNIT.startswith("notebook-native73ff-daniel-3ebed39c-resolve")
    assert sha(Path(__file__)) == C["controllerSHA256"]
    assert not EV.exists()
    prior = status()
    assert prior.get("LoadState") == "not-found", prior
    assert time.time() - C["admissionCreatedUnix"] < 180
    mem = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    available = int(mem["MemAvailable"].split()[0]) * 1024
    free = shutil.disk_usage(ROOT).free
    required_ram = C["ownRAMBytes"] + C["peerRAMBytes"] + C["osRAMBytes"]
    required_disk = C["ownNewBytes"] + C["peerNewBytes"] + C["osNewBytes"]
    if available < required_ram or free < required_disk:
        print(json.dumps({"status": "NOT_ENTERED_CAPACITY", "availableRAMBytes": available,
            "requiredRAMBytes": required_ram, "freeBytes": free, "requiredDiskBytes": required_disk}))
        return 2
    for path, digest in C["immutableInputs"].items():
        assert sha(path) == digest, path
    account = pwd.getpwuid(999)
    EV.mkdir()
    os.chown(EV, 999, account.pw_gid)
    for name in ("scratch", "cache", "config", "security", "tmp", "modules", "clang"):
        p = EV / name
        p.mkdir()
        os.chown(p, 999, account.pw_gid)
    package = Path(C["package"])
    lock = package / "Package.resolved"
    assert not lock.exists(), "Frozen host has no original lock; do not replace an existing one"
    seed = Path(C["seedLock"])
    lock.write_bytes(seed.read_bytes())
    os.chown(lock, 999, account.pw_gid)
    env = dict(C["environment"])
    env.update({"PATH": C["swiftBin"] + ":/usr/local/bin:/usr/bin:/bin",
        "TMPDIR": str(EV / "tmp"), "XDG_CACHE_HOME": str(EV / "cache"),
        "SWIFTPM_MODULECACHE_OVERRIDE": str(EV / "modules"),
        "CLANG_MODULE_CACHE_PATH": str(EV / "clang"), "GIT_TERMINAL_PROMPT": "0"})
    original = [str(Path(C["swiftBin"]) / "swift"), "package", "--package-path", str(package),
        "--scratch-path", str(EV / "scratch"), "--cache-path", str(EV / "cache"),
        "--config-path", str(EV / "config"), "--security-path", str(EV / "security"),
        "--skip-update", "--jobs", "2", "resolve"]
    command = ["systemd-run", "--quiet", "--no-block", "--unit=" + UNIT,
        "--property=User=999", "--property=Group=" + str(account.pw_gid),
        "--property=WorkingDirectory=" + str(package),
        "--property=MemoryMax=" + str(C["unitMemoryMaxBytes"]),
        "--property=MemorySwapMax=0", "--property=CPUQuota=200%",
        "--property=KillMode=control-group", "--property=TimeoutStopSec=20",
        "--property=RemainAfterExit=yes", "--property=RuntimeMaxSec=" + str(C["runtimeSeconds"]),
        "--property=StandardOutput=append:" + str(EV / "stdout.log"),
        "--property=StandardError=append:" + str(EV / "stderr.log")]
    command += ["--setenv=" + k + "=" + v for k, v in env.items()]
    command += original
    save("ENTRY.json", {"utc": utc(), "controllerPID": os.getpid(), "controllerIdentity": identity(os.getpid()),
        "unit": UNIT, "originalCommand": original, "environment": env, "admission": C,
        "availableRAMBytes": available, "diskFreeBytes": free, "seedLockSHA256": sha(seed),
        "appleCompile": False, "nativeTests": False})
    launch = subprocess.run(command, capture_output=True, text=True, timeout=12)
    save("DISPATCH.json", {"exit": launch.returncode, "stdout": launch.stdout, "stderr": launch.stderr})
    assert launch.returncode == 0, launch.stderr
    started = time.monotonic()
    known, samples = {}, []
    invocation = None
    reason = None
    observer_error = None
    terminal = None
    try:
        while True:
            current = status()
            this_invocation = current.get("InvocationID")
            if this_invocation:
                invocation = invocation or this_invocation
                assert this_invocation == invocation, "Owned unit identity changed"
            current_members = members(current)
            for row in current_members:
                known[(row["pid"], row["birth"])] = row
            owned = bytes_owned()
            samples.append({"utc": utc(), "state": current, "members": current_members, "ownedBytes": owned})
            if current.get("SubState") in ("exited", "dead", "failed") and not current_members and invocation:
                terminal = current
                break
            if time.monotonic() - started > C["runtimeSeconds"] + 25:
                reason = "OWNED_WHOLE_TIME_LIMIT"
                break
            if owned > C["ownNewBytes"]:
                reason = "OWNED_DISK_GROWTH_LIMIT"
                break
            if shutil.disk_usage(ROOT).free < C["osNewBytes"]:
                reason = "GLOBAL_OS_DISK_RESERVE"
                break
            time.sleep(1)
    except Exception as error:
        observer_error = repr(error)
        reason = "OWNED_OBSERVER_ERROR"
    # The one systemd invocation owns all its descendants, including Git helpers.
    current = status()
    assert invocation and current.get("InvocationID") == invocation
    before_stop = terminal or current
    stopped = subprocess.run(["systemctl", "stop", UNIT], capture_output=True, text=True, timeout=30)
    save("OWNED-STOP.json", {"utc": utc(), "exit": stopped.returncode, "stdout": stopped.stdout,
        "stderr": stopped.stderr, "reason": reason or "Deactivate completed owned unit"})
    observations = []
    closure_deadline = time.monotonic() + 5
    consecutive_absent = 0
    while time.monotonic() < closure_deadline and consecutive_absent < 2:
        current = status()
        active = members(current)
        originals = []
        for row in known.values():
            after = identity(row["pid"])
            if after and after["birth"] == row["birth"]:
                originals.append(after)
        observations.append({"utc": utc(), "state": current, "cgroupMembers": active,
            "originalIdentitiesStillPresent": originals})
        absent = not active and not originals and current.get("ActiveState") in ("inactive", "failed")
        consecutive_absent = consecutive_absent + 1 if absent else 0
        if consecutive_absent < 2:
            time.sleep(.3)
    closed = consecutive_absent >= 2
    # systemd reports status 0 while a process is still running. It is an exit
    # result only after the original invocation actually exited (CLD_EXITED).
    original_completed = terminal is not None and terminal.get("ExecMainCode") == "1" and \
        terminal.get("InvocationID") == invocation
    original_exit = terminal.get("ExecMainStatus") if original_completed else None
    resolved_output = original_completed and original_exit == "0" and reason is None
    unchanged = {p: sha(p) == digest for p, digest in C["immutableInputs"].items()}
    resolved = json.loads(lock.read_text())
    pins = {p["identity"]: p for p in resolved.get("pins", [])}
    pin_guards = {k: pins.get(k, {}).get("state", {}).get("revision") == v for k, v in C["consumerPins"].items()}
    result = {"utc": utc(), "status": ("ORIGINAL_SWIFTPM_RESOLVE_RETURNED"
        if original_completed else "ORIGINAL_SWIFTPM_RESOLVE_STOPPED"),
        "terminalUnit": before_stop, "originalCommandCompleted": original_completed,
        "originalExitStatus": original_exit,
        "controlStopReason": reason, "observerError": observer_error, "physicalClosure": closed,
        "knownOriginalIdentities": list(known.values()), "observations": observations,
        "immutableInputsUnchanged": unchanged, "inputSeedLockSHA256": sha(seed),
        "actualLockSHA256": sha(lock), "lockPinsAfter": pins, "lockIsActualResolvedOutput": resolved_output, "consumerPinsPreserved": pin_guards,
        "elapsedSeconds": time.monotonic() - started, "appleCompile": False, "nativeTests": False,
        "futureOwnRAMBytes": 0 if closed else C["ownRAMBytes"],
        "futureOwnNewBytes": 0 if closed else C["ownNewBytes"]}
    save("RESOURCE-OBSERVATIONS.json", samples)
    save("RESULT.json", result)
    print(json.dumps({k: v for k, v in result.items() if k not in
        ("knownOriginalIdentities", "observations", "lockPinsAfter", "immutableInputsUnchanged")}))
    assert closed and all(unchanged.values())
    return 0 if resolved_output and all(pin_guards.values()) else 1

if __name__ == "__main__":
    sys.exit(main())
