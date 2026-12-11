"""Inert negative controls for one experimental native wheel prelude."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch, call

import observe_sidebar as observer


class WheelPreludeTests(unittest.TestCase):
    def setUp(self):
        names = ["CGPreflightPostEventAccess", "CGEventCreate", "CGEventGetLocation",
                 "CGEventCreateMouseEvent", "CGEventCreateScrollWheelEvent2",
                 "CGEventSetLocation", "CGEventPostToPid"]
        self.cg = SimpleNamespace(**{name: Mock() for name in names})
        self.cf = SimpleNamespace(CFRelease=Mock())
        self.cg.CGPreflightPostEventAccess.return_value = True
        self.cg.CGEventCreate.side_effect = [101, 102, 103]
        self.cg.CGEventGetLocation.return_value = SimpleNamespace(x=50.0, y=70.0)
        self.cg.CGEventCreateMouseEvent.return_value = 201
        self.cg.CGEventCreateScrollWheelEvent2.return_value = 202
        self.identity = {"birth": [100, 200]}
        self.identities = [self.identity] * 4
        self.request = {"pid": 730001, "processBirth": {"seconds": 100, "microseconds": 200},
                        "amount": 8, "point": {"x": 445.0, "y": 455.5}}

    def run_child(self, should_raise=False):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "request.json"
            p.write_text(json.dumps(self.request))
            with patch.object(observer.ctypes, "CDLL",
                              side_effect=lambda path: self.cg if "CoreGraphics" in path else self.cf), \
                 patch.object(observer, "process_identity", side_effect=self.identities), \
                 contextlib.redirect_stdout(out):
                if should_raise:
                    with self.assertRaises(AssertionError):
                        observer.wheel_child(p)
                else:
                    self.assertEqual(observer.wheel_child(p), 0)
        return json.loads(out.getvalue())

    def test_exact_preallocated_move_then_one_original_wheel(self):
        def require_preallocated(*args):
            self.cg.CGEventCreateMouseEvent.assert_called_once()
            self.cg.CGEventCreateScrollWheelEvent2.assert_called_once_with(None, 1, 1, 8, 0, 0)
        self.cg.CGEventPostToPid.side_effect = require_preallocated
        result = self.run_child()
        self.assertEqual(self.cg.CGEventPostToPid.call_args_list,
                         [call(730001, 201), call(730001, 202)])
        args = self.cg.CGEventCreateMouseEvent.call_args.args
        self.assertEqual((args[0], args[1], args[2].x, args[2].y, args[3]),
                         (None, 5, 445.0, 455.5, 0))
        self.assertEqual(result["returnedPosts"], ["mouseMoved", "wheel"])
        self.assertEqual(result["status"], "DISPATCHED_NOT_YET_OBSERVED")
        self.assertFalse(result["acceptanceClaim"])
        self.assertEqual(result["cursorBefore"], result["cursorAfterPrelude"])
        self.assertEqual(result["cursorBefore"], result["cursorAfterWheel"])
        self.assertEqual(self.cf.CFRelease.call_args_list,
                         [call(101), call(102), call(103), call(202), call(201)])

    def test_permission_refusal_posts_nothing_and_requests_nothing(self):
        self.cg.CGPreflightPostEventAccess.return_value = False
        result = self.run_child(should_raise=True)
        self.cg.CGEventPostToPid.assert_not_called()
        self.cg.CGEventCreateMouseEvent.assert_not_called()
        self.assertEqual(result["returnedPosts"], [])

    def test_either_input_allocation_failure_posts_nothing(self):
        for failed in ["CGEventCreateMouseEvent", "CGEventCreateScrollWheelEvent2"]:
            with self.subTest(failed=failed):
                self.setUp()
                getattr(self.cg, failed).return_value = None
                result = self.run_child(should_raise=True)
                self.cg.CGEventPostToPid.assert_not_called()
                self.assertEqual(result["returnedPosts"], [])
                survivor = 202 if failed == "CGEventCreateMouseEvent" else 201
                self.cf.CFRelease.assert_any_call(survivor)

    def test_replacement_pid_between_prelude_and_wheel_stops_without_replay(self):
        self.identities = [self.identity, self.identity, {"birth": [101, 0]}]
        result = self.run_child(should_raise=True)
        self.assertEqual(self.cg.CGEventPostToPid.call_args_list, [call(730001, 201)])
        self.assertEqual(result["returnedPosts"], ["mouseMoved"])
        self.assertEqual(result["status"], "REFUSED_OR_PARTIAL_DISPATCH")
        self.cf.CFRelease.assert_any_call(202)
        self.cf.CFRelease.assert_any_call(201)

    def test_global_cursor_change_after_prelude_refuses_wheel(self):
        self.cg.CGEventGetLocation.side_effect = [
            SimpleNamespace(x=50.0, y=70.0), SimpleNamespace(x=51.0, y=70.0)]
        result = self.run_child(should_raise=True)
        self.assertEqual(self.cg.CGEventPostToPid.call_args_list, [call(730001, 201)])
        self.assertNotEqual(result["cursorBefore"], result["cursorAfterPrelude"])
        self.assertNotIn("cursorAfterWheel", result)

    def test_global_cursor_change_after_wheel_does_not_report_success_or_replay(self):
        self.cg.CGEventGetLocation.side_effect = [
            SimpleNamespace(x=50.0, y=70.0), SimpleNamespace(x=50.0, y=70.0),
            SimpleNamespace(x=50.0, y=71.0)]
        result = self.run_child(should_raise=True)
        self.assertEqual(self.cg.CGEventPostToPid.call_count, 2)
        self.assertEqual(result["status"], "REFUSED_OR_PARTIAL_DISPATCH")
        self.assertFalse(result["acceptanceClaim"])
        self.assertNotEqual(result["cursorBefore"], result["cursorAfterWheel"])


class WheelDispatchReceiptTests(unittest.TestCase):
    def test_failed_partial_child_is_recorded_before_failure_and_never_replayed(self):
        with tempfile.TemporaryDirectory() as directory:
            value = object.__new__(observer.SidebarObserver)
            value.pid = 730001
            value.plan = {"processBirth": {"seconds": 100, "microseconds": 200}}
            value.attempt = Path(directory)
            value.state = lambda: None
            value.check = lambda: None
            value.actions = []
            events = []
            value.event = lambda name, status, **fields: events.append((name, status, fields))
            partial = json.dumps({"status": "REFUSED_OR_PARTIAL_DISPATCH",
                                  "returnedPosts": ["mouseMoved"],
                                  "cursorBefore": {"x": 50, "y": 70},
                                  "cursorAfterPrelude": {"x": 51, "y": 70}})
            value.run = Mock(return_value={"rc": 1, "out": partial, "err": "cursor guard"})
            geometry = {"globalWheelPoint": {"x": 445, "y": 455.5}}
            with self.assertRaisesRegex(AssertionError, "full dispatch receipt retained"):
                value.wheel("native-wheel-away", geometry, 8)
            value.run.assert_called_once()
            self.assertEqual(value.run.call_args.kwargs, {"timeout": 6, "check": False})
            self.assertEqual(events[-1][1], "DISPATCH_RETURNED")
            self.assertEqual(events[-1][2]["result"], {"rc": 1, "out": partial, "err": "cursor guard"})
            self.assertFalse(events[-1][2]["acceptanceClaim"])
            with self.assertRaises(AssertionError):
                value.dispatch_once("native-wheel-away", value.run)
            self.assertEqual(value.run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
