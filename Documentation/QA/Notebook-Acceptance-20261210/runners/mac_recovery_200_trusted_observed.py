#!/usr/bin/env python3
"""Source-bound Mac application recovery cohort; requires an admitted Aqua plan.

200 verified cycles, 180 normal closes and 20 forced stops AFTER saved readback.
No save-boundary/ACK fault, iOS orientation, sanitizer or long-soak claim.
Only this controller's exact app executable and synthetic library may be stopped.
"""
import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import plistlib
import random
import re
import signal
import subprocess
import threading
import time
import traceback

SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
SEED = 202612100402
GIB = 1024 ** 3
MIB = 1024 ** 2


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    return digest(Path(path).read_bytes())


def atomic_json(path, value):
    temp = Path(str(path) + ".new")
    with temp.open("w") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    os.replace(temp, path)


class ClosedChildTimeout(RuntimeError):
    """A timed-out owned child whose communicate() confirmed its termination."""
    def __init__(self, executable, pid, returncode):
        super().__init__("OWN_CHILD_TIMEOUT " + executable)
        self.executable = executable
        self.pid = pid
        self.returncode = returncode


class Recovery:
    def __init__(self, plan, attempt, resume):
        self.plan = plan
        self.root = Path(plan["evidenceRoot"])
        self.attempt = self.root / ("attempt-%02d" % attempt)
        self.library = Path(plan["libraryPath"])
        self.app = Path(plan["appPath"])
        self.exe = str(self.app / "Contents/MacOS/Notebook")
        self.commands = self.root / "commands.txt"
        self.command_log = Path(str(self.commands) + ".log")
        self.start = time.monotonic()
        # Reserve one minute for normal closure and monitor join inside the hard
        # 3,600-second allocation; active work cannot consume that reserve.
        self.hard_deadline = self.start + 3600
        self.deadline = self.hard_deadline - 60
        self.abort = threading.Event()
        self.done = threading.Event()
        self.reason = None
        self.pid = None
        self.observed_pids = set()
        self.events_lock = threading.Lock()
        self.children_lock = threading.Lock()
        self.child_pids = set()
        self.last_sample = None
        self.peak_rss = 0
        self.resume = resume
        self.cycle = 0
        self.active_action = None
        self.launch_issued = False
        self.root.mkdir(parents=True, exist_ok=True)
        self.lease = (self.root / "runtime.lock").open("a+")
        fcntl.flock(self.lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ownership = self.root / "OWNERSHIP.json"
        if ownership.exists():
            prior_owner = json.loads(ownership.read_text())
            assert prior_owner["state"] == "PHYSICALLY_CLOSED", "Outstanding ownership requires explicit root physical-closure handoff"
        self.attempt.mkdir(parents=True, exist_ok=False)
        rng = random.Random(SEED)
        self.targets = [rng.choice(["recovery-en.md", "recovery-he.md"]) for _ in range(200)]
        self.forced = set(rng.sample(range(1, 201), 20))
        self.completed = 0
        self.counts = {"cyclesVerified": 0, "normalClosures": 0, "forcedPostReadbackClosures": 0,
                       "backgroundVerified": 0, "foregroundVerified": 0, "orientationSkipped": 0,
                       "actionsSelected": 0, "actionsDispatched": 0, "actionsVerified": 0,
                       "actionsSkipped": 0, "actionsUnhittable": 0, "failedDispatches": 0,
                       "verificationFailures": 0, "actionsFailed": 0}
        self.expected = {}

    def event(self, action, status, **facts):
        row = dict(at=now(), monotonic=time.monotonic(), cycle=self.cycle,
                   action=action, status=status, **facts)
        with self.events_lock, (self.attempt / "EVENTS.jsonl").open("a") as out:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            os.fsync(out.fileno())
        if status == "SELECTED":
            self.counts["actionsSelected"] += 1
        elif status == "DISPATCHED":
            self.counts["actionsDispatched"] += 1
        elif status == "VERIFIED":
            self.counts["actionsVerified"] += 1
            if action == self.active_action:
                self.active_action = None
        elif status == "SKIPPED":
            self.counts["actionsSkipped"] += 1

    def dispatch(self, action, **facts):
        self.active_action = action
        self.event(action, "SELECTED", **facts)
        self.event(action, "DISPATCHED", **facts)

    def check(self):
        if time.monotonic() >= self.deadline:
            raise RuntimeError("ACTIVE_BOUND_RESERVING_HARD_3600S_CLOSURE")
        if self.abort.is_set():
            raise RuntimeError(self.reason or "OWN_GUARD_STOP")

    def run(self, args, timeout=6, check=True, safety=True):
        if safety:
            self.check()
        p = subprocess.Popen(["/bin/launchctl", "asuser", "501", "/usr/bin/sudo", "-n", "-u", "m1"] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        with self.children_lock:
            self.child_pids.add(p.pid)
        try:
            until = self.deadline if safety else self.hard_deadline
            out, err = p.communicate(timeout=min(timeout, max(0.1, until - time.monotonic())))
        except subprocess.TimeoutExpired:
            # Only this newly created, known child group; never a shared app group.
            os.killpg(p.pid, signal.SIGTERM)
            try:
                out, err = p.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                out, err = p.communicate(timeout=2)
            if p.returncode is None:
                raise RuntimeError("OWN_CHILD_CLOSURE_UNCERTAIN " + args[0])
            raise ClosedChildTimeout(args[0], p.pid, p.returncode)
        finally:
            with self.children_lock:
                self.child_pids.discard(p.pid)
        if check and p.returncode:
            raise RuntimeError("OWN_CHILD_EXIT %s %s" % (p.returncode, err[-1000:]))
        return dict(rc=p.returncode, out=out, err=err)

    def jxa(self, code, safety=True):
        return json.loads(self.run(["/usr/bin/osascript", "-l", "JavaScript", "-e", code],
                                   safety=safety)["out"])

    def state(self, safety=True):
        code = '''ObjC.import("AppKit");ObjC.import("CoreGraphics");
var a=$.NSRunningApplication.runningApplicationWithProcessIdentifier(%d);
if(a.isNil()) throw new Error("Owned app absent");
if(a.bundleIdentifier.js!==%s || a.executableURL.path.js!==%s) throw new Error("Wrong app identity");
var f=$.NSWorkspace.sharedWorkspace.frontmostApplication;
var windows=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo(17,0))).filter(function(w){return w.kCGWindowOwnerPID===%d && w.kCGWindowLayer===0;});
JSON.stringify({pid:%d,bundle:a.bundleIdentifier.js,executable:a.executableURL.path.js,hidden:Boolean(a.isHidden),frontmostPID:f.isNil()?0:Number(f.processIdentifier),windows:windows});''' % (self.pid, json.dumps(BUNDLE), json.dumps(self.exe), self.pid, self.pid)
        return self.jxa(code, safety=safety)

    def app_action(self, action, safety=True):
        assert action in {"hide", "activate", "terminate"}
        command = {"hide": "var accepted=Boolean(a.hide);",
                   "activate": "var unhidden=Boolean(a.unhide);var accepted=Boolean(a.activateWithOptions(3));",
                   "terminate": "var accepted=Boolean(a.terminate);"}[action]
        code = '''ObjC.import("AppKit");var a=$.NSRunningApplication.runningApplicationWithProcessIdentifier(%d);
if(a.isNil() || a.bundleIdentifier.js!==%s || a.executableURL.path.js!==%s) throw new Error("Wrong app identity");
%s JSON.stringify({pid:%d,action:%s,accepted:accepted});''' % (
            self.pid, json.dumps(BUNDLE), json.dumps(self.exe), command, self.pid, json.dumps(action))
        return self.jxa(code, safety=safety)

    def ax_script(self, body):
        # Direct numeric index is re-qualified every call. Named object aliases can
        # resolve to another Notebook process and must never be retained.
        return '''tell application "System Events"
set ids to unix id of every application process
set ix to 0
repeat with k from 1 to count of ids
if item k of ids is %d then set ix to k
end repeat
if ix is 0 then error "QA app absent"
if unix id of application process ix is not %d then error "PID index changed"
%s
end tell''' % (self.pid, self.pid, body)

    def ax_text(self, timeout=6):
        code = self.ax_script("return value of text area 1 of scroll area 1 of group 2 of splitter group 1 of group 1 of splitter group 1 of group 1 of window 1 of application process ix")
        return self.run(["/usr/bin/osascript", "-e", code], timeout=timeout, check=False)

    def wait_text(self, expected, label, seconds=20):
        until = min(self.deadline, time.monotonic() + seconds)
        observations = []
        while time.monotonic() < until:
            self.check()
            remaining = until - time.monotonic()
            if remaining <= 0:
                break
            child_timeout = min(6, remaining)
            try:
                r = self.ax_text(timeout=child_timeout)
            except ClosedChildTimeout as exc:
                observation = dict(at=now(), kind="OWN_READ_TIMEOUT_CHILD_CLOSED",
                                   childPID=exc.pid, childReturncode=exc.returncode,
                                   childTimeoutSeconds=child_timeout, childClosed=True,
                                   equal=False, deadlineUnchanged=True)
                observations.append(observation)
                self.event(label, "OBSERVATION_TIMEOUT", observation=observation)
                continue
            except Exception as exc:
                self.event(label, "FAILED_OBSERVATION", observations=observations,
                           fatalReadError=str(exc), replayPermitted=False)
                raise
            within_budget = time.monotonic() < until
            equal = within_budget and r["rc"] == 0 and r["out"].rstrip("\n") == expected.rstrip("\n")
            observations.append(dict(at=now(), rc=r["rc"], equal=equal, withinBudget=within_budget,
                                     observedSHA=digest(r["out"].rstrip("\n").encode()), error=r["err"][-300:]))
            if equal:
                self.event(label, "OBSERVED", observations=observations)
                return
            time.sleep(min(.15, max(0, until - time.monotonic())))
        self.event(label, "FAILED_OBSERVATION", observations=observations)
        raise RuntimeError("AX_TEXT_MISMATCH_" + label)

    def command(self, text):
        self.check()
        try:
            with self.commands.open("a") as out:
                out.write(text + "\n")
                out.flush()
                os.fsync(out.fileno())
        except Exception as exc:
            self.counts["failedDispatches"] += 1
            self.event(self.active_action or "readiness-query", "FAILED_DISPATCH", error=str(exc),
                       uncertainPartialWrite=True, replayPermitted=False)
            raise

    def pid_rows(self, pids, safety=True):
        if not pids:
            return []
        r = self.run(["/bin/ps", "-ww", "-p", ",".join(str(x) for x in sorted(set(pids))),
                      "-o", "pid=,ppid=,rss=,args="], timeout=5, safety=safety, check=False)
        if r["rc"] not in (0, 1) or r["err"].strip():
            raise RuntimeError("SCOPED_PROCESS_OBSERVATION_UNAVAILABLE " + r["err"][-300:])
        rows = []
        for line in r["out"].splitlines():
            parts = line.split(None, 3)
            if len(parts) != 4:
                raise RuntimeError("SCOPED_PROCESS_ROW_UNPARSEABLE")
            rows.append(dict(pid=int(parts[0]), ppid=int(parts[1]), rssBytes=int(parts[2]) * 1024,
                             args=parts[3]))
        return rows

    def scope_matches(self, row):
        return row["args"].startswith(self.exe + " ") and (
            " -NotebookLibrary " + str(self.library) + " ") in (" " + row["args"] + " ")

    def apps(self, safety=True):
        # Public AppKit candidate discovery is already qualified by this app's
        # earlier native cold-reopen receipt. No global process-table scan.
        code = '''ObjC.import("AppKit");var a=$.NSRunningApplication.runningApplicationsWithBundleIdentifier(%s);var r=[];
for(var i=0;i<a.count;i++){var x=a.objectAtIndex(i);if(!x.executableURL.isNil() && x.executableURL.path.js===%s)r.push(Number(x.processIdentifier));}JSON.stringify(r);''' % (json.dumps(BUNDLE), json.dumps(self.exe))
        candidates = self.jxa(code, safety=safety)
        return [row for row in self.pid_rows(candidates, safety=safety) if self.scope_matches(row)]

    def launch(self):
        assert self.apps() == [], "Owned library already has an app; no duplicate launch"
        args = ["/usr/bin/open", "-n", str(self.app), "--args", "-NotebookLibrary", str(self.library),
                "-NotebookDemo", "NO", "-NotebookDemoExport", "NO", "-AppleLanguages", "(he)",
                "-AppleLocale", "he_IL", "-debugCommandFile", str(self.commands)]
        # Claim the exact scope BEFORE issuing open. Cleanup must discover it
        # even if open/LaunchServices fails before a PID can be assigned.
        self.launch_issued = True
        atomic_json(self.root / "OWNERSHIP.json", dict(at=now(), state="ACTIVE",
                    owner="/root/native_quality", controllerPID=os.getpid(), attempt=str(self.attempt),
                    executable=self.exe, library=str(self.library), budgetsReleased=False))
        self.run(args, timeout=10)
        until = time.monotonic() + 20
        while time.monotonic() < until:
            found = self.apps()
            if len(found) == 1:
                self.pid = found[0]["pid"]
                self.observed_pids.add(self.pid)
                self.state()
                self.app_action("activate")
                # App startup skips command lines already present when its
                # listener initializes. Retry only this read-only readiness
                # query; never retry an uncertain edit or save dispatch.
                ready_until = min(self.deadline, time.monotonic() + 20)
                while time.monotonic() < ready_until:
                    offset = self.command_log.stat().st_size if self.command_log.exists() else 0
                    self.command("windows")
                    time.sleep(.2)
                    tail = self.command_log.read_bytes()[offset:].decode() if self.command_log.exists() else ""
                    if 'window "' in tail and self.state()["windows"]:
                        self.event("command-listener-ready", "OBSERVED", pid=self.pid, log=tail)
                        return
                raise RuntimeError("COMMAND_LISTENER_NOT_OBSERVED")
            assert len(found) <= 1, "Duplicate owned apps"
            time.sleep(.2)
        raise RuntimeError("APP_LAUNCH_NOT_OBSERVED")

    @staticmethod
    def alive(pid):
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            return False

    def close_app(self, forced=False, safety=True):
        if not self.pid or not self.alive(self.pid):
            return
        identity = self.state(safety=safety)
        old_pid = self.pid
        if forced:
            assert safety, "No forced test kill from cleanup"
            self.event("post-readback-forced-stop", "BOUNDARY", identity=identity,
                       qualification="Only AFTER exact saved readback; not kill-during-save/pre-ACK")
            os.kill(old_pid, signal.SIGKILL)
        else:
            self.app_action("terminate", safety=safety)
        until = time.monotonic() + 10
        while self.alive(old_pid) and time.monotonic() < until:
            time.sleep(.2)
        assert not self.alive(old_pid), "Owned app did not close; no duplicate launch"
        checks = []
        for _ in range(2):
            checks.append(dict(at=now(), pid=old_pid, present=self.alive(old_pid)))
            time.sleep(.15)
        assert all(not x["present"] for x in checks)
        self.event("process-closure", "OBSERVED", forced=forced, checks=checks)
        self.pid = None

    def final_scope_closure(self):
        receipt = dict(startedAt=now(), launchWasIssued=self.launch_issued, rediscoveries=[], normalRequests=[])
        if not self.launch_issued:
            receipt.update(physicallyClosed=True, qualification="This attempt never issued an app launch")
            return receipt
        try:
            # This is a narrowly qualified scope, not all processes named Notebook.
            found = self.apps(safety=False)
            receipt["rediscoveries"].append(dict(at=now(), apps=found))
            for row in found:
                self.pid = row["pid"]
                self.observed_pids.add(self.pid)
                try:
                    self.close_app(safety=False)
                    receipt["normalRequests"].append(dict(pid=row["pid"], closed=True))
                except Exception as exc:
                    receipt["normalRequests"].append(dict(pid=row["pid"], closed=False, error=str(exc)))
            # Two absent observations also include every assigned/discovered PID.
            checks = []
            for _ in range(2):
                found = self.apps(safety=False)
                known_rows = self.pid_rows(self.observed_pids, safety=False)
                alive = sorted(row["pid"] for row in known_rows if self.scope_matches(row))
                reused = sorted(row["pid"] for row in known_rows if not self.scope_matches(row))
                checks.append(dict(at=now(), exactScope=found, knownPIDsStillPresent=alive,
                                   priorPIDsNowOutsideOwnedScope=reused))
                time.sleep(.5)
            receipt["physicalChecks"] = checks
            receipt["physicallyClosed"] = all(not x["exactScope"] and not x["knownPIDsStillPresent"] for x in checks)
        except Exception as exc:
            receipt.update(physicallyClosed=False, observationError=str(exc))
        receipt["endedAt"] = now()
        return receipt

    def sample(self):
        s = dict(at=now(), monotonic=time.monotonic())
        try:
            applications = self.apps(safety=False)
            with self.children_lock:
                children = set(self.child_pids)
            owned = {os.getpid()} | children | {x["pid"] for x in applications}
            observed = self.pid_rows(owned, safety=False)
            rows = [{key: row[key] for key in ["pid", "ppid", "rssBytes"]} for row in observed
                    if row["pid"] == os.getpid() or row["pid"] in children or self.scope_matches(row)]
            s.update(ownedProcesses=rows, ownRSSBytes=sum(x["rssBytes"] for x in rows))
            s["scopeMethod"] = "Public AppKit exact executable + bounded selected-PID argv/RSS; direct children tracked at creation"
        except Exception as exc:
            s.update(ownRSSBytes=None, processObservationUnavailable=str(exc))
        disk = os.statvfs("/System/Volumes/Data")
        s["freeDiskBytes"] = disk.f_bavail * disk.f_frsize
        try:
            # Atomic checkpoint replacement can remove a .new file between its
            # directory listing and stat. Record that read gap, never lose the
            # monitoring thread or infer zero bytes.
            paths = [p for root in [self.root, self.library] for p in root.rglob("*") if p.is_file()]
            s["trackedWorkingFileAllocatedBytes"] = sum(p.stat().st_blocks * 512 for p in paths)
        except OSError as exc:
            s["trackedWorkingFileAllocatedBytes"] = None
            s["workingFilesObservationUnavailable"] = str(exc)
        for key, args in [("pressure", ["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"]),
                          ("memory", ["/usr/bin/memory_pressure", "-Q"]),
                          ("swap", ["/usr/sbin/sysctl", "vm.swapusage"])]:
            try:
                q = subprocess.run(args, capture_output=True, text=True, timeout=3, check=True)
                s[key] = q.stdout.strip()
            except Exception as exc:
                s[key] = None
                s[key + "Unavailable"] = str(exc)
        return s

    def monitor(self):
        critical_since = missing_since = None
        while not self.done.is_set():
            try:
                s = self.sample()
            except Exception as exc:
                s = dict(at=now(), ownRSSBytes=None, freeDiskBytes=None,
                         trackedWorkingFileAllocatedBytes=None, monitorObservationUnavailable=str(exc))
            self.last_sample = s
            try:
                with (self.attempt / "RESOURCE-SAMPLES.jsonl").open("a") as out:
                    out.write(json.dumps(s) + "\n")
            except OSError as exc:
                # The cohort must not continue after its evidence writer dies.
                # Set the main-thread guard before any best-effort reporting;
                # no edit/save is retried because a logging operation failed.
                s["evidenceWriteError"] = str(exc)
                self.reason = "RESOURCE_EVIDENCE_WRITE_FAILED: " + str(exc)
                self.abort.set()
                return
            rss = s.get("ownRSSBytes")
            resources_observed = all(isinstance(s.get(key), int) for key in (
                "ownRSSBytes", "freeDiskBytes", "trackedWorkingFileAllocatedBytes")) and s.get("pressure") in {"1", "2", "4"}
            if resources_observed:
                missing_since = None
            else:
                missing_since = missing_since or time.monotonic()
                if time.monotonic() - missing_since >= 30:
                    self.reason = "SUSTAINED_RESOURCE_OBSERVATION_UNAVAILABLE"
            if isinstance(rss, int):
                self.peak_rss = max(self.peak_rss, rss)
                if rss > GIB:
                    self.reason = "OWN_COMBINED_RSS_LIMIT"
            if s.get("pressure") == "4":
                critical_since = critical_since or time.monotonic()
                if time.monotonic() - critical_since >= 20:
                    self.reason = "SUSTAINED_CRITICAL_PRESSURE"
            elif s.get("pressure") in {"1", "2"}:
                critical_since = None
            if isinstance(s.get("freeDiskBytes"), int) and s["freeDiskBytes"] < 2 * GIB:
                self.reason = "OS_DISK_FLOOR_EXHAUSTED"
            if isinstance(s.get("trackedWorkingFileAllocatedBytes"), int) and s["trackedWorkingFileAllocatedBytes"] > 128 * MIB:
                self.reason = "OWN_TRACKED_WORKING_FILES_LIMIT"
            if time.monotonic() >= self.deadline:
                self.reason = "ACTIVE_BOUND_RESERVING_HARD_3600S_CLOSURE"
            if self.reason:
                self.abort.set()
            self.done.wait(2)

    def checkpoint(self):
        cp = dict(at=now(), sourceSHA=SOURCE, seed=SEED, completedCycles=self.completed,
                  counts=self.counts, expected=self.expected, forcedCycles=sorted(self.forced),
                  appBinarySHA256=self.plan["appBinarySHA256"], planSHA256=digest(json.dumps(self.plan, sort_keys=True).encode()),
                  lastAttempt=str(self.attempt), safeCycleBoundary=True)
        atomic_json(self.root / "CHECKPOINT.json", cp)
        if self.completed % 25 == 0:
            atomic_json(self.attempt / ("CHECKPOINT-%03d.json" % self.completed), cp)

    def app_identity(self):
        members = []
        for path in sorted(self.app.rglob("*")):
            relative = str(path.relative_to(self.app))
            if path.is_symlink():
                members.append(dict(path=relative, link=os.readlink(path)))
            elif path.is_file():
                members.append(dict(path=relative, bytes=path.stat().st_size, sha256=file_hash(path)))
        return members

    def prepare(self):
        assert os.getuid() == 0, "Must execute in the original trusted Sentinel controller context"
        for directory in (self.root, self.attempt):
            os.chown(directory, 501, 20)
        assert self.run(["/bin/launchctl", "managername"])["out"].strip() == "Aqua"
        assert self.plan["sourceSHA"] == SOURCE and self.plan["seed"] == SEED
        assert file_hash(__file__) == self.plan["runnerSHA256"], "Wrong immutable controller source"
        assert self.plan["rootGUIAdmitted"] is True
        trust = self.jxa('ObjC.import("ApplicationServices");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted())});')
        self.event("execution-route-trust", "OBSERVED", existingAXTrust=trust,
                   route="Original Sentinel -> launchctl asuser501 -> sudo m1")
        assert trust["axTrusted"] is True, "Existing Sentinel Aqua accessibility trust required; no permission request"
        admitted = dt.datetime.fromisoformat(self.plan["rootAdmissionAtUTC"])
        assert 0 <= (dt.datetime.now(dt.timezone.utc) - admitted).total_seconds() <= 300, "Stale root GUI/resource join"
        assert self.plan["wallSeconds"] == 3600 and self.plan["ownRSSLimitBytes"] == GIB
        assert self.plan["newDiskForecastBytes"] == 128 * MIB
        assert file_hash(self.app / "Contents/MacOS/Notebook") == self.plan["appBinarySHA256"]
        assert self.app_identity() == self.plan["appMembers"], "Full app/framework/extension identity differs"
        self.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(self.app)], timeout=10)
        manifest = json.loads(Path(self.plan["sourceManifestPath"]).read_text())
        source_root = Path(self.plan["sourceRoot"])
        assert manifest["sourceSHA"] == SOURCE and len(manifest["files"]) == 710
        for row in manifest["files"]:
            p = source_root / row["path"]
            assert file_hash(p) == row["sha256"] and (p.stat().st_mode & 511) == int(row["mode"][-3:], 8)
        pref = self.run(["/usr/bin/defaults", "export", BUNDLE, "-"])["out"].encode()
        values = plistlib.loads(pref)
        cfg = json.loads(values["AppleNotesSync.configuration.v1"])
        assert cfg["automatically"] is False and values["AppleNotesSync.direction.v2"] == "importOnly"
        assert values["AppleNotesSync.batchSize.v2"] == 1
        self.library.mkdir(parents=True, exist_ok=True)
        self.commands.touch(exist_ok=True)
        if self.resume:
            cp = json.loads((self.root / "CHECKPOINT.json").read_text())
            assert cp["sourceSHA"] == SOURCE and cp["seed"] == SEED and cp["safeCycleBoundary"]
            assert cp["appBinarySHA256"] == self.plan["appBinarySHA256"]
            prior = json.loads((Path(cp["lastAttempt"]) / "RESULT.json").read_text())
            assert prior["status"] == "CLOSED_AT_VERIFIED_CYCLE_BOUNDARY", "No replay after an uncertain edit/failure"
            self.completed = cp["completedCycles"]
            self.counts = cp["counts"]
            self.expected = cp["expected"]
            assert self.forced == set(cp["forcedCycles"])
        else:
            assert not (self.root / "CHECKPOINT.json").exists()
            self.expected = {
                "recovery-en.md": "# NSQ Recovery English\n\nSynthetic cohort 202612100402.\n",
                "recovery-he.md": "# בדיקת התאוששות\n\nנתונים סינתטיים בלבד. Seed 202612100402.\n"}
            existing = list(self.library.iterdir())
            if existing:
                assert {p.name for p in existing} == set(self.expected), "No reset of an existing or uncertain dataset"
                assert all((self.library / n).read_text() == b for n, b in self.expected.items()), "No replay/reset after an uncertain edit"
            else:
                for name, body in self.expected.items():
                    (self.library / name).write_text(body)
        for name, body in self.expected.items():
            assert (self.library / name).read_text() == body
        fresh = self.sample()
        atomic_json(self.attempt / "PRE-ENTRY-RESOURCE.json", dict(
            at=now(), sourceSHA=SOURCE, runnerSHA256=file_hash(__file__), actual=fresh,
            thresholds=dict(ownRSSLimitBytes=GIB, ownNewDiskForecastBytes=128*MIB,
                            peerRAMGrowthBytes=self.plan["peerRAMGrowthBytes"],
                            peerDiskGrowthBytes=self.plan["peerDiskGrowthBytes"],
                            osRAMReserveBytes=2*GIB, osDiskReserveBytes=4*GIB,
                            requiredRAMBytes=GIB+self.plan["peerRAMGrowthBytes"]+2*GIB,
                            requiredDiskBytes=128*MIB+self.plan["peerDiskGrowthBytes"]+4*GIB),
            qualification="Exact fresh sample recorded before original unchanged admission assertions; rounded memory estimate"))
        assert fresh["pressure"] == "1" and fresh.get("ownRSSBytes") is not None
        percent = int(re.search(r"free percentage: (\d+)%", fresh["memory"]).group(1))
        available = percent / 100 * 16 * GIB
        assert available >= GIB + self.plan["peerRAMGrowthBytes"] + 2 * GIB
        assert fresh["freeDiskBytes"] >= 128 * MIB + self.plan["peerDiskGrowthBytes"] + 4 * GIB
        atomic_json(self.attempt / "ADMISSION.json", dict(at=now(), controllerPID=os.getpid(), sourceSHA=SOURCE,
                    plan=self.plan, actual=fresh, memoryCapacityIsRoundedEstimate=True))
        atomic_json(self.attempt / "RUN.json", dict(at=now(), controllerPID=os.getpid(), sourceSHA=SOURCE,
                    runnerSHA256=file_hash(__file__), seed=SEED, plannedCycles=200, priorVerifiedCycles=self.completed,
                    plannedTargets=self.targets, plannedForcedPostReadbackCycles=sorted(self.forced)))

    def cycle_once(self, number):
        self.cycle = number
        name = self.targets[number - 1]
        expected = self.expected[name]
        self.dispatch("open", path=name)
        self.command("open " + name)
        self.wait_text(expected, "open-readback")
        self.event("open", "VERIFIED", path=name)
        token = "NSQ-RECOVERY-%d-%03d-%s" % (SEED, number, digest((str(SEED)+":"+str(number)).encode())[:12])
        new_body = expected + "\n" + token + "\n"
        self.dispatch("edit", path=name, token=token, beforeSHA=digest(expected.encode()), expectedSHA=digest(new_body.encode()))
        self.command("usewindow main\ncaret %d\ntype \\n%s\\n" % (len(expected.encode("utf-16-le")) // 2, token))
        self.wait_text(new_body, "typed-token")
        self.event("edit", "VERIFIED", token=token)
        self.app_action("activate")
        until = time.monotonic() + 5
        while self.state()["frontmostPID"] != self.pid:
            assert time.monotonic() < until, "Actual foreground not attained"
            time.sleep(.15)
        self.dispatch("save", token=token)
        code = self.ax_script('if frontmost of application process ix is false then error "Not actual foreground"\nkeystroke "s" using command down')
        try:
            self.run(["/usr/bin/osascript", "-e", code])
        except Exception as exc:
            self.counts["failedDispatches"] += 1
            self.event("save", "FAILED_DISPATCH", error=str(exc), uncertainActionOutcome=True, replayPermitted=False)
            raise
        until = time.monotonic() + 15
        while (self.library / name).read_text() != new_body:
            self.check()
            assert time.monotonic() < until, "Saved bytes not observed; edit must not be replayed"
            time.sleep(.15)
        self.wait_text(new_body, "saved-view")
        self.expected[name] = new_body
        self.event("save", "VERIFIED", fileSHA=file_hash(self.library / name), token=token)
        self.dispatch("background")
        self.app_action("hide")
        until = time.monotonic() + 5
        while True:
            st = self.state()
            if st["hidden"] and st["frontmostPID"] != self.pid and not any(x.get("kCGWindowIsOnscreen") for x in st["windows"]):
                break
            assert time.monotonic() < until, "Actual background not observed"
            time.sleep(.15)
        self.counts["backgroundVerified"] += 1
        self.event("background", "VERIFIED", state=st)
        self.dispatch("foreground")
        self.app_action("activate")
        until = time.monotonic() + 5
        while True:
            st = self.state()
            if not st["hidden"] and st["frontmostPID"] == self.pid and any(x.get("kCGWindowIsOnscreen") for x in st["windows"]):
                break
            assert time.monotonic() < until, "Actual foreground not observed"
            time.sleep(.15)
        self.counts["foregroundVerified"] += 1
        self.event("foreground", "VERIFIED", state=st)
        self.counts["orientationSkipped"] += 1
        self.event("orientation", "SELECTED")
        self.event("orientation", "SKIPPED", reason="Mac desktop has no iPhone/iPad orientation; not substituted by resize")
        forced = number in self.forced
        self.dispatch("cold-restart", forcedAfterReadback=forced)
        assert all((self.library / n).read_text() == b for n, b in self.expected.items())
        self.close_app(forced=forced)
        self.launch()
        self.command("open " + name)
        self.wait_text(new_body, "cold-reopen")
        assert all((self.library / n).read_text() == b for n, b in self.expected.items())
        self.counts["forcedPostReadbackClosures" if forced else "normalClosures"] += 1
        self.event("cold-restart", "VERIFIED", newPID=self.pid, forcedAfterReadback=forced,
                   fileHashes={n: digest(b.encode()) for n, b in self.expected.items()})
        self.completed = number
        self.counts["cyclesVerified"] = number
        self.checkpoint()

    def execute(self):
        result = dict(startedAt=now(), sourceSHA=SOURCE, seed=SEED, status="RUNNING", controllerPID=os.getpid())
        monitor = None
        try:
            self.prepare()
            monitor = threading.Thread(target=self.monitor, daemon=True)
            monitor.start()
            self.launch()
            for number in range(self.completed + 1, 201):
                self.check()
                # An external handoff stops only at a verified cycle boundary.
                if (self.root / "STOP.REQUEST").exists():
                    result["status"] = "CLOSED_AT_VERIFIED_CYCLE_BOUNDARY"
                    self.checkpoint()
                    break
                self.cycle_once(number)
            else:
                self.check()
                assert self.completed == 200
                assert self.counts["normalClosures"] == 180 and self.counts["forcedPostReadbackClosures"] == 20
                assert self.counts["backgroundVerified"] == 200 and self.counts["foregroundVerified"] == 200
                result["status"] = "VERIFIED_200_MAC_RECOVERY_CYCLES"
        except Exception as exc:
            self.counts["actionsFailed"] += 1
            self.counts["verificationFailures"] += 1
            result.update(status="FAILED_PRESERVED_NO_AUTOMATIC_REPLAY", error=str(exc), traceback=traceback.format_exc(),
                          unresolvedDispatchedAction=self.active_action)
            self.event("attempt", "FAILED", error=str(exc), currentCycle=self.cycle)
        finally:
            # Cleanup never performs a scheduled force-kill. If normal closure is
            # blocked, report it and retain ownership until physical follow-up.
            closure = self.final_scope_closure()
            result["physicalScopeClosure"] = closure
            result["normalFinalClosure"] = closure["physicallyClosed"]
            self.done.set()
            if monitor:
                monitor.join(timeout=min(12, max(.1, self.hard_deadline-time.monotonic())))
            result.update(endedAt=now(), elapsedSeconds=time.monotonic()-self.start, completedCycles=self.completed,
                          counts=self.counts, observedAppPIDs=sorted(self.observed_pids), peakObservedCombinedRSSBytes=self.peak_rss,
                          currentPID=self.pid, noLongSoakCredit=True, noSaveBoundaryOrACKFaultCredit=True,
                          orientationPlatformGate="NOT_RUN_IOS", finalFileHashes={n:file_hash(self.library/n) for n in self.expected})
            result["appBinarySHA256After"] = file_hash(self.app / "Contents/MacOS/Notebook")
            result["fullAppMembersExactAfter"] = self.app_identity() == self.plan["appMembers"]
            if result["appBinarySHA256After"] != self.plan["appBinarySHA256"]:
                result["status"] = "FAILED_BINARY_IDENTITY_CHANGED"
            if not result["fullAppMembersExactAfter"]:
                result["status"] = "FAILED_FULL_APP_IDENTITY_CHANGED"
            if not result.get("normalFinalClosure"):
                result["status"] = "OWN_PROCESS_CLOSURE_INCOMPLETE"
                handoff = dict(at=now(), state="NEEDS_EXPLICIT_ROOT_PHYSICAL_CLOSURE",
                               owner="/root/native_quality", controllerPID=os.getpid(), attempt=str(self.attempt),
                               executable=self.exe, library=str(self.library), knownPIDs=sorted(self.observed_pids),
                               closure=closure, budgetsReleased=False, successorAdmissionForbidden=True,
                               note="Controller exit may release the OS flock; this durable ownership record remains authoritative. No physical closure or released budget is claimed.")
                atomic_json(self.root / "OWNERSHIP.json", handoff)
                atomic_json(self.attempt / "HANDOFF-REQUIRED.json", handoff)
            else:
                atomic_json(self.root / "OWNERSHIP.json", dict(at=now(), state="PHYSICALLY_CLOSED",
                            owner="/root/native_quality", attempt=str(self.attempt), closure=closure, budgetsReleased=True))
            atomic_json(self.attempt / "RESULT.json", result)
            if result.get("normalFinalClosure"):
                fcntl.flock(self.lease, fcntl.LOCK_UN)
                self.lease.close()
            print(json.dumps(result, ensure_ascii=False))
        return 0 if result["status"] in {"VERIFIED_200_MAC_RECOVERY_CYCLES", "CLOSED_AT_VERIFIED_CYCLE_BOUNDARY"} else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--attempt", type=int, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    return Recovery(json.loads(args.plan.read_text()), args.attempt, args.resume).execute()


if __name__ == "__main__":
    raise SystemExit(main())
