"""Read-only title readiness uses the original observation budget."""
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import observe_sidebar as observer
import test_consumer as fixture


def state_with_title(title):
    value = fixture.native_state()
    value["window"]["title"] = title
    return value


class TargetTitleReadinessTests(unittest.TestCase):
    def make(self, directory, states):
        return fixture.FiniteSidebarConsumerTests.make_observer(self, directory, states)

    def test_unsettled_title_defers_without_body_read_or_fabricated_body(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make(directory, [state_with_title("מחברת")])
            with patch.object(observer.ORIGINAL.Recovery, "run") as child:
                result = value.ax_text(timeout=0.5)
            child.assert_not_called()
            self.assertEqual(result["rc"], 1)
            self.assertEqual(result["out"], "")
            self.assertFalse(result["nativeBodyReadExecuted"])
            self.assertIsNone(value.last_body)
            self.assertIsNone(value.observation_deadline)
            receipt = json.loads((Path(directory) / "ORIGINAL-AX-001.json").read_text())
            self.assertEqual(receipt["bodyReadDeferred"], "TARGET_WINDOW_TITLE_NOT_READY")
            self.assertNotIn("originalResult", receipt)
            self.assertNotIn("beforeAfterSameOwnedProcessAndCGWindow", receipt)

    def test_original_wait_retries_only_readiness_then_reads_exact_full_body(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make(directory, [state_with_title("מחברת"), fixture.native_state(), fixture.native_state()])
            value.deadline = time.monotonic() + 1
            value.check = lambda: None
            events = []
            value.event = lambda name, status, **fields: events.append((name, status, fields))
            body = "# Title\n\nExact body שָׁלוֹם\n\n"
            with patch.object(observer.ORIGINAL.Recovery, "run",
                              return_value={"rc": 0, "out": body, "err": ""}) as child:
                value.wait_text(body, "ready", seconds=0.5)
            child.assert_called_once()
            self.assertEqual(value.request_number, 2)
            self.assertEqual(value.last_body, body)
            self.assertEqual(events[-1][1], "OBSERVED")
            observations = events[-1][2]["observations"]
            self.assertEqual([x["rc"] for x in observations], [1, 0])
            self.assertEqual([x["equal"] for x in observations], [False, True])
            self.assertTrue(all(x["withinBudget"] for x in observations))

    def test_title_change_during_an_admitted_body_read_still_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make(directory, [fixture.native_state(), state_with_title("Another document")])
            with patch.object(observer.ORIGINAL.Recovery, "run",
                              return_value={"rc": 0, "out": "body", "err": ""}):
                with self.assertRaisesRegex(AssertionError, "Owned window changed"):
                    value.ax_text()
            self.assertIsNone(value.last_body)


if __name__ == "__main__":
    unittest.main()
