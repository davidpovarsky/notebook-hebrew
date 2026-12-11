import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("finite_observer", Path(__file__).with_name("finite_observer.py"))
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)

class FiniteObservationTests(unittest.TestCase):
    def test_two_timeouts_are_unavailable_and_never_zero_rss(self):
        with mock.patch.object(observer.os, "killpg"), mock.patch.object(
            observer.subprocess, "run", side_effect=subprocess.TimeoutExpired(["ps"], 3)
        ) as call:
            result = observer.observe_group(12345)
        self.assertEqual(call.call_count, 2)
        self.assertFalse(result["available"])
        self.assertIsNone(result["rows"])
        self.assertIsNone(result["rssBytes"])

    def test_live_group_without_ps_rows_cannot_prove_absence(self):
        q = subprocess.CompletedProcess(["ps"], 1, "", "")
        with mock.patch.object(observer.os, "killpg"), mock.patch.object(
            observer.subprocess, "run", return_value=q
        ):
            result = observer.observe_group(12345)
        self.assertFalse(result["available"])
        self.assertIsNone(result["rssBytes"])

    def test_explicit_esrch_proves_group_absent_without_ps(self):
        with mock.patch.object(observer.os, "killpg", side_effect=ProcessLookupError), mock.patch.object(
            observer.subprocess, "run"
        ) as call:
            result = observer.observe_group(12345)
        self.assertTrue(result["available"])
        self.assertEqual(result["rows"], [])
        self.assertEqual(result["rssBytes"], 0)
        call.assert_not_called()

    def test_mixed_available_and_missing_groups_do_not_sum_to_false_total(self):
        missing={"available":False,"rows":None,"rssBytes":None}
        known={"available":True,"rows":[{"rssBytes":100}],"rssBytes":100}
        with mock.patch.object(observer,"observe_group",side_effect=[known,missing]):
            result=observer.observe_groups([12345,12346])
        self.assertFalse(result["available"])
        self.assertIsNone(result["rows"])
        self.assertIsNone(result["rssBytes"])

    def test_exhausted_observation_budget_does_not_start_a_probe(self):
        with mock.patch.object(observer.time, "monotonic", return_value=10), mock.patch.object(
            observer.os, "killpg"
        ) as signal_probe, mock.patch.object(observer.subprocess, "run") as command:
            result=observer.observe_group(12345, deadline=10)
        self.assertFalse(result["available"])
        self.assertIsNone(result["rssBytes"])
        signal_probe.assert_not_called()
        command.assert_not_called()

    def test_many_groups_receive_one_shared_observation_deadline(self):
        absent={"available":True,"rows":[],"rssBytes":0}
        with mock.patch.object(observer.time, "monotonic", return_value=100), mock.patch.object(
            observer,"observe_group",return_value=absent
        ) as group:
            observer.observe_groups([12345,12346,12347])
        self.assertEqual([c.kwargs["deadline"] for c in group.call_args_list],[106,106,106])

    def test_memory_second_probe_cannot_extend_exhausted_deadline(self):
        clock=[100.0]
        def one_probe(*args,**kwargs):
            clock[0]=106.0
            return subprocess.CompletedProcess(args[0],0,"System-wide memory free percentage: 60%","")
        with mock.patch.object(observer.time, "monotonic", side_effect=lambda:clock[0]), mock.patch.object(
            observer.subprocess,"run",side_effect=one_probe
        ) as run:
            result=observer.memory_observation(deadline=106)
        self.assertEqual(run.call_count,1)
        self.assertFalse(result["available"])
        self.assertIsNone(result["pressure"])
        self.assertIsNone(result["swapUsedMiB"])

if __name__ == "__main__":
    unittest.main()
