#!/usr/bin/env python3
"""Local mock checks for recovery controller ownership; no Apple/app credit."""
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import time
from unittest.mock import patch

SOURCE = Path(__file__).with_name("mac_recovery_200.py")
spec = importlib.util.spec_from_file_location("recovery_controller", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
checks = []


def fake_scope():
    r = module.Recovery.__new__(module.Recovery)
    r.exe = "/synthetic/Notebook.app/Contents/MacOS/Notebook"
    r.library = Path("/synthetic/recovery/library")
    r.launch_issued = True
    r.pid = None
    r.observed_pids = set()
    row = dict(pid=424242, ppid=1, rssBytes=1234,
               args=r.exe + " -NotebookLibrary " + str(r.library) + " -NotebookDemo NO")
    return r, row


with patch.object(module.time, "sleep", lambda _: None):
    r, row = fake_scope()
    live = [row]
    r.apps = lambda safety=True: list(live)
    r.pid_rows = lambda pids, safety=True: [v for v in live if v["pid"] in pids]
    r.close_app = lambda safety=False: live.clear()
    receipt = r.final_scope_closure()
    assert receipt["physicallyClosed"] and r.observed_pids == {424242}
    assert len(receipt["physicalChecks"]) == 2
    checks.append(dict(case="discover_launch_before_assigned_pid", passed=True, receipt=receipt))

    r, row = fake_scope()
    r.apps = lambda safety=True: [row]
    r.pid_rows = lambda pids, safety=True: [row] if row["pid"] in pids else []
    def refusal(safety=False):
        raise RuntimeError("MOCK_NORMAL_TERMINATION_REFUSED")
    r.close_app = refusal
    receipt = r.final_scope_closure()
    assert receipt["physicallyClosed"] is False
    assert all(v["knownPIDsStillPresent"] == [424242] for v in receipt["physicalChecks"])
    checks.append(dict(case="normal_failure_retains_incomplete_scope", passed=True, receipt=receipt))

    r, _ = fake_scope()
    r.launch_issued = False
    def unexpected(*args, **kwargs):
        raise AssertionError("Unexpected process observation")
    r.apps = unexpected
    assert r.final_scope_closure()["physicallyClosed"] is True
    checks.append(dict(case="never_issued_launch_does_not_claim_an_app", passed=True))

    r, row = fake_scope()
    r.observed_pids = {424242}
    row["args"] = "/foreign/unrelated/process"
    r.apps = lambda safety=True: []
    r.pid_rows = lambda pids, safety=True: [row]
    r.close_app = unexpected
    receipt = r.final_scope_closure()
    assert receipt["physicallyClosed"] is True
    assert all(v["priorPIDsNowOutsideOwnedScope"] == [424242] for v in receipt["physicalChecks"])
    checks.append(dict(case="reused_pid_outside_exact_scope_is_not_signalled", passed=True, receipt=receipt))

with tempfile.TemporaryDirectory(prefix="recovery-controller-preflight-") as tmp:
    root = Path(tmp)
    evidence = root / "evidence"
    evidence.mkdir()
    (evidence / "OWNERSHIP.json").write_text(json.dumps({"state": "NEEDS_EXPLICIT_ROOT_PHYSICAL_CLOSURE"}))
    r = module.Recovery.__new__(module.Recovery)
    try:
        r.__init__({"evidenceRoot": str(evidence), "libraryPath": str(root / "library"),
                    "appPath": str(root / "Notebook.app")}, 2, False)
    except AssertionError as exc:
        assert "Outstanding ownership" in str(exc)
    else:
        raise AssertionError("Unclosed scope was admitted")
    finally:
        r.lease.close()
    assert not (evidence / "attempt-02").exists()
    checks.append(dict(case="unresolved_ownership_blocks_successor_before_attempt_creation", passed=True))

    r, row = fake_scope()
    commands = []
    def selected_read(args, **kwargs):
        commands.append(args)
        return dict(rc=0, out="424242 1 2 " + row["args"] + "\n", err="")
    r.run = selected_read
    rows = r.pid_rows({424242})
    assert rows[0]["rssBytes"] == 2048 and r.scope_matches(rows[0])
    assert commands == [["/bin/ps", "-ww", "-p", "424242", "-o", "pid=,ppid=,rss=,args="]]
    r.run = lambda args, **kwargs: dict(rc=0, out="unparseable row\n", err="")
    try:
        r.pid_rows({424242})
    except RuntimeError as exc:
        assert str(exc) == "SCOPED_PROCESS_ROW_UNPARSEABLE"
    else:
        raise AssertionError("Malformed observation was accepted as absence")
    checks.append(dict(case="selected_pid_wide_argv_and_malformed_rows_fail_closed", passed=True))

    r = module.Recovery.__new__(module.Recovery)
    r.attempt = root / "monitor"
    r.attempt.mkdir()
    r.reason = None
    r.abort = threading.Event()
    r.peak_rss = 0
    r.deadline = time.monotonic() + 60
    class TwoSamples:
        def __init__(self):
            self.n = 0
        def is_set(self):
            return self.n >= 2
        def wait(self, seconds):
            self.n += 1
    r.done = TwoSamples()
    samples = [OSError("MOCK_ATOMIC_CHECKPOINT_READ_RACE"),
               dict(at="mock", ownRSSBytes=1234, freeDiskBytes=4*module.GIB,
                    trackedWorkingFileAllocatedBytes=1024, pressure="1")]
    def sample():
        value = samples.pop(0)
        if isinstance(value, Exception):
            raise value
        return value
    r.sample = sample
    r.monitor()
    observed = [json.loads(line) for line in (r.attempt / "RESOURCE-SAMPLES.jsonl").read_text().splitlines()]
    assert len(observed) == 2 and observed[0]["ownRSSBytes"] is None
    assert observed[1]["ownRSSBytes"] == 1234 and r.peak_rss == 1234
    assert not r.abort.is_set() and r.reason is None
    checks.append(dict(case="single_observation_error_recorded_then_monitor_recovers", passed=True,
                       samples=observed))

    r.done = TwoSamples()
    r.sample = lambda: dict(at="mock", ownRSSBytes=1234, freeDiskBytes=4*module.GIB,
                            trackedWorkingFileAllocatedBytes=1024, pressure="1")
    real_open = Path.open
    def fail_resource_log(path, *args, **kwargs):
        if path.name == "RESOURCE-SAMPLES.jsonl":
            raise OSError("MOCK_RESOURCE_LOG_IO_FAILURE")
        return real_open(path, *args, **kwargs)
    with patch.object(Path, "open", fail_resource_log):
        r.monitor()
    assert r.abort.is_set() and r.reason.startswith("RESOURCE_EVIDENCE_WRITE_FAILED:")
    assert r.last_sample["evidenceWriteError"] == "MOCK_RESOURCE_LOG_IO_FAILURE"
    checks.append(dict(case="resource_log_write_failure_aborts_main_cohort", passed=True,
                       reason=r.reason))

receipt = dict(at=dt.datetime.now(dt.timezone.utc).isoformat(),
               runnerSHA256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
               scope="Local Python controller branches with mocked process identities; zero Apple/app executions",
               checks=checks, passedChecks=len(checks), appleAcceptanceCredit=False)
output = SOURCE.with_name("recovery_controller_scoped_preflight.json")
output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"runnerSHA256": receipt["runnerSHA256"], "passedChecks": len(checks),
                  "receiptPath": str(output), "receiptSHA256": hashlib.sha256(output.read_bytes()).hexdigest(),
                  "appleAcceptanceCredit": False}))
