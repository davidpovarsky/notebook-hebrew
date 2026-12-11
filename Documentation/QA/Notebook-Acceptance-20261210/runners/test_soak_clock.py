#!/usr/bin/env python3
"""Focused controls for the actual Darwin 3.9 cross-observer clock defect."""
from pathlib import Path
import tempfile
import types
import unittest
from unittest import mock

import mac_soak_observer as adapter
from soak_protocol import (NS, accrue_observation, atomic_json, continue_state,
                           fresh_state, read_json)

IDENTITY = {"pid": 123, "processStartAbsoluteTicks": 9001,
            "executable": "/synthetic/Notebook", "bundle": "isolated.synthetic",
            "library": "/synthetic/library"}


class SharedClockControls(unittest.TestCase):
    def test_read_uses_posix_boot_clock_without_process_local_fallback(self):
        with mock.patch.object(adapter.time, "clock_gettime_ns", return_value=7000*NS) as call:
            with mock.patch.object(adapter.time, "monotonic_ns", side_effect=AssertionError("local origin")):
                self.assertEqual(adapter.observer_clock_ns(), 7000*NS)
        call.assert_called_once_with(adapter.time.CLOCK_MONOTONIC)

    def test_missing_or_failing_shared_api_refuses_instead_of_local_fallback(self):
        for error in [AttributeError("missing"), OSError("unsupported")]:
            with self.subTest(error=type(error).__name__):
                with mock.patch.object(adapter.time, "clock_gettime_ns", side_effect=error):
                    with mock.patch.object(adapter.time, "monotonic_ns", side_effect=AssertionError("fallback")):
                        with self.assertRaisesRegex(RuntimeError, "NO_LOCAL_FALLBACK"):
                            adapter.observer_clock_ns()

    def test_invalid_clock_values_are_never_persisted(self):
        for value in [0, -1, True, 1.5, None]:
            with self.subTest(value=value):
                with mock.patch.object(adapter.time, "clock_gettime_ns", return_value=value):
                    with self.assertRaisesRegex(RuntimeError, "INVALID_SHARED"):
                        adapter.observer_clock_ns()

    def test_real_offer_deadline_uses_shared_start_and_preserves_closure_reserve(self):
        with tempfile.TemporaryDirectory() as directory:
            obj = adapter.Observer.__new__(adapter.Observer)
            obj.root = Path(directory)
            obj.attempt = obj.root / "observer-01"
            obj.attempt.mkdir()
            obj.identity, obj.contract_sha = IDENTITY, "c"*64
            obj.observer_id, obj.start_ns = "observer-01", 7000*NS
            # A different process-local origin must have no effect on the offer.
            obj.hard_deadline = 1
            obj.args = types.SimpleNamespace(successor="observer-02")
            state = fresh_state(obj.contract_sha, IDENTITY, {}, "start", "end", started_ns=7000*NS)
            obj.journal = types.SimpleNamespace(snapshot=lambda: state)
            obj.event = mock.Mock()
            self.assertFalse(obj.handoff())
            offer = read_json(obj.attempt / "HANDOFF-OFFER.json")
            self.assertEqual(offer["handoffDeadlineMonotonicNanoseconds"], (7000+3540)*NS)
            self.assertEqual(offer["monotonicClockDomain"], adapter.CLOCK_DOMAIN)

    def test_legacy_process_local_offer_refused_before_native_lookup(self):
        with tempfile.TemporaryDirectory() as directory:
            obj = adapter.Observer.__new__(adapter.Observer)
            obj.root = Path(directory)
            previous = obj.root / "observer-01"
            previous.mkdir()
            offer = previous / "HANDOFF-OFFER.json"
            digest = atomic_json(offer, {"monotonicClockDomain": "old-process-local"})
            obj.args = types.SimpleNamespace(attach_offer=str(offer), offer_sha256=digest)
            obj.current_identity = mock.Mock(side_effect=AssertionError("native lookup"))
            with self.assertRaisesRegex(RuntimeError, "CLOCK_DOMAIN_MISMATCH"):
                obj.attach()
            obj.current_identity.assert_not_called()

    def test_new_process_origin_cannot_add_handoff_gap_to_observed_duration(self):
        state = fresh_state("c"*64, IDENTITY, {}, "start", "end", started_ns=7000*NS)
        state["monotonicClockDomain"] = adapter.CLOCK_DOMAIN
        def sample(seconds):
            with mock.patch.object(adapter.time, "clock_gettime_ns", return_value=seconds*NS):
                with mock.patch.object(adapter.time, "monotonic_ns", return_value=1):
                    return {"monotonicNanoseconds": adapter.observer_clock_ns(), "valid": True,
                            "identity": IDENTITY}
        accrue_observation(state, sample(7001), 10*NS)
        accrue_observation(state, sample(7003), 10*NS)
        incoming = continue_state(state, "c"*64, IDENTITY,
                                  parent_receipt_sha="a"*64, observer_id="observer-02")
        accrue_observation(incoming, sample(7012), 10*NS)
        self.assertEqual(incoming["observedNanoseconds"], 2*NS)
        self.assertEqual(incoming["gaps"][-1]["excludedNanoseconds"], 9*NS)
        accrue_observation(incoming, sample(7014), 10*NS)
        self.assertEqual(incoming["observedNanoseconds"], 4*NS)

    def test_phase_wall_cap_preserves_closure_and_never_grants_another_hour(self):
        obj = adapter.Observer.__new__(adapter.Observer)
        obj.hard_deadline = 4600
        obj.journal = types.SimpleNamespace(state={"campaignDeadlineMonotonicNanoseconds": 8000*NS})
        with mock.patch.object(adapter, "observer_clock_ns", return_value=7900*NS):
            with mock.patch.object(adapter.time, "monotonic", return_value=1000):
                obj.bind_phase_deadline()
        self.assertEqual(obj.hard_deadline, 1100)
        self.assertEqual(obj.deadline, 1040)
        with mock.patch.object(adapter, "observer_clock_ns", return_value=7950*NS):
            with mock.patch.object(adapter.time, "monotonic", return_value=1000):
                with self.assertRaisesRegex(RuntimeError, "NO_ACTIVE_ALLOWANCE"):
                    obj.bind_phase_deadline()

    def test_phase_offer_caps_shared_deadline_at_original_phase_closure_reserve(self):
        with tempfile.TemporaryDirectory() as directory:
            obj = adapter.Observer.__new__(adapter.Observer)
            obj.root = Path(directory)
            obj.attempt = obj.root / "observer-03"
            obj.attempt.mkdir()
            obj.identity, obj.contract_sha = IDENTITY, "c"*64
            obj.observer_id, obj.start_ns = "observer-03", 14000*NS
            obj.hard_deadline = 1
            obj.args = types.SimpleNamespace(successor="observer-04")
            state = fresh_state(obj.contract_sha, IDENTITY, {}, "start", "end", started_ns=7000*NS)
            obj.journal = types.SimpleNamespace(snapshot=lambda: state)
            obj.event = mock.Mock()
            self.assertFalse(obj.handoff())
            offer = read_json(obj.attempt / "HANDOFF-OFFER.json")
            self.assertEqual(offer["handoffDeadlineMonotonicNanoseconds"], (7000+7440-60)*NS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
