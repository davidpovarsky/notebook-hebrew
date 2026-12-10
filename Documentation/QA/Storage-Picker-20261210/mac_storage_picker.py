#!/usr/bin/env python3
"""Prepared-only native File > Open / Cancel cohort. No edit, sync or provider setup.

Execute only after a fresh root admission via ORIGINAL Sentinel sudo:true Python.
Native actions reuse the existing Aqua identity/closure machinery. New picker AX
selectors are fail-closed runtime gates, not previously accepted native evidence.
"""
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import socket
import sys
import threading
import time
import traceback

BASE_SHA = "f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890"
SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
HOST = "b9c3396a-d75c-4700-870e-9cb7387c97ae"
PREFIX = ["/bin/launchctl", "asuser", "501", "/usr/bin/sudo", "-n", "-u", "m1"]
NAMESPACE = Path("/Users/m1/builds/notebook-storage-picker-d2f85ca0-01")
NAMES = ["en.md", "he.md", "mixed.adoc"]
FIXTURES = {
    "en.md": (92, "ffb7cc42967d0627b783946eb9557e8f4dee86619c6eef837492cf85564c27e5"),
    "he.md": (133, "9e7f46fbbad500fd8a49cc87bbffc6c36372a15d57eb1a1440d8b29c855f8dc0"),
    "mixed.adoc": (84, "ed55525f6f2906611a03dee2e9498be96b489139ca03a9fb0956c45221c6e22f"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_plan(plan, now):
    """Pure guard: a prepared plan cannot create files or launch an app."""
    assert plan["schema"] == "NotebookNativeStoragePickerPlan.v1"
    assert plan["sourceSHA"] == SOURCE and plan["frozenBaseSHA256"] == BASE_SHA
    assert plan["rootGUIAdmitted"] is True and plan["rootAdmissionReference"]
    admitted = dt.datetime.fromisoformat(plan["rootAdmissionAtUTC"])
    end = dt.datetime.fromisoformat(plan["absoluteDeadlineUTC"])
    assert admitted.tzinfo and end.tzinfo
    assert 0 <= (now - admitted).total_seconds() <= 300
    assert 60 < (end - now).total_seconds() <= 300
    assert 0 < (end - admitted).total_seconds() <= 300
    assert plan["wallSeconds"] == 300 and plan["closureReserveSeconds"] == 60
    assert plan["ownRSSLimitBytes"] == 1024**3 and plan["newDiskForecastBytes"] == 128*1024**2
    assert isinstance(plan["peerRAMGrowthBytes"], int) and plan["peerRAMGrowthBytes"] >= 0
    assert isinstance(plan["peerDiskGrowthBytes"], int) and plan["peerDiskGrowthBytes"] >= 0
    expected = {
        "evidenceRoot": NAMESPACE / "runtime",
        "libraryPath": NAMESPACE / "runtime/library",
        "selectionPath": NAMESPACE / "runtime/selection-d2f85ca0-01",
        "frozenHelperPath": NAMESPACE / "source/mac_recovery_200_f2663e2a.py",
        "pickerAXHelperPath": NAMESPACE / "source/native_picker_ax.js",
        "goldenRoot": Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/fixture-custody-mac2-01/fresh-extraction/local-fixtures-01"),
        "appPath": Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-01/fresh-restore-verification/Notebook.app"),
        "sourceRoot": Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/source"),
        "sourceManifestPath": Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/inputs/SOURCE-f0b1de97.json"),
    }
    for key, value in expected.items():
        assert Path(plan[key]) == value and ".." not in Path(plan[key]).parts
    assert plan["selectionNames"] == NAMES
    assert plan["executionRoute"] == "ORIGINAL_SENTINEL_SUDO_ROOT_TO_EXISTING_AQUA501"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    validate_plan(plan, dt.datetime.now(dt.timezone.utc))
    assert sys.platform == "darwin" and os.getuid() == 0 and socket.gethostname() == HOST
    assert digest(Path(__file__).read_bytes()) == plan["runnerSHA256"]
    base = Path(plan["frozenHelperPath"])
    helper = Path(plan["pickerAXHelperPath"])
    assert digest(base.read_bytes()) == BASE_SHA
    assert digest(helper.read_bytes()) == plan["pickerAXHelperSHA256"]
    assert not Path(plan["evidenceRoot"]).exists(), "Never reuse or reset a prior runtime namespace"
    for p in [NAMESPACE, base.parent, helper, base]:
        assert not p.is_symlink()
    spec = importlib.util.spec_from_file_location("frozen_native_recovery", base)
    m = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(m)

    class Picker(m.Recovery):
        def run(self, command, timeout=6, check=True, safety=True):
            return super().run(PREFIX + command, timeout=timeout, check=check, safety=safety)

        def check(self):
            if time.monotonic() >= self.deadline:
                raise RuntimeError("PICKER_ACTIVE_BOUND_WITH_60S_CLOSURE_RESERVE")
            if self.abort.is_set():
                raise RuntimeError(self.reason or "OWN_GUARD_STOP")

        def ui(self, mode, safety=True, **extra):
            scope = dict(pid=self.pid, bundle=m.BUNDLE, executable=self.exe,
                         libraryPath=str(self.library), selectionPath=plan["selectionPath"], names=NAMES)
            scope.update(extra)
            return json.loads(self.run(["/usr/bin/osascript", "-l", "JavaScript", str(helper),
                                        json.dumps(scope, ensure_ascii=False), mode], safety=safety)["out"])

        def action(self, mode, **extra):
            # Exactly one dispatch per selected action; a failed return is not replayed.
            self.dispatch("picker:" + mode, arguments=extra)
            result = self.ui(mode, **extra)
            self.event("picker:" + mode, "VERIFIED", native=result)
            return result

        def keys(self, label, body):
            assert self.state()["frontmostPID"] == self.pid
            code = self.ax_script('if frontmost of application process ix is not true then error "Wrong frontmost process"\n' + body)
            self.dispatch("picker:" + label)
            result = self.run(["/usr/bin/osascript", "-e", code])
            self.event("picker:" + label, "VERIFIED", native=result)

        def launch(self):
            # Same exact executable+library discovery as the frozen helper; correct
            # owner and explicit per-process English locale for new selector names.
            assert self.apps() == [], "No duplicate scoped launch"
            self.launch_issued = True
            m.atomic_json(self.root / "OWNERSHIP.json", dict(at=m.now(), state="ACTIVE",
                          owner="/root/shortcuts_live", controllerPID=os.getpid(),
                          attempt=str(self.attempt), executable=self.exe,
                          library=str(self.library), budgetsReleased=False))
            argv = ["/usr/bin/open", "-n", str(self.app), "--args", "-NotebookLibrary", str(self.library),
                    "-NotebookDemo", "NO", "-NotebookDemoExport", "NO", "-AppleLanguages", "(en)",
                    "-AppleLocale", "en_US", "-debugCommandFile", str(self.commands)]
            self.run(argv, timeout=10)
            until = min(self.deadline, time.monotonic()+20)
            while time.monotonic() < until:
                found = self.apps()
                assert len(found) <= 1, "Duplicate owned app"
                if found:
                    self.pid = found[0]["pid"]
                    self.observed_pids.add(self.pid)
                    self.state()
                    self.app_action("activate")
                    return
                time.sleep(.2)
            raise RuntimeError("APP_LAUNCH_NOT_OBSERVED")

    r = Picker(plan, 1, False)
    remaining = (dt.datetime.fromisoformat(plan["absoluteDeadlineUTC"]) - dt.datetime.now(dt.timezone.utc)).total_seconds()
    r.hard_deadline = r.start + remaining
    r.deadline = r.hard_deadline - 60
    for directory in [r.root, r.attempt]:
        os.chown(directory, 501, 20)
    result = dict(startedAt=m.now(), sourceSHA=SOURCE, status="RUNNING",
                  controllerPID=os.getpid(), controllerPGID=os.getpgrp(),
                  runnerSHA256=digest(Path(__file__).read_bytes()), frozenBaseSHA256=BASE_SHA,
                  route=plan["executionRoute"], newPickerSelectorsPreviouslyNativeQualified=False,
                  wallSeconds=300, absoluteDeadlineUTC=plan["absoluteDeadlineUTC"],
                  edits=0, saves=0, syncCalls=0, providerChanges=0,
                  cases={"nativeCancel":"NOT_RUN", "nativeMultiSelection":"NOT_RUN"})
    monitor = None
    fixture_paths = {}
    m.atomic_json(r.attempt / "RUN.json", result)
    try:
        assert r.run(["/bin/launchctl", "managername"])["out"].strip() == "Aqua"
        trust = r.jxa('ObjC.import("ApplicationServices");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted())});')
        result["trustBeforeLaunch"] = trust
        assert trust["axTrusted"] is True, "Existing trust only; never request a grant"
        assert r.app_identity() == plan["appMembers"]
        r.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(r.app)], timeout=8)
        manifest = json.loads(Path(plan["sourceManifestPath"]).read_text())
        assert manifest["sourceSHA"] == SOURCE and len(manifest["files"]) == 710
        for row in manifest["files"]:
            p = Path(plan["sourceRoot"]) / row["path"]
            assert m.file_hash(p) == row["sha256"] and p.stat().st_mode & 511 == int(row["mode"][-3:],8)
        prefs = plistlib.loads(r.run(["/usr/bin/defaults", "export", m.BUNDLE, "-"])["out"].encode())
        cfg = json.loads(prefs["AppleNotesSync.configuration.v1"])
        assert cfg["automatically"] is False and prefs["AppleNotesSync.direction.v2"] == "importOnly"
        assert prefs["AppleNotesSync.batchSize.v2"] == 1
        r.library.mkdir(exist_ok=False)
        selection = Path(plan["selectionPath"])
        selection.mkdir(exist_ok=False)
        for directory in [r.library, selection]:
            os.chown(directory, 501, 20)
        for name in NAMES:
            original = Path(plan["goldenRoot"]) / "F-FILES" / name
            assert not original.is_symlink() and original.is_file()
            body = original.read_bytes()
            assert (len(body), digest(body)) == FIXTURES[name]
            copied = selection / name
            with copied.open("xb") as out:
                out.write(body)
            os.chown(copied, 501, 20)
            fixture_paths[name] = (original, copied)
        assert sorted(p.name for p in selection.iterdir()) == sorted(NAMES)
        result["fixtureCopies"] = {n:{"bytes":FIXTURES[n][0],"sha256":FIXTURES[n][1]} for n in NAMES}
        fresh = r.sample()
        pct = int(re.search(r"free percentage: (\d+)%", fresh["memory"]).group(1))
        assert fresh["pressure"] == "1" and fresh["ownRSSBytes"] is not None
        assert "used = 0.00M" in fresh["swap"]
        assert pct/100*16*m.GIB >= m.GIB + plan["peerRAMGrowthBytes"] + 2*m.GIB
        assert fresh["freeDiskBytes"] >= 128*m.MIB + plan["peerDiskGrowthBytes"] + 4*m.GIB
        m.atomic_json(r.attempt / "ADMISSION.json", dict(at=m.now(), plan=plan, fresh=fresh, roundedMemoryPercent=True))
        r.commands.touch(exist_ok=False)
        monitor = threading.Thread(target=r.monitor, daemon=True)
        monitor.start()
        r.launch()
        result["appPID"] = r.pid
        before = r.ui("inventory")
        before_cg = sorted(w["kCGWindowNumber"] for w in r.state()["windows"])
        m.atomic_json(r.attempt / "BEFORE-PICKER.json", dict(native=before, cgWindows=before_cg))

        r.action("open-menu")
        time.sleep(.2)
        cancel_panel = r.ui("panel")
        m.atomic_json(r.attempt / "CANCEL-PANEL.json", cancel_panel)
        r.action("cancel")
        time.sleep(.2)
        after_cancel = r.ui("inventory")
        after_cg = sorted(w["kCGWindowNumber"] for w in r.state()["windows"])
        assert before["windows"] == after_cancel["windows"] and before_cg == after_cg
        assert all(m.file_hash(copy) == FIXTURES[name][1] for name, (_,copy) in fixture_paths.items())
        result["cases"]["nativeCancel"] = "PASS"
        m.atomic_json(r.attempt / "CANCEL-VERIFIED.json", dict(before=before, after=after_cancel, cgBefore=before_cg, cgAfter=after_cg, filesUnchanged=True))

        r.action("open-menu")
        time.sleep(.2)
        r.ui("panel")
        r.keys("open-go-to-folder", 'keystroke "g" using {command down, shift down}')
        time.sleep(.2)
        r.ui("path-field")
        path_text = json.dumps(str(selection))
        r.keys("enter-owned-folder", 'keystroke "a" using {command down}\nkeystroke ' + path_text)
        r.ui("focused-path")
        r.keys("confirm-owned-path", "key code 36")
        time.sleep(.3)
        location = r.ui("location")
        m.atomic_json(r.attempt / "NATIVE-LOCATION.json", location)
        r.keys("select-only-owned-files", 'keystroke "a" using {command down}')
        selected = r.ui("selected")
        m.atomic_json(r.attempt / "NATIVE-SELECTION.json", selected)
        r.action("open-selected")
        time.sleep(.4)
        result["documents"] = []
        for name in NAMES:
            title = Path(name).stem
            r.action("select-document", documentTitle=title)
            observed = r.ui("document", documentTitle=title, documentPath=str(selection/name),
                            expectedBody=(selection/name).read_text())
            observed["rawBodySHA256"] = digest(observed["body"].encode())
            m.atomic_json(r.attempt / ("DOCUMENT-"+name+".json"), observed)
            result["documents"].append(dict(name=name, nativeDocumentURLQualified=True,
                                            rawBodySHA256=observed["rawBodySHA256"], exactBodyIgnoringTerminalLF=True))
        result["cases"]["nativeMultiSelection"] = "PASS"
        result["status"] = "PASS_LOCAL_PICKER_ONLY"
    except Exception as exc:
        result.update(status="FAILED_PRESERVED_NO_REPLAY", error=str(exc), traceback=traceback.format_exc(),
                      uncertainUIAction=r.active_action)
    finally:
        # If this run left its own verified Open panel, one bounded Cancel is
        # cleanup only; never dismiss a security/foreign/unknown dialog.
        if r.pid:
            try:
                r.ui("panel", safety=False)
                result["cleanupPanelCancel"] = r.ui("cancel", safety=False)
            except Exception as exc:
                result["cleanupPanelObservation"] = str(exc)
        closure = r.final_scope_closure()
        r.done.set()
        if monitor:
            monitor.join(timeout=max(.1, min(8, r.hard_deadline-time.monotonic())))
        result["closure"] = closure
        result["monitorStopped"] = not monitor or not monitor.is_alive()
        with r.children_lock:
            result["ownedChildrenStillTracked"] = sorted(r.child_pids)
        try:
            result["fixtureBytesUnchanged"] = all(m.file_hash(p) == FIXTURES[n][1]
                                                  for n,pair in fixture_paths.items() for p in pair)
            result["appMembersUnchanged"] = r.app_identity() == plan["appMembers"]
        except Exception as exc:
            result["preservationError"] = str(exc)
        complete = (closure["physicallyClosed"] and result["monitorStopped"] and not result["ownedChildrenStillTracked"])
        if not complete:
            result["status"] = "HANDOFF_REQUIRED_OWNERSHIP_RETAINED"
        elif not result.get("fixtureBytesUnchanged",False) or not result.get("appMembersUnchanged",False):
            result["status"] = "FAILED_PRESERVATION_REVIEW_REQUIRED"
        result.update(endedAt=m.now(), peakObservedOwnRSSBytes=r.peak_rss,
                      elapsedSeconds=time.monotonic()-r.start, counters=r.counts,
                      physicalControllerClosureRequiresExternalTwoChecks=True,
                      providerAcceptance=False, bookmarkAuthorizationAcceptance=False)
        m.atomic_json(r.attempt / "RESULT.json", result)
        m.atomic_json(r.root / "OWNERSHIP.json", dict(at=m.now(), state="PHYSICALLY_CLOSED" if complete else "HANDOFF_REQUIRED",
                      owner="/root/shortcuts_live", controllerPID=os.getpid(), appScopeClosed=complete,
                      externalControllerClosureRequired=True, budgetsReleased=False))
        if not complete:
            m.atomic_json(r.root / "HANDOFF-REQUIRED.json", result)
        r.lease.close()
    print(json.dumps({"status":result["status"],"cases":result["cases"],"result":str(r.attempt/"RESULT.json"),
                      "resultSHA256":m.file_hash(r.attempt/"RESULT.json"),"appScopeClosed":complete}))
    return 0 if result["status"] == "PASS_LOCAL_PICKER_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
