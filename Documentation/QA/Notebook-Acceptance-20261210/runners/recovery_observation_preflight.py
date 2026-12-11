#!/usr/bin/env python3
"""Focused mocked child-timeout checks; no native execution or app acceptance."""
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import signal
import subprocess
import threading
from unittest.mock import patch

source = Path(__file__).with_name("mac_recovery_200.py")
spec = importlib.util.spec_from_file_location("recovery", source)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
checks = []


def exercise(uncertain):
    clock = [100.0]
    calls, signals, events = [], [], []
    r = m.Recovery.__new__(m.Recovery)
    r.deadline, r.hard_deadline = 3640.0, 3700.0
    r.pid, r.abort, r.reason = 424242, threading.Event(), None
    r.children_lock, r.child_pids = threading.Lock(), set()
    r.event = lambda action, status, **facts: events.append(dict(action=action, status=status, **facts))
    expected = "# Synthetic document\nExact Hebrew body עברית\n"

    class Child:
        def __init__(self, number, args):
            self.number, self.args, self.pid = number, args, 500000 + number
            self.returncode, self.reads = None, 0

        def communicate(self, timeout):
            self.reads += 1
            calls[-1]["waits"].append(timeout)
            if self.number == 1 and (uncertain or self.reads == 1):
                clock[0] += timeout
                raise subprocess.TimeoutExpired(self.args, timeout)
            if self.number == 1:
                clock[0] += .2
                self.returncode = -signal.SIGTERM
                return "", ""
            clock[0] += .1
            self.returncode = 0
            return expected, ""

    def popen(args, **kwargs):
        assert kwargs["start_new_session"] is True
        assert args[:2] == ["/usr/bin/osascript", "-e"]
        assert "unix id of application process ix is not 424242" in args[2]
        assert "return value of text area 1" in args[2]
        calls.append(dict(args=args, waits=[]))
        return Child(len(calls), args)

    def killpg(pid, sig):
        assert pid == 500001
        signals.append(dict(pid=pid, signal=int(sig)))

    with patch.object(m.time, "monotonic", lambda: clock[0]), \
         patch.object(m.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)), \
         patch.object(m.subprocess, "Popen", popen), patch.object(m.os, "killpg", killpg):
        if uncertain:
            try:
                r.wait_text(expected, "open-readback")
            except subprocess.TimeoutExpired:
                pass
            else:
                raise AssertionError("Uncertain child cleanup was retried or accepted")
            assert len(calls) == 1 and calls[0]["waits"] == [6, 2, 2]
            assert [x["signal"] for x in signals] == [signal.SIGTERM, signal.SIGKILL]
            assert [x["status"] for x in events] == ["FAILED_OBSERVATION"]
            assert events[0]["replayPermitted"] is False
            case = "uncertain_child_closure_remains_fatal_without_retry"
        else:
            r.wait_text(expected, "open-readback")
            assert len(calls) == 2 and calls[0]["waits"] == [6, 2] and calls[1]["waits"] == [6]
            assert [x["signal"] for x in signals] == [signal.SIGTERM]
            assert [x["status"] for x in events] == ["OBSERVATION_TIMEOUT", "OBSERVED"]
            assert events[0]["observation"]["childClosed"] is True
            assert events[-1]["observations"][-1]["withinBudget"] is True
            assert events[-1]["observations"][-1]["equal"] is True
            case = "closed_child_timeout_then_exact_body_within_original_20s"
    assert clock[0] - 100 < 20
    assert all(call["waits"][0] <= 6 for call in calls)
    return dict(case=case, passed=True, elapsedMockSeconds=clock[0] - 100,
                readOnlyDispatches=len(calls), openEditSaveDispatches=0,
                childWaits=[c["waits"] for c in calls], signals=signals, events=events)


checks = [exercise(False), exercise(True)]
receipt = dict(at=dt.datetime.now(dt.timezone.utc).isoformat(),
               sourceSHA="f0b1de974750e5430bdfc747a3568e60aaba4f57",
               priorRunnerSHA256="2e12b2966b28e464f98e0739a90509e24c0cda381752ea49375b4455da2916c9",
               runnerSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),
               scope="Two focused mocked subprocess branches only; no Apple runtime",
               checks=checks, passedChecks=len(checks), appleAcceptanceCredit=False)
target = source.with_name("recovery_observation_preflight.json")
target.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(dict(runnerSHA256=receipt["runnerSHA256"], passedChecks=len(checks),
                     receiptPath=str(target), receiptSHA256=hashlib.sha256(target.read_bytes()).hexdigest(),
                     appleAcceptanceCredit=False)))
