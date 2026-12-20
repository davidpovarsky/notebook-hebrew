"""macOS: python3 Tools/QA/s04_concurrent_writer.py /absolute/NotebookKitTests.xctest /new/evidence-dir"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


bundle = Path(sys.argv[1]).resolve(strict=True)
require(sys.platform == "darwin" and bundle.name == "NotebookKitTests.xctest" and bundle.is_dir(),
        "Expected macOS NotebookKit test bundle")
base = Path(sys.argv[2]).resolve()
base.mkdir(mode=0o700, exist_ok=False)
nonce = str(uuid.uuid4()).upper()
root = base / ("S04-" + nonce)
case = "NotebookKitTests.AppleNotesConcurrentWriterTests/testDuplicatePrepareDuringCommit"
cmd = [subprocess.check_output(["xcrun", "--find", "xctest"], text=True, timeout=15).strip(),
       "-XCTest", case, str(bundle)]
env = dict(os.environ, TMPDIR=str(base) + "/", NOTEBOOK_S04_ID=nonce, NOTEBOOK_S04_PARENT=str(os.getpid()))


def record(name, **data):
    with (base / name).open("x") as output:
        json.dump(dict(data, timeNS=time.time_ns()), output, indent=2)


def read(name):
    return json.loads((root / name).read_bytes())


def snapshot():
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in ("State", "Notes") for p in (root / folder).rglob("*") if p.is_file()}


def launch(role, writer=""):
    with (base / (role + ".log")).open("x") as log:
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                env=dict(env, NOTEBOOK_S04_ROLE=role, NOTEBOOK_S04_WRITER=writer))


def event(proc, stage):
    require(read(stage + ".json") == dict(nonce=nonce, parent=os.getpid(), pid=proc.pid, stage=stage),
            "Unexpected XCTest identity: " + stage)


def finish(proc, role):
    status = proc.wait(timeout=45)
    record(role + "-exit.json", pid=proc.pid, returncode=status)
    require(status == 0, role + " failed")


record("identity.json", cmd=cmd, nonce=nonce, parent=os.getpid(), root=str(root))
a = launch("writer")
b = None
try:
    deadline = time.monotonic() + 60
    while not (root / "held.json").exists():
        require(a.poll() is None and time.monotonic() < deadline, "No live writer at lock boundary")
        time.sleep(0.05)
    event(a, "held")
    prepared = read("prepared.json")
    active = read("State/session-v2.json")
    claim = active["claim"]
    batch = prepared["batchID"]
    before = snapshot()
    require(active["status"] == "committing" and not active["receipts"] and not active["committed"]
            and active["sessionID"] == prepared["sessionID"] and claim["batchID"] == batch
            and claim["leaseEpoch"] == prepared["leaseEpoch"] == active["leaseEpoch"]
            and claim["selection"] == prepared["selectedEntries"] and claim["contentHash"]
            and "State/state.json" in before and not any(k.startswith("Notes/") for k in before)
            and a.poll() is None, "No exclusive, unacknowledged claim")
    record("held.json", writer=a.pid, ledger=active, hashes=before)
    b = launch("duplicate", str(a.pid))
    finish(b, "duplicate")
    event(b, "busy")
    after = snapshot()
    require(a.pid != b.pid and a.poll() is None and after == before and not (root / "ack.json").exists(),
            "Writer exited or duplicate changed the fixture")
    record("busy.json", writer=a.pid, duplicate=b.pid, hashes=after)
    ticket = root / "ticket"
    ticket.write_text(f"{nonce}/{a.pid}/{os.getpid()}")
    ticket.rename(root / "release")
    finish(a, "writer")
    event(a, "complete")
finally:
    for child in (b, a):
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=15)

ack = read("ack.json")
ledger = read("State/session-v2.json")
entries = read("State/state.json")["entries"]
hashes = snapshot()
receipt = ledger["receipts"][batch]
require(len(entries) == 1 and ledger["committed"] == list(entries) and not ledger.get("claim")
        and ledger["sessionID"] == active["sessionID"] and ledger["leaseEpoch"] == active["leaseEpoch"]
        and ledger["manifest"] == active["manifest"] and ledger["status"] == "waitingNext"
        and len(ledger["receipts"]) == 1 and receipt["contentHash"] == claim["contentHash"]
        and receipt["envelope"] == ack and ack["checkpoint"]["receiptID"] == batch
        and ack["checkpoint"]["cursor"] == 1, "Unexpected durable ACK")
entry = next(iter(entries.values()))
require({k: v for k, v in hashes.items() if k.startswith("Notes/")} ==
        {"Notes/" + entry["path"]: entry["importedHash"]}, "Expected a single matching durable note")
record("result.json", writer=a.pid, duplicate=b.pid, nonce=nonce, ack=ack, hashes=hashes)
