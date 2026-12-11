import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import app_build_observer as app
import owned_rss_observer as public
from test_owned_rss_observer import FakePublicProc, rows


class CanonicalBirthAPI(FakePublicProc):
    def bsd(self, pid):
        value = super().bsd(pid)
        value["birthIdentity"] = "%d:000000" % self.births[pid]
        return value


class ApplicationCollectorTests(unittest.TestCase):
    def setUp(self):
        self.rows = rows()
        self.births = {pid: 1000 + pid for pid in self.rows}
        self.births[100] = 1000
        self.request = dict(
            mode="application", ownerPID=100, minimumBirth=1000,
            phases=[dict(pid=200, pgid=200)],
            rememberedPIDs=[], rememberedBirths={},
        )

    def api(self):
        return CanonicalBirthAPI(self.rows, self.births, {})

    def test_process_scope_has_complete_graph_without_device_arguments(self):
        api = self.api()
        value = public.collect_public_snapshot(self.request, api)
        self.assertEqual(set(value["rows"]), set(self.rows))
        self.assertEqual(value["detailedPIDs"], [100, 101, 200, 201, 202])
        self.assertEqual(api.argv_reads, [])
        self.assertEqual(value["arguments"], {})
        self.assertNotIn("deviceUUID", self.request)
        self.assertNotIn("deviceRoot", self.request)

    def test_exact_remembered_birth_retains_reparented_owned_group(self):
        self.rows[303] = dict(pid=303, ppid=1, pgid=303, comm="owned-compiler", rssBytes=70)
        self.rows[304] = dict(pid=304, ppid=303, pgid=304, comm="owned-leaf", rssBytes=30)
        self.births.update({303: 1303, 304: 1304})
        self.request.update(rememberedPIDs=[303], rememberedBirths={"303": "1303:000000"})
        api = self.api()
        value = public.collect_public_snapshot(self.request, api)
        self.assertIn(303, value["detailedPIDs"])
        self.assertIn(304, value["detailedPIDs"])
        self.assertEqual(value["reusedRememberedPIDs"], [])

    def test_reused_remembered_pid_never_acquires_owned_resource_authority(self):
        self.rows[303] = dict(pid=303, ppid=1, pgid=303, comm="foreign-reused", rssBytes=70)
        self.rows[304] = dict(pid=304, ppid=303, pgid=304, comm="foreign-leaf", rssBytes=30)
        self.births.update({303: 1303, 304: 1304})
        self.request.update(rememberedPIDs=[303], rememberedBirths={"303": "1200:000000"})
        api = self.api()
        value = public.collect_public_snapshot(self.request, api)
        self.assertEqual(value["reusedRememberedPIDs"], [303])
        self.assertNotIn(303, api.detail_reads)
        self.assertNotIn(304, api.detail_reads)
        self.assertNotIn(303, value["detailedPIDs"])

    def test_missing_remembered_birth_refuses_scope(self):
        self.request.update(rememberedPIDs=[202], rememberedBirths={})
        with self.assertRaisesRegex(public.ObservationError, "exact birth identities"):
            public.collect_public_snapshot(self.request, self.api())

    def test_complete_graph_validation_is_preserved(self):
        api = self.api()
        api.pids = lambda: [100, 100, 200]
        with self.assertRaisesRegex(public.ObservationError, "invalid public process graph"):
            public.collect_public_snapshot(self.request, api)


class ActualChildCustodyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        app.close_public_worker()
        app._public_birth_floor = None
        app._public_worker_records.clear()
        app.configure(dict(
            ev=self.root, root=self.root, source=self.root, env=dict(os.environ),
            started=time.monotonic(), overall=60,
            forecast=dict(ownRAMNeedGiB=1, ownNeedGiB=1, foreignMarginGiB=0, osMarginGiB=0),
            result={"commands": []}, known={}, phase_members={},
            initial_free=shutil.disk_usage(self.root).free,
        ))

    def tearDown(self):
        app.close_public_worker()
        self.temp.cleanup()

    def test_actual_natural_exit_refreshes_direct_custody_on_transient_retry(self):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(0.05)"],
            start_new_session=True)
        requests = []
        observed_at = []
        app._public_birth_floor = 1000
        def collect(request, deadline):
            observed_at.append(time.monotonic())
            requests.append(request)
            if len(requests) == 1:
                self.assertEqual(request["phases"], [dict(pid=child.pid, pgid=child.pid)])
                time.sleep(0.15)  # The original child exits naturally before retry.
                raise public.MetadataTransition("exact child exited during census")
            self.assertEqual(child.returncode, 0, "Only actual Popen reaping closes custody")
            self.assertEqual(request["phases"], [])
            return dict(rows={}, globalProcessCount=1, reusedRememberedPIDs=[])
        try:
            with patch.object(app, "_public_request", side_effect=collect):
                _, owned = app._public_owned_rows(child, 10)
            self.assertEqual(owned, {})
            self.assertEqual(len(requests), 2)
            self.assertGreaterEqual(observed_at[1] - observed_at[0], 1)
            self.assertLess(observed_at[1] - observed_at[0], 3)
            self.assertEqual(child.returncode, 0)
            self.assertEqual(app.known, {})
        finally:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=2)

    def test_persistent_metadata_transition_keeps_three_fresh_attempts_and_fails(self):
        class LiveChild:
            pid = 200
            def poll(self):
                return None
        clock = [100.0]
        sleeps, requests = [], []
        app.started = 100.0
        app._public_birth_floor = 1000
        def pause(seconds):
            sleeps.append(seconds)
            clock[0] += seconds
        def collect(request, deadline):
            requests.append((request, deadline))
            raise public.MetadataTransition(
                "terminal census PID does not predate the owned run: pid=303 birth=1303 minimumBirth=1000")
        with patch.object(app.time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(app.time, "sleep", side_effect=pause), \
             patch.object(app, "_public_request", side_effect=collect):
            with self.assertRaisesRegex(public.MetadataTransition, "pid=303"):
                app._public_owned_rows(LiveChild(), 10)
        self.assertEqual(len(requests), 3)
        self.assertEqual(sleeps, [1, 1])
        self.assertTrue(all(deadline == 110 for _, deadline in requests))
        self.assertTrue(all(request["phases"] == [dict(pid=200, pgid=200)]
                            for request, _ in requests))
        self.assertEqual(len(app.result["snapshotTransitions"]), 3)
        self.assertEqual(app.known, {})
        self.assertEqual(app.phase_members, {})

    def test_metadata_retry_refuses_wait_without_full_next_request_budget(self):
        class LiveChild:
            pid = 200
            def poll(self):
                return None
        clock = [100.0]
        requests, sleeps = [], []
        app.started = 100.0
        app._public_birth_floor = 1000
        def collect(request, deadline):
            requests.append((request, deadline))
            clock[0] += 1.25  # 3.75s remain inside the original cleanup deadline.
            raise public.MetadataTransition("persistent exact candidate")
        with patch.object(app.time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(app.time, "sleep", side_effect=sleeps.append), \
             patch.object(app, "_public_request", side_effect=collect):
            with self.assertRaisesRegex(public.MetadataTransition, "persistent exact candidate"):
                app._public_owned_rows(LiveChild(), 5)
        self.assertEqual(len(requests), 1)
        self.assertEqual(requests[0][1], 105)
        self.assertEqual(sleeps, [])
        self.assertEqual(app.result["snapshotTransitions"][0]["remainingOriginalMetadataSeconds"], 3.75)
        self.assertEqual(app.known, {})
        self.assertEqual(app.phase_members, {})

    def test_reaped_direct_child_pid_reuse_cannot_seed_owned_scope(self):
        class ReapedChild:
            pid = 200
            def poll(self):
                return 0
        app._public_birth_floor = 1000
        graph = {200: dict(pid=200, ppid=1, pgid=200, comm="foreign-reused")}
        value = dict(rows=graph, globalProcessCount=1, reusedRememberedPIDs=[])
        with patch.object(app, "_public_request", return_value=value):
            returned, owned = app._public_owned_rows(ReapedChild(), 5)
        self.assertEqual(returned, graph)
        self.assertEqual(owned, {})
        self.assertEqual(app.known, {})
        self.assertEqual(app.phase_members, {})

    def test_monitor_and_metadata_failure_reap_exact_child_preserve_foreign_and_ledger(self):
        foreign = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
        try:
            with patch.object(app, "snapshot", side_effect=RuntimeError("original census failure")), \
                 patch.object(app, "_public_owned_rows", side_effect=RuntimeError("cleanup metadata unavailable")):
                with self.assertRaisesRegex(RuntimeError, "original census failure"):
                    app.run([sys.executable, "-c", "import time; time.sleep(30)"], "actual-custody", 5)
            entry = app.result["commands"][0]
            self.assertIn("original census failure", entry["primaryError"])
            self.assertTrue(entry["childReaped"])
            self.assertFalse(entry["cleanup"]["completed"])
            self.assertTrue(entry["cleanup"]["metadataErrors"])
            self.assertTrue(entry["cleanup"]["signals"])
            receipt = json.loads((self.root / "OWNED-PHASE-EXIT-actual-custody.json").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(receipt["pid"], 0)
            self.assertIsNone(foreign.poll(), "Unrelated process must stay alive")
            self.assertLess(entry["seconds"], 13)
        finally:
            foreign.terminate()
            foreign.wait(timeout=2)

    def test_cleanup_exception_cannot_erase_failure_or_create_unbounded_wait(self):
        children = []
        original = subprocess.Popen
        def capture(*args, **kwargs):
            child = original(*args, **kwargs)
            children.append(child)
            return child
        try:
            with patch.object(app.subprocess, "Popen", side_effect=capture), \
                 patch.object(app, "snapshot", side_effect=RuntimeError("primary monitor failure")), \
                 patch.object(app, "stop_owned", side_effect=RuntimeError("secondary cleanup failure")):
                with self.assertRaisesRegex(RuntimeError, "primary monitor failure"):
                    app.run([sys.executable, "-c", "import time; time.sleep(30)"], "cleanup-failure", 5)
            entry = app.result["commands"][0]
            self.assertIn("primary monitor failure", entry["primaryError"])
            self.assertIn("secondary cleanup failure", entry["cleanup"]["error"])
            self.assertFalse(entry["childReaped"])
            self.assertFalse(entry["cleanup"]["completed"])
            self.assertLess(entry["seconds"], 1)
            self.assertTrue((self.root / "OWNED-PHASE-EXIT-cleanup-failure.json").exists())
        finally:
            for child in children:
                if child.poll() is None:
                    child.terminate()
                child.wait(timeout=2)

    def test_original_rss_refusal_still_fails_after_successful_owned_cleanup(self):
        def close(child):
            child.terminate()
            child.wait(timeout=2)
            return dict(completed=True, childReaped=True)
        with patch.object(app, "snapshot", return_value=2 * 1024 ** 3), \
             patch.object(app, "stop_owned", side_effect=close):
            with self.assertRaisesRegex(RuntimeError, "OWN_RSS_BUDGET_EXCEEDED"):
                app.run([sys.executable, "-c", "import time; time.sleep(30)"], "rss-refusal", 5)
        entry = app.result["commands"][0]
        self.assertEqual(entry["reason"], "OWN_RSS_BUDGET_EXCEEDED")
        self.assertTrue(entry["childReaped"])
        self.assertEqual(entry["peakOwnedRSSBytes"], 2 * 1024 ** 3)

    def test_normal_original_command_records_reaped_exit_and_exact_log(self):
        with patch.object(app, "snapshot", return_value=0):
            text = app.run([sys.executable, "-c", "print('original command completed')"], "normal", 5)
        entry = app.result["commands"][0]
        self.assertEqual(text, "original command completed\n")
        self.assertEqual(entry["exitCode"], 0)
        self.assertTrue(entry["childReaped"])
        self.assertIsNone(entry["reason"])


if __name__ == "__main__":
    unittest.main()
