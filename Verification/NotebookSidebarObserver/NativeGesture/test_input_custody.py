#!/usr/bin/env python3
"""One actual process-cancellation qualification, not an Apple/native UI test."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("owned_input_custody", HERE / "input_custody.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SixSecondCustodyTest(unittest.TestCase):
    def test_blocking_owned_driver_is_reaped_before_six_seconds_and_foreign_survives(self):
        self.assertEqual(sys.platform, "linux", "This qualification uses actual Linux children only")
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
        foreign = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
        custody = None
        try:
            processes = {child.pid: child, foreign.pid: foreign}

            def identity(pid):
                if pid in processes and processes[pid].poll() is not None:
                    return None
                path = Path("/proc") / str(pid) / "stat"
                try:
                    fields = path.read_text().rpartition(")")[2].split()
                except FileNotFoundError:
                    return None
                return {"pid": pid, "ppid": int(fields[1]), "pgid": int(fields[2]),
                        "birth": [int(fields[19]), 0]}

            def executable(pid):
                return os.readlink("/proc/%d/exe" % pid)

            actual = identity(child.pid)
            driver = {"driverPID": child.pid, "driverPGID": child.pid,
                      "driverBirth": {"seconds": actual["birth"][0], "microseconds": 0}}
            with tempfile.TemporaryDirectory(prefix="notebook-six-second-custody-") as temporary:
                directory = Path(temporary)
                abort = threading.Event()
                root_start = time.monotonic()
                custody = module.DriverInputCustody(
                    directory, "f" * 64, driver, executable(child.pid), identity, executable,
                    abort, root_start + 300, root_start + 330)
                issued = time.time()
                request = {"sequence": 1, "issuedAtEpoch": issued, "expiresAtEpoch": issued + 4.5,
                           "inputHardDeadlineEpoch": issued + 6, "nonce": "no-native-test"}
                request_path = directory / "original-request.json"
                request_path.write_text(json.dumps(request))
                # A current PID with a different recorded birth must be refused
                # before arm/publication and must never be signalled.
                def replacement_identity(pid):
                    value = identity(pid)
                    if value is not None:
                        value = dict(value, birth=[value["birth"][0] + 1, 0])
                    return value
                custody.identity_reader = replacement_identity
                with self.assertRaises(module.InputCustodyError):
                    custody.arm(request, request_path, time.monotonic())
                self.assertIsNone(child.poll())
                self.assertIsNone(foreign.poll())
                self.assertEqual(custody.used, [])
                custody.identity_reader = identity
                # Block the caller while the independent watchdog must act.
                issued_mono = time.monotonic()
                issued = time.time()
                request.update(issuedAtEpoch=issued, expiresAtEpoch=issued + 4.5,
                               inputHardDeadlineEpoch=issued + 6)
                request_path.write_text(json.dumps(request))
                custody.arm(request, request_path, issued_mono)
                self.assertTrue(custody.closed.wait(6.0))
                elapsed = time.monotonic() - issued_mono
                self.assertLess(elapsed, 6.0)
                self.assertTrue(abort.is_set())
                self.assertTrue(custody.failed)
                cancellation = json.loads((directory / "01.ROOT-INPUT-CANCELLATION.json").read_text())
                print(json.dumps({"actualCancellation": cancellation}), flush=True)
                self.assertTrue(custody.physical_closed, cancellation)
                self.assertEqual(child.wait(timeout=.2), -signal.SIGKILL)
                self.assertIsNone(foreign.poll())
                cancellation = json.loads((directory / "01.ROOT-INPUT-CANCELLATION.json").read_text())
                self.assertTrue(cancellation["closedInsideOriginalSixSeconds"])
                self.assertEqual(cancellation["sharedProcessGroupsSignalled"], [])
                self.assertEqual([x["pid"] for x in cancellation["signals"]], [child.pid])
                self.assertEqual([x["driverAbsent"] for x in cancellation["physicalChecks"]][-2:], [True, True])
                self.assertFalse(cancellation["nativeAcceptanceClaim"])
                self.assertEqual(cancellation["status"], "FAILED_UNCERTAIN_NO_REPLAY")
                with self.assertRaises(module.InputCustodyError):
                    custody.fail_and_wait("Retained failure after actual closure")
                self.assertIsNone(foreign.poll())
                print(json.dumps({
                    "platform": "GCP Linux",
                    "elapsedSeconds": elapsed,
                    "originalInputDeadlineSeconds": 6,
                    "stricterInputCutoffSeconds": 4.5,
                    "actualOwnedPID": child.pid,
                    "actualForeignPID": foreign.pid,
                    "ownedExitCode": child.returncode,
                    "foreignSurvived": foreign.poll() is None,
                    "replacementBirthRefusedBeforeArm": True,
                    "actualSignalPIDs": [x["pid"] for x in cancellation["signals"]],
                    "sharedGroupsSignalled": [],
                    "actualAbsentChecks": cancellation["physicalChecks"][-2:],
                    "lateSuccessOrReplayAccepted": False,
                    "nativeUIAcceptanceClaim": False,
                }), flush=True)
        finally:
            if custody is not None:
                custody.stop_watcher()
            for process in (child, foreign):
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=2)


    def test_blocked_return_persistence_cannot_hide_deadline_or_stop_watchdog(self):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
        custody = None
        try:
            def identity(pid):
                if child.poll() is not None:
                    return None
                fields = (Path("/proc") / str(pid) / "stat").read_text().rpartition(")")[2].split()
                return {"pid": pid, "ppid": int(fields[1]), "pgid": int(fields[2]),
                        "birth": [int(fields[19]), 0]}
            def executable(pid):
                return os.readlink("/proc/%d/exe" % pid)
            actual = identity(child.pid)
            driver = {"driverPID": child.pid, "driverPGID": child.pid,
                      "driverBirth": {"seconds": actual["birth"][0], "microseconds": 0}}
            with tempfile.TemporaryDirectory(prefix="notebook-return-persistence-") as temporary:
                directory = Path(temporary)
                start = time.monotonic()
                custody = module.DriverInputCustody(directory, "d" * 64, driver, executable(child.pid),
                    identity, executable, threading.Event(), start + 300, start + 330)
                mono = time.monotonic()
                epoch = time.time()
                request = {"sequence": 1, "issuedAtEpoch": epoch, "expiresAtEpoch": epoch + 4.5,
                           "inputHardDeadlineEpoch": epoch + 6, "nonce": "synthetic-response-only"}
                path = directory / "original-request.json"
                path.write_text(json.dumps(request))
                custody.arm(request, path, mono)
                request_sha = hashlib.sha256(path.read_bytes()).hexdigest()
                # This response is a controlled Python fixture, never UI evidence.
                intent = {"requestSHA256": request_sha, "scrollCalled": True,
                          "status": "DISPATCH_ENTERED_NOT_YET_RETURNED"}
                (directory / "01.dispatch-intent.json").write_text(json.dumps(intent))
                response = {"sequence": 1, "requestSHA256": request_sha, "scrollCalled": True,
                            "status": "DISPATCH_RETURNED", "returnedAtEpoch": time.time()}
                original_write = custody._write_once
                def delayed_return_write(name, value):
                    if "RETURN-CANDIDATE" in name:
                        # Real blocked receipt persistence outlasts the input cutoff.
                        time.sleep(5.0)
                    return original_write(name, value)
                custody._write_once = delayed_return_write
                with self.assertRaises(module.InputCustodyError):
                    custody.finish_success(request, response)
                elapsed = time.monotonic() - mono
                self.assertLess(elapsed, 6.0)
                self.assertTrue(custody.closed.is_set())
                self.assertTrue(custody.physical_closed)
                self.assertTrue(custody.failed)
                self.assertEqual(child.wait(timeout=.2), -signal.SIGKILL)
                candidate = json.loads((directory / "01.ROOT-INPUT-RETURN-CANDIDATE.json").read_text())
                self.assertEqual(candidate["status"], "RETURN_CANDIDATE_NOT_YET_ADMITTED")
                self.assertFalse(any(r["status"] == "RETURNED_WITHIN_UNRENEWED_INPUT_CUTOFF"
                                     for r in custody.history))
                cancellation = json.loads((directory / "01.ROOT-INPUT-CANCELLATION.json").read_text())
                self.assertTrue(cancellation["closedInsideOriginalSixSeconds"])
                self.assertLess(cancellation["finishedMonotonic"] - mono, 6.0)
                self.assertEqual(cancellation["sharedProcessGroupsSignalled"], [])
                print(json.dumps({
                    "platform": "GCP Linux", "blockedPersistenceSeconds": 5.0,
                    "callerReturnedSeconds": elapsed,
                    "driverPhysicalClosureSeconds": cancellation["finishedMonotonic"] - mono,
                    "watchdogWasNotBlockedByPersistence": True,
                    "lateReturnPromoted": False, "syntheticResponseUsedOnlyForDeadlineRegression": True,
                    "actualOwnedPID": child.pid, "nativeUIAcceptanceClaim": False,
                }), flush=True)
        finally:
            if custody is not None:
                custody.stop_watcher()
            if child.poll() is None:
                child.kill()
            child.wait(timeout=2)



if __name__ == "__main__":
    unittest.main(verbosity=2)
