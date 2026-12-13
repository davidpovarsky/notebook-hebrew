#!/usr/bin/env python3
"""Finite phase-budget controls on Linux. ZERO native or elapsed soak credit."""
import copy
from pathlib import Path
import tempfile
import threading
import types
import unittest
from unittest import mock

import mac_soak_observer as adapter
from soak_protocol import (NS, continue_state, digest_json, fresh_state,
                           read_json, validate_handoff)

FILES = {"2h": "mac-soak-finite.prepared.json",
         "8h": "mac-soak-finite-8h.prepared.json",
         "24h": "mac-soak-finite-24h.prepared.json"}
CAPS = {"2h": 134217728, "8h": 536870912, "24h": 1610612736}
LEGACY_CONTRACT = "9436ab31fd9c3d3b2ca91578cc37883e5d305848128eb2bfce3df0f377de569e"
IDENTITY = {"pid": 421, "processStartAbsoluteTicks": 123456789,
            "executable": "/synthetic/Notebook", "bundle": "isolated.synthetic",
            "library": "/synthetic/fresh-library"}


def plan(phase="2h"):
    return read_json(Path(__file__).with_name(FILES[phase]))


class PhaseDiskBudgetControls(unittest.TestCase):
    def test_each_prepared_phase_derives_exact_approved_cap(self):
        for phase, cap in CAPS.items():
            with self.subTest(phase=phase):
                value = plan(phase)
                self.assertEqual(value["phaseDiskBudgetBytes"], CAPS)
                self.assertEqual(adapter.phase_disk_budget(value), cap)
                with self.assertRaisesRegex(ValueError, "NOT_ADMITTED"):
                    adapter.validate_plan(value)

    def test_wrong_active_cap_is_refused_even_if_other_phase_allows_it(self):
        for phase, cap in CAPS.items():
            for wrong in [cap-1, cap+1, True, float(cap),
                          CAPS["24h"] if phase != "24h" else CAPS["2h"]]:
                with self.subTest(phase=phase, wrong=wrong):
                    value = plan(phase)
                    value["newDiskForecastBytes"] = wrong
                    with self.assertRaisesRegex(ValueError, "ACTIVE_PHASE_DISK_CAP_MISMATCH"):
                        adapter.validate_plan(value)
                    with self.assertRaisesRegex(ValueError, "ACTIVE_PHASE_DISK_CAP_MISMATCH"):
                        adapter.campaign_contract(value, {"appMembers": []})

    def test_any_schedule_change_is_refused_before_admission(self):
        original = plan()
        candidates = []
        for phase in CAPS:
            for wrong in [CAPS[phase]+1, float(CAPS[phase]), True]:
                changed = copy.deepcopy(CAPS)
                changed[phase] = wrong
                candidates.append(changed)
        candidates += [None, {}, {"2h": CAPS["2h"]}, dict(CAPS, extra=123)]
        for schedule in candidates:
            with self.subTest(schedule=schedule):
                value = dict(original, phaseDiskBudgetBytes=schedule)
                with self.assertRaisesRegex(ValueError, "APPROVED_FINITE_PHASE_DISK_SCHEDULE_REQUIRED"):
                    adapter.validate_plan(value)

    def test_all_legitimate_phases_share_one_schedule_bound_contract(self):
        base = {"appMembers": ["unchanged-original-member"]}
        contracts = []
        for phase in CAPS:
            value = plan(phase)
            contracts.append(adapter.campaign_contract(value, base))
            admitted = dict(value, rootGUIAdmitted=True,
                            rootAdmissionAtUTC="synthetic-source-control",
                            rootAdmissionReference="synthetic-source-control",
                            peerRAMGrowthBytes=123, peerDiskGrowthBytes=456)
            self.assertEqual(contracts[-1], adapter.campaign_contract(admitted, base))
        self.assertEqual(len(set(contracts)), 1)
        self.assertNotEqual(contracts[0], LEGACY_CONTRACT)
        self.assertNotEqual(contracts[0], adapter.campaign_contract(
            dict(plan(), evidenceRoot="/synthetic/different-campaign"), base))

    def test_wrong_contract_and_old_partial_chain_cannot_attach(self):
        contract = adapter.campaign_contract(plan(), {"appMembers": []})
        offer = {"observerID": "two-end", "successorObserverID": "eight-01",
                 "phase": "2h", "successorPhase": "2h", "phaseParentReceipt": None,
                 "contractSHA256": LEGACY_CONTRACT, "identity": IDENTITY,
                 "handoffDeadlineMonotonicNanoseconds": 100*NS,
                 "unresolvedAction": None, "pendingEdits": {}}
        ready = {"observerID": "eight-01", "phase": "2h", "phaseParentReceipt": None,
                 "contractSHA256": contract, "identity": IDENTITY,
                 "offerSHA256": digest_json(offer)}
        with self.assertRaisesRegex(ValueError, "HANDOFF_CONTRACT_MISMATCH"):
            validate_handoff(offer, ready, current_contract=contract,
                             current_identity=IDENTITY, now_ns=99*NS)
        partial = fresh_state(LEGACY_CONTRACT, IDENTITY, {}, "synthetic", "synthetic")
        partial["observedNanoseconds"] = 3428*NS
        partial["counts"].update(actionsSelected=220, actionsDispatched=220, actionsVerified=220)
        before = copy.deepcopy(partial)
        with self.assertRaisesRegex(ValueError, "CAMPAIGN_CONTRACT_CHANGED"):
            continue_state(partial, contract, IDENTITY,
                           parent_receipt_sha="b"*64, observer_id="new-chain")
        self.assertEqual(partial, before)

    def test_fresh_fit_uses_current_phase_cap_and_original_peer_os_ram_budgets(self):
        for phase, cap in CAPS.items():
            value = dict(plan(phase), peerDiskGrowthBytes=17*1024**2,
                         peerRAMGrowthBytes=13*1024**2)
            self.assertEqual(adapter.resource_requirements(value), {
                "requiredRAMBytes": 3*1024**3+13*1024**2,
                "requiredDiskBytes": cap+4*1024**3+17*1024**2})

    def observe_once(self, phase, working_bytes, *, rss=1024**2, free=8*1024**3):
        obj = adapter.Observer.__new__(adapter.Observer)
        obj.plan = plan(phase)
        obj.done = mock.Mock()
        obj.done.is_set.side_effect = [False, True]
        obj.abort = threading.Event()
        obj.reason, obj.peak_rss = None, 0
        obj.sample = lambda: {"ownRSSBytes": rss, "freeDiskBytes": free,
                              "trackedWorkingFileAllocatedBytes": working_bytes,
                              "pressure": "1"}
        obj.current_identity = lambda: (IDENTITY, {})
        obj.journal = types.SimpleNamespace(observe=mock.Mock())
        obj.observe_resources()
        obj.journal.observe.assert_called_once()
        return obj

    def test_real_monitor_accepts_exact_cap_and_stops_at_one_byte_over(self):
        for phase, cap in CAPS.items():
            with self.subTest(phase=phase):
                at_limit = self.observe_once(phase, cap)
                self.assertFalse(at_limit.abort.is_set())
                over = self.observe_once(phase, cap+1)
                self.assertTrue(over.abort.is_set())
                self.assertEqual(over.reason, "ADMITTED_PHASE_WORKING_FILES_BOUND")
                self.assertEqual(over.last_sample["resource"]["trackedWorkingFileAllocatedBytes"], cap+1)

    def test_later_disk_budget_does_not_relax_original_rss_or_os_stop(self):
        over_rss = self.observe_once("24h", 200*1024**2, rss=1024**3+1)
        self.assertTrue(over_rss.abort.is_set())
        self.assertEqual(over_rss.reason, "OWN_COMBINED_RSS_LIMIT")
        low_disk = self.observe_once("24h", 200*1024**2, free=2*1024**3-1)
        self.assertTrue(low_disk.abort.is_set())
        self.assertEqual(low_disk.reason, "ORIGINAL_OS_DISK_FLOOR_EXHAUSTED")

    def test_existing_evidence_root_is_refused_without_writing_or_native_lookup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root/"preserved.json"
            marker.write_bytes(b'{"actualPartialRun":"preserve"}')
            original = marker.read_bytes()
            args = types.SimpleNamespace(observer="new-01", attach_offer=None)
            value = dict(plan(), evidenceRoot=str(root))
            with mock.patch.object(adapter, "observer_clock_ns",
                                   side_effect=AssertionError("must refuse before setup")):
                with self.assertRaisesRegex(RuntimeError, "UNUSED_EVIDENCE_ROOT"):
                    adapter.Observer(value, {}, args)
            self.assertEqual(marker.read_bytes(), original)
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["preserved.json"])

    def test_prepared_namespaces_are_new_and_fixture_admission_is_unfilled(self):
        previous_library = "/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-soak-2h-3ffe18bd/library"
        previous_root = "/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac2-soak-2h-3ffe18bd-02"
        for phase in CAPS:
            value = plan(phase)
            self.assertEqual(value["schema"], "NotebookMacSoakFiniteObserverPlan.v3")
            self.assertNotEqual(value["campaignID"], "notebook-mac-soak-2h-3ffe18bd")
            self.assertNotEqual(value["libraryPath"], previous_library)
            self.assertNotEqual(value["evidenceRoot"], previous_root)
            self.assertIs(value["rootGUIAdmitted"], False)
            self.assertIsNone(value["rootAdmissionAtUTC"])
            self.assertIsNone(value["fixtureIsolationReceiptSHA256"])

    def test_legacy_plan_schema_is_not_migrated(self):
        with self.assertRaisesRegex(ValueError, "WRONG_SOAK_PLAN_SCHEMA"):
            adapter.validate_plan(dict(plan(), schema="NotebookMacSoakFiniteObserverPlan.v2"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
