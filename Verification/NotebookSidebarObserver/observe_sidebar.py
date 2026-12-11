#!/usr/bin/env python3
"""One root-admitted native Sidebar observation; no app launch or document edits.

The original f266 child/20-second observation implementation is imported unchanged.
Its original structural AX read uses the qualified Sentinel root foreground route:
each native child enters Aqua 501 as m1. No alternate body reader is required.
"""
import argparse
import base64
import ctypes
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import plistlib
import re
import signal
import subprocess
import sys
import threading
import time
import traceback

from process_guard import process_identity

SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
ROOT_AGENT = "agent-0e80c0871bea4a80bdf397acc3a9c03c"
ROOT = Path("/Users/m1/builds/notebook-sidebar-observer-5d1c1ec6")
APP = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-01/fresh-restore-verification/Notebook.app")
APP_SHA = "9c784ffe3b37a40683cd7f5fd0a231e456d5f0a372cbc6bac6cd85c0b4fc1566"
BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
ORIGINAL_LIBRARY = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library")
ORIGINAL_SHA = "f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890"
PUBLIC_AX_READER_SHA = '816f3215dc89e3b23306c505effa053415774bd153b175cad91cad0cccf442c1'
PROCESS_GUARD_SHA = "1c1a7c96d035b4c6caa813c38c3ba89287e424717d49fa5f202df467b03f9004"
TRUSTED_READINESS_SHA = "603320c68ead818b5ec83585c268923672d4ce5144354cbc19ef4f9032119eec"
ROUTE = "Original Sentinel -> launchctl asuser501 -> sudo m1"
PREFIX = ["/bin/launchctl", "asuser", "501", "/usr/bin/sudo", "-n", "-u", "m1"]
TARGET = "LOCAL-000990"
PALETTE_LABEL = "חיפוש או הפעלת פקודה"
# f0b1de9 CommandPalette.swift:73,140 and he Localizable.strings:5297.
PALETTE_PLACEHOLDER = "חיפוש בפתקים ובקבצים, או הקלדת פקודה"
GIB = 1024 ** 3
HERE = Path(__file__).resolve().parent


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest_bytes(value):
    return hashlib.sha256(value).hexdigest()


def digest(path):
    return digest_bytes(Path(path).read_bytes())


def save_once(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def load_original():
    path = HERE / "original_recovery.py"
    assert digest(path) == ORIGINAL_SHA
    spec = importlib.util.spec_from_file_location("original_f266_recovery", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.SOURCE == SOURCE and module.BUNDLE == BUNDLE
    return module


ORIGINAL = load_original()


def birth(identity):
    assert identity is not None
    return {"seconds": identity["birth"][0], "microseconds": identity["birth"][1]}


def require_single_structural_window(state):
    # f266 reads window 1 structurally. A sole visible owned CG window is the
    # original qualified route's boundary, not a direct AX window-ID lookup.
    candidates = [w for w in state["process"]["windows"]
                  if w.get("kCGWindowIsOnscreen")
                  and w.get("kCGWindowBounds", {}).get("Width", 0) > 100
                  and w.get("kCGWindowBounds", {}).get("Height", 0) > 100]
    assert len(candidates) == 1, "Original structural AX read requires one visible owned window"
    assert candidates[0]["kCGWindowNumber"] == state["window"]["id"]


def require_same_native_authority(before, after):
    require_single_structural_window(before)
    require_single_structural_window(after)
    assert before["process"]["pid"] == after["process"]["pid"]
    assert birth(before["identity"]) == birth(after["identity"])
    assert before["window"] == after["window"], "Owned window changed during original native read"


def palette_target_is_first(text):
    # Original DebugRemote.describe prints each section and its ordered items.
    # Requiring the first section/item avoids dispatching Return on another hit.
    lines = [line for line in text.splitlines() if line.startswith("palette ")]
    return (len(lines) == 1 and re.match(
        r"^palette Optional\(NotebookKit\.PaletteMode\.search\): \[קבצים\] "
        + re.escape(TARGET) + r"(?: \(|$)", lines[0]) is not None)

def structural_focus_selector(path):
    # Native discovery returns only one-based indexes, never an AppleScript
    # object/name specifier (which can resolve to a different Notebook process).
    assert isinstance(path, list) and 1 <= len(path) <= 16
    assert all(type(index) is int and 1 <= index <= 256 for index in path)
    return "".join("UI element %d of " % index for index in reversed(path)) + \
        "window 1 of application process ix"


def palette_focus_path_native(pid, window, seconds_left):
    assert type(pid) is int and pid > 1
    # Follow only native focus ancestry with PRO-02's existing bounded reader.
    # Return scalar indexes to the original in-key System Events focus guard.
    helper = HERE / "public_ax_reader.py"
    assert digest(helper) == PUBLIC_AX_READER_SHA
    spec = importlib.util.spec_from_file_location("reused_pro02_public_ax", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with module.NativeAX(seconds_left) as ax:
        ax.a.AXUIElementGetPid.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        ax.a.AXUIElementGetPid.restype = ctypes.c_int
        ax.f.CFEqual.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        ax.f.CFEqual.restype = ctypes.c_bool
        def require_pid(element):
            actual = ctypes.c_int()
            assert ax.a.AXUIElementGetPid(element, ctypes.byref(actual)) == 0
            assert actual.value == pid, "Foreign native focus ancestry"
        def equal(a, b):
            return bool(ax.f.CFEqual(a, b))
        def optional_text(element, name):
            try:
                return ax.text(element, name)
            except AssertionError:
                # These labels were optional in the original guard. Role,
                # focus, value, identity and geometry are never optional.
                return ""
        app = ax.application(pid)
        require_pid(app)
        assert ax.boolean(app, "AXFrontmost"), "Owned palette app not frontmost"
        windows = ax.array(app, "AXWindows")
        assert len(windows) == 1, "Original palette window ambiguous"
        native_window = windows[0]
        require_pid(native_window)
        focused = ax.copy(app, "AXFocusedUIElement")
        require_pid(focused)
        assert equal(ax.copy(focused, "AXWindow"), native_window)
        assert ax.text(native_window, "AXTitle") == window["title"]
        bounds = window["bounds"]
        assert ax.geometry(native_window) == {
            "X": bounds["x"], "Y": bounds["y"],
            "Width": bounds["width"], "Height": bounds["height"]}
        data = {"role": ax.text(focused, "AXRole"),
                "focused": ax.boolean(focused, "AXFocused"),
                "description": optional_text(focused, "AXDescription"),
                "title": optional_text(focused, "AXTitle"),
                "placeholder": optional_text(focused, "AXPlaceholderValue"),
                "value": ax.text(focused, "AXValue")}
        assert data["role"] == "AXTextField" and data["focused"] is True
        reverse_path, node = [], focused
        while not equal(node, native_window):
            assert seconds_left() > 0 and len(reverse_path) < 16
            parent = ax.copy(node, "AXParent")
            require_pid(parent)
            children = ax.array(parent, "AXChildren")
            matches = [index + 1 for index, child in enumerate(children) if equal(child, node)]
            assert len(matches) == 1, "Native focused ancestry is not uniquely structural"
            reverse_path.append(matches[0])
            node = parent
        data["path"] = list(reversed(reverse_path))
        structural_focus_selector(data["path"])
        assert equal(ax.copy(app, "AXFocusedUIElement"), focused)
        assert equal(ax.copy(focused, "AXWindow"), native_window)
        assert ax.boolean(app, "AXFrontmost")
        return {"pid": pid, "windowIndex": 1, "focused": data,
                "objectReferencesReturned": False,
                "nativeReader": "Reused PRO-02 bounded public AX class",
                "nativeReaderSHA256": PUBLIC_AX_READER_SHA,
                "ancestryLength": len(reverse_path)}


def palette_focus_guard_script(window, expected_value, path):
    # Re-read every scalar through the numeric path inside the actual original
    # key script. No AXFocusedUIElement reference is rebound by process name.
    assert expected_value in ("", TARGET)
    selector = structural_focus_selector(path)
    title = window["title"]
    assert isinstance(title, str) and title and all(ord(c) >= 32 for c in title)
    bounds = window["bounds"]
    assert all(type(bounds[k]) in (int, float) and math.isfinite(bounds[k])
               for k in ("x", "y", "width", "height"))
    q = lambda value: json.dumps(value, ensure_ascii=False)
    position = "{%s, %s}" % (bounds["x"], bounds["y"])
    size = "{%s, %s}" % (bounds["width"], bounds["height"])
    return '''if frontmost of application process ix is not true then error "Owned app not frontmost"
if (count of windows of application process ix) is not 1 then error "Original palette window ambiguous"
set focusedRole to value of attribute "AXRole" of %s
if focusedRole is not "AXTextField" then error "Original palette text field not focused"
if (value of attribute "AXFocused" of %s) is not true then error "Original palette focus absent"
set focusedDescription to ""
set focusedTitle to ""
set focusedPlaceholder to ""
try
set focusedDescription to value of attribute "AXDescription" of %s
end try
try
set focusedTitle to value of attribute "AXTitle" of %s
end try
try
set focusedPlaceholder to value of attribute "AXPlaceholderValue" of %s
end try
if focusedDescription is not %s and focusedTitle is not %s then
if focusedDescription is not "" or focusedTitle is not "" or focusedPlaceholder is not %s then error "Original palette source label/placeholder mismatch"
end if
set focusedValue to value of attribute "AXValue" of %s
if focusedValue is not %s then error "Original palette query value mismatch"
if (name of window 1 of application process ix) is not %s then error "Original palette window title mismatch"
if (position of window 1 of application process ix) is not %s then error "Original palette window position mismatch"
if (size of window 1 of application process ix) is not %s then error "Original palette window size mismatch"
''' % (selector, selector, selector, selector, selector, q(PALETTE_LABEL), q(PALETTE_LABEL), q(PALETTE_PLACEHOLDER),
       selector, q(expected_value), q(title), position, size)


def view_records(text, kind):
    # Accept only the four actual CGRect numeric fields; preserve raw format.
    # Closed scale evidence contains no views output, so Apple-format/runtime
    # compatibility is deliberately unqualified until the first real readback.
    number = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
    pattern = re.compile(r"^view (\S+) frame=(.+) hidden=(true|false) subviews=(\d+)$", re.MULTILINE)
    values = []
    for match in pattern.finditer(text):
        name, raw_frame, hidden, children = match.groups()
        if kind not in name or hidden != "false":
            continue
        frame = re.sub(r"\b(?:x|y|width|height)\s*:", "", raw_frame)
        numbers = re.findall(number, frame)
        leftover = re.sub(number, "", frame)
        assert len(numbers) == 4 and not re.sub(r"[(){}\s,]", "", leftover), "Unknown native CGRect serialization"
        x, y, width, height = map(float, numbers)
        assert all(math.isfinite(value) for value in [x, y, width, height])
        values.append(dict(className=name, x=x, y=y, width=width, height=height,
                           subviews=int(children), rawFrame=raw_frame))
    return values


def sidebar_geometry(text, window):
    outlines = [v for v in view_records(text, "SidebarOutlineView")
                if v["width"] > 50 and v["height"] > 50]
    assert len(outlines) == 1, "One actually mounted SidebarOutlineView is required"
    outline = outlines[0]
    clips = [v for v in view_records(text, "NSClipView")
             if v["width"] > 50 and v["height"] > 100
             and abs(v["x"] - outline["x"]) <= 2
             and abs(v["width"] - outline["width"]) <= 2]
    assert len(clips) == 1, "Sidebar clip geometry is ambiguous; never guess a wheel target"
    clip = clips[0]
    bounds = window["bounds"]
    assert 0 <= clip["x"] and 0 <= clip["y"]
    assert clip["x"] + clip["width"] <= bounds["width"] + 1
    assert clip["y"] + clip["height"] <= bounds["height"] + 1
    point = {"x": bounds["x"] + clip["x"] + clip["width"] / 2,
             "y": bounds["y"] + bounds["height"] - clip["y"] - clip["height"] / 2}
    return {"outline": outline, "clip": clip, "globalWheelPoint": point,
            "source": "Original mounted NSView geometry, never sidebar row enumeration"}


class TrackingChildren(set):
    def __init__(self, owner):
        super().__init__()
        self.owner = owner

    def add(self, pid):
        # Instrumentation must not raise between Popen and f266's communicate
        # cleanup boundary. Preserve the known child even if its receipt fails.
        super().add(pid)
        record = {"at": now(), "pid": pid, "processGroup": pid,
                  "command": self.owner.active_child,
                  "scope": "New child created by unchanged original f266 run"}
        self.owner.children_history.append(record)
        self.owner.current_child = record
        try:
            record["identity"] = process_identity(pid)
            save_once(self.owner.attempt / ("PROCESS-child-%03d.json" % len(self.owner.children_history)), record)
        except BaseException as error:
            record["trackingError"] = repr(error)


class SidebarObserver:
    # No Recovery constructor/prepare/execute/cycle is called. In particular no
    # 200-cycle sequence, open/edit/save, app launch or sync mutation is inherited.
    wait_text = ORIGINAL.Recovery.wait_text
    ax_script = ORIGINAL.Recovery.ax_script
    apps = ORIGINAL.Recovery.apps
    scope_matches = ORIGINAL.Recovery.scope_matches
    pid_rows = ORIGINAL.Recovery.pid_rows

    def __init__(self, plan_path):
        self.plan_path = Path(plan_path).resolve()
        self.plan = json.loads(self.plan_path.read_text())
        self.root = ROOT
        self.attempt = ROOT / ("attempt-%02d" % self.plan["attempt"])
        self.attempt.mkdir(exist_ok=False)
        # The original trusted controller is root. Only this newly created own
        # output directory is assigned to m1 for original screenshot children.
        assert os.getuid() == 0, "Use the original Sentinel foreground controller context"
        os.chown(self.attempt, 501, 20)
        self.lease = (ROOT / "sidebar-observation.lock").open("a+")
        fcntl.flock(self.lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.app = APP
        self.exe = str(APP / "Contents/MacOS/Notebook")
        self.pid = self.plan["pid"]
        self.identity = None
        self.window = None
        self.library = Path(self.plan["libraryPath"]).resolve()
        self.commands = Path(self.plan["commandsPath"]).resolve()
        self.command_log = Path(str(self.commands) + ".log")
        self.start = time.monotonic()
        self.deadline = self.start + 300
        self.hard_deadline = self.start + 330
        self.abort = threading.Event()
        self.children_lock = threading.Lock()
        self.events_lock = threading.Lock()
        self.children_history = []
        self.child_pids = TrackingChildren(self)
        self.current_child = None
        self.active_child = []
        self.actions = []
        self.request_number = 0
        self.focus_number = 0
        self.read_number = 0
        self.observation_deadline = None
        self.admitted = False
        self.last_body = None
        self.last_native = None
        self.expected = None
        self.captures = []
        self.result = {"schema": "NotebookSidebarObservationResult.v1",
                       "sourceSHA": SOURCE, "state": "NOT_RUN",
                       "startedAt": now(), "cyclesPlanned": 1,
                       "nativeAcceptanceClaim": False,
                       "gapCause": "OPEN_OBSERVED_NOT_YET_REPRODUCED",
                       "appLaunchesByController": 0, "documentEditsOrSavesByController": 0,
                       "originalCommandFileWritten": False,
                       "appPhysicalClosure": "ROOT_OWNS_HANDOFF_AND_CLOSURE",
                       "route": ROUTE, "frozenRecoverySHA256": ORIGINAL_SHA,
                       "qualifiedReadinessRunnerSHA256": TRUSTED_READINESS_SHA,
                       "nativeBodySelector": "Original structural window 1/text area path",
                       "directAXWindowIDBindingClaim": False}

    def event(self, action, status, **details):
        with self.events_lock:
            with (self.attempt / "EVENTS.jsonl").open("a") as stream:
                stream.write(json.dumps({"at": now(), "action": action,
                                         "status": status, **details}, ensure_ascii=False) + "\n")
                stream.flush()
                os.fsync(stream.fileno())

    def check(self):
        if self.abort.is_set() or time.monotonic() >= self.deadline:
            raise RuntimeError("FINITE_SIDEBAR_OBSERVATION_DEADLINE")
        if self.identity is not None:
            current = process_identity(self.pid)
            assert current is not None and birth(current) == birth(self.identity), "Owned app incarnation retired"

    def run(self, args, timeout=6, check=True, safety=True):
        if self.observation_deadline is not None:
            remaining = self.observation_deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError("NATIVE_READ_BUDGET_EXHAUSTED_WITHOUT_DISPATCH")
            timeout = min(timeout, remaining)
        actual_args = PREFIX + list(map(str, args))
        self.active_child = actual_args
        self.current_child = None
        result, error = None, None
        try:
            result = ORIGINAL.Recovery.run(self, actual_args, timeout=timeout, check=check, safety=safety)
            return result
        except BaseException as exc:
            error = exc
            raise
        finally:
            record = self.current_child
            if record is not None:
                pid = record["pid"]
                try:
                    current = process_identity(pid)
                    try:
                        os.killpg(pid, 0)
                        group_exists = True
                    except ProcessLookupError:
                        group_exists = False
                    observed = {"at": now(), "pid": pid, "identityAfter": current,
                                "groupStillExists": group_exists,
                                "returncode": result["rc"] if result else getattr(error, "returncode", None),
                                "error": None if error is None else repr(error),
                                "globalPhysicalClosure": "ROOT_MUST_VERIFY"}
                except BaseException as observation_error:
                    observed = {"at": now(), "pid": pid, "closureObservationError": repr(observation_error)}
                save_once(self.attempt / ("CHILD-EXIT-%03d.json" % len(self.children_history)), observed)

    def jxa(self, code, safety=True):
        response = self.run(["/usr/bin/osascript", "-l", "JavaScript", "-e", code], safety=safety)
        return json.loads(response["out"])

    def state(self, safety=True):
        value = ORIGINAL.Recovery.state(self, safety=safety)
        current = process_identity(self.pid)
        assert current is not None and birth(current) == self.plan["processBirth"]
        assert not value["hidden"] and value["frontmostPID"] == self.pid
        windows = [w for w in value["windows"]
                   if w.get("kCGWindowIsOnscreen") and w.get("kCGWindowBounds", {}).get("Width", 0) > 500
                   and w.get("kCGWindowBounds", {}).get("Height", 0) > 200]
        assert len(windows) == 1, "Require one unambiguous current main window"
        raw = windows[0]
        assert raw["kCGWindowNumber"] == self.plan["window"]["id"]
        rect = raw["kCGWindowBounds"]
        selected = {"id": raw["kCGWindowNumber"], "title": raw.get("kCGWindowName", ""),
                    "bounds": {"x": rect["X"], "y": rect["Y"],
                               "width": rect["Width"], "height": rect["Height"]}}
        assert selected["title"], "Window title unavailable"
        if self.window is not None:
            assert selected["id"] == self.window["id"] and selected["bounds"] == self.window["bounds"]
        self.window = selected
        return {"process": value, "identity": current, "window": selected}

    def verify_library(self, initial=False):
        path = Path(self.plan["libraryManifestPath"])
        assert digest(path) == self.plan["libraryManifestSHA256"]
        manifest = json.loads(path.read_text())
        assert manifest["sourceSHA"] == SOURCE
        assert Path(manifest["sourceLibrary"]) == ORIGINAL_LIBRARY
        assert Path(manifest["copiedLibrary"]).resolve() == self.library
        files = manifest["files"]
        assert files and len({r["path"] for r in files}) == len(files)
        mismatches = []
        for row in files:
            relative = Path(row["path"])
            assert not relative.is_absolute() and ".." not in relative.parts
            item = self.library / relative
            if (not item.is_file() or item.is_symlink()
                    or not item.resolve().is_relative_to(self.library)
                    or digest(item) != row["sha256"]):
                mismatches.append(str(relative))
        assert not mismatches, {"changedOriginalPayload": mismatches}
        known = {row["path"] for row in files}
        new_markdown = [str(p.relative_to(self.library)) for p in self.library.rglob("*.md")
                        if str(p.relative_to(self.library)) not in known]
        assert not new_markdown, {"unexpectedMarkdown": new_markdown}
        return {"manifestSHA256": digest(path), "originalPayloadFilesUnchanged": len(files),
                "unexpectedMarkdown": [], "sourceLibraryWritten": False,
                "rootMustRecheckAfterNormalAppClosure": True}

    def verify_app(self):
        path = Path(self.plan["appMembersPath"])
        assert digest(path) == self.plan["appMembersSHA256"]
        expected = json.loads(path.read_text())
        if isinstance(expected, dict):
            expected = expected["members"]
        assert isinstance(expected, list) and expected
        assert ORIGINAL.Recovery.app_identity(self) == expected
        assert digest(self.exe) == APP_SHA
        return {"membersSHA256": digest(path), "memberCount": len(expected), "executableSHA256": APP_SHA}

    def prepare(self):
        p = self.plan
        assert p["schema"] == "NotebookSidebarObservationPlan.v1" and p["sourceSHA"] == SOURCE
        assert p["rootAgentID"] == ROOT_AGENT and p["rootOwnsAppWindowAndCommandFile"] is True
        assert p["rootGUIAdmitted"] is True and p["rootContinuousResourceObservationConfirmed"] is True
        assert isinstance(p["ownerJoinEvidence"], str) and p["ownerJoinEvidence"]
        assert 0 <= time.time() - p["observedAtEpoch"] < 180
        assert p["wallSeconds"] == 330 and p["language"] == "he"
        assert p["runnerSHA256"] == digest(__file__)
        assert Path(p["appPath"]) == APP and p["appBinarySHA256"] == APP_SHA and p["bundleIdentifier"] == BUNDLE
        assert Path(p["sourceLibraryPath"]) == ORIGINAL_LIBRARY
        assert self.library == ROOT / "library" and not (ROOT / "library").is_symlink()
        assert self.commands == ROOT / "commands.txt" and not self.commands.is_symlink()
        assert self.commands.is_file() and self.command_log.is_file()
        assert os.getuid() == 0 and p["route"] == ROUTE
        assert p["originalRecoverySHA256"] == ORIGINAL_SHA
        assert digest(HERE / "process_guard.py") == PROCESS_GUARD_SHA
        assert p["rootObservedCurrentRouteTrustedBeforeAppLaunch"] is True
        assert isinstance(p["rootTrustBeforeAppLaunchEvidence"], str) and p["rootTrustBeforeAppLaunchEvidence"]
        assert self.run(["/bin/launchctl", "managername"])["out"].strip() == "Aqua"
        assert self.run(["/bin/launchctl", "manageruid"])["out"].strip() == "501"
        trusted = self.jxa('ObjC.import("ApplicationServices");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted())});')
        save_once(self.attempt / "CURRENT-ORIGINAL-ROUTE-TRUST.json",
                  {"at": now(), "route": ROUTE, "actual": trusted,
                   "requestedPermission": False, "beforeAnyControllerNavigation": True})
        assert trusted["axTrusted"] is True, "Existing route must already be authorized; do not request access"
        # Original sync safety values are only read. Never reset a preference.
        pref = self.run(["/usr/bin/defaults", "export", BUNDLE, "-"])["out"].encode()
        values = plistlib.loads(pref)
        cfg = json.loads(values["AppleNotesSync.configuration.v1"])
        assert cfg["automatically"] is False and values["AppleNotesSync.direction.v2"] == "importOnly"
        assert values["AppleNotesSync.batchSize.v2"] == 1
        save_once(self.attempt / "SYNC-READ-ONLY-GUARD.json",
                  {"automatically": False, "direction": "importOnly", "batchSize": 1, "preferencesWritten": False})
        save_once(self.attempt / "APP-BEFORE.json", self.verify_app())
        self.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(APP)], timeout=6)
        save_once(self.attempt / "LIBRARY-BEFORE.json", self.verify_library(initial=True))
        relative = Path(p["targetRelativePath"])
        assert not relative.is_absolute() and ".." not in relative.parts and relative.stem == TARGET
        target = self.library / relative
        assert target.resolve().is_relative_to(self.library) and not target.is_symlink()
        assert digest(target) == p["targetSHA256"]
        self.expected = target.read_bytes().decode("utf-8")
        self.identity = process_identity(self.pid)
        assert birth(self.identity) == p["processBirth"]
        owned_apps = self.apps()
        assert [row["pid"] for row in owned_apps] == [self.pid], "Require exactly this PID in the copied-library scope"
        save_once(self.attempt / "ORIGINAL-APP-SCOPE.json", {"at": now(), "apps": owned_apps})
        state = self.state()
        assert state["window"] == p["window"]
        require_single_structural_window(state)
        available_report = self.run(["/usr/bin/memory_pressure", "-Q"])["out"]
        match = re.search(r"System-wide memory free percentage:\s*(\d+)%", available_report)
        assert match
        memory_size = int(self.run(["/usr/sbin/sysctl", "-n", "hw.memsize"])["out"])
        pressure = int(self.run(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"])["out"])
        fields = ("ownNeedGiB", "foreignMarginGiB", "osMarginGiB",
                  "ownRAMNeedGiB", "foreignRAMMarginGiB", "osRAMMarginGiB")
        for key in fields:
            assert type(p[key]) in (int, float) and math.isfinite(p[key]) and p[key] >= 0
        assert p["ownNeedGiB"] > 0 and p["ownRAMNeedGiB"] > 0
        assert p["osMarginGiB"] >= 1 and p["osRAMMarginGiB"] >= 1
        disk = os.statvfs(ROOT)
        free = disk.f_bavail * disk.f_frsize
        available = memory_size * int(match.group(1)) // 100
        assert pressure < 4 and free >= sum(p[k] for k in fields[:3]) * GIB
        assert available >= sum(p[k] for k in fields[3:]) * GIB
        save_once(self.attempt / "ADMISSION.json", {"at": now(), "plan": p, "planSHA256": digest(self.plan_path),
                  "actualState": state, "freeDiskBytes": free, "estimatedAvailableMemoryBytes": available,
                  "memoryPressureLevel": pressure, "controllerContinuousMemoryLimitClaim": False})
        self.debug_query("listener-ready", ["usewindow main", "windows"])
        self.admitted = True
        self.result["state"] = "ADMITTED_NOT_NAVIGATED"

    def debug_query(self, label, commands):
        self.check()
        allowed = {"usewindow main", "windows", "palette rows", "scrollers",
                   "views SidebarOutlineView", "views NSClipView",
                   "views SidebarRowView", "views SidebarFileCell"}
        assert all(item in allowed for item in commands)
        offset = self.command_log.stat().st_size
        with self.commands.open("a") as stream:
            sequence = commands if commands and commands[-1] == "windows" else commands + ["windows"]
            stream.write("\n".join(sequence) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        until = min(self.deadline, time.monotonic() + 6)
        body = ""
        while time.monotonic() < until:
            self.check()
            with self.command_log.open("rb") as stream:
                stream.seek(offset)
                body = stream.read().decode("utf-8", errors="strict")
            if 'window "' in body:
                self.read_number += 1
                path = self.attempt / ("DEBUG-%02d-%s.txt" % (self.read_number, label))
                path.write_text(body)
                self.event(label, "ORIGINAL_DEBUG_READ", commands=commands, logSHA256=digest(path))
                return body
            time.sleep(.1)
        raise RuntimeError("ORIGINAL_COMMAND_LISTENER_READ_TIMEOUT_" + label)

    def dispatch_once(self, name, callback):
        self.check()
        assert name not in self.actions, "Uncertain navigation may never be replayed"
        self.actions.append(name)
        self.event(name, "DISPATCH_INTENT", sequence=len(self.actions), replayPermitted=False)
        result = callback()
        self.event(name, "DISPATCH_RETURNED", result=result, acceptanceClaim=False)
        return result

    def discover_palette_focus(self, window):
        return palette_focus_path_native(self.pid, window,
            lambda: self.observation_deadline - time.monotonic())

    def require_palette_focus(self, expected_value):
        # Read-only admission before a typing/Return intent is created. Repeat
        # this same narrow native guard inside the actual one-shot key script.
        self.focus_number += 1
        self.observation_deadline = time.monotonic() + 6
        receipt = {"at": now(), "pid": self.pid, "processBirth": self.plan["processBirth"],
                   "route": ROUTE, "sourceLabel": PALETTE_LABEL, "sourcePlaceholder": PALETTE_PLACEHOLDER,
                   "expectedNativeValue": expected_value, "inputDispatchedByProbe": False}
        try:
            before = self.state()
            require_single_structural_window(before)
            discovery = self.discover_palette_focus(before["window"])
            receipt["nativeStructuralFocusDiscovery"] = discovery
            assert discovery["pid"] == self.pid and discovery["windowIndex"] == 1
            focused = discovery["focused"]
            assert focused["role"] == "AXTextField" and focused["focused"] is True
            assert (PALETTE_LABEL in (focused["description"], focused["title"]) or
                    (focused["description"] == focused["title"] == "" and
                     focused.get("placeholder", "") == PALETTE_PLACEHOLDER)), "Original palette source identity mismatch"
            assert focused["value"] == expected_value
            guard = palette_focus_guard_script(before["window"], expected_value, focused["path"])
            code = self.ax_script(guard + 'return "ORIGINAL_PALETTE_FOCUS_VERIFIED" & linefeed & focusedRole & linefeed & focusedDescription & linefeed & focusedTitle & linefeed & focusedPlaceholder & linefeed & focusedValue')
            receipt["before"] = before
            receipt["nativeGuardScriptSHA256"] = digest_bytes(code.encode())
            result = self.run(["/usr/bin/osascript", "-e", code], timeout=6)
            receipt["originalRouteNativeResult"] = result
            assert result["rc"] == 0 and result["out"].splitlines()[0] == "ORIGINAL_PALETTE_FOCUS_VERIFIED"
            after = self.state()
            receipt["after"] = after
            require_same_native_authority(before, after)
            assert time.monotonic() < self.observation_deadline
            receipt["sameOwnerNativeFocusVerified"] = True
            return guard
        except BaseException as error:
            receipt["error"] = repr(error)
            raise
        finally:
            self.observation_deadline = None
            save_once(self.attempt / ("PALETTE-FOCUS-%02d.json" % self.focus_number), receipt)

    def key(self, name, script, expected_palette_value=None):
        self.state()
        guard = ""
        if expected_palette_value is not None:
            guard = self.require_palette_focus(expected_palette_value)
        code = self.ax_script(guard + "tell application process ix\nif frontmost is not true then error \"Owned app not frontmost\"\n" +
                              script + "\nend tell")
        return self.dispatch_once(name, lambda: self.run(["/usr/bin/osascript", "-e", code], timeout=6))

    def ax_text(self, timeout=6):
        # Keep the original f266 read itself and its typed closed-child timeout.
        # All native children, including metadata before/after, share this one
        # <=6-second read budget. Only original wait_text may repeat a read.
        self.observation_deadline = time.monotonic() + min(6, timeout)
        self.request_number += 1
        receipt = {"at": now(), "route": ROUTE, "pid": self.pid,
                   "processBirth": self.plan["processBirth"],
                   "selector": "Original f266 structural window 1/text area path",
                   "directAXWindowIDBindingClaim": False}
        try:
            before = self.state()
            require_single_structural_window(before)
            receipt["before"] = before
            if before["window"]["title"] != TARGET:
                # The original 20-second wait_text loop alone may retry this
                # read-only readiness observation. Never read or accept a body
                # while the owned Return navigation still has its old title.
                assert time.monotonic() < self.observation_deadline
                receipt["bodyReadDeferred"] = "TARGET_WINDOW_TITLE_NOT_READY"
                receipt["nativeBodyReadExecuted"] = False
                return {"rc": 1, "out": "", "err": "TARGET_WINDOW_TITLE_NOT_READY",
                        "nativeBodyReadExecuted": False}
            original = ORIGINAL.Recovery.ax_text(self, timeout=timeout)
            receipt["originalResult"] = original
            after = self.state()
            receipt["after"] = after
            require_same_native_authority(before, after)
            assert time.monotonic() < self.observation_deadline
            receipt["beforeAfterSameOwnedProcessAndCGWindow"] = True
            if original["rc"] == 0:
                body = original["out"].encode("utf-8")
                receipt["fullNativeOutput"] = {"utf8Base64": base64.b64encode(body).decode("ascii"),
                    "sha256": digest_bytes(body), "bytes": len(body),
                    "utf16Length": len(original["out"].encode("utf-16-le")) // 2}
                self.last_body, self.last_native = original["out"], receipt
            return original
        except BaseException as error:
            receipt["error"] = repr(error)
            receipt["typedClosedChildTimeout"] = isinstance(error, ORIGINAL.ClosedChildTimeout)
            raise
        finally:
            save_once(self.attempt / ("ORIGINAL-AX-%03d.json" % self.request_number), receipt)
            self.observation_deadline = None

    def confirm_target(self, label):
        # Byte-lossless observation is saved separately. Comparison preserves
        # f266's original trailing-newline policy; no fixture text is returned
        # from ax_text or substituted for a failed native read.
        self.wait_text(self.expected, label, seconds=20)
        assert self.window["title"] == TARGET
        assert self.last_body.rstrip("\n") == self.expected.rstrip("\n")
        self.event(label, "NATIVE_BODY_CONFIRMED",
                   actualBodySHA256=digest_bytes(self.last_body.encode()),
                   expectedFileSHA256=self.plan["targetSHA256"],
                   comparison="Original f266 trailing-newline policy",
                   windowID=self.window["id"])

    def capture(self, label):
        self.confirm_target(label + "-body-before")
        before = self.state()
        frames = self.debug_query(label + "-geometry",
            ["scrollers", "views SidebarOutlineView", "views NSClipView",
             "views SidebarRowView", "views SidebarFileCell"])
        shot = self.attempt / (label + ".png")
        self.run(["/usr/sbin/screencapture", "-x", "-l", str(before["window"]["id"]), str(shot)], timeout=6)
        assert shot.is_file() and shot.stat().st_size > 0
        after = self.state()
        assert before["window"] == after["window"]
        self.confirm_target(label + "-body-after")
        geometry, geometry_error = None, None
        try:
            geometry = sidebar_geometry(frames, before["window"])
        except BaseException as error:
            geometry_error = repr(error)
        receipt = {"at": now(), "label": label, "window": after["window"], "geometry": geometry,
                   "geometryError": geometry_error,
                   "screenshot": str(shot), "screenshotSHA256": digest(shot),
                   "actualBodySHA256": digest_bytes(self.last_body.encode()),
                   "gapVisualConclusion": "ROOT_MUST_INSPECT_ACTUAL_IMAGE"}
        save_once(self.attempt / (label + ".json"), receipt)
        self.captures.append(receipt)
        assert geometry_error is None, "Native frame screenshot preserved; wheel target is unqualified: " + str(geometry_error)
        return receipt

    def wheel(self, name, geometry, amount):
        self.state()
        request = {"pid": self.pid, "processBirth": self.plan["processBirth"],
                   "point": geometry["globalWheelPoint"], "amount": amount}
        path = self.attempt / (name + "-request.json")
        save_once(path, request)
        result = self.dispatch_once(name, lambda: self.run(
            ["/usr/bin/python3", str(Path(__file__).resolve()), "--wheel", str(path)], timeout=6, check=False))
        assert result["rc"] == 0, "Native wheel child failed; full dispatch receipt retained"
        return result

    def execute(self):
        try:
            self.prepare()
            self.key("native-cmd-k", 'keystroke "k" using command down')
            palette = self.debug_query("palette-open", ["palette rows"])
            assert "PaletteMode.search" in palette, "Native Cmd-K did not expose the original search palette"
            self.key("native-type-query", 'keystroke "' + TARGET + '"', expected_palette_value="")
            until = min(self.deadline, time.monotonic() + 6)
            while True:
                palette = self.debug_query("palette-target", ["palette rows"])
                if palette_target_is_first(palette):
                    break
                assert time.monotonic() < until, "Exact target is not the original first file result"
                time.sleep(.1)
            self.key("native-return", "key code 36", expected_palette_value=TARGET)
            first = self.capture("native-baseline-1")
            time.sleep(.5)
            second = self.capture("native-baseline-2")
            self.wheel("native-wheel-away", second["geometry"], 8)
            time.sleep(.5)
            away = self.capture("native-wheel-away")
            moved = abs(away["geometry"]["outline"]["y"] - second["geometry"]["outline"]["y"]) > .5
            assert moved, "Native wheel dispatch did not establish actual Sidebar movement"
            self.wheel("native-wheel-return", away["geometry"], -8)
            time.sleep(.5)
            returned = self.capture("native-wheel-return")
            # Instrumentation which can materialize preceding cells comes only
            # after both genuine Cmd-K and native wheel baseline observations.
            def clickrow():
                with self.commands.open("a") as stream:
                    stream.write("clickrow " + TARGET + "\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                return {"command": "clickrow " + TARGET, "instrumentedComparisonOnly": True}
            self.state()
            self.dispatch_once("original-clickrow-comparison", clickrow)
            compared = self.capture("instrumented-clickrow-1")
            time.sleep(.5)
            self.capture("instrumented-clickrow-2")
            self.result.update(state="OBSERVATIONS_CAPTURED_PENDING_ROOT_VISUAL_REVIEW_AND_CLOSURE",
                               nativeWheelMovementObserved=True,
                               wheelReturnedWithinOnePoint=abs(returned["geometry"]["outline"]["y"] -
                                                              second["geometry"]["outline"]["y"]) <= 1,
                               gapCause="UNDETERMINED_PENDING_ACTUAL_IMAGE_COMPARISON",
                               captures=len(self.captures))
        except BaseException as error:
            self.result.update(state="OBSERVATION_FAILED_NO_PRODUCT_CAUSE_CLAIM",
                               error=repr(error), traceback=traceback.format_exc())
        finally:
            self.result["actionsDispatched"] = list(self.actions)
            self.result["captures"] = self.captures
            if self.admitted and self.result["state"] != "OBSERVATIONS_CAPTURED_PENDING_ROOT_VISUAL_REVIEW_AND_CLOSURE":
                try:
                    diagnostic_state = self.state(safety=False)
                    diagnostic = self.attempt / "diagnostic-failure-unqualified.png"
                    self.run(["/usr/sbin/screencapture", "-x", "-l", str(diagnostic_state["window"]["id"]), str(diagnostic)],
                             timeout=6, safety=False)
                    self.result["diagnosticScreenshot"] = {"path": str(diagnostic), "sha256": digest(diagnostic),
                        "nativeBodyOrGapAcceptance": False, "state": diagnostic_state}
                except BaseException as diagnostic_error:
                    self.result["diagnosticScreenshotError"] = repr(diagnostic_error)
            try:
                save_once(self.attempt / "APP-AFTER.json", self.verify_app())
                save_once(self.attempt / "LIBRARY-AFTER.json", self.verify_library())
                self.result["sourcePayloadAndAppUnchangedBeforeRootClosure"] = True
            except BaseException as error:
                self.result["postflightError"] = repr(error)
                self.result["sourcePayloadAndAppUnchangedBeforeRootClosure"] = False
                self.result["state"] = "OBSERVATION_FAILED_POSTFLIGHT"
            groups = []
            for row in self.children_history:
                try:
                    os.killpg(row["processGroup"], 0)
                    exists = True
                except ProcessLookupError:
                    exists = False
                except BaseException as group_error:
                    groups.append({"pid": row["pid"], "processGroup": row["processGroup"],
                                   "groupStillExists": None, "observationError": repr(group_error)})
                    continue
                groups.append({"pid": row["pid"], "processGroup": row["processGroup"],
                               "groupStillExists": exists})
            self.result["ownedChildGroupsAbsent"] = all(row["groupStillExists"] is False for row in groups)
            self.result["childReceiptTrackingErrors"] = [row for row in self.children_history if "trackingError" in row]
            save_once(self.attempt / "CHILD-GROUPS-AFTER.json",
                      {"groups": groups, "rootMustCheckEscapedDescendants": True})
            if not self.result["ownedChildGroupsAbsent"] or self.result["childReceiptTrackingErrors"]:
                self.result["state"] = "OBSERVATION_FAILED_UNQUALIFIED_CHILD_CLOSURE"
            self.result["endedAt"] = now()
            save_once(self.attempt / "RESULT.json", self.result)
            print(json.dumps(self.result), flush=True)
            self.lease.close()
        return 0 if self.result["state"] == "OBSERVATIONS_CAPTURED_PENDING_ROOT_VISUAL_REVIEW_AND_CLOSURE" else 1


def wheel_child(path):
    """One PID-bound mouse-move prelude and the original wheel; still an experiment."""
    request = json.loads(Path(path).read_text())
    pid = request["pid"]
    assert type(pid) is int and pid > 1
    assert birth(process_identity(pid)) == request["processBirth"]
    amount = request["amount"]
    assert amount in (-8, 8)
    point = request["point"]
    assert all(type(point[key]) in (int, float) and math.isfinite(point[key]) for key in ["x", "y"])
    class CGPoint(ctypes.Structure):
        _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]
    cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    cg.CGPreflightPostEventAccess.argtypes = []
    cg.CGPreflightPostEventAccess.restype = ctypes.c_bool
    cg.CGEventCreate.argtypes = [ctypes.c_void_p]
    cg.CGEventCreate.restype = ctypes.c_void_p
    cg.CGEventGetLocation.argtypes = [ctypes.c_void_p]
    cg.CGEventGetLocation.restype = CGPoint
    cg.CGEventCreateMouseEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint32, CGPoint, ctypes.c_uint32]
    cg.CGEventCreateMouseEvent.restype = ctypes.c_void_p
    cg.CGEventCreateScrollWheelEvent2.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                                                ctypes.c_int32, ctypes.c_int32, ctypes.c_int32]
    cg.CGEventCreateScrollWheelEvent2.restype = ctypes.c_void_p
    cg.CGEventSetLocation.argtypes = [ctypes.c_void_p, CGPoint]
    cg.CGEventSetLocation.restype = None
    cg.CGEventPostToPid.argtypes = [ctypes.c_int, ctypes.c_void_p]
    cg.CGEventPostToPid.restype = None
    cf.CFRelease.argtypes = [ctypes.c_void_p]
    cf.CFRelease.restype = None

    def cursor_position():
        sample = cg.CGEventCreate(None)
        assert sample, "Native cursor sample allocation failed"
        try:
            location = cg.CGEventGetLocation(sample)
            assert math.isfinite(location.x) and math.isfinite(location.y)
            return {"x": location.x, "y": location.y}
        finally:
            cf.CFRelease(sample)

    receipt = {"status": "REFUSED_OR_PARTIAL_DISPATCH", "pid": pid, "amount": amount,
               "point": point, "returnedPosts": [], "acceptanceClaim": False,
               "source": "Public PID-bound mouse-move prelude plus original native wheel"}
    move = event = None
    try:
        assert cg.CGPreflightPostEventAccess(), "Posting permission absent; no permission request"
        receipt["cursorBefore"] = cursor_position()
        move = cg.CGEventCreateMouseEvent(None, 5, CGPoint(point["x"], point["y"]), 0)
        event = cg.CGEventCreateScrollWheelEvent2(None, 1, 1, amount, 0, 0)
        assert move and event, "Native mouse-move or wheel allocation failed"
        cg.CGEventSetLocation(event, CGPoint(point["x"], point["y"]))
        assert birth(process_identity(pid)) == request["processBirth"]
        cg.CGEventPostToPid(pid, move)
        receipt["returnedPosts"].append("mouseMoved")
        receipt["cursorAfterPrelude"] = cursor_position()
        assert receipt["cursorBefore"] == receipt["cursorAfterPrelude"], "Cursor changed; wheel refused"
        assert birth(process_identity(pid)) == request["processBirth"]
        cg.CGEventPostToPid(pid, event)
        receipt["returnedPosts"].append("wheel")
        receipt["cursorAfterWheel"] = cursor_position()
        assert receipt["cursorBefore"] == receipt["cursorAfterWheel"], "Cursor changed during wheel"
        assert birth(process_identity(pid)) == request["processBirth"]
        receipt["status"] = "DISPATCHED_NOT_YET_OBSERVED"
    finally:
        if event:
            cf.CFRelease(event)
        if move:
            cf.CFRelease(move)
        print(json.dumps(receipt), flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan")
    parser.add_argument("--wheel")
    args = parser.parse_args()
    assert bool(args.plan) != bool(args.wheel)
    if args.wheel:
        return wheel_child(args.wheel)
    assert sys.platform == "darwin" and os.getuid() == 0 and Path(__file__).resolve().parent == ROOT / "runner"
    return SidebarObserver(args.plan).execute()


if __name__ == "__main__":
    sys.exit(main())
