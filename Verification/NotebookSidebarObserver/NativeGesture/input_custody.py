#!/usr/bin/env python3
"""Root custody for one once-only input in the original six-second interval.

The actual input remains in the frozen, signed XCTest bundle. A separate thread
can close that exact driver while a synchronous XCTest call or transport blocks.
No process group, shared XCTest service or app belonging to another owner is
signalled here. Failure stays failure after closure; no input is replayed.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import threading
import time


class InputCustodyError(RuntimeError):
    pass


class DriverInputCustody:
    # A stricter input cutoff reserves physical cancellation time inside the
    # existing six-second command, without extending that command or its retries.
    INPUT_SECONDS = 4.5
    HARD_SECONDS = 6.0

    def __init__(self, directory, config_hash, driver, driver_path,
                 identity_reader, path_reader, abort, work_deadline, hard_deadline):
        self.directory = Path(directory)
        self.config_hash = config_hash
        self.driver = dict(driver)
        self.driver_path = str(Path(driver_path).resolve())
        self.identity_reader = identity_reader
        self.path_reader = path_reader
        self.abort = abort
        self.work_deadline = work_deadline
        self.hard_deadline = hard_deadline
        self.lock = threading.RLock()
        self.changed = threading.Event()
        self.closed = threading.Event()
        self.shutdown = threading.Event()
        self.active = None
        self.used = []
        self.failed = False
        self.physical_closed = False
        self.error = None
        self.history = []
        assert self._require_driver() is not None
        self.thread = threading.Thread(target=self._watch, name="owned-xctest-input-custody", daemon=True)
        self.thread.start()

    def _write_once(self, name, value):
        path = self.directory / name
        with path.open("x") as stream:
            json.dump(value, stream, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _require_driver(self):
        pid = self.driver["driverPID"]
        assert type(pid) is int and pid > 1
        identity = self.identity_reader(pid)
        expected = self.driver["driverBirth"]
        if identity is None:
            return None
        if identity["birth"] != [expected["seconds"], expected["microseconds"]]:
            raise InputCustodyError("Exact owned driver incarnation changed; never signal replacement")
        if identity["pgid"] != self.driver["driverPGID"]:
            raise InputCustodyError("Exact owned driver group changed")
        try:
            path = self.path_reader(pid)
        except (ProcessLookupError, FileNotFoundError):
            if self.identity_reader(pid) is None:
                return None
            raise
        after = self.identity_reader(pid)
        if after is None:
            return None
        if after != identity:
            raise InputCustodyError("Driver identity changed across executable verification")
        if path != self.driver_path:
            raise InputCustodyError("Exact owned signed driver executable changed")
        return identity

    def arm(self, request, request_path, started_monotonic):
        # No blocking I/O is performed while holding the watchdog lock.
        wire = Path(request_path).read_bytes()
        assert json.loads(wire) == request
        assert self._require_driver() is not None
        with self.lock:
            assert not self.failed and not self.shutdown.is_set() and self.active is None
            sequence = request["sequence"]
            assert sequence == len(self.used) + 1 and sequence in (1, 2)
            assert sequence not in self.used
            assert math.isfinite(started_monotonic)
            assert self.work_deadline - started_monotonic >= self.HARD_SECONDS
            assert time.monotonic() - started_monotonic < .5
            assert 0 < request["expiresAtEpoch"] - request["issuedAtEpoch"] <= self.INPUT_SECONDS
            assert request["inputHardDeadlineEpoch"] == request["issuedAtEpoch"] + self.HARD_SECONDS
            self.used.append(sequence)
            self.active = {
                "sequence": sequence,
                "requestSHA256": hashlib.sha256(wire).hexdigest(),
                "issuedAtEpoch": request["issuedAtEpoch"],
                "expiresAtEpoch": request["expiresAtEpoch"],
                "startedMonotonic": started_monotonic,
                "inputDeadlineMonotonic": started_monotonic + self.INPUT_SECONDS,
                "hardDeadlineMonotonic": started_monotonic + self.HARD_SECONDS,
            }
            active = self.active
            self.changed.set()
        self._write_once("%02d.ROOT-INPUT-ARMED.json" % sequence, dict(
            active, driverPID=self.driver["driverPID"],
            driverBirth=self.driver["driverBirth"],
            configurationSHA256=self.config_hash,
            noReplay=True, physicalClosureOnFailureRequired=True))
        with self.lock:
            if self.failed or time.monotonic() >= active["inputDeadlineMonotonic"]:
                self._begin_cancel("Input arming persistence exceeded the unrenewed cutoff")
                raise InputCustodyError("Expired arm cannot dispatch native input")

    def has_pending_request(self):
        with self.lock:
            return self.active is not None

    def finish_success(self, request, response):
        with self.lock:
            active = self.active
            if self.failed or active is None:
                raise InputCustodyError("Input custody failed; returned or later movement cannot recover it")
            assert request["sequence"] == active["sequence"]
            if time.monotonic() >= active["inputDeadlineMonotonic"]:
                self._begin_cancel("Original input response was late")
                raise InputCustodyError("Original input response was late; never replay")
        assert response["sequence"] == active["sequence"]
        assert response["requestSHA256"] == active["requestSHA256"]
        assert response["status"] == "DISPATCH_RETURNED" and response["scrollCalled"] is True
        assert active["issuedAtEpoch"] <= response["returnedAtEpoch"] < active["expiresAtEpoch"]
        intent_path = self.directory / ("%02d.dispatch-intent.json" % active["sequence"])
        intent = json.loads(intent_path.read_text())
        assert intent["requestSHA256"] == active["requestSHA256"] and intent["scrollCalled"] is True
        assert intent["status"] == "DISPATCH_ENTERED_NOT_YET_RETURNED"
        identity = self._require_driver()
        if identity is None:
            assert active["sequence"] == 2
            terminal = json.loads((self.directory / "TERMINAL.json").read_text())
            assert terminal["coordinateCallsReturned"] == 2
            assert terminal["nonce"] == request["nonce"]
            assert terminal["nativeAcceptanceClaim"] is False
        with self.lock:
            if self.failed or self.active is not active or time.monotonic() >= active["inputDeadlineMonotonic"]:
                self._begin_cancel("Original return validation exceeded the unrenewed cutoff")
                raise InputCustodyError("Late validated return cannot recover a failed request")
        # Persist only a candidate outside the watchdog lock. A slow filesystem
        # cannot block cancellation, and this file alone never admits success.
        candidate = dict(active, status="RETURN_CANDIDATE_NOT_YET_ADMITTED",
                         observedResponse=response, nativeAcceptanceClaim=False)
        self._write_once("%02d.ROOT-INPUT-RETURN-CANDIDATE.json" % active["sequence"], candidate)
        with self.lock:
            if self.failed or self.active is not active or time.monotonic() >= active["inputDeadlineMonotonic"]:
                self._begin_cancel("Return receipt persistence exceeded the unrenewed cutoff")
                raise InputCustodyError("Late persisted return cannot recover a failed request")
            completed = dict(active, returnedMonotonic=time.monotonic(),
                             status="RETURNED_WITHIN_UNRENEWED_INPUT_CUTOFF",
                             nativeAcceptanceClaim=False)
            # Final state is sealed later in the original root closure receipt.
            self.history.append(completed)
            self.active = None
            self.changed.set()

    def _begin_cancel(self, reason):
        # Called with lock held. The watchdog performs physical cancellation;
        # this event changes no native outcome and grants no following input.
        self.failed = True
        self.error = reason
        self.abort.set()
        self.changed.set()

    def fail_and_wait(self, reason):
        with self.lock:
            if self.active is None:
                raise InputCustodyError("No armed native request for failure custody")
            hard = self.active["hardDeadlineMonotonic"]
            self._begin_cancel(reason)
        self.closed.wait(max(0, hard - time.monotonic()))
        if not self.closed.is_set():
            raise InputCustodyError("Exact driver physical closure unproved within original six seconds")
        if not self.history or not self.history[-1].get("closedInsideOriginalSixSeconds"):
            raise InputCustodyError("Input failed; physical closure exceeded original six seconds")
        raise InputCustodyError("Input failed and exact driver closed inside original six seconds")

    def assert_native_child_allowed(self):
        # The inherited observer also calls run() in its failure finally block.
        # No diagnostic capture or subsequent input may race uncertain cleanup.
        if self.failed and not self.physical_closed:
            raise InputCustodyError("Native child refused while driver physical closure is unproved")

    def _cancel(self, active):
        record = dict(active, status="FAILED_UNCERTAIN_NO_REPLAY", reason=self.error,
                      driverPID=self.driver["driverPID"], driverBirth=self.driver["driverBirth"],
                      signals=[], physicalChecks=[], nativeAcceptanceClaim=False,
                      sharedProcessGroupsSignalled=[])
        try:
            # Advisory STOP belongs to normal root cleanup. No filesystem
            # write may precede this exact signal and its physical checks.
            # READY is write-once before every driver request loop. A replacement
            # XCTest runner cannot enter input, even if a host attempted respawn.
            if self._require_driver() is not None:
                pid = self.driver["driverPID"]
                os.kill(pid, signal.SIGKILL)
                record["signals"].append({"pid": pid, "signal": "SIGKILL",
                                          "atMonotonic": time.monotonic()})
            absent = 0
            while time.monotonic() < active["hardDeadlineMonotonic"]:
                # After the one authorized signal, only physical identity is
                # observed. A dying process can lose its executable path while
                # still enumerated; it is not absent until public PID metadata
                # is absent twice. This grants no further signal or input.
                identity = self.identity_reader(self.driver["driverPID"])
                if identity is not None:
                    expected = self.driver["driverBirth"]
                    if identity["birth"] != [expected["seconds"], expected["microseconds"]]:
                        raise InputCustodyError("Replacement PID observed during physical closure; never signal it")
                check = {"atMonotonic": time.monotonic(), "driverAbsent": identity is None}
                record["physicalChecks"].append(check)
                absent = absent + 1 if identity is None else 0
                if absent == 2:
                    break
                time.sleep(min(.025, max(0, active["hardDeadlineMonotonic"] - time.monotonic())))
            record["closedInsideOriginalSixSeconds"] = (
                absent == 2 and time.monotonic() <= active["hardDeadlineMonotonic"])
        except BaseException as error:
            record["closureError"] = repr(error)
            record["closedInsideOriginalSixSeconds"] = False
        finally:
            record["finishedMonotonic"] = time.monotonic()
            self.physical_closed = record["closedInsideOriginalSixSeconds"]
            self.history.append(record)
            try:
                self._write_once("%02d.ROOT-INPUT-CANCELLATION.json" % active["sequence"], record)
            finally:
                # Closed means the bounded cancellation protocol terminated;
                # the receipt explicitly distinguishes actual closure failure.
                self.closed.set()

    def _watch(self):
        while not self.shutdown.is_set():
            with self.lock:
                active = self.active
                failure = self.failed
                if active is not None:
                    if self.abort.is_set() and not failure:
                        self._begin_cancel("Original resource/work guard stopped active native input")
                        failure = True
                    remaining = active["inputDeadlineMonotonic"] - time.monotonic()
                    if remaining <= 0:
                        self._begin_cancel("Native input cutoff expired")
                        failure = True
                else:
                    remaining = .05
            if active is not None and failure:
                self._cancel(active)
                return
            self.changed.wait(min(.025, max(0, remaining)))
            self.changed.clear()

    def stop_watcher(self):
        with self.lock:
            if self.active is not None and not self.closed.is_set():
                self._begin_cancel("Root controller stopped with a pending native request")
        if self.active is not None and not self.closed.is_set():
            self.closed.wait(max(0, min(self.hard_deadline,
                                       self.active["hardDeadlineMonotonic"]) - time.monotonic()))
        self.shutdown.set()
        self.changed.set()
        self.thread.join(timeout=max(0, min(1.0, self.hard_deadline - time.monotonic())))
        return {"failed": self.failed, "error": self.error, "history": self.history,
                "watcherAlive": self.thread.is_alive()}
