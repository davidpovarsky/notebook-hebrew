#!/usr/bin/env python3
"""One <=120s read-only Notebook readiness diagnostic via original Sentinel Aqua."""
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import threading
import time
import traceback

BASE_SHA = "f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890"
BASE = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/runners/mac_recovery_200_f2663e2a.py")
PREFIX = ["/bin/launchctl", "asuser", "501", "/usr/bin/sudo", "-n", "-u", "m1"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    assert hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
    spec = importlib.util.spec_from_file_location("frozen_recovery", BASE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    class Readiness(m.Recovery):
        def run(self, command, timeout=6, check=True, safety=True):
            # Each native call retains the already-qualified Sentinel asuser route.
            return super().run(PREFIX + command, timeout=timeout, check=check, safety=safety)

        def check(self):
            if time.monotonic() >= self.deadline:
                raise RuntimeError("READINESS_ACTIVE_80S_BOUND_WITH_40S_CLOSURE_RESERVE")
            if self.abort.is_set():
                raise RuntimeError(self.reason or "OWN_GUARD_STOP")

    r = Readiness(plan, 1, False)
    r.hard_deadline = r.start + 120
    r.deadline = r.start + 80
    # The application must be able to create its own diagnostic command log.
    for directory in [r.root, r.attempt]:
        os.chown(directory, 501, 20)
    result = dict(startedAt=m.now(), sourceSHA=m.SOURCE, status="RUNNING",
                  controllerPID=os.getpid(), controllerPGID=os.getpgrp(),
                  runnerSHA256=m.file_hash(__file__), frozenBaseSHA256=BASE_SHA,
                  route="Original Sentinel -> launchctl asuser501 -> sudo m1",
                  wallSeconds=120, activeSeconds=80, closureReserveSeconds=40,
                  oneOpenDispatched=False, edits=0, saves=0, recoveryCycles=0)
    monitor = None
    m.atomic_json(r.attempt / "RUN.json", result)
    try:
        assert os.getuid() == 0, "Execute in the original Sentinel controller context"
        assert plan["runnerSHA256"] == m.file_hash(__file__)
        assert plan["frozenBaseSHA256"] == BASE_SHA
        assert plan["sourceSHA"] == m.SOURCE and plan["seed"] == m.SEED
        assert plan["wallSeconds"] == 120 and plan["activeWorkSeconds"] == 80
        assert plan["ownRSSLimitBytes"] == m.GIB and plan["newDiskForecastBytes"] == 128*m.MIB
        assert plan["rootGUIAdmitted"] is True
        admitted = dt.datetime.fromisoformat(plan["rootAdmissionAtUTC"])
        assert 0 <= (dt.datetime.now(dt.timezone.utc)-admitted).total_seconds() <= 300
        assert r.app_identity() == plan["appMembers"]
        r.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(r.app)], timeout=6)
        manifest = json.loads(Path(plan["sourceManifestPath"]).read_text())
        assert manifest["sourceSHA"] == m.SOURCE and len(manifest["files"]) == 710
        for row in manifest["files"]:
            p = Path(plan["sourceRoot"])/row["path"]
            assert m.file_hash(p) == row["sha256"] and (p.stat().st_mode & 511) == int(row["mode"][-3:],8)
        result["libraryHashesBefore"] = {p.name:m.file_hash(p) for p in r.library.iterdir() if p.is_file()}
        assert result["libraryHashesBefore"] == plan["initialLibraryHashes"]
        prefs = plistlib.loads(r.run(["/usr/bin/defaults", "export", m.BUNDLE, "-"])["out"].encode())
        cfg = json.loads(prefs["AppleNotesSync.configuration.v1"])
        assert cfg["automatically"] is False and prefs["AppleNotesSync.direction.v2"] == "importOnly" and prefs["AppleNotesSync.batchSize.v2"] == 1
        fresh = r.sample()
        pct = int(re.search(r"free percentage: (\d+)%", fresh["memory"]).group(1))
        assert fresh["pressure"] == "1" and fresh.get("ownRSSBytes") is not None
        assert pct/100*16*m.GIB >= m.GIB+plan["peerRAMGrowthBytes"]+2*m.GIB
        assert fresh["freeDiskBytes"] >= 128*m.MIB+plan["peerDiskGrowthBytes"]+4*m.GIB
        m.atomic_json(r.attempt/"ADMISSION.json", dict(at=m.now(), plan=plan, fresh=fresh, memoryCapacityIsRounded=True))
        trusted = r.jxa('ObjC.import("ApplicationServices");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted())});')
        result["actualAXTrustBeforeAppLaunch"] = trusted
        assert trusted["axTrusted"] is True, "Existing route must already be authorized; do not request access"
        r.commands.touch(exist_ok=False)
        monitor = threading.Thread(target=r.monitor, daemon=True)
        monitor.start()
        r.launch()
        result["appPID"] = r.pid
        expected = (r.library/"recovery-he.md").read_text()
        r.dispatch("open", path="recovery-he.md")
        r.command("open recovery-he.md")
        result["oneOpenDispatched"] = True
        time.sleep(.5)
        r.command("windows\nseen")
        time.sleep(.5)
        state = r.state()
        result["stateBeforeBodyRead"] = state
        candidates = [w for w in state["windows"] if w.get("kCGWindowIsOnscreen") and w["kCGWindowBounds"]["Width"] > 100 and w["kCGWindowBounds"]["Height"] > 100]
        assert len(candidates) == 1, "Expected one unambiguous owned document window"
        screenshot = r.attempt/"OWNED-WINDOW-BEFORE-AX.png"
        cap = r.run(["/usr/sbin/screencapture", "-x", "-o", "-l", str(candidates[0]["kCGWindowNumber"]), str(screenshot)], timeout=6, check=False)
        result["screenshotBeforeBodyRead"] = dict(at=m.now(), window=candidates[0], **cap)
        if cap["rc"] == 0 and screenshot.is_file():
            result["screenshotBeforeBodyRead"].update(path=str(screenshot), bytes=screenshot.stat().st_size, sha256=m.file_hash(screenshot))
        m.atomic_json(r.attempt/"BEFORE-AX.json", result)
        try:
            ax = r.ax_text(timeout=6)
            result["originalSystemEventsAX"] = dict(**ax, exactBody=ax["rc"] == 0 and ax["out"].rstrip("\n") == expected.rstrip("\n"))
        except m.ClosedChildTimeout as exc:
            result["originalSystemEventsAX"] = dict(timedOut=True, childPID=exc.pid, childReturncode=exc.returncode, childClosed=True, exactBody=False)
        m.atomic_json(r.attempt/"ORIGINAL-AX.json", result["originalSystemEventsAX"])
        if result["originalSystemEventsAX"].get("exactBody"):
            result["status"] = "ORIGINAL_AX_BODY_VERIFIED_READONLY"
        elif plan.get("allowTargetedPublicAXRead"):
            helper = Path(plan["targetedAXHelperPath"])
            assert m.file_hash(helper) == plan["targetedAXHelperSHA256"]
            r.state()  # Requalify exact PID/bundle/executable before target-only AX.
            direct = r.run(["/usr/bin/osascript", "-l", "JavaScript", str(helper), str(r.pid), m.BUNDLE, r.exe, expected], timeout=6, check=False)
            result["targetedPublicAX"] = direct
            if direct["rc"] == 0:
                result["targetedPublicAX"]["observed"] = json.loads(direct["out"])
            result["status"] = "TARGETED_AX_BODY_VERIFIED_ORIGINAL_UNAVAILABLE" if result["targetedPublicAX"].get("observed",{}).get("matched") else "READINESS_BOUNDARY_UNRESOLVED"
        else:
            result["status"] = "READINESS_BOUNDARY_UNRESOLVED"
    except Exception as exc:
        result.update(status="READINESS_DIAGNOSTIC_FAILED_PRESERVED", error=str(exc), traceback=traceback.format_exc())
    finally:
        closure = r.final_scope_closure()
        r.done.set()
        if monitor:
            monitor.join(timeout=min(10,max(.1,r.hard_deadline-time.monotonic())))
        result.update(endedAt=m.now(), elapsedSeconds=time.monotonic()-r.start,
                      observedAppPIDs=sorted(r.observed_pids), physicalScopeClosure=closure,
                      peakObservedCombinedRSSBytes=r.peak_rss, resourceGuardReason=r.reason,
                      libraryHashesAfter={p.name:m.file_hash(p) for p in r.library.iterdir() if p.is_file()},
                      fullAppMembersExactAfter=r.app_identity() == plan["appMembers"],
                      commandLog=r.command_log.read_text() if r.command_log.exists() else None,
                      noRecoveryOrSoakCredit=True)
        result["libraryUnchanged"] = result["libraryHashesAfter"] == plan["initialLibraryHashes"]
        result["sourceFilesExactAfter"] = all(m.file_hash(Path(plan["sourceRoot"])/row["path"]) == row["sha256"] for row in json.loads(Path(plan["sourceManifestPath"]).read_text())["files"])
        if not result["libraryUnchanged"] or not result["fullAppMembersExactAfter"] or not result["sourceFilesExactAfter"]:
            result["status"] = "FAILED_IMMUTABILITY_ASSERTION"
        if not closure["physicallyClosed"]:
            result["status"] = "OWN_PROCESS_CLOSURE_INCOMPLETE"
        m.atomic_json(r.root/"OWNERSHIP.json", dict(at=m.now(), state="PHYSICALLY_CLOSED" if closure["physicallyClosed"] else "NEEDS_EXPLICIT_ROOT_PHYSICAL_CLOSURE", closure=closure, budgetsReleased=closure["physicallyClosed"]))
        m.atomic_json(r.attempt/"RESULT.json", result)
        if closure["physicallyClosed"]:
            r.lease.close()
        print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"].endswith("READONLY") or result["status"] == "TARGETED_AX_BODY_VERIFIED_ORIGINAL_UNAVAILABLE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
