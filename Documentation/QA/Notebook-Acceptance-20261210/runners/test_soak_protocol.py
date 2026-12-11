#!/usr/bin/env python3
"""Linux source/ownership controls. These tests provide ZERO Mac soak credit."""
import copy
from datetime import datetime as RealDateTime, timezone as RealTimezone
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from soak_protocol import (NS, PHASES, PHASE_STATUS, Journal, accrue_observation, atomic_json, checked_json,
                           check_identity, continue_state, digest_bytes, digest_json,
                           fresh_state, phase_reference, qualification, read_json, validate_handoff,
                           validate_phase_transfer_result)
from mac_soak_observer import Observer, campaign_contract, observer_clock_ns, validate_plan

IDENTITY = {"pid": 421, "processStartAbsoluteTicks": 123456789,
            "executable": "/fixture/Notebook.app/Contents/MacOS/Notebook",
            "bundle": "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0", "library": "/fixture/isolated-library"}


def state():
    return fresh_state("a"*64, copy.deepcopy(IDENTITY), {"en.md": "English\n", "he.md": "עברית\n"},
                       "2026-12-11T00:00:00+00:00", "2026-12-11T02:04:00+00:00")


def sample(seconds, valid=True, identity=None):
    return {"monotonicNanoseconds": int(seconds*NS), "valid": valid,
            "identity": copy.deepcopy(identity or IDENTITY), "at": "test-only"}


class ObservationControls(unittest.TestCase):
    def test_first_readiness_observation_does_not_credit_startup(self):
        value = state()
        accrue_observation(value, sample(180), 10*NS)
        self.assertEqual(value["observedNanoseconds"], 0)
        accrue_observation(value, sample(182), 10*NS)
        self.assertEqual(value["observedNanoseconds"], 2*NS)

    def test_dropped_interval_is_excluded_and_next_good_interval_resumes(self):
        value = state()
        for seconds in [0, 2, 16, 18]:
            accrue_observation(value, sample(seconds), 10*NS)
        self.assertEqual(value["observedNanoseconds"], 4*NS)
        self.assertEqual(value["gaps"][0]["excludedNanoseconds"], 14*NS)

    def test_invalid_samples_exclude_whole_gap_from_last_valid_observation(self):
        value = state()
        for item in [sample(0), sample(2), sample(4, False), sample(6, False), sample(8), sample(10)]:
            accrue_observation(value, item, 10*NS)
        self.assertEqual(value["observedNanoseconds"], 4*NS)
        self.assertEqual(value["gaps"][0]["excludedNanoseconds"], 6*NS)

    def test_same_pid_reused_with_new_start_identity_is_rejected(self):
        value = state()
        accrue_observation(value, sample(0), 10*NS)
        reused = dict(IDENTITY, processStartAbsoluteTicks=123456790)
        with self.assertRaisesRegex(ValueError, "LIFETIME_CHANGED"):
            accrue_observation(value, sample(2, identity=reused), 10*NS)
        self.assertEqual(value["observedNanoseconds"], 0)

    def test_wrong_library_cannot_inherit_accepted_app_identity(self):
        with self.assertRaisesRegex(ValueError, "LIFETIME_CHANGED"):
            check_identity(IDENTITY, dict(IDENTITY, library="/fixture/another-library"))

    def test_backward_or_duplicate_sample_cannot_double_count(self):
        value = state()
        accrue_observation(value, sample(10), 10*NS)
        for seconds in [10, 9]:
            with self.assertRaisesRegex(ValueError, "NON_MONOTONIC"):
                accrue_observation(value, sample(seconds), 10*NS)

    def test_handoff_gap_is_explicit_even_when_same_pid_survives(self):
        value = state()
        accrue_observation(value, sample(0), 10*NS)
        accrue_observation(value, sample(2), 10*NS)
        successor = continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="observer-02")
        accrue_observation(successor, sample(5), 10*NS)
        accrue_observation(successor, sample(7), 10*NS)
        self.assertEqual(successor["observedNanoseconds"], 4*NS)
        self.assertEqual(successor["gaps"][0]["excludedNanoseconds"], 3*NS)
        self.assertEqual(successor["gaps"][0]["reason"], "EXPLICIT_FINITE_OBSERVER_HANDOFF")


class DurableActionControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.journal = Journal(self.root, state(), "observer-01")
        self.journal.persist()

    def tearDown(self):
        self.temp.cleanup()

    def test_selection_without_native_dispatch_ack_is_not_verified_or_counted(self):
        action = self.journal.begin_action("save", file="en.md")
        self.assertEqual(read_json(self.root/"STATE.json")["counts"]["actionsSelected"], 1)
        self.assertEqual(self.journal.state["counts"]["actionsDispatched"], 0)
        with self.assertRaisesRegex(ValueError, "PROOF_DOES_NOT_MATCH"):
            self.journal.finish_action(action, fakeProof="no dispatch was acknowledged")
        self.assertEqual(self.journal.state["counts"]["actionsVerified"], 0)

    def test_uncertain_action_survives_reload_and_cannot_be_replayed(self):
        action = self.journal.begin_action("edit", file="en.md")
        self.journal.dispatched(action)
        recovered = Journal(self.root, read_json(self.root/"STATE.json"), "observer-02")
        with self.assertRaisesRegex(ValueError, "NO_REPLAY"):
            recovered.begin_action("edit", file="en.md")
        with self.assertRaisesRegex(ValueError, "EXPLICIT_RECONCILIATION"):
            continue_state(recovered.state, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="observer-02")
        self.assertEqual(recovered.state["counts"]["actionsVerified"], 0)

    def test_native_proof_is_bound_to_one_exact_action_id(self):
        action = self.journal.begin_action("open")
        self.journal.dispatched(action)
        with self.assertRaises(ValueError):
            self.journal.finish_action("wrong-id", fileSHA256="f"*64)
        self.journal.finish_action(action, fileSHA256="f"*64, elapsedNanoseconds=1)
        with self.assertRaises(ValueError):
            self.journal.finish_action(action, fileSHA256="f"*64, elapsedNanoseconds=1)
        self.assertEqual(self.journal.state["counts"]["actionsVerified"], 1)

    def test_unsaved_edit_is_not_a_clean_handoff_boundary(self):
        value = state()
        value["pendingEdits"]["en.md"] = {"expectedBodySHA256": "c"*64}
        with self.assertRaisesRegex(ValueError, "EXPLICIT_RECONCILIATION"):
            continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="observer-02")
        self.assertFalse(qualification(value)["cleanActionBoundary"])

    def test_pre_dispatch_evidence_failure_never_executes_the_action(self):
        native_calls = []
        with mock.patch("soak_protocol.os.fsync", side_effect=OSError("disk refused")):
            with self.assertRaises(OSError):
                self.journal.begin_action("edit")
                native_calls.append("would have changed a document")
        self.assertEqual(native_calls, [])

    def test_failed_observer_cannot_be_renamed_a_successful_continuation(self):
        value = state()
        value["counts"]["verificationFailures"] = 1
        with self.assertRaisesRegex(ValueError, "FAILED_OBSERVER"):
            continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="observer-02")


class HandoffControls(unittest.TestCase):
    def offer_ready(self):
        offer = {"observerID": "observer-01", "successorObserverID": "observer-02",
                 "phase": "2h", "successorPhase": "2h", "phaseParentReceipt": None,
                 "contractSHA256": "a"*64, "identity": IDENTITY,
                 "handoffDeadlineMonotonicNanoseconds": 100*NS, "unresolvedAction": None, "pendingEdits": {}}
        ready = {"observerID": "observer-02", "contractSHA256": "a"*64,
                 "phase": "2h", "phaseParentReceipt": None,
                 "identity": IDENTITY, "offerSHA256": digest_json(offer)}
        return offer, ready

    def test_actual_successor_must_bind_exact_offer_and_contract(self):
        offer, ready = self.offer_ready()
        validate_handoff(offer, ready, current_contract="a"*64, current_identity=IDENTITY, now_ns=99*NS)
        for key, wrong in [("offerSHA256", "z"*64), ("observerID", "observer-03"), ("contractSHA256", "c"*64)]:
            with self.subTest(field=key), self.assertRaises(ValueError):
                validate_handoff(offer, dict(ready, **{key: wrong}), current_contract="a"*64,
                                 current_identity=IDENTITY, now_ns=99*NS)

    def test_expired_offer_cannot_resurrect_abandoned_app_ownership(self):
        offer, ready = self.offer_ready()
        with self.assertRaisesRegex(ValueError, "DEADLINE_EXPIRED"):
            validate_handoff(offer, ready, current_contract="a"*64, current_identity=IDENTITY, now_ns=100*NS)

    def test_same_observer_receipt_cannot_be_consumed_twice(self):
        value = continue_state(state(), "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="observer-02")
        with self.assertRaisesRegex(ValueError, "ALREADY_CONSUMED"):
            continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="c"*64, observer_id="observer-02")

    def test_real_os_lock_allows_only_one_writer_process(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)/"runtime.lock"
            mutation = Path(name)/"mutation"
            with path.open("a+") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                code = ("import fcntl,pathlib,sys\n"
                        "f=open(sys.argv[1],'a+')\n"
                        "try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)\n"
                        "except BlockingIOError: raise SystemExit(23)\n"
                        "pathlib.Path(sys.argv[2]).write_text('owned write')\n")
                refused = subprocess.run([sys.executable, "-c", code, str(path), str(mutation)], capture_output=True)
                self.assertEqual(refused.returncode, 23)
                self.assertFalse(mutation.exists())
                fcntl.flock(lock, fcntl.LOCK_UN)
                accepted = subprocess.run([sys.executable, "-c", code, str(path), str(mutation)], capture_output=True)
                self.assertEqual(accepted.returncode, 0)
                self.assertEqual(mutation.read_text(), "owned write")

    def test_parent_receipt_hash_rejects_tamper_and_exclusive_seal_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)/"SEGMENT.json"
            sealed = atomic_json(path, {"state": state()}, exclusive=True)
            self.assertEqual(checked_json(path, sealed)["state"]["observedNanoseconds"], 0)
            with self.assertRaises(FileExistsError):
                atomic_json(path, {"state": "replacement"}, exclusive=True)
            path.write_text('{"invented":"pass"}')
            with self.assertRaisesRegex(ValueError, "HASH_MISMATCH"):
                checked_json(path, sealed)


class QualificationControls(unittest.TestCase):
    def completed_state(self):
        value = state()
        value["observedNanoseconds"] = 7200*NS
        value["burstsCompleted"] = 24
        for key in ["actionsSelected", "actionsDispatched", "actionsVerified"]:
            value["counts"][key] = 480
        return value

    def test_two_hours_of_wall_time_without_native_action_proofs_is_insufficient(self):
        value = state()
        value["observedNanoseconds"] = 7200*NS
        self.assertFalse(qualification(value)["twoHourPhaseComplete"])

    def test_one_nanosecond_short_never_rounds_up_to_two_hours(self):
        value = self.completed_state()
        value["observedNanoseconds"] -= 1
        self.assertFalse(qualification(value)["twoHourPhaseComplete"])

    def test_verified_two_hour_scope_never_closes_5000_or_eight_twentyfour_hour_gates(self):
        result = qualification(self.completed_state())
        self.assertTrue(result["twoHourPhaseComplete"])
        self.assertFalse(result["campaign5000EventGateComplete"])
        self.assertFalse(result["eightHourPhaseComplete"])
        self.assertFalse(result["twentyFourHourPhaseComplete"])

    def test_large_component_operation_count_is_not_imported_as_native_work(self):
        value = state()
        value["historicalComponentOperations"] = 90048
        value["observedNanoseconds"] = 7200*NS
        self.assertFalse(qualification(value)["twoHourPhaseComplete"])
        self.assertEqual(qualification(value)["verifiedMeaningfulActions"], 0)


class AdapterClosureControls(unittest.TestCase):
    """Drive the REAL adapter finally/handoff branch; native callbacks are spies."""
    def controller(self, root, outcome):
        obj = Observer.__new__(Observer)
        obj.root, obj.attempt = root, root/"observer-01"
        obj.attempt.mkdir()
        obj.observer_id, obj.identity = "observer-01", IDENTITY
        obj.plan = {"protocolSHA256": "p"*64, "agentID": "source-control-only", "phase": "2h"}
        obj.contract_sha, obj.phase_receipt = "a"*64, None
        obj.base = {"appMembers": ["fixed-original-member"], "appBinarySHA256": "d"*64}
        obj.exe, obj.library = IDENTITY["executable"], Path(IDENTITY["library"])
        obj.args = type("Arguments", (), {"attach_offer": None, "successor": "observer-02"})()
        obj.start = time.monotonic()
        obj.start_ns = observer_clock_ns()
        obj.offer_after = obj.start-1
        obj.hard_deadline, obj.deadline = obj.start+3600, obj.start+3540
        obj.peak_rss, obj.pid = 0, IDENTITY["pid"]
        obj.handed_off, obj.transfer_uncertain, obj.released_for_handoff = False, False, False
        obj.owns_app, obj.launch_issued, obj.lock_held = True, True, True
        obj.active_action, obj.monitor_thread = None, None
        obj.done, obj.abort = threading.Event(), threading.Event()
        obj.lease = (root/"runtime.lock").open("a+")
        fcntl.flock(obj.lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        actual_state = state()
        actual_state["campaignDeadlineMonotonicNanoseconds"] = observer_clock_ns()+7440*NS
        obj.journal = Journal(root, actual_state, "observer-01")
        obj.journal.persist()
        obj.counts = obj.journal.state["counts"]
        obj.original_preflight = lambda: None
        obj.initial_start = lambda: None
        obj.observe_resources = lambda: None
        obj.check = lambda: None
        obj.app_identity = lambda: ["fixed-original-member"]
        obj.current_identity = lambda: (IDENTITY, {})
        obj.verify_library = lambda: "c"*64
        closures = []
        obj.final_scope_closure = lambda: (closures.append("normal exact-scope closure") or {"physicallyClosed": True})
        def handoff(target_phase=None):
            if outcome == "missing":
                return False
            obj.unlock()
            obj.released_for_handoff, obj.owns_app = True, False
            if outcome == "accepted":
                obj.handed_off = True
                return True
            raise ValueError("invalid acknowledgement after ownership release")
        obj.handoff = handoff
        return obj, closures

    def test_missing_successor_normally_closes_app_and_never_credits_two_hours(self):
        with tempfile.TemporaryDirectory() as directory:
            obj, closures = self.controller(Path(directory), "missing")
            with mock.patch("mac_soak_observer.dt.datetime") as datetime_mock:
                datetime_mock.now.return_value = RealDateTime(2026, 12, 11, 0, 1, tzinfo=RealTimezone.utc)
                datetime_mock.fromisoformat.side_effect = RealDateTime.fromisoformat
                with mock.patch("builtins.print"):
                    code = obj.execute()
            result = read_json(obj.attempt/"RESULT.json")
            self.assertEqual(code, 0)  # A clean partial stop is not a native PASS.
            self.assertEqual(closures, ["normal exact-scope closure"])
            self.assertEqual(result["status"], "CLOSED_PARTIAL_NO_SUCCESSOR")
            self.assertFalse(result["qualification"]["twoHourPhaseComplete"])

    def test_uncertain_handoff_never_closes_successors_app_without_its_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            obj, closures = self.controller(Path(directory), "unknown")
            original_ledger = (Path(directory)/"STATE.json").read_bytes()
            with mock.patch("mac_soak_observer.dt.datetime") as datetime_mock:
                datetime_mock.now.return_value = RealDateTime(2026, 12, 11, 0, 1, tzinfo=RealTimezone.utc)
                datetime_mock.fromisoformat.side_effect = RealDateTime.fromisoformat
                with mock.patch("builtins.print"):
                    code = obj.execute()
            result = read_json(obj.attempt/"RESULT.json")
            self.assertEqual(code, 1)
            self.assertEqual(closures, [])
            self.assertEqual((Path(directory)/"STATE.json").read_bytes(), original_ledger)
            self.assertEqual(result["status"], "HANDOFF_UNCERTAIN_EXPLICIT_ROOT_RECOVERY_REQUIRED")

class PhaseContinuationControls(unittest.TestCase):
    """Exercise ledger continuity with synthetic states, never native time credit."""
    def completed(self, value=None):
        value = state() if value is None else value
        value["observedNanoseconds"] = value["phaseRequiredObservedNanoseconds"]
        value["burstsCompleted"] = PHASES[value["phase"]]["bursts"]
        for key in ["actionsSelected", "actionsDispatched", "actionsVerified"]:
            value["counts"][key] = value["burstsCompleted"]*20
        value["activeActionNanoseconds"] += 123*NS
        return value

    def seal(self, value, root):
        path = root / ("PHASE-" + value["phase"] + ".json")
        receipt = {"schema": "NotebookMacSoakPhaseReceipt.v1",
                   "status": "OBSERVED_PHASE_COMPLETE_PENDING_OWNERSHIP_DISPOSITION",
                   "phase": value["phase"], "contractSHA256": value["contractSHA256"],
                   "identity": copy.deepcopy(IDENTITY), "state": copy.deepcopy(value)}
        sha = atomic_json(path, receipt, exclusive=True)
        reference = phase_reference(value["phase"], str(path), sha)
        value["phaseReceipts"].append(reference)
        return reference, checked_json(path, sha)

    def advance(self, value, root, phase, name, *, accepted_ns=7300*NS):
        reference, receipt = self.seal(value, root)
        continued = continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64,
                                   observer_id=name, phase=phase, parent_phase_reference=reference,
                                   parent_phase_receipt=receipt, accepted_ns=accepted_ns)
        return continued, reference, receipt

    def test_two_eight_twentyfour_preserve_cohort_and_exact_parent_receipts(self):
        with tempfile.TemporaryDirectory() as name:
            value = self.completed()
            original_bodies = copy.deepcopy(value["expectedBodies"])
            eight, two_ref, _ = self.advance(value, Path(name), "8h", "eight-01")
            self.assertEqual(eight["observedNanoseconds"], 7200*NS)
            self.assertEqual(eight["phaseRequiredObservedNanoseconds"], 28800*NS)
            self.assertEqual(eight["campaignDeadlineMonotonicNanoseconds"], 29040*NS)
            self.assertTrue(qualification(eight)["twoHourPhaseComplete"])
            self.assertFalse(qualification(eight)["eightHourPhaseComplete"])
            self.assertEqual(eight["phaseParentReceipt"], two_ref)
            twentyfour, eight_ref, _ = self.advance(self.completed(eight), Path(name), "24h",
                                                  "twentyfour-01", accepted_ns=28900*NS)
            self.assertEqual(twentyfour["phaseRequiredObservedNanoseconds"], 86400*NS)
            self.assertEqual(twentyfour["campaignDeadlineMonotonicNanoseconds"], 86640*NS)
            self.assertEqual(twentyfour["phaseParentReceipt"], eight_ref)
            self.assertEqual(twentyfour["identity"], IDENTITY)
            self.assertEqual(twentyfour["expectedBodies"], original_bodies)
            self.assertEqual(twentyfour["campaignStartedMonotonicNanoseconds"], 0)
            qualified = qualification(self.completed(twentyfour))
            self.assertTrue(qualified["twentyFourHourPhaseComplete"])
            self.assertTrue(qualified["campaign5000EventGateComplete"])
            self.assertEqual(qualified["verifiedMeaningfulActions"], 5760)
            self.assertEqual(qualified["phaseCounts"]["actionsVerified"], 3840)
            self.assertEqual(qualified["phaseObservedSeconds"], 57600)
            self.assertEqual(qualified["phaseActiveActionSeconds"], 123)

    def test_prior_phase_overshoot_never_shortens_next_six_hours(self):
        with tempfile.TemporaryDirectory() as name:
            value = self.completed()
            value["observedNanoseconds"] += 2
            eight, _, _ = self.advance(value, Path(name), "8h", "eight-01")
            self.completed(eight)
            eight["observedNanoseconds"] -= 1
            self.assertFalse(qualification(eight)["eightHourPhaseComplete"])
            eight["observedNanoseconds"] += 1
            self.assertTrue(qualification(eight)["eightHourPhaseComplete"])

    def test_new_phase_cannot_use_missing_changed_or_skipped_parent(self):
        with tempfile.TemporaryDirectory() as name:
            value = self.completed()
            ref, receipt = self.seal(value, Path(name))
            args = {"parent_receipt_sha": "b"*64, "observer_id": "next-01",
                    "phase": "8h", "parent_phase_reference": ref,
                    "parent_phase_receipt": receipt, "accepted_ns": 7300*NS}
            for change in [{"parent_phase_receipt": None},
                           {"parent_phase_reference": dict(ref, sha256="0"*64)},
                           {"phase": "24h"}]:
                with self.subTest(change=change), self.assertRaises(ValueError):
                    continue_state(value, "a"*64, IDENTITY, **dict(args, **change))
            changed = copy.deepcopy(receipt)
            changed["state"]["expectedBodies"]["en.md"] = "unrecorded write"
            with self.assertRaisesRegex(ValueError, "STATE_CHANGED"):
                continue_state(value, "a"*64, IDENTITY, **dict(args, parent_phase_receipt=changed))
            with self.assertRaisesRegex(ValueError, "LIFETIME_CHANGED"):
                continue_state(value, "a"*64, dict(IDENTITY, processStartAbsoluteTicks=9), **args)

    def test_sealed_phase_cannot_restart_as_same_phase_or_replay_pending_write(self):
        with tempfile.TemporaryDirectory() as name:
            value = self.completed()
            ref, receipt = self.seal(value, Path(name))
            with self.assertRaisesRegex(ValueError, "SEALED_PHASE"):
                continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="same-01")
            value["pendingEdits"]["en.md"] = {"token": "unknown"}
            with self.assertRaisesRegex(ValueError, "EXPLICIT_RECONCILIATION"):
                continue_state(value, "a"*64, IDENTITY, parent_receipt_sha="b"*64, observer_id="eight-01",
                               phase="8h", parent_phase_reference=ref, parent_phase_receipt=receipt,
                               accepted_ns=7300*NS)

    def test_cross_phase_and_observer_gaps_are_excluded_without_resetting_counts(self):
        with tempfile.TemporaryDirectory() as name:
            value = self.completed()
            value["lastSampleNanoseconds"] = 7210*NS
            value["lastValidSample"] = sample(7210)
            eight, ref, _ = self.advance(value, Path(name), "8h", "eight-01")
            accrue_observation(eight, sample(7310), 10*NS)
            accrue_observation(eight, sample(7312), 10*NS)
            self.assertEqual(eight["observedNanoseconds"], 7202*NS)
            self.assertEqual(eight["gaps"][-1]["excludedNanoseconds"], 100*NS)
            next_observer = continue_state(eight, "a"*64, IDENTITY, parent_receipt_sha="c"*64,
                                          observer_id="eight-02", phase="8h", parent_phase_reference=ref)
            accrue_observation(next_observer, sample(7316), 10*NS)
            self.assertEqual(next_observer["observedNanoseconds"], 7202*NS)
            self.assertEqual(next_observer["counts"]["actionsVerified"], 480)
            with self.assertRaisesRegex(ValueError, "PARENT_RECEIPT_CHANGED"):
                continue_state(eight, "a"*64, IDENTITY, parent_receipt_sha="d"*64,
                               observer_id="eight-wrong", phase="8h")

    def test_sealed_two_hours_survive_a_later_failed_phase_without_eight_hour_credit(self):
        with tempfile.TemporaryDirectory() as name:
            eight, _, _ = self.advance(self.completed(), Path(name), "8h", "eight-01")
            eight["counts"]["actionsFailed"] += 1
            result = qualification(eight)
            self.assertTrue(result["twoHourPhaseComplete"])
            self.assertFalse(result["eightHourPhaseComplete"])
            self.assertFalse(result["campaign5000EventGateComplete"])

    def test_twentyfour_hours_without_actual_event_gate_never_pass(self):
        with tempfile.TemporaryDirectory() as name:
            eight, _, _ = self.advance(self.completed(), Path(name), "8h", "eight-01")
            value, _, _ = self.advance(self.completed(eight), Path(name), "24h", "day-01",
                                       accepted_ns=28900*NS)
            self.completed(value)
            value["observedNanoseconds"] -= 1
            self.assertFalse(qualification(value)["twentyFourHourPhaseComplete"])
            value["observedNanoseconds"] += 1
            value["counts"].update(actionsSelected=4999, actionsDispatched=4999, actionsVerified=4999)
            self.assertFalse(qualification(value)["twentyFourHourPhaseComplete"])
            self.assertFalse(qualification(value)["campaign5000EventGateComplete"])

    def test_verified_action_elapsed_only_is_accounted_not_selection_or_wait(self):
        with tempfile.TemporaryDirectory() as name:
            journal = Journal(Path(name), state(), "observer-01")
            action = journal.begin_action("open")
            journal.dispatched(action)
            self.assertEqual(journal.state["activeActionNanoseconds"], 0)
            with self.assertRaisesRegex(ValueError, "ACTION_ELAPSED"):
                journal.finish_action(action, fileSHA256="f"*64)
            journal.finish_action(action, elapsedNanoseconds=12345, fileSHA256="f"*64)
            self.assertEqual(journal.state["activeActionNanoseconds"], 12345)
            self.assertEqual(journal.state["observedNanoseconds"], 0)

    def test_phase_transfer_requires_final_exact_live_owner_result(self):
        reference = phase_reference("2h", "/campaign/phase-end/PHASE-2h.json", "c"*64)
        result = {"status": PHASE_STATUS["2h"], "phaseReceipt": reference,
                  "handedOff": True, "transferUncertain": False, "originalAppMembersExactAfter": True,
                  "phaseSuccessorObserverID": "eight-01", "state": {"identity": IDENTITY}}
        validate_phase_transfer_result(result, reference, IDENTITY, "eight-01")
        for change in [{"handedOff": False}, {"transferUncertain": True},
                       {"status": "RUNNING"}, {"phaseSuccessorObserverID": "wrong"},
                       {"phaseReceipt": dict(reference, sha256="d"*64)}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_phase_transfer_result(dict(result, **change), reference, IDENTITY, "eight-01")

    def test_offer_cannot_sneak_in_a_different_phase_or_parent(self):
        reference = phase_reference("2h", "/campaign/phase-end/PHASE-2h.json", "c"*64)
        offer, ready = HandoffControls().offer_ready()
        offer.update(successorPhase="8h", phaseParentReceipt=reference)
        ready.update(phase="8h", phaseParentReceipt=reference, offerSHA256=digest_json(offer))
        validate_handoff(offer, ready, current_contract="a"*64, current_identity=IDENTITY, now_ns=99*NS)
        for change in [{"phase": "24h"}, {"phaseParentReceipt": None}]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "PHASE_OR_PARENT"):
                validate_handoff(offer, dict(ready, **change), current_contract="a"*64,
                                 current_identity=IDENTITY, now_ns=99*NS)

    def test_prepared_phases_require_fresh_admission_and_one_fixed_contract(self):
        original = read_json(Path(__file__).with_name("mac-soak-finite.prepared.json"))
        base = {"appMembers": ["fixed-original-member"]}
        hashes = []
        for phase, spec in PHASES.items():
            plan = dict(original, phase=phase, observedSecondsRequired=spec["observedSeconds"],
                        campaignWallSeconds=spec["wallSeconds"], plannedBursts=spec["bursts"],
                        newDiskForecastBytes=original["phaseDiskBudgetBytes"][phase])
            hashes.append(campaign_contract(plan, base))
            with self.assertRaisesRegex(ValueError, "NOT_ADMITTED"):
                validate_plan(plan)
        self.assertEqual(len(set(hashes)), 1)
        self.assertNotEqual(hashes[0], campaign_contract(dict(original, libraryPath="/another-library"), base))
        self.assertNotEqual(hashes[0], campaign_contract(dict(original, ownRSSLimitBytes=2**31), base))

    def test_later_phase_can_never_launch_a_fresh_app(self):
        obj = Observer.__new__(Observer)
        obj.plan = {"phase": "8h"}
        obj.acquire, obj.launch = mock.Mock(), mock.Mock()
        with self.assertRaisesRegex(RuntimeError, "SAME_LIVE_PROCESS"):
            obj.initial_start()
        obj.acquire.assert_not_called()
        obj.launch.assert_not_called()


class PhaseAdapterControls(unittest.TestCase):
    def phase_controller(self, root, outcome):
        obj, closures = AdapterClosureControls().controller(root, outcome)
        value = QualificationControls().completed_state()
        value["campaignDeadlineMonotonicNanoseconds"] = observer_clock_ns()+240*NS
        obj.journal.state = value
        obj.journal.persist()
        obj.counts = value["counts"]
        return obj, closures

    def test_completed_phase_without_admitted_successor_normally_closes_and_seals(self):
        with tempfile.TemporaryDirectory() as name:
            obj, closures = self.phase_controller(Path(name), "missing")
            with mock.patch("builtins.print"):
                self.assertEqual(obj.execute(), 0)
            result = read_json(obj.attempt/"RESULT.json")
            self.assertEqual(result["status"], PHASE_STATUS["2h"])
            self.assertEqual(result["phaseOwnershipDisposition"], "NORMALLY_CLOSED_NO_CONTINUATION")
            self.assertEqual(closures, ["normal exact-scope closure"])
            receipt = checked_json(result["phaseReceipt"]["path"], result["phaseReceipt"]["sha256"])
            self.assertEqual(receipt["state"]["observedNanoseconds"], 7200*NS)
            self.assertFalse(result["qualification"]["eightHourPhaseComplete"])

    def test_completed_phase_handoff_preserves_app_instead_of_forced_two_hour_close(self):
        with tempfile.TemporaryDirectory() as name:
            obj, closures = self.phase_controller(Path(name), "accepted")
            with mock.patch("builtins.print"):
                self.assertEqual(obj.execute(), 0)
            result = read_json(obj.attempt/"RESULT.json")
            self.assertEqual(result["status"], PHASE_STATUS["2h"])
            self.assertEqual(result["phaseOwnershipDisposition"], "HANDED_OFF_LIVE_SAME_PROCESS")
            self.assertEqual(result["phaseSuccessorObserverID"], "observer-02")
            self.assertIsNone(result["physicalClosure"])
            self.assertEqual(closures, [])

    def test_phase_transfer_uncertainty_never_claims_acceptance_or_closes_new_owner(self):
        with tempfile.TemporaryDirectory() as name:
            obj, closures = self.phase_controller(Path(name), "unknown")
            with mock.patch("builtins.print"):
                self.assertEqual(obj.execute(), 1)
            result = read_json(obj.attempt/"RESULT.json")
            self.assertEqual(result["status"], "HANDOFF_UNCERTAIN_EXPLICIT_ROOT_RECOVERY_REQUIRED")
            self.assertEqual(closures, [])
            self.assertEqual(result["nativeAcceptance"], "NOT_COMPLETE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
