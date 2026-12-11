#!/usr/bin/env python3
"""Focused inert checks for the new finite consumer; no Apple/native execution."""
import base64
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import observe_sidebar as observer


def native_state(pid=730001, born=(100, 200), window_id=210):
    bounds = {"X": 10, "Y": 20, "Width": 1200, "Height": 900}
    raw = {"kCGWindowNumber": window_id, "kCGWindowIsOnscreen": True,
           "kCGWindowBounds": bounds}
    return {"process": {"pid": pid, "windows": [raw]},
            "identity": {"pid": pid, "ppid": 1, "pgid": pid, "birth": list(born)},
            "window": {"id": window_id, "title": observer.TARGET,
                       "bounds": {"x": 10, "y": 20, "width": 1200, "height": 900}}}


class FiniteSidebarConsumerTests(unittest.TestCase):
    def make_observer(self, directory, states):
        value = object.__new__(observer.SidebarObserver)
        value.pid = 730001
        value.plan = {"processBirth": {"seconds": 100, "microseconds": 200}}
        value.attempt = Path(directory)
        value.observation_deadline = None
        value.request_number = 0
        value.current_child = None
        value.active_child = []
        value.children_history = []
        value.last_body = None
        value.last_native = None
        prepared = iter(states)
        value.state = lambda: copy.deepcopy(next(prepared))
        return value

    def test_original_body_route_preserves_every_byte(self):
        body = "# פתק\n\nטקסט מלא עם ניקוד שָׁלוֹם\n\n"
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory, [native_state(), native_state()])
            calls = []
            def original_child(owner, args, timeout=6, check=True, safety=True):
                calls.append((args, timeout, check))
                return {"rc": 0, "out": body, "err": ""}
            with patch.object(observer.ORIGINAL.Recovery, "run", new=original_child):
                result = value.ax_text(timeout=6)
            self.assertEqual(result, {"rc": 0, "out": body, "err": ""})
            self.assertEqual(len(calls), 1)
            args, timeout, check = calls[0]
            self.assertEqual(args[:len(observer.PREFIX)], observer.PREFIX)
            self.assertEqual(args[len(observer.PREFIX):len(observer.PREFIX)+2],
                             ["/usr/bin/osascript", "-e"])
            self.assertIn("if item k of ids is 730001", args[-1])
            self.assertIn("return value of text area 1", args[-1])
            self.assertLessEqual(timeout, 6)
            self.assertFalse(check)
            receipt = json.loads((Path(directory)/"ORIGINAL-AX-001.json").read_text())
            self.assertEqual(base64.b64decode(receipt["fullNativeOutput"]["utf8Base64"]), body.encode())
            self.assertTrue(receipt["beforeAfterSameOwnedProcessAndCGWindow"])
            self.assertFalse(receipt["directAXWindowIDBindingClaim"])

    def test_replacement_process_during_read_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory, [native_state(), native_state(born=(101, 0))])
            with patch.object(observer.ORIGINAL.Recovery, "run",
                              new=lambda *a, **kw: {"rc": 0, "out": "body", "err": ""}):
                with self.assertRaises(AssertionError):
                    value.ax_text()
            self.assertIsNone(value.last_body)
            receipt = json.loads((Path(directory)/"ORIGINAL-AX-001.json").read_text())
            self.assertIn("error", receipt)
            self.assertNotIn("beforeAfterSameOwnedProcessAndCGWindow", receipt)

    def test_replacement_window_during_read_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory, [native_state(), native_state(window_id=211)])
            with patch.object(observer.ORIGINAL.Recovery, "run",
                              new=lambda *a, **kw: {"rc": 0, "out": "body", "err": ""}):
                with self.assertRaises(AssertionError):
                    value.ax_text()
            self.assertIsNone(value.last_body)

    def test_ambiguous_visible_window_prevents_body_read(self):
        ambiguous = native_state()
        other = copy.deepcopy(ambiguous["process"]["windows"][0])
        other["kCGWindowNumber"] = 211
        ambiguous["process"]["windows"].append(other)
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory, [ambiguous])
            with patch.object(observer.ORIGINAL.Recovery, "run") as child:
                with self.assertRaises(AssertionError):
                    value.ax_text()
                child.assert_not_called()
            self.assertIsNone(value.last_body)

    def test_original_closed_child_timeout_remains_typed(self):
        original_timeout = observer.ORIGINAL.ClosedChildTimeout("/bin/launchctl", 730002, -15)
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory, [native_state()])
            with patch.object(observer.ORIGINAL.Recovery, "run", side_effect=original_timeout):
                with self.assertRaises(observer.ORIGINAL.ClosedChildTimeout) as caught:
                    value.ax_text()
            self.assertIs(caught.exception, original_timeout)
            self.assertIsNone(value.observation_deadline)
            receipt = json.loads((Path(directory)/"ORIGINAL-AX-001.json").read_text())
            self.assertTrue(receipt["typedClosedChildTimeout"])
            self.assertIsNone(value.last_body)

    def test_failed_input_intent_cannot_be_replayed(self):
        value = object.__new__(observer.SidebarObserver)
        value.actions = []
        value.check = lambda: None
        events, dispatches = [], []
        value.event = lambda *a, **kw: events.append((a, kw))
        def uncertain_action():
            dispatches.append("one")
            raise RuntimeError("Input may already have happened")
        with self.assertRaises(RuntimeError):
            value.dispatch_once("native-return", uncertain_action)
        with self.assertRaises(AssertionError):
            value.dispatch_once("native-return", uncertain_action)
        self.assertEqual(dispatches, ["one"])
        self.assertEqual(value.actions, ["native-return"])
        self.assertFalse(events[0][1]["replayPermitted"])

    def test_only_first_original_file_result_admits_return(self):
        prefix = "palette Optional(NotebookKit.PaletteMode.search): "
        self.assertTrue(observer.palette_target_is_first(prefix+"[קבצים] LOCAL-000990 (library) | LOCAL-000500 (library)"))
        self.assertFalse(observer.palette_target_is_first(prefix+"[קבצים] LOCAL-000500 (library) | LOCAL-000990 (library)"))
        self.assertFalse(observer.palette_target_is_first(prefix+"[כותרות] LOCAL-000990 (library) [קבצים] LOCAL-000990 (library)"))
        self.assertFalse(observer.palette_target_is_first((prefix+"[קבצים] LOCAL-000990 (library)\n")*2))

    def test_supported_native_rect_forms_produce_single_wheel_target(self):
        window = {"bounds": {"x": 100, "y": 50, "width": 1200, "height": 900}}
        for clip in ["(12.0, 20.0, 280.0, 650.0)", "{{12, 20}, {280, 650}}",
                     "(x: 12, y: 20, width: 280, height: 650)"]:
            text = ("view NotebookKit.SidebarOutlineView frame=(12, -500, 280, 20000) hidden=false subviews=10\n"
                    "view NSClipView frame="+clip+" hidden=false subviews=1\n")
            with self.subTest(serialization=clip):
                geometry = observer.sidebar_geometry(text, window)
                self.assertEqual(geometry["globalWheelPoint"], {"x": 252.0, "y": 605.0})
                self.assertEqual(geometry["outline"]["y"], -500.0)

    def test_ambiguous_or_unknown_geometry_refuses_wheel(self):
        window = {"bounds": {"x": 100, "y": 50, "width": 1200, "height": 900}}
        outline = "view NotebookKit.SidebarOutlineView frame=(12, -500, 280, 20000) hidden=false subviews=10\n"
        clip = "view NSClipView frame=(12, 20, 280, 650) hidden=false subviews=1\n"
        with self.assertRaises(AssertionError):
            observer.sidebar_geometry(outline+clip+clip, window)
        with self.assertRaises(AssertionError):
            observer.sidebar_geometry(outline+clip.replace("(12, 20, 280, 650)", "(12, 20, 280, 650, 99)"), window)


class NativePaletteFocusTests(unittest.TestCase):
    def make_observer(self, directory):
        value = FiniteSidebarConsumerTests.make_observer(
            self, directory, [native_state(), native_state(), native_state()])
        value.focus_number = 0
        value.discovery = {"pid": value.pid, "windowIndex": 1,
            "focused": {"path": [1, 2], "role": "AXTextField", "focused": True,
                        "description": observer.PALETTE_LABEL, "title": "", "value": ""}}
        value.discover_palette_focus = lambda window: copy.deepcopy(value.discovery)
        value.actions = ["native-cmd-k"]
        value.check = lambda: None
        value.event = lambda *args, **kwargs: None
        return value

    def test_wrong_native_focused_element_dispatches_no_typing(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory)
            calls = []
            def original_child(owner, args, timeout=6, check=True, safety=True):
                calls.append(args)
                self.assertIn('focusedRole is not "AXTextField"', args[-1])
                self.assertIn(observer.PALETTE_LABEL, args[-1])
                self.assertNotIn('keystroke "LOCAL-000990"', args[-1])
                # Controlled native guard result for an editor AXTextArea.
                raise RuntimeError("Original palette text field not focused: AXTextArea")
            with patch.object(observer.ORIGINAL.Recovery, "run", new=original_child):
                with self.assertRaisesRegex(RuntimeError, "AXTextArea"):
                    value.key("native-type-query", 'keystroke "LOCAL-000990"',
                              expected_palette_value="")
            self.assertEqual(value.actions, ["native-cmd-k"])
            self.assertEqual(len(calls), 1)
            receipt = json.loads((Path(directory)/"PALETTE-FOCUS-01.json").read_text())
            self.assertFalse(receipt["inputDispatchedByProbe"])
            self.assertNotIn("sameOwnerNativeFocusVerified", receipt)

    def test_current_palette_focus_admits_one_guarded_original_input(self):
        for name, script, expected in [
                ("native-type-query", 'keystroke "LOCAL-000990"', ""),
                ("native-return", "key code 36", observer.TARGET)]:
            with self.subTest(action=name), tempfile.TemporaryDirectory() as directory:
                value = self.make_observer(directory)
                value.discovery["focused"]["value"] = expected
                calls = []
                def original_child(owner, args, timeout=6, check=True, safety=True):
                    calls.append(args)
                    self.assertIn('focusedRole is not "AXTextField"', args[-1])
                    self.assertIn(observer.PALETTE_LABEL, args[-1])
                    if len(calls) == 1:
                        self.assertNotIn(script, args[-1])
                        return {"rc": 0, "out": "ORIGINAL_PALETTE_FOCUS_VERIFIED\nAXTextField\n"+
                                observer.PALETTE_LABEL+"\n\n"+expected+"\n", "err": ""}
                    self.assertEqual(len(calls), 2)
                    self.assertIn(script, args[-1])
                    self.assertLess(args[-1].index('focusedRole is not "AXTextField"'),
                                    args[-1].index(script))
                    return {"rc": 0, "out": "", "err": ""}
                with patch.object(observer.ORIGINAL.Recovery, "run", new=original_child):
                    value.key(name, script, expected_palette_value=expected)
                self.assertEqual(value.actions, ["native-cmd-k", name])
                self.assertEqual(len(calls), 2)
                receipt = json.loads((Path(directory)/"PALETTE-FOCUS-01.json").read_text())
                self.assertTrue(receipt["sameOwnerNativeFocusVerified"])
                self.assertEqual(receipt["expectedNativeValue"], expected)


    def test_foreign_discovery_pid_dispatches_no_typing(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory)
            value.discovery["pid"] = 519
            with patch.object(observer.ORIGINAL.Recovery, "run") as child:
                with self.assertRaises(AssertionError):
                    value.key("native-type-query", 'keystroke "LOCAL-000990"', expected_palette_value="")
                child.assert_not_called()
            self.assertEqual(value.actions, ["native-cmd-k"])

    def test_structural_path_rejects_names_and_non_integer_indexes(self):
        for path in [[], [0], [-1], [True], [1.5], ["Notebook"], [1, "2 of application process 519"], [257], [1] * 17]:
            with self.subTest(path=path), self.assertRaises(AssertionError):
                observer.structural_focus_selector(path)
        self.assertEqual(observer.structural_focus_selector([1, 3, 2]),
                         "UI element 2 of UI element 3 of UI element 1 of window 1 of application process ix")


class NativePalettePlaceholderTests(unittest.TestCase):
    make_observer = NativePaletteFocusTests.make_observer

    def test_empty_native_labels_require_exact_source_placeholder_before_input(self):
        for bad in [None, "", "Find a folder", "חיפוש", observer.PALETTE_PLACEHOLDER + " "]:
            with self.subTest(placeholder=bad), tempfile.TemporaryDirectory() as directory:
                value = self.make_observer(directory)
                value.discovery["focused"].update(description="", title="", placeholder=bad)
                with patch.object(observer.ORIGINAL.Recovery, "run") as child:
                    with self.assertRaisesRegex(AssertionError, "source identity mismatch"):
                        value.key("native-type-query", 'keystroke "LOCAL-000990"', expected_palette_value="")
                    child.assert_not_called()
                self.assertEqual(value.actions, ["native-cmd-k"])

    def test_conflicting_nonempty_native_label_cannot_use_placeholder_fallback(self):
        for key in ["description", "title"]:
            with self.subTest(label=key), tempfile.TemporaryDirectory() as directory:
                value = self.make_observer(directory)
                value.discovery["focused"].update(description="", title="", placeholder=observer.PALETTE_PLACEHOLDER)
                value.discovery["focused"][key] = "Another field"
                with patch.object(observer.ORIGINAL.Recovery, "run") as child:
                    with self.assertRaisesRegex(AssertionError, "source identity mismatch"):
                        value.key("native-type-query", 'keystroke "LOCAL-000990"', expected_palette_value="")
                    child.assert_not_called()
                self.assertEqual(value.actions, ["native-cmd-k"])

    def test_exact_placeholder_still_requires_native_recheck_before_one_input(self):
        with tempfile.TemporaryDirectory() as directory:
            value = self.make_observer(directory)
            value.discovery["focused"].update(description="", title="", placeholder=observer.PALETTE_PLACEHOLDER)
            calls = []
            def native_child(owner, args, timeout=6, check=True, safety=True):
                calls.append(args)
                self.assertIn('value of attribute "AXPlaceholderValue" of UI element 2 of UI element 1 of window 1 of application process ix', args[-1])
                self.assertIn(observer.PALETTE_PLACEHOLDER, args[-1])
                self.assertIn('focusedDescription is not "" or focusedTitle is not ""', args[-1])
                if len(calls) == 1:
                    self.assertNotIn('keystroke "LOCAL-000990"', args[-1])
                    return {"rc": 0, "out": "ORIGINAL_PALETTE_FOCUS_VERIFIED\n", "err": ""}
                self.assertEqual(len(calls), 2)
                self.assertLess(args[-1].index('AXPlaceholderValue'), args[-1].index('keystroke "LOCAL-000990"'))
                return {"rc": 0, "out": "", "err": ""}
            with patch.object(observer.ORIGINAL.Recovery, "run", new=native_child):
                value.key("native-type-query", 'keystroke "LOCAL-000990"', expected_palette_value="")
            self.assertEqual(value.actions, ["native-cmd-k", "native-type-query"])
            self.assertEqual(len(calls), 2)
            receipt = json.loads((Path(directory)/"PALETTE-FOCUS-01.json").read_text())
            self.assertTrue(receipt["sameOwnerNativeFocusVerified"])
            self.assertEqual(receipt["nativeStructuralFocusDiscovery"]["focused"]["placeholder"], observer.PALETTE_PLACEHOLDER)


if __name__ == "__main__":
    unittest.main(verbosity=2)
