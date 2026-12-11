"""Finite observations and explicit root admission for the recovered iOS QA lane."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import os
import re
import signal
import subprocess
import time

SOURCE = "edb2179257b477514e4be40f0aa945084aa71105"
OWNER = "/root/asana_quality_storage"
GIB = 1024 ** 3

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bounded_timeout(deadline, cap, reserve=0):
    remaining = deadline - time.monotonic() - reserve
    if remaining <= 0:
        raise TimeoutError("No positive remaining operation budget")
    return min(cap, remaining)

def terminate_owned(proc, pgid, deadline):
    """Signal only this live Popen process group; waits share the hard deadline."""
    assert pgid == proc.pid and pgid > 1
    actions = []
    for sig, cap in [(signal.SIGTERM, 15), (signal.SIGKILL, 5)]:
        if proc.poll() is not None:
            break
        try:
            os.killpg(pgid, sig)
            actions.append({"signal": sig.name, "dispatched": True})
        except ProcessLookupError:
            actions.append({"signal": sig.name, "groupAbsentAtDispatch": True})
        try:
            proc.wait(timeout=bounded_timeout(deadline, cap))
        except (subprocess.TimeoutExpired, TimeoutError):
            actions.append({"waitCompleted": False, "remainingSeconds": max(0, deadline-time.monotonic())})
    return {"at": now(), "exitCode": proc.poll(), "terminalObserved": proc.poll() is not None, "actions": actions}

def observe_group(pgid, attempts=2, timeout=3, deadline=None):
    """Only the owned process group. A missing observation is never zero RSS."""
    assert isinstance(pgid, int) and pgid > 1
    errors = []
    deadline = time.monotonic() + attempts * timeout if deadline is None else deadline
    for attempt in range(attempts):
        if time.monotonic() >= deadline:
            errors.append("OBSERVATION_DEADLINE_EXHAUSTED")
            break
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return {"at": now(), "available": True, "rows": [], "rssBytes": 0,
                    "pgid": pgid, "absenceEvidence": "killpg(signal=0): ESRCH", "attempts": attempt + 1}
        except PermissionError as exc:
            errors.append(type(exc).__name__)
        else:
            try:
                q = subprocess.run(
                    ["/bin/ps", "-g", str(pgid), "-o", "pid=,ppid=,pgid=,rss=,etime=,comm="],
                    capture_output=True, text=True, timeout=bounded_timeout(deadline, timeout),
                )
                rows = []
                for line in q.stdout.splitlines():
                    a = line.split(None, 5)
                    if len(a) == 6 and int(a[2]) == pgid:
                        rows.append({"pid": int(a[0]), "ppid": int(a[1]), "pgid": int(a[2]),
                                     "rssBytes": int(a[3]) * 1024, "elapsed": a[4], "executable": a[5]})
                if q.returncode == 0 and rows:
                    return {"at": now(), "available": True, "rows": rows,
                            "rssBytes": sum(x["rssBytes"] for x in rows), "pgid": pgid,
                            "attempts": attempt + 1}
                # A command can end between the signal-zero probe and ps.
                try:
                    os.killpg(pgid, 0)
                except ProcessLookupError:
                    return {"at": now(), "available": True, "rows": [], "rssBytes": 0,
                            "pgid": pgid, "absenceEvidence": "post-ps killpg(signal=0): ESRCH",
                            "attempts": attempt + 1}
                errors.append("ps exit %s without an observed owned row" % q.returncode)
            except (subprocess.TimeoutExpired, OSError, ValueError, PermissionError, TimeoutError) as exc:
                errors.append(type(exc).__name__ + ": " + str(exc)[:300])
    return {"at": now(), "available": False, "rows": None, "rssBytes": None,
            "pgid": pgid, "attempts": attempts, "errors": errors}

def observe_groups(groups, deadline=None):
    deadline = time.monotonic() + 6 if deadline is None else deadline
    observations = [observe_group(x, deadline=deadline) for x in sorted(set(groups))]
    available = all(x["available"] for x in observations)
    rows = [row for item in observations if item["available"] for row in item["rows"]]
    return {"at": now(), "available": available, "rows": rows if available else None,
            "rssBytes": sum(row["rssBytes"] for row in rows) if available else None,
            "observations": observations}

def memory_observation(deadline=None):
    deadline = time.monotonic() + 6 if deadline is None else deadline
    results = {}
    for name, command in [
        ("memory", ["/usr/bin/memory_pressure", "-Q"]),
        ("sysctl", ["/usr/sbin/sysctl", "vm.swapusage", "kern.memorystatus_vm_pressure_level"]),
    ]:
        try:
            p = subprocess.run(command, capture_output=True, text=True, timeout=bounded_timeout(deadline, 3))
            results[name] = p.stdout if p.returncode == 0 else None
            if p.returncode:
                results[name + "Error"] = {"exit": p.returncode, "stderr": p.stderr[:300]}
        except (subprocess.TimeoutExpired, OSError, TimeoutError) as exc:
            results[name] = None
            results[name + "Error"] = type(exc).__name__
    text = results.get("memory") or ""
    percent = re.search(r"free percentage: (\d+)%", text)
    sysctl = results.get("sysctl") or ""
    pressure = re.search(r"kern.memorystatus_vm_pressure_level:\s*(\d+)", sysctl)
    swap = re.search(r"used = ([\d.]+)M", sysctl)
    results.update(at=now(), available=bool(percent and pressure and swap),
                   freePercent=int(percent.group(1)) if percent else None,
                   pressure=int(pressure.group(1)) if pressure else None,
                   swapUsedMiB=float(swap.group(1)) if swap else None,
                   memoryCapacityIsRoundedEstimate=True)
    return results

def require_admission(plan_path, admission, phase):
    plan_path = Path(plan_path)
    plan = json.loads(plan_path.read_text())
    assert plan["sourceSHA"] == admission["sourceSHA"] == SOURCE
    assert plan["owner"] == admission["owner"] == OWNER
    assert plan["phase"] == phase and admission["phase"] == phase
    assert admission["planSHA256"] == sha(plan_path)
    assert admission["rootAllocationConfirmed"] is True and admission["rootAdmissionReference"]
    if phase == "ui":
        assert admission["rootNativeGranted"] is True
    start = dt.datetime.fromisoformat(admission["at"])
    end = dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])
    current = dt.datetime.now(dt.timezone.utc)
    assert start.tzinfo and end.tzinfo
    assert 0 <= (current - start).total_seconds() <= 300
    assert plan["closureReserveSeconds"] < (end - current).total_seconds() <= plan["wallSeconds"]
    assert 0 < (end - start).total_seconds() <= plan["wallSeconds"]
    for key in ["peerAdditionalBudgetBytes", "peerAdditionalRAMBytes"]:
        assert isinstance(admission[key], int) and admission[key] >= 0
    assert plan["controllerSHA256"] == sha(Path(__file__).parent / plan["controllerFile"])
    assert plan["observerSHA256"] == sha(__file__)
    return time.monotonic() + (end - current).total_seconds()

def require_resource_fit(plan, admission, fresh, available_disk):
    assert fresh["available"], "Fresh memory observation unavailable"
    assert fresh["pressure"] != 4, "Current critical memory pressure"
    # Historical used swap is observed; this iOS recipe has no zero-swap gate.
    required_ram = plan["ownRAMForecastBytes"] + admission["peerAdditionalRAMBytes"] + GIB
    assert fresh["freePercent"] / 100 * 16 * GIB >= required_ram, "Current rounded RAM estimate does not fit"
    required_disk = plan["newDiskEstimateBytes"] + plan["operatingMarginBytes"] + admission["peerAdditionalBudgetBytes"]
    assert available_disk > required_disk, "Current disk does not fit phase plus peers and margin"
    return {"requiredDiskBytes": required_disk, "requiredRAMBytes": required_ram,
            "availableRAMRoundedBytes": fresh["freePercent"] / 100 * 16 * GIB}
