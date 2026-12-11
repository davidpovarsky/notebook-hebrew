"""Local negative admission checks only. Never imports or invokes macOS APIs."""
import copy
import datetime as dt
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("picker", HERE / "mac_storage_picker.py")
picker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(picker)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.prepared = json.loads((HERE / "PLAN.prepared.json").read_text())
        self.now = dt.datetime(2026, 12, 10, 21, 0, tzinfo=dt.timezone.utc)
        self.admitted = copy.deepcopy(self.prepared)
        self.admitted.update(rootGUIAdmitted=True, rootAdmissionReference="LOCAL_MOCK_NOT_RUNTIME",
                             rootAdmissionAtUTC=(self.now-dt.timedelta(seconds=5)).isoformat(),
                             absoluteDeadlineUTC=(self.now+dt.timedelta(seconds=295)).isoformat(),
                             peerRAMGrowthBytes=2*1024**3, peerDiskGrowthBytes=2*1024**3)

    def test_prepared_plan_cannot_enter_runtime(self):
        with self.assertRaises(AssertionError):
            picker.validate_plan(self.prepared, self.now)

    def test_exact_admission_is_structurally_valid(self):
        picker.validate_plan(self.admitted, self.now)

    def test_expired_or_extended_deadline_is_rejected(self):
        variants = [
            {"absoluteDeadlineUTC": (self.now-dt.timedelta(seconds=1)).isoformat()},
            {"absoluteDeadlineUTC": (self.now+dt.timedelta(seconds=301)).isoformat()},
            {"rootAdmissionAtUTC": (self.now-dt.timedelta(seconds=301)).isoformat()},
            {"rootAdmissionAtUTC": (self.now+dt.timedelta(seconds=1)).isoformat()},
        ]
        for change in variants:
            with self.subTest(change=change), self.assertRaises(AssertionError):
                picker.validate_plan(dict(self.admitted, **change), self.now)

    def test_existing_or_foreign_storage_scope_is_rejected(self):
        variants = [
            {"libraryPath": "/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library"},
            {"selectionPath": self.admitted["goldenRoot"]+"/F-FILES"},
            {"goldenRoot": "/Users/m1/Documents"},
            {"evidenceRoot": self.admitted["evidenceRoot"]+"/../accepted"},
            {"appPath": "/Applications/Notebook.app"},
            {"selectionNames": ["en.md", "he.md", "mixed.adoc", "unknown.md"]},
        ]
        for change in variants:
            with self.subTest(change=change), self.assertRaises(AssertionError):
                picker.validate_plan(dict(self.admitted, **change), self.now)

    def test_unjoined_resources_or_other_execution_route_are_rejected(self):
        variants = [{"peerRAMGrowthBytes":None}, {"peerDiskGrowthBytes":-1},
                    {"ownRSSLimitBytes":0}, {"newDiskForecastBytes":0},
                    {"executionRoute":"ONE_SHOT_LAUNCH_AGENT"}, {"rootAdmissionReference":None}]
        for change in variants:
            with self.subTest(change=change), self.assertRaises(AssertionError):
                picker.validate_plan(dict(self.admitted, **change), self.now)


if __name__ == "__main__":
    unittest.main(verbosity=2)
