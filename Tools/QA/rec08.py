"""macOS: python3 Tools/QA/rec08.py /absolute/NotebookKitTests.xctest /new/evidence-dir

Use the exact debug bundle built with swift build --build-tests in Packages/NotebookKit.
The owner host intentionally cannot report XCTest success. Only its verified death
and the cold host's successful selector plus matching completion count as a result.
"""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid


bundle = Path(sys.argv[1]).resolve(strict=True)
base = Path(sys.argv[2]).resolve()
if sys.platform != "darwin" or bundle.name != "NotebookKitTests.xctest" or not bundle.is_dir():
    raise RuntimeError("Expected an isolated macOS NotebookKit test bundle")
base.mkdir(mode=0o700, exist_ok=False)
uid = str(uuid.uuid4()).upper()
suite = "REC08-" + uid
root = base / suite
binary = subprocess.check_output(["xcrun", "--find", "xctest"], text=True, timeout=15).strip()
case = "NotebookKitTests.AppleNotesInterruptedCancellationTests/testConfirmEndedOwnerThenRestartOnlyB"
cmd = [binary, "-XCTest", case, str(bundle)]


def record(path, value):
    with path.open("x") as output:
        json.dump(value, output, indent=2)


def read(name):
    return json.loads((root / name).read_text())


def interrupt(proc):
    deadline = time.monotonic() + 90
    while not (root / "armed.json").is_file():
        if proc.poll() is not None or time.monotonic() > deadline:
            raise RuntimeError("No armed marker in time")
        time.sleep(0.1)
    event = read("armed.json")
    checkpoint = event["checkpoint"]
    ledger = read("pending-ledger.json")
    fence = event["fence"]
    if (event["suite"] != suite or event["pid"] != proc.pid or event["parent"] != os.getpid()
            or checkpoint != read("pending-checkpoint.json") or checkpoint["cursor"] != 1
            or checkpoint["receiptID"] != read("ack-A.json")["receipt"]["runID"]
            or ledger["claim"]["batchID"] != event["batchID"] or ledger["cancelRequested"] is not True
            or ledger["claim"].get("contentHash") is not None or len(ledger["receipts"]) != 1
            or fence["outboxLeaseIDs"] != [uid] or not fence["outboxClaimGeneration"]):
        raise RuntimeError("Unverified pending cancellation")
    line = subprocess.check_output(["ps", "-ww", "-p", str(proc.pid), "-o", "ppid=,command="],
                                   text=True, timeout=10)
    parent, command = line.strip().split(None, 1)
    if (int(parent) != os.getpid() or not command.endswith(" -XCTest " + case + " " + str(bundle))
            or Path(command.split(" -XCTest ")[0]).name != "xctest" or proc.poll() is not None):
        raise RuntimeError("Unexpected XCTest ownership")
    proof = dict(event, command=command, observedAt=time.time())
    record(base / "interruption.json", proof)
    proc.send_signal(signal.SIGKILL)
    status = proc.wait(timeout=30)
    if status != -signal.SIGKILL or (root / "expired.json").exists():
        raise RuntimeError("Unverified interruption")
    proof.update(observedExit=True, returncode=status, exitTime=time.time())
    record(base / "exit.json", proof)
    record(root / "exit.json", proof)


def run(phase):
    env = dict(os.environ, TMPDIR=str(base) + "/", NOTEBOOK_REC08_ID=uid, NOTEBOOK_REC08_PHASE=phase)
    with (base / (phase + ".log")).open("x") as log:
        proc = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            if phase == "arm":
                interrupt(proc)
                return
            status = proc.wait(timeout=120)
            record(base / "recover-exit.json", {"pid": proc.pid, "returncode": status})
            if status != 0:
                raise RuntimeError("Recovery XCTest failed")
            done = read("complete.json")
            start = read("armed.json")
            if (done["suite"] != suite or done["pid"] != proc.pid or done["parent"] != os.getpid()
                    or done["checkpoint"]["cursor"] != 2 or done["fence"] != start["fence"]
                    or done["checkpoint"]["sessionID"] != start["checkpoint"]["sessionID"]
                    or done["batchID"] == start["batchID"]):
                raise RuntimeError("Missing exact recovery result")
            record(base / "result.json", done)
        finally:
            # Timeout cleanup can never issue an exit ticket or launch recovery.
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=15)


record(base / "identity.json", {"cmd": cmd, "suite": suite, "root": str(root)})
run("arm")
run("recover")
