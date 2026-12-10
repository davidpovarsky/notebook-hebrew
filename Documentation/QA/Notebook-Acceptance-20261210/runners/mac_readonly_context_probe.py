#!/usr/bin/env python3
"""Four tiny read-only IPC/trust probes; no app/window enumeration or access request."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

parser = argparse.ArgumentParser()
parser.add_argument("--context", choices=["sentinel-aqua", "launchd-aqua"], required=True)
parser.add_argument("--evidence", type=Path, required=True)
args = parser.parse_args()
started = time.monotonic()
deadline = started + 55
evidence = args.evidence
evidence.mkdir(parents=True, exist_ok=True)
target = evidence / (args.context + ".json")
assert not target.exists(), "Do not overwrite a context observation"
prefix = ["/bin/launchctl", "asuser", "501", "/usr/bin/sudo", "-n", "-u", "m1"] if args.context == "sentinel-aqua" else []
assert os.getuid() == (0 if prefix else 501)
stages = [
    ("literal", ["/usr/bin/osascript", "-e", 'return "NOTEBOOK_READONLY_CONTEXT_PROBE"']),
    ("public-trust-preflight", ["/usr/bin/osascript", "-l", "JavaScript", "-e", 'ObjC.import("ApplicationServices");ObjC.import("CoreGraphics");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted()),screenCapturePreflight:Boolean($.CGPreflightScreenCaptureAccess())});']),
    ("system-events-name", ["/usr/bin/osascript", "-e", 'tell application "System Events" to return name']),
    ("system-events-ui-elements-enabled", ["/usr/bin/osascript", "-e", 'tell application "System Events" to return UI elements enabled']),
]
result = dict(startedAt=dt.datetime.now(dt.timezone.utc).isoformat(), context=args.context,
              controllerPID=os.getpid(), parentPID=os.getppid(), uid=os.getuid(),
              controllerExecutable=sys.executable, sessionID=os.getsid(0),
              runnerSHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              childCapSeconds=6, overallBoundSeconds=55, stages=[],
              appLaunch=False, processOrWindowEnumeration=False, explicitPermissionRequestAPIUsed=False,
              automaticPermissionPromptObservation="NOT_OBSERVED_BY_THIS_PROBE",
              permissionMutation=False, productAcceptance=False)
try:
    for name, command in stages:
        timeout = min(6, deadline - time.monotonic() - 4)
        assert timeout > 0, "No remaining child/cleanup budget"
        begin = time.monotonic()
        p = subprocess.Popen(prefix + command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        row = dict(stage=name, startedAt=dt.datetime.now(dt.timezone.utc).isoformat(),
                   childPID=p.pid, command=prefix + command, timeoutSeconds=timeout,
                   timedOut=False, signals=[])
        result["stages"].append(row)
        try:
            out, err = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            row["timedOut"] = True
            os.killpg(p.pid, signal.SIGTERM)
            row["signals"].append("SIGTERM")
            try:
                out, err = p.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                row["signals"].append("SIGKILL")
                out, err = p.communicate(timeout=2)
        row.update(rc=p.returncode, childClosed=p.returncode is not None,
                   elapsedSeconds=time.monotonic() - begin, out=out, err=err)
        assert row["childClosed"], "Uncertain own-child closure"
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    result["status"] = "READS_RECORDED"
except Exception as exc:
    result.update(status="DIAGNOSTIC_FAILED_RETAIN_OWNERSHIP_IF_CHILD_UNCLOSED", error=str(exc))
finally:
    result.update(endedAt=dt.datetime.now(dt.timezone.utc).isoformat(), elapsedSeconds=time.monotonic()-started,
                  firstFailedStage=next((r["stage"] for r in result["stages"] if r.get("timedOut") or r.get("rc") != 0), None))
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False))
