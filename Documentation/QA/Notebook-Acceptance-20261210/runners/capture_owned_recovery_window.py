#!/usr/bin/env python3
"""Optional single window read; never launches, activates or terminates the app."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

parser = argparse.ArgumentParser()
parser.add_argument("--plan", type=Path, required=True)
parser.add_argument("--attempt", type=Path, required=True)
args = parser.parse_args()
plan = json.loads(args.plan.read_text())
assert plan["sourceSHA"] == "f0b1de974750e5430bdfc747a3568e60aaba4f57"
assert plan["runnerSHA256"] == "f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890"
assert args.attempt.parent == Path(plan["evidenceRoot"])
bundle = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
exe = str(Path(plan["appPath"]) / "Contents/MacOS/Notebook")
events = [json.loads(x) for x in (args.attempt / "EVENTS.jsonl").read_text().splitlines()]
ready = [x for x in events if x["action"] == "command-listener-ready" and x["status"] == "OBSERVED"]
assert ready, "No previously qualified app PID"
assert any(x["status"] in {"OBSERVATION_TIMEOUT", "FAILED_OBSERVATION"} for x in events), "No observation failure"
pid = ready[-1]["pid"]
admitted = dt.datetime.fromisoformat(plan["rootAdmissionAtUTC"])
# Admission precedes actual start: this bound is deliberately conservative.
remaining = (admitted + dt.timedelta(seconds=3600) - dt.datetime.now(dt.timezone.utc)).total_seconds()
deadline = time.monotonic() + min(15, remaining)
target = args.attempt / "FIRST-OBSERVATION-WINDOW.png"
receipt_path = args.attempt / "FIRST-OBSERVATION-WINDOW.json"
claim = args.attempt / "FIRST-OBSERVATION-WINDOW.claim"
fd = os.open(claim, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
os.close(fd)
assert not target.exists() and not receipt_path.exists(), "One shot only"
receipt = dict(at=dt.datetime.now(dt.timezone.utc).isoformat(), pid=pid,
               sourceSHA=plan["sourceSHA"], status="UNAVAILABLE", activated=False,
               appLaunched=False, appSignalled=False, interpretation="Diagnostic only")


def run(command):
    budget = min(4, deadline - time.monotonic() - 4)
    assert budget > 0, "No time remains for read and owned-child cleanup"
    child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
    try:
        out, err = child.communicate(timeout=budget)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGTERM)
        try:
            child.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            child.communicate(timeout=2)
        raise
    assert child.returncode == 0, err[-500:]
    return out


try:
    argv = run(["/bin/ps", "-ww", "-p", str(pid), "-o", "args="]).strip()
    assert argv.startswith(exe + " ")
    assert " -NotebookLibrary " + plan["libraryPath"] + " " in " " + argv + " "
    code = '''ObjC.import("AppKit");ObjC.import("CoreGraphics");
var a=$.NSRunningApplication.runningApplicationWithProcessIdentifier(%d);
if(a.isNil() || a.bundleIdentifier.js!==%s || a.executableURL.path.js!==%s)throw new Error("Wrong or absent app");
var w=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo(17,0))).filter(function(x){return x.kCGWindowOwnerPID===%d && x.kCGWindowLayer===0 && x.kCGWindowBounds.Width>100 && x.kCGWindowBounds.Height>100;});
if(!w.length)throw new Error("No owned onscreen document window");JSON.stringify(w[0]);''' % (pid, json.dumps(bundle), json.dumps(exe), pid)
    window = json.loads(run(["/usr/bin/osascript", "-l", "JavaScript", "-e", code]))
    receipt["window"] = window
    run(["/usr/sbin/screencapture", "-x", "-l", str(window["kCGWindowNumber"]), str(target)])
    receipt.update(status="CAPTURED_NOT_YET_VISUALLY_REVIEWED", path=str(target),
                   bytes=target.stat().st_size, sha256=hashlib.sha256(target.read_bytes()).hexdigest())
except Exception as exc:
    receipt["error"] = str(exc)
finally:
    receipt["endedAt"] = dt.datetime.now(dt.timezone.utc).isoformat()
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False))
