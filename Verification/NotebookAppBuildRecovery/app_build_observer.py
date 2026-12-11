"""Original app build process custody using the qualified public collector.

The app's source, command, RSS/disk limits and 810/900-second budgets are
unchanged. This adapter has no simulator or launcher-UUID ownership.
"""
import datetime
import hashlib
import json
import os
import signal
import subprocess
import time
from pathlib import Path

import owned_rss_observer as public_observer
from warm_snapshot_worker import WarmSnapshotWorker

_public_worker = None
_public_birth_floor = None
_public_worker_records = {}


def configure(context):
    required = {"ev", "root", "source", "env", "started", "overall", "forecast",
                "result", "known", "phase_members", "initial_free"}
    if set(context) != required:
        raise ValueError("original app observer context is incomplete")
    globals().update(context)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name, data):
    (ev / name).write_text(json.dumps(data, indent=2) + "\n")

def read(cmd, timeout=20):
    remaining = overall - 15 - (time.monotonic() - started)
    assert remaining > 0, "Finite operation metadata deadline reached"
    return subprocess.check_output(cmd, env=env, text=True, timeout=min(timeout, remaining))

def available_disk():
    st = os.statvfs(root)
    return st.f_bavail * st.f_frsize


def close_public_worker():
    global _public_worker
    if _public_worker is None:
        return
    worker = _public_worker
    pid = worker.process.pid if worker.process is not None else None
    worker.close()
    if pid is not None:
        _public_worker_records.setdefault(pid, {"pid": pid})["reaped"] = True
    public_observer._WARM_SNAPSHOT_WORKER = None
    _public_worker = None


def _public_request(request, deadline):
    global _public_worker
    if deadline - time.monotonic() < 3:
        raise public_observer.SnapshotChildTimeout(
            "original metadata budget cannot contain a complete three-second request")
    if _public_worker is None:
        _public_worker = WarmSnapshotWorker()
        public_observer._WARM_SNAPSHOT_WORKER = _public_worker
    try:
        value = public_observer.public_snapshot_request(request)
    finally:
        if _public_worker.process is not None:
            pid = _public_worker.process.pid
            _public_worker_records.setdefault(pid, {"pid": pid, "reaped": False})
    if time.monotonic() > deadline:
        raise public_observer.SnapshotChildTimeout("original metadata deadline reached")
    return value


def _public_owned_rows(child, timeout):
    global _public_birth_floor
    deadline = min(time.monotonic() + timeout, started + overall - 1)
    if _public_birth_floor is None:
        value = _public_request({"mode": "births", "pids": [os.getpid()]}, deadline)
        _public_birth_floor = value["births"][os.getpid()]
    # Only the original collector's qualified transient state is retryable.
    # Every attempt is a complete fresh graph; no previous RSS is substituted.
    for attempt in range(3):
        # A naturally exited direct child can be reaped between census attempts.
        # Refresh exact Popen custody instead of carrying a stale protected PID.
        live_direct = child.poll() is None
        phases = [{"pid": child.pid, "pgid": child.pid}] if live_direct else []
        remembered = {str(pid): row["birthIdentity"] for pid, row in phase_members.items()}
        request = {
            "mode": "application", "ownerPID": os.getpid(),
            "minimumBirth": _public_birth_floor,
            "rememberedPIDs": sorted(phase_members),
            "rememberedBirths": remembered, "phases": phases,
        }
        try:
            value = _public_request(request, deadline)
            break
        except public_observer.MetadataTransition as error:
            remaining = deadline - time.monotonic()
            result.setdefault("snapshotTransitions", []).append({
                "at": utc(), "attempt": attempt + 1, "error": str(error),
                "remainingOriginalMetadataSeconds": remaining,
            })
            # Let an actual parent reap a transient census entry before the next
            # complete fresh sample. Keep three attempts and the original 10/5s
            # metadata deadline; reserve the next full three-second request.
            if attempt == 2 or remaining < 4:
                raise
            time.sleep(1)
    rows = value["rows"]
    matching = {
        pid for pid, before in phase_members.items()
        if pid in rows and rows[pid].get("birthIdentity") == before["birthIdentity"]
    }
    seeds = matching | ({child.pid} if live_direct and child.pid in rows else set())
    owned = public_observer.descendants(rows, seeds)
    if live_direct:
        owned |= {pid for pid, row in rows.items() if row["pgid"] == child.pid}
    owned = public_observer.descendants(rows, owned)
    selected = {}
    for pid in sorted(owned):
        row = rows[pid]
        if (not row.get("birthIdentity") or row.get("rssBytes") is None
                or row.get("physicalFootprintBytes") is None):
            raise public_observer.ObservationError("owned process lacks qualified birth/RSS")
        identity = {
            "pid": pid, "ppid": row["ppid"], "pgid": row["pgid"],
            "startIdentity": row["birthIdentity"],
            "birthIdentity": row["birthIdentity"], "commandName": row["comm"],
        }
        known[pid] = identity
        phase_members[pid] = identity
        selected[pid] = row
    result["lastPublicSnapshot"] = {
        "at": utc(), "globalProcessCount": value["globalProcessCount"],
        "ownedCount": len(selected), "freshCompleteGraph": True,
        "deviceLauncherInspection": False,
        "snapshotTransport": value.get("snapshotTransport"),
        "reusedRememberedPIDs": value.get("reusedRememberedPIDs", []),
    }
    return rows, selected


def snapshot(child):
    _, rows = _public_owned_rows(child, 10)
    result["lastOwnedPhysicalFootprintBytes"] = sum(
        row["physicalFootprintBytes"] for row in rows.values())
    return sum(row["rssBytes"] for row in rows.values())


def stop_owned(child):
    """Keep direct Popen custody even when discovery of other groups fails."""
    outcome = {
        "startedAt": utc(), "signals": [], "metadataErrors": [],
        "childReaped": False, "lastKnownScopeVerified": False,
        "remainingKnownPIDs": None, "completed": False,
    }
    # Preserve the original 8/5-second stage maxima and the total whole bound.
    cleanup_deadline = min(time.monotonic() + 13, started + overall - 1)
    for sig, stage_seconds in [(signal.SIGTERM, 8), (signal.SIGKILL, 5)]:
        stage_deadline = min(cleanup_deadline, time.monotonic() + stage_seconds)
        if time.monotonic() >= stage_deadline:
            break
        direct_group = None
        if child.poll() is None:
            # This exact unreaped child cannot have been replaced by a reused PID.
            try:
                direct_group = os.getpgid(child.pid)
                if direct_group == child.pid and direct_group != os.getpgrp():
                    os.killpg(direct_group, sig)
                    outcome["signals"].append({
                        "at": utc(), "group": direct_group, "signal": int(sig),
                        "authority": "exact unreaped Popen child and its original session",
                    })
                else:
                    child.send_signal(sig)
                    outcome["signals"].append({
                        "at": utc(), "pid": child.pid, "signal": int(sig),
                        "authority": "exact unreaped Popen child only",
                    })
            except ProcessLookupError:
                pass
        try:
            remaining = min(5, stage_deadline - time.monotonic())
            if remaining < 3:
                raise public_observer.SnapshotChildTimeout("cleanup identity budget exhausted")
            graph, current = _public_owned_rows(child, remaining)
            groups = sorted({row["pgid"] for row in current.values()})
            for group in groups:
                if group == direct_group or group <= 1 or group == os.getpgrp():
                    continue
                # Every live member must have current own birth/ancestry proof.
                members = {pid for pid, row in graph.items() if row["pgid"] == group}
                if not members or not members.issubset(current):
                    raise public_observer.ObservationError(
                        "current process group includes an unowned member")
                # Obtain a fresh complete identity snapshot immediately before action.
                remaining = min(5, stage_deadline - time.monotonic())
                if remaining < 3:
                    raise public_observer.SnapshotChildTimeout("cleanup identity budget exhausted")
                fresh_graph, fresh_owned = _public_owned_rows(child, remaining)
                fresh_members = {
                    pid for pid, row in fresh_graph.items() if row["pgid"] == group}
                if not fresh_members:
                    continue
                if not fresh_members.issubset(fresh_owned):
                    raise public_observer.ObservationError("process group ownership changed")
                if any(
                    pid not in current
                    or fresh_owned[pid]["birthIdentity"] != current[pid]["birthIdentity"]
                    for pid in fresh_members
                ):
                    raise public_observer.MetadataTransition("process group birth changed")
                try:
                    os.killpg(group, sig)
                    outcome["signals"].append({
                        "at": utc(), "group": group, "signal": int(sig),
                        "authority": "fresh complete public graph and original own birth",
                        "members": sorted(fresh_members),
                    })
                except ProcessLookupError:
                    pass
            outcome["lastKnownScopeVerified"] = True
        except BaseException as error:
            outcome["lastKnownScopeVerified"] = False
            outcome["metadataErrors"].append(type(error).__name__ + ": " + str(error))
        finally:
            # A cleanup wait does not leave the serial worker waiting past its
            # original idle bound. Its exact Popen child is reaped by close().
            try:
                close_public_worker()
            except BaseException as error:
                outcome["metadataErrors"].append("worker closure: " + repr(error))
                outcome["lastKnownScopeVerified"] = False
        remaining = max(0, stage_deadline - time.monotonic())
        if child.poll() is None and remaining:
            try:
                child.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                pass
        outcome["childReaped"] = child.poll() is not None
        if outcome["childReaped"] and outcome["lastKnownScopeVerified"]:
            try:
                remaining = min(5, cleanup_deadline - time.monotonic())
                if remaining < 3:
                    raise public_observer.SnapshotChildTimeout("final cleanup identity budget exhausted")
                _, current = _public_owned_rows(child, remaining)
                outcome["remainingKnownPIDs"] = sorted(current)
                if not current:
                    outcome["completed"] = True
                    break
            except BaseException as error:
                outcome["metadataErrors"].append("final identity: " + repr(error))
                outcome["lastKnownScopeVerified"] = False
            finally:
                try:
                    close_public_worker()
                except BaseException as error:
                    outcome["metadataErrors"].append("final worker closure: " + repr(error))
                    outcome["lastKnownScopeVerified"] = False
    outcome["endedAt"] = utc()
    return outcome


def run(command, name, seconds):
    phase_members.clear()
    result["currentStep"] = name
    phase_start = time.monotonic()
    log = ev / (name + ".log")
    child = None
    peak = 0
    peak_footprint = 0
    reason = None
    primary_error = None
    cleanup = None
    with log.open("wb") as output:
        try:
            child = subprocess.Popen(
                command, cwd=source, env=env, stdout=output,
                stderr=subprocess.STDOUT, start_new_session=True)
            save("PROCESS-" + name + ".json", {
                "at": utc(), "pid": child.pid, "pgid": child.pid,
                "command": command, "limitSeconds": seconds,
            })
            while child.poll() is None:
                peak = max(peak, snapshot(child))
                peak_footprint = max(peak_footprint, result.get(
                    "lastOwnedPhysicalFootprintBytes", 0))
                if peak > forecast["ownRAMNeedGiB"] * 1024 ** 3:
                    reason = "OWN_RSS_BUDGET_EXCEEDED"
                elif initial_free - available_disk() > (forecast["ownNeedGiB"] + forecast["foreignMarginGiB"]) * 1024 ** 3:
                    reason = "AGGREGATE_DECLARED_NEW_DISK_BUDGET_EXCEEDED"
                elif available_disk() < forecast["osMarginGiB"] * 1024 ** 3:
                    reason = "OS_DISK_MARGIN_REACHED"
                elif time.monotonic() - phase_start > seconds:
                    reason = "ORIGINAL_PHASE_TIMEOUT"
                elif time.monotonic() - started > overall - 15:
                    reason = "FINITE_OPERATION_TIMEOUT"
                if reason:
                    break
                time.sleep(1)
        except BaseException as error:
            primary_error = type(error).__name__ + ": " + str(error)
            reason = "OBSERVER_MONITOR_FAILURE: " + primary_error
        finally:
            if child is not None and (reason is not None or child.poll() is None):
                try:
                    cleanup = stop_owned(child)
                except BaseException as error:
                    cleanup = {
                        "completed": False, "childReaped": child.poll() is not None,
                        "error": type(error).__name__ + ": " + str(error),
                    }
                if not cleanup.get("completed"):
                    reason = reason or "OWNED_CLEANUP_INCOMPLETE"
            try:
                close_public_worker()
            except BaseException as error:
                reason = reason or "OWNED_SNAPSHOT_WORKER_CLEANUP_FAILED"
                cleanup = dict(cleanup or {}, workerClosureError=repr(error), completed=False)
    # No unconditional wait follows failed cleanup. A completed Popen.poll()
    # has already reaped the exact direct child.
    exit_code = child.poll() if child is not None else None
    entry = {
        "command": command, "log": log.name, "exitCode": exit_code,
        "seconds": time.monotonic() - phase_start, "sha256": digest(log),
        "peakOwnedRSSBytes": peak,
        "peakOwnedPhysicalFootprintBytes": peak_footprint,
        "reason": reason, "primaryError": primary_error, "cleanup": cleanup,
        "childReaped": child is not None and exit_code is not None,
        "snapshotWorkers": list(_public_worker_records.values()),
        "globalPhysicalClosure": "INDEPENDENT_VERIFICATION_REQUIRED",
    }
    result["commands"].append(entry)
    save("OWNED-PHASE-EXIT-" + name + ".json", {
        **entry, "pid": child.pid if child is not None else None,
    })
    if reason:
        raise RuntimeError(reason)
    assert child is not None and child.returncode == 0, (
        "Original command failed", name, exit_code)
    return log.read_text(errors="replace")
