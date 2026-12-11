#!/usr/bin/env python3
"""Finite, manually admitted observers of the same real Notebook app lifetime.

Each 2h -> 8h -> 24h phase needs a fresh admission. Each observer stays <= 3600 s.
An observer never launches a successor. The root coordinator must actually
start an independently admitted successor before the bounded handoff ends.
"""
import argparse
import ctypes
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import struct
import sys
import threading
import time
import traceback

from soak_protocol import (ACTIONS_PER_BURST, NS, PHASES, PHASE_STATUS,
                           Journal, atomic_json, check_identity, checked_json,
                           continue_state, digest_bytes, digest_json, fresh_state,
                           identifier, now, phase_reference, phase_spec, qualification,
                           read_json, validate_handoff, validate_phase_transfer_result)

SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
HELPER_SHA = "cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381"
BASE_PLAN_SHA = "c51650953a9169419fae0b326feb596f033c41ace006a40aa16ef0096dc10ac7"
BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
GIB, MIB = 1024 ** 3, 1024 ** 2
CLOCK_DOMAIN = "POSIX_CLOCK_MONOTONIC_BOOT_EPOCH_NANOSECONDS_V1"
PHASE_DISK_BUDGET_BYTES = {"2h": 128 * MIB, "8h": 512 * MIB, "24h": 1536 * MIB}


def phase_disk_budget(plan):
    """Validate the complete sealed schedule and its exact active phase cap."""
    phase_spec(plan["phase"])
    schedule = plan.get("phaseDiskBudgetBytes")
    if (not isinstance(schedule, dict) or set(schedule) != set(PHASE_DISK_BUDGET_BYTES)
            or any(type(schedule[key]) is not int or schedule[key] != cap
                   for key, cap in PHASE_DISK_BUDGET_BYTES.items())):
        raise ValueError("APPROVED_FINITE_PHASE_DISK_SCHEDULE_REQUIRED")
    active = plan.get("newDiskForecastBytes")
    if type(active) is not int or active != schedule[plan["phase"]]:
        raise ValueError("ACTIVE_PHASE_DISK_CAP_MISMATCH")
    return active


def resource_requirements(plan):
    return {"requiredRAMBytes": GIB + plan["peerRAMGrowthBytes"] + 2 * GIB,
            "requiredDiskBytes": phase_disk_budget(plan) + plan["peerDiskGrowthBytes"] + 4 * GIB}


def observer_clock_ns():
    """A shared boot clock, including on the original Darwin Python 3.9.

    That toolchain's time.monotonic_ns() has a process-local origin. Keep
    time.monotonic() for the unchanged helper's local operation deadlines,
    but never persist or compare that origin across finite observers.
    """
    try:
        value = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
    except (AttributeError, OSError) as exc:
        raise RuntimeError("SHARED_POSIX_MONOTONIC_CLOCK_REQUIRED_NO_LOCAL_FALLBACK") from exc
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise RuntimeError("INVALID_SHARED_MONOTONIC_NANOSECONDS")
    return value


def file_hash(path):
    return digest_bytes(Path(path).read_bytes())


class RUsageV0(ctypes.Structure):
    # Exact public SDK sys/resource.h rusage_info_v0, RUSAGE_INFO_V0 == 0.
    # SDK header 1067178025c5fd88c9a1b8206a07c2695ef94dd471fe2783f06c512995382961.
    _fields_ = [("ri_uuid", ctypes.c_uint8 * 16)] + [
        (name, ctypes.c_uint64) for name in (
            "ri_user_time", "ri_system_time", "ri_pkg_idle_wkups", "ri_interrupt_wkups",
            "ri_pageins", "ri_wired_size", "ri_resident_size", "ri_phys_footprint",
            "ri_proc_start_abstime", "ri_proc_exit_abstime")]


def process_usage(pid):
    if sys.platform != "darwin" or ctypes.sizeof(RUsageV0) != 96:
        raise RuntimeError("DARWIN_PUBLIC_RUSAGE_LAYOUT_REQUIRED")
    library = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    library.proc_pid_rusage.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    library.proc_pid_rusage.restype = ctypes.c_int
    value = RUsageV0()
    if library.proc_pid_rusage(pid, 0, ctypes.byref(value)) != 0:
        raise OSError(ctypes.get_errno(), "proc_pid_rusage failed for exact owned PID")
    if not value.ri_proc_start_abstime or value.ri_proc_exit_abstime:
        raise RuntimeError("OWN_APP_START_IDENTITY_UNAVAILABLE_OR_EXITED")
    return {"processStartAbsoluteTicks": int(value.ri_proc_start_abstime),
            "physicalFootprintBytes": int(value.ri_phys_footprint),
            "appResidentBytes": int(value.ri_resident_size),
            "userCPUTimeRaw": int(value.ri_user_time),
            "systemCPUTimeRaw": int(value.ri_system_time),
            "cpuMeasurement": "Public rusage_info_v0 raw counters; no CPU percentage inferred"}


def corpus_files(path):
    path = Path(path)
    if path.is_symlink() or not path.is_dir():
        raise ValueError("ISOLATED_SYNTHETIC_LIBRARY_REQUIRED")
    values = {}
    for leaf in sorted(path.rglob("*")):
        if leaf.is_symlink():
            raise ValueError("UNEXPECTED_FIXTURE_SYMLINK")
        if leaf.is_file():
            values[str(leaf.relative_to(path))] = file_hash(leaf)
    return values


def plan_phase_parent(plan):
    previous = phase_spec(plan["phase"])["previous"]
    path, sha = plan.get("phaseParentReceiptPath"), plan.get("phaseParentReceiptSHA256")
    if previous is None:
        if path is not None or sha is not None:
            raise ValueError("INITIAL_PHASE_CANNOT_HAVE_A_PARENT_RECEIPT")
        return None, None
    reference = phase_reference(previous, path, sha)
    receipt_path = Path(path)
    if (receipt_path.parent.parent != Path(plan["evidenceRoot"])
            or receipt_path.name != "PHASE-" + previous + ".json"):
        raise ValueError("PARENT_PHASE_RECEIPT_MUST_BELONG_TO_THIS_CAMPAIGN")
    receipt = checked_json(receipt_path, sha)
    if (receipt.get("phase") != previous or receipt.get("sourceSHA") != SOURCE
            or receipt.get("monotonicClockDomain") != CLOCK_DOMAIN):
        raise ValueError("WRONG_PREVIOUS_PHASE_SOURCE_OR_CLOCK")
    return reference, receipt


def validate_plan(plan):
    if plan.get("schema") != "NotebookMacSoakFiniteObserverPlan.v3":
        raise ValueError("WRONG_SOAK_PLAN_SCHEMA")
    identifier(plan["campaignID"])
    if plan["sourceSHA"] != SOURCE:
        raise ValueError("ONLY_ORIGINAL_SOURCE_IMPLEMENTED")
    phase = phase_spec(plan["phase"])
    disk_budget = phase_disk_budget(plan)
    exact = {"observedSecondsRequired": phase["observedSeconds"], "campaignWallSeconds": phase["wallSeconds"],
             "observerWallSeconds": 3600, "closureReserveSeconds": 60,
             "handoffOfferAfterSeconds": 3300, "burstIntervalSeconds": 300,
             "plannedBursts": phase["bursts"], "meaningfulActionsPerBurst": 20,
             "ownRSSLimitBytes": GIB, "newDiskForecastBytes": disk_budget,
             "osRAMReserveBytes": 2 * GIB, "osDiskReserveBytes": 4 * GIB,
             "sampleIntervalSeconds": 2, "maximumObservationGapSeconds": 10,
             "monotonicClockDomain": CLOCK_DOMAIN}
    if any(plan.get(key) != value for key, value in exact.items()):
        raise ValueError("ORIGINAL_SOAK_SCOPE_OR_RESOURCE_GUARD_CHANGED")
    if len(plan["documents"]) != 4 or len(set(plan["documents"])) != 4 or len(plan["pdfs"]) != 3:
        raise ValueError("FOUR_DISTINCT_DOCUMENTS_AND_THREE_PDF_FIXTURES_REQUIRED")
    if sorted(item["pages"] for item in plan["pdfs"]) != [3, 16, 64]:
        raise ValueError("ORIGINAL_PDF_PAGE_COUNTS_REQUIRED")
    for name in plan["documents"] + [item["path"] for item in plan["pdfs"]]:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or "\n" in name or "\r" in name:
            raise ValueError("SYNTHETIC_CORPUS_RELATIVE_PATH_REQUIRED")
    if plan["rootGUIAdmitted"] is not True:
        raise ValueError("ROOT_HAS_NOT_ADMITTED_THIS_FINITE_OBSERVER")
    admitted = dt.datetime.fromisoformat(plan["rootAdmissionAtUTC"])
    if not 0 <= (dt.datetime.now(dt.timezone.utc) - admitted).total_seconds() <= 300:
        raise ValueError("STALE_ROOT_GUI_AND_RESOURCE_JOIN")
    for name in ["peerRAMGrowthBytes", "peerDiskGrowthBytes"]:
        if not isinstance(plan[name], int) or plan[name] < 0:
            raise ValueError("ACTUAL_CURRENT_PEER_GROWTH_REQUIRED")
    if plan["runnerSHA256"] != file_hash(__file__):
        raise ValueError("WRONG_IMMUTABLE_OBSERVER_SOURCE")
    if plan["protocolSHA256"] != file_hash(Path(__file__).with_name("soak_protocol.py")):
        raise ValueError("WRONG_IMMUTABLE_PROTOCOL_SOURCE")
    if plan["nativeHelperSHA256"] != HELPER_SHA or file_hash(plan["nativeHelperPath"]) != HELPER_SHA:
        raise ValueError("ORIGINAL_NATIVE_HELPER_CHANGED")
    base = checked_json(plan["nativeBasePlanPath"], BASE_PLAN_SHA)
    recovery = checked_json(plan["recoveryAcceptancePath"], plan["recoveryAcceptanceSHA256"])
    if (recovery.get("status") != "VERIFIED_200_MAC_RECOVERY_CYCLES"
            or recovery.get("sourceSHA") != SOURCE or recovery.get("completedCycles") != 200
            or recovery.get("normalFinalClosure") is not True
            or recovery.get("fullAppMembersExactAfter") is not True
            or recovery.get("appBinarySHA256After") != base["appBinarySHA256"]):
        raise ValueError("ORIGINAL_RECOVERY200_NATIVE_ACCEPTANCE_REQUIRED")
    if Path(plan["libraryPath"]).resolve() == Path(plan["originalFixtureLibraryPath"]).resolve():
        raise ValueError("NEVER_MUTATE_THE_ACCEPTED_ORIGINAL_FIXTURE")
    isolation = checked_json(plan["fixtureIsolationReceiptPath"], plan["fixtureIsolationReceiptSHA256"])
    if (isolation.get("originalLibraryPath") != plan["originalFixtureLibraryPath"]
            or isolation.get("isolatedLibraryPath") != plan["libraryPath"]
            or isolation.get("verifiedMemberSHA256") != plan["fixtureManifestSHA256"]
            or isolation.get("distinctPhysicalDestination") is not True):
        raise ValueError("EXACT_SYNTHETIC_FIXTURE_ISOLATION_RECEIPT_REQUIRED")
    plan_phase_parent(plan)
    return base


def campaign_contract(plan, base):
    # Only rigidly validated phase fields and the current root admission vary.
    # The complete timing AND disk schedules stay in the same-lifetime contract.
    # Only the exactly derived active phase disk cap varies; no legacy migration.
    phase_disk_budget(plan)
    changing = {"rootGUIAdmitted", "rootAdmissionAtUTC", "rootAdmissionReference",
                "peerRAMGrowthBytes", "peerDiskGrowthBytes", "phase",
                "observedSecondsRequired", "campaignWallSeconds", "plannedBursts", "newDiskForecastBytes",
                "phaseParentReceiptPath", "phaseParentReceiptSHA256"}
    return digest_json({"plan": {k: v for k, v in plan.items() if k not in changing},
                        "phaseSchedule": PHASES,
                        "originalArtifactPlanSHA256": BASE_PLAN_SHA,
                        "originalAppMembersSHA256": digest_json(base["appMembers"])})


class Observer:
    """Mixed with the unchanged qualified Recovery helper only at runtime."""
    def __init__(self, plan, base, args):
        self.plan, self.base, self.args = plan, base, args
        self.observer_id = identifier(args.observer)
        self.root = Path(plan["evidenceRoot"])
        if not args.attach_offer and os.path.lexists(self.root):
            raise RuntimeError("NEW_PHASE_BUDGET_CAMPAIGN_REQUIRES_UNUSED_EVIDENCE_ROOT")
        self.attempt = self.root / self.observer_id
        self.library = Path(plan["libraryPath"])
        self.app = Path(base["appPath"])
        self.exe = str(self.app / "Contents/MacOS/Notebook")
        self.commands = self.root / "commands.txt"
        self.command_log = Path(str(self.commands) + ".log")
        self.start = time.monotonic()
        self.start_ns = observer_clock_ns()
        self.campaign_start_wall = dt.datetime.now(dt.timezone.utc)
        self.hard_deadline = self.start + 3600
        self.deadline = self.hard_deadline - 60
        self.offer_after = self.start + 3300
        self.abort, self.done = threading.Event(), threading.Event()
        self.reason, self.pid, self.active_action = None, None, None
        self.observed_pids, self.child_pids = set(), set()
        self.events_lock, self.children_lock = threading.Lock(), threading.Lock()
        self.last_sample, self.peak_rss, self.cycle = None, 0, 0
        self.launch_issued, self.owns_app, self.lock_held = False, False, False
        self.handed_off, self.transfer_uncertain = False, False
        self.released_for_handoff, self.pending_action_id = False, None
        self.journal, self.monitor_thread, self.identity = None, None, None
        self.counts = {key: 0 for key in ["failedDispatches", "actionsFailed", "verificationFailures"]}
        self.contract_sha = campaign_contract(plan, base)
        self.manifest = checked_json(plan["fixtureManifestPath"], plan["fixtureManifestSHA256"])
        self.expected = {}
        self.phase_receipt = None
        self.root.mkdir(parents=True, exist_ok=True)
        self.attempt.mkdir(exist_ok=False)
        for directory in (self.root, self.attempt):
            os.chown(directory, 501, 20)
        self.lease = (self.root / "runtime.lock").open("a+")

    def event(self, action, status, **facts):
        # Technical observations never inflate meaningful action counts.
        with self.events_lock, (self.attempt / "NATIVE-EVENTS.jsonl").open("a") as out:
            out.write(json.dumps({"at": now(), "monotonicNanoseconds": observer_clock_ns(),
                                  "monotonicClockDomain": CLOCK_DOMAIN,
                                  "action": action, "status": status, **facts}, ensure_ascii=False) + "\n")
            out.flush()
            os.fsync(out.fileno())

    def acquire(self, blocking=False):
        fcntl.flock(self.lease, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        self.lock_held = True

    def unlock(self):
        if self.lock_held:
            fcntl.flock(self.lease, fcntl.LOCK_UN)
            self.lock_held = False

    def original_preflight(self):
        if os.getuid() != 0 or self.run(["/bin/launchctl", "managername"])["out"].strip() != "Aqua":
            raise RuntimeError("ORIGINAL_SENTINEL_SUDO_AQUA_ROUTE_REQUIRED")
        trust = self.jxa('ObjC.import("ApplicationServices");ObjC.import("CoreGraphics");'
                         'if(typeof $.CGPreflightScreenCaptureAccess!=="function")'
                         '{ObjC.bindFunction("CGPreflightScreenCaptureAccess",["bool",[]]);}'
                         'JSON.stringify({ax:Boolean($.AXIsProcessTrusted()),'
                         'screen:Boolean($.CGPreflightScreenCaptureAccess())});')
        if trust != {"ax": True, "screen": True}:
            raise RuntimeError("EXISTING_AX_AND_CAPTURE_TRUST_REQUIRED_NO_PERMISSION_REQUEST")
        if self.app_identity() != self.base["appMembers"]:
            raise RuntimeError("ORIGINAL_134_APP_MEMBERS_CHANGED")
        self.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(self.app)], timeout=10)
        source = read_json(self.base["sourceManifestPath"])
        if source["sourceSHA"] != SOURCE or len(source["files"]) != 710:
            raise RuntimeError("ORIGINAL_710_SOURCE_MANIFEST_REQUIRED")
        for row in source["files"]:
            path = Path(self.base["sourceRoot"]) / row["path"]
            if file_hash(path) != row["sha256"] or path.stat().st_mode & 511 != int(row["mode"][-3:], 8):
                raise RuntimeError("ORIGINAL_SOURCE_MEMBER_CHANGED: " + row["path"])
        pref = plistlib.loads(self.run(["/usr/bin/defaults", "export", BUNDLE, "-"])["out"].encode())
        config = json.loads(pref["AppleNotesSync.configuration.v1"])
        if config["automatically"] is not False or pref["AppleNotesSync.direction.v2"] != "importOnly" or pref["AppleNotesSync.batchSize.v2"] != 1:
            raise RuntimeError("UNCHANGED_ISOLATED_AUTOMATIC_OFF_QA_DEFAULTS_REQUIRED")
        fresh = self.sample()
        thresholds = resource_requirements(self.plan)
        atomic_json(self.attempt / "PRE-ENTRY-RESOURCE.json", {"at": now(), "actual": fresh,
                    "thresholds": thresholds, "originalNonDiskGuardsUnchanged": True,
                    "activeWorkingFileLimitBytes": phase_disk_budget(self.plan),
                    "phaseDiskBudgetBytes": self.plan["phaseDiskBudgetBytes"]}, exclusive=True)
        if fresh["pressure"] != "1" or fresh.get("ownRSSBytes") is None:
            raise RuntimeError("ORIGINAL_RESOURCE_OBSERVATION_GUARD")
        available = int(re.search(r"free percentage: (\d+)%", fresh["memory"]).group(1)) / 100 * 16 * GIB
        if available < thresholds["requiredRAMBytes"] or fresh["freeDiskBytes"] < thresholds["requiredDiskBytes"]:
            raise RuntimeError("ORIGINAL_MEMORY_OR_DISK_ADMISSION_REFUSAL")
        atomic_json(self.attempt / "ADMISSION.json", {"at": now(), "plan": self.plan,
                    "actual": fresh, "contractSHA256": self.contract_sha,
                    "roundedMemoryCapacityEstimate": True}, exclusive=True)

    def current_identity(self):
        if not self.pid:
            raise RuntimeError("EXACT_OWN_APP_PID_REQUIRED")
        candidates = self.apps(safety=False)
        if len(candidates) != 1 or candidates[0]["pid"] != self.pid:
            raise RuntimeError("EXACT_SINGLE_APP_AND_LIBRARY_SCOPE_REQUIRED")
        state = self.state(safety=False)
        usage = process_usage(self.pid)
        identity = {"pid": self.pid, "processStartAbsoluteTicks": usage["processStartAbsoluteTicks"],
                    "executable": state["executable"], "bundle": state["bundle"], "library": str(self.library)}
        if self.identity is not None:
            if self.identity != identity:
                self.event("process-start-identity", "CHANGED", expected=self.identity, actual=identity)
            check_identity(self.identity, identity)
        return identity, usage

    def verify_library(self):
        actual = corpus_files(self.library)
        expected = dict(self.manifest["files"])
        for name, text in self.expected.items():
            expected[name] = digest_bytes(text.encode())
        if actual != expected:
            missing = sorted(set(expected) - set(actual))
            added = sorted(set(actual) - set(expected))
            changed = sorted(k for k in set(actual) & set(expected) if actual[k] != expected[k])
            raise RuntimeError("CORPUS_CHANGED " + json.dumps({"missing": missing, "added": added, "changed": changed}))
        return digest_json(actual)

    def visible_capture(self, label):
        state = self.state()
        if state["frontmostPID"] != self.pid or state["hidden"]:
            raise RuntimeError("REAL_FOREGROUND_REQUIRED")
        windows = [w for w in state["windows"] if w.get("kCGWindowIsOnscreen")]
        if len(windows) != 1:
            raise RuntimeError("ONE_OWNED_VISIBLE_DOCUMENT_WINDOW_REQUIRED")
        path = self.attempt / (identifier(label) + ".png")
        self.run(["/usr/sbin/screencapture", "-x", "-l", str(windows[0]["kCGWindowNumber"]), str(path)], timeout=10)
        raw = path.read_bytes()
        if raw[:8] != b"\x89PNG\r\n\x1a\n" or min(struct.unpack(">II", raw[16:24])) <= 0:
            raise RuntimeError("REAL_WINDOW_PNG_CAPTURE_REQUIRED")
        return {"path": str(path), "sha256": digest_bytes(raw), "window": windows[0],
                "visualPixelReview": "NOT_AUTOMATICALLY_INFERRED_FROM_PNG_OR_LOG"}

    def initial_start(self):
        if self.plan["phase"] != "2h":
            raise RuntimeError("LATER_PHASE_MUST_ATTACH_TO_THE_SAME_LIVE_PROCESS")
        self.acquire()
        if (self.root / "STATE.json").exists() or (self.root / "OWNERSHIP.json").exists():
            raise RuntimeError("START_MUST_NOT_REUSE_EXISTING_OR_UNCERTAIN_CAMPAIGN")
        if self.manifest.get("sourceSHA") != SOURCE or len(self.manifest["files"]) != 1043:
            raise RuntimeError("ACCEPTED_1043_FILE_FIXTURE_REQUIRED")
        original = Path(self.plan["originalFixtureLibraryPath"])
        for name in self.manifest["files"]:
            if os.path.samefile(original/name, self.library/name):
                raise RuntimeError("FIXTURE_SHARES_ORIGINAL_INODE_NO_MUTATION: " + name)
        for name in self.plan["documents"]:
            self.expected[name] = (self.library / name).read_text()
        self.verify_library()
        self.commands.touch(exist_ok=False)
        os.chown(self.commands, 501, 20)
        self.launch()
        self.owns_app = True
        self.identity, _ = self.current_identity()
        first = self.plan["documents"][0]
        self.command("usewindow main\nopen " + first)
        self.wait_text(self.expected[first], "initial-real-document-readiness")
        capture = self.visible_capture("initial-readiness")
        if time.monotonic()-self.start > 180:
            raise RuntimeError("ORIGINAL_180_SECOND_STARTUP_ENVELOPE_EXCEEDED")
        started = self.campaign_start_wall
        state = fresh_state(self.contract_sha, self.identity, self.expected, started.isoformat(),
                            (started + dt.timedelta(seconds=7440)).isoformat(), started_ns=self.start_ns)
        state["monotonicClockDomain"] = CLOCK_DOMAIN
        state["observerChain"].append({"observerID": self.observer_id, "parentReceiptSHA256": None,
                                       "acceptedAtUTC": now()})
        self.journal = Journal(self.root, state, self.observer_id)
        self.counts = self.journal.state["counts"]
        self.journal.persist()
        self.bind_phase_deadline()
        self.journal.append("ACTUAL_INITIAL_READINESS", identity=self.identity, capture=capture,
                            controllerStartupSeconds=time.monotonic()-self.start)
        self.write_owner("ACTIVE")

    def bind_phase_deadline(self):
        remaining = (self.journal.state["campaignDeadlineMonotonicNanoseconds"]-observer_clock_ns()) / NS
        self.hard_deadline = min(self.hard_deadline, time.monotonic()+remaining)
        self.deadline = self.hard_deadline-60
        if time.monotonic() >= self.deadline:
            raise RuntimeError("PHASE_DEADLINE_HAS_NO_ACTIVE_ALLOWANCE")

    def write_owner(self, status, **extra):
        atomic_json(self.root / "OWNERSHIP.json", {"at": now(), "state": status,
                    "observerID": self.observer_id, "agentID": self.plan["agentID"],
                    "controllerPID": os.getpid(), "identity": self.identity,
                    "library": str(self.library), "executable": self.exe,
                    "budgetReleased": False, **extra})

    def attach(self):
        offer_path = Path(self.args.attach_offer)
        if offer_path.parent.parent != self.root or offer_path.name != "HANDOFF-OFFER.json":
            raise RuntimeError("HANDOFF_MUST_BELONG_TO_THIS_CAMPAIGN")
        offer = checked_json(offer_path, self.args.offer_sha256)
        if offer.get("monotonicClockDomain") != CLOCK_DOMAIN:
            raise RuntimeError("HANDOFF_CLOCK_DOMAIN_MISMATCH")
        reference, phase_receipt = plan_phase_parent(self.plan)
        self.pid = offer["identity"]["pid"]
        self.identity, _ = self.current_identity()
        ready = {"at": now(), "observerID": self.observer_id, "controllerPID": os.getpid(),
                 "phase": self.plan["phase"], "phaseParentReceipt": reference,
                 "contractSHA256": self.contract_sha, "identity": self.identity,
                 "monotonicClockDomain": CLOCK_DOMAIN,
                 "offerSHA256": digest_json(offer), "admissionSHA256": file_hash(self.attempt / "ADMISSION.json")}
        validate_handoff(offer, ready, current_contract=self.contract_sha,
                         current_identity=self.identity, now_ns=observer_clock_ns())
        ready_path = self.attempt / "HANDOFF-READY.json"
        atomic_json(ready_path, ready, exclusive=True)
        transfer_path = offer_path.parent / "HANDOFF-TRANSFER.json"
        while observer_clock_ns() < offer["handoffDeadlineMonotonicNanoseconds"]:
            self.check()
            if transfer_path.exists():
                try:
                    self.acquire()
                    break
                except BlockingIOError:
                    pass
            time.sleep(.2)
        else:
            raise RuntimeError("PREDECESSOR_DID_NOT_TRANSFER_OWNERSHIP_WITHIN_BOUND")
        transfer = read_json(transfer_path)
        if transfer.get("state") != "TRANSFER_PENDING" or transfer["readySHA256"] != file_hash(ready_path):
            raise RuntimeError("TRANSFER_CANCELLED_OR_WRONG_SUCCESSOR")
        owner = read_json(self.root / "OWNERSHIP.json")
        if owner.get("state") != "TRANSFER_PENDING" or owner.get("observerID") != offer["observerID"]:
            raise RuntimeError("PREDECESSOR_NO_LONGER_OWNS_TRANSFER")
        parent_path = offer_path.parent / "SEGMENT.json"
        parent = checked_json(parent_path, transfer["parentReceiptSHA256"])
        if parent["state"].get("monotonicClockDomain") != CLOCK_DOMAIN:
            raise RuntimeError("PARENT_CLOCK_DOMAIN_MISMATCH")
        self.current_identity()
        self.expected = dict(parent["state"]["expectedBodies"])
        self.verify_library()
        advancing = parent["state"]["phase"] != self.plan["phase"]
        state = continue_state(parent["state"], self.contract_sha, self.identity,
                               parent_receipt_sha=transfer["parentReceiptSHA256"], observer_id=self.observer_id,
                               phase=self.plan["phase"], parent_phase_reference=reference,
                               parent_phase_receipt=phase_receipt, accepted_ns=observer_clock_ns())
        self.journal = Journal(self.root, state, self.observer_id)
        self.counts = self.journal.state["counts"]
        self.journal.persist()
        self.owns_app, self.launch_issued = True, True
        self.bind_phase_deadline()
        self.observed_pids.add(self.pid)
        self.write_owner("ACTIVE", predecessor=offer["observerID"], parentReceiptSHA256=transfer["parentReceiptSHA256"])
        atomic_json(self.attempt / "HANDOFF-ACCEPTED.json", {"at": now(), "observerID": self.observer_id,
                    "identity": self.identity, "contractSHA256": self.contract_sha,
                    "parentReceiptSHA256": transfer["parentReceiptSHA256"],
                    "offerSHA256": digest_json(offer), "runtimeLockHeld": True}, exclusive=True)
        if advancing:
            # Acceptance lets the old owner finish its immutable result. Before
            # the first next-phase action, require that actual terminal transfer.
            path = Path(reference["path"]).with_name("RESULT.json")
            until = min(self.deadline, time.monotonic()+60)
            while not path.exists() and time.monotonic() < until:
                self.check()
                time.sleep(.2)
            if not path.exists():
                raise RuntimeError("PREVIOUS_PHASE_TERMINAL_TRANSFER_UNAVAILABLE")
            raw = path.read_bytes()
            validate_phase_transfer_result(json.loads(raw), reference, self.identity, self.observer_id)
            self.journal.state["phaseParentResult"] = {"path": str(path), "sha256": digest_bytes(raw),
                                                       "firstSuccessorObserverID": self.observer_id}
            self.journal.persist()
        elif reference:
            terminal = state.get("phaseParentResult")
            if not terminal:
                raise RuntimeError("PREVIOUS_PHASE_TERMINAL_TRANSFER_BINDING_MISSING")
            actual = checked_json(terminal["path"], terminal["sha256"])
            validate_phase_transfer_result(actual, reference, self.identity, terminal["firstSuccessorObserverID"])

    def native_action(self, kind, function, **facts):
        self.check()
        self.current_identity()
        action = self.journal.begin_action(kind, **facts)
        self.active_action = kind
        self.pending_action_id = action
        start = observer_clock_ns()
        proof = function()
        self.current_identity()
        self.journal.finish_action(action, elapsedNanoseconds=observer_clock_ns()-start, **proof)
        self.active_action = None
        self.pending_action_id = None

    def acknowledge_dispatch(self):
        if self.pending_action_id is not None:
            self.journal.dispatched(self.pending_action_id)

    def open_document(self, name):
        self.command("usewindow main\nopen " + name)
        self.acknowledge_dispatch()
        self.wait_text(self.expected[name], "open-or-reopen-exact-body")
        return {"file": name, "AXBodySHA256": digest_bytes(self.expected[name].rstrip("\n").encode())}

    def edit_document(self, name, burst):
        before = self.expected[name]
        token = "NSQ-SOAK-%s-%02d-%s" % (self.plan["campaignID"], burst, digest_bytes(name.encode())[:12])
        if token in before:
            raise RuntimeError("WRITE_TOKEN_ALREADY_PRESENT_NO_REPLAY")
        body = before + "\n" + token + "\n"
        with self.journal.lock:
            self.journal.state["pendingEdits"][name] = {"expectedBodySHA256": digest_bytes(body.encode()), "token": token}
            self.journal.persist()
        self.command("usewindow main\ncaret %d\ntype \\n%s\\n" % (len(before.encode("utf-16-le")) // 2, token))
        self.acknowledge_dispatch()
        self.wait_text(body, "actual-edited-body")
        self.pending_body = (name, body)
        return {"file": name, "token": token, "expectedBodySHA256": digest_bytes(body.encode())}

    def save_document(self, name):
        if self.pending_body[0] != name:
            raise RuntimeError("SAVE_MUST_MATCH_ACTUAL_EDIT")
        body = self.pending_body[1]
        self.app_action("activate")
        until = min(self.deadline, time.monotonic() + 5)
        while self.state()["frontmostPID"] != self.pid:
            if time.monotonic() >= until:
                raise RuntimeError("ACTUAL_FOREGROUND_NOT_ATTAINED")
            time.sleep(.15)
        command = self.ax_script('if frontmost of application process ix is false then error "Not actual foreground"\nkeystroke "s" using command down')
        self.run(["/usr/bin/osascript", "-e", command])
        self.acknowledge_dispatch()
        until = min(self.deadline, time.monotonic() + 15)
        while (self.library / name).read_text() != body:
            self.check()
            if time.monotonic() >= until:
                raise RuntimeError("SAVED_BYTES_NOT_OBSERVED_NO_REPLAY")
            time.sleep(.15)
        self.wait_text(body, "saved-body-readback")
        self.expected[name] = body
        with self.journal.lock:
            self.journal.state["expectedBodies"][name] = body
            self.journal.state["pendingEdits"].pop(name)
        return {"file": name, "durableFileSHA256": file_hash(self.library / name), "AXMatched": True}

    def pdf_observation(self, offset, expected_title):
        until = min(self.deadline, time.monotonic() + 20)
        while time.monotonic() < until:
            self.command("pdfinfo\nwindows")  # Read-only query can be repeated.
            time.sleep(.2)
            tail = self.command_log.read_bytes()[offset:].decode() if self.command_log.exists() else ""
            rows = re.findall(r"pdf clip=\(([^)]+)\).*?document=\(([^)]+)\) selection=([^\n]*)", tail)
            if rows and ('window "' + expected_title + '"') in tail:
                clip = [float(x.strip()) for x in rows[-1][0].split(",")]
                doc = [float(x.strip()) for x in rows[-1][1].split(",")]
                if len(clip) == 4 and len(doc) == 4 and doc[3] > 0:
                    return {"clip": clip, "document": doc, "selection": rows[-1][2], "raw": tail[-12000:]}
        raise RuntimeError("ACTUAL_PDF_VIEW_NOT_OBSERVED")

    def open_pdf(self, spec, burst):
        offset = self.command_log.stat().st_size if self.command_log.exists() else 0
        self.command("usewindow main\nopen " + spec["path"])
        self.acknowledge_dispatch()
        self.pdf_state = self.pdf_observation(offset, Path(spec["path"]).name)
        capture = self.visible_capture("burst-%02d-pdf-open" % burst)
        return {"path": spec["path"], "fileSHA256": file_hash(self.library/spec["path"]),
                "nativePDFView": self.pdf_state, "capture": capture}

    def navigate_pdf(self, spec, burst):
        page = 1 + (burst * 7) % spec["pages"]
        marker = "PAGE-%d-OF-%d" % (page, spec["pages"])
        y = (page - 1) * self.pdf_state["document"][3] / spec["pages"]
        offset = self.command_log.stat().st_size
        self.command("pdfselect %d %s\npdfscroll %.8f" % (page, marker, y))
        self.acknowledge_dispatch()
        observed = self.pdf_observation(offset, Path(spec["path"]).name)
        if observed["selection"] != marker or abs(observed["clip"][1]-y) > 1:
            raise RuntimeError("ACTUAL_PDF_NAVIGATION_NOT_OBSERVED")
        return {"page": page, "marker": marker, "actualPDFView": observed,
                "capture": self.visible_capture("burst-%02d-pdf-page" % burst)}

    def foreground_transition(self, hidden):
        self.app_action("hide" if hidden else "activate")
        self.acknowledge_dispatch()
        until = min(self.deadline, time.monotonic() + 5)
        while time.monotonic() < until:
            state = self.state()
            visible = any(w.get("kCGWindowIsOnscreen") for w in state["windows"])
            if ((hidden and state["hidden"] and state["frontmostPID"] != self.pid and not visible)
                    or (not hidden and not state["hidden"] and state["frontmostPID"] == self.pid and visible)):
                return {"actualAppKitState": state}
            time.sleep(.15)
        raise RuntimeError("ACTUAL_BACKGROUND_OR_FOREGROUND_NOT_OBSERVED")

    def burst(self, number):
        before = self.counts["actionsVerified"]
        self.cycle = number
        for name in self.plan["documents"]:
            self.native_action("open", lambda n=name: self.open_document(n), file=name, burst=number)
            self.native_action("edit", lambda n=name: self.edit_document(n, number), file=name, burst=number)
            self.native_action("save", lambda n=name: self.save_document(n), file=name, burst=number)
        spec = self.plan["pdfs"][(number-1) % len(self.plan["pdfs"])]
        self.native_action("pdf-open", lambda: self.open_pdf(spec, number), burst=number)
        self.native_action("pdf-page-navigation", lambda: self.navigate_pdf(spec, number), burst=number)
        for name in self.plan["documents"]:
            self.native_action("reopen-and-readback", lambda n=name: self.open_document(n), file=name, burst=number)
        self.native_action("background", lambda: self.foreground_transition(True), burst=number)
        self.native_action("foreground", lambda: self.foreground_transition(False), burst=number)
        corpus_sha = self.verify_library()
        if self.counts["actionsVerified"] - before != ACTIONS_PER_BURST:
            raise RuntimeError("MEANINGFUL_ACTION_COUNT_NOT_20")
        with self.journal.lock:
            self.journal.state["burstsCompleted"] = number
            self.journal.append("BURST_VERIFIED", burst=number, corpusSHA256=corpus_sha)
            self.journal.persist()

    def observe_resources(self):
        critical_since = missing_since = None
        while not self.done.is_set():
            try:
                resource = self.sample()
                identity, usage = self.current_identity()
                resource.update(usage)
                valid = all(isinstance(resource.get(k), int) for k in
                            ["ownRSSBytes", "freeDiskBytes", "trackedWorkingFileAllocatedBytes"])
                valid = valid and resource.get("pressure") in {"1", "2", "4"}
                sample = {"at": now(), "monotonicNanoseconds": observer_clock_ns(), "valid": valid,
                          "identity": identity, "resource": resource}
            except ValueError as exc:
                self.reason = str(exc)
                self.abort.set()
                return
            except Exception as exc:
                sample = {"at": now(), "monotonicNanoseconds": observer_clock_ns(), "valid": False,
                          "observationUnavailable": str(exc)}
                resource = {}
            try:
                self.journal.observe(sample, 10 * NS)
            except Exception as exc:
                self.reason = "RESOURCE_EVIDENCE_OR_IDENTITY_FAILURE: " + str(exc)
                self.abort.set()
                return
            self.last_sample = sample
            rss = resource.get("ownRSSBytes")
            if isinstance(rss, int):
                self.peak_rss = max(self.peak_rss, rss)
                if rss > GIB:
                    self.reason = "OWN_COMBINED_RSS_LIMIT"
            if sample["valid"]:
                missing_since = None
            else:
                missing_since = missing_since or time.monotonic()
                if time.monotonic()-missing_since >= 30:
                    self.reason = "SUSTAINED_RESOURCE_OBSERVATION_UNAVAILABLE"
            if resource.get("pressure") == "4":
                critical_since = critical_since or time.monotonic()
                if time.monotonic()-critical_since >= 20:
                    self.reason = "SUSTAINED_CRITICAL_PRESSURE"
            elif resource.get("pressure") in {"1", "2"}:
                critical_since = None
            if isinstance(resource.get("freeDiskBytes"), int) and resource["freeDiskBytes"] < 2*GIB:
                self.reason = "ORIGINAL_OS_DISK_FLOOR_EXHAUSTED"
            if isinstance(resource.get("trackedWorkingFileAllocatedBytes"), int) and resource["trackedWorkingFileAllocatedBytes"] > phase_disk_budget(self.plan):
                self.reason = "ADMITTED_PHASE_WORKING_FILES_BOUND"
            if self.reason:
                self.abort.set()
            self.done.wait(2)

    def stop_observer(self):
        self.done.set()
        if self.monitor_thread:
            self.monitor_thread.join(timeout=min(12, max(.1, self.hard_deadline-time.monotonic())))
            if self.monitor_thread.is_alive():
                raise RuntimeError("OWN_RESOURCE_OBSERVER_NOT_JOINED")

    def seal_phase(self):
        self.stop_observer()
        self.check()
        self.current_identity()
        corpus_sha = self.verify_library()
        if self.app_identity() != self.base["appMembers"]:
            raise RuntimeError("ORIGINAL_134_APP_MEMBERS_CHANGED_AT_PHASE_BOUNDARY")
        state = self.journal.snapshot()
        q = qualification(state)
        phase = state["phase"]
        if phase != self.plan["phase"] or not q["currentPhaseComplete"]:
            raise RuntimeError("ACTUAL_PHASE_OBSERVATIONS_NOT_COMPLETE")
        if any(row["phase"] == phase for row in state["phaseReceipts"]):
            raise RuntimeError("PHASE_ALREADY_SEALED_NO_DUPLICATE")
        receipt = {"schema": "NotebookMacSoakPhaseReceipt.v1", "at": now(),
                   "status": "OBSERVED_PHASE_COMPLETE_PENDING_OWNERSHIP_DISPOSITION",
                   "phase": phase, "sourceSHA": SOURCE, "observerID": self.observer_id,
                   "contractSHA256": self.contract_sha, "identity": self.identity,
                   "monotonicClockDomain": CLOCK_DOMAIN,
                   "sealedAtMonotonicNanoseconds": observer_clock_ns(),
                   "parentPhaseReceipt": state["phaseParentReceipt"],
                   "originalAppMembersSHA256": digest_json(self.base["appMembers"]),
                   "appBinarySHA256": self.base["appBinarySHA256"],
                   "corpusSHA256": corpus_sha, "state": state, "qualification": q,
                   "ownershipDisposition": "SEE_IMMUTABLE_OBSERVER_RESULT_NOT_AN_UNBOUNDED_APP_HOLD",
                   "plannedCountsAreNotResults": True,
                   "sourceControlTestsGrantNoNativeElapsedCredit": True}
        path = self.attempt / ("PHASE-" + phase + ".json")
        sha = atomic_json(path, receipt, exclusive=True)
        self.phase_receipt = phase_reference(phase, str(path), sha)
        with self.journal.lock:
            self.journal.state["phaseReceipts"].append(self.phase_receipt)
            self.journal.persist()
        return self.phase_receipt

    def handoff(self, target_phase=None):
        state = self.journal.snapshot()
        if state["unresolvedAction"] is not None or state["pendingEdits"] or not qualification(state)["cleanActionBoundary"]:
            raise RuntimeError("UNCERTAIN_ACTION_FORBIDS_HANDOFF")
        successor = self.args.successor
        if not successor:
            return False  # No root-started successor: normal close; keep actual phase/partial scope.
        target_phase = state["phase"] if target_phase is None else target_phase
        phase_spec(target_phase)
        reference = state["phaseParentReceipt"]
        if target_phase != state["phase"]:
            if (PHASES[state["phase"]]["next"] != target_phase
                    or not self.phase_receipt or self.phase_receipt["phase"] != state["phase"]):
                raise RuntimeError("EXACT_COMPLETED_PHASE_REQUIRED_BEFORE_CONTINUATION_OFFER")
            reference = self.phase_receipt
        offer = {"at": now(), "observerID": self.observer_id, "successorObserverID": identifier(successor),
                 "phase": state["phase"], "successorPhase": target_phase, "phaseParentReceipt": reference,
                 "contractSHA256": self.contract_sha, "identity": self.identity, "unresolvedAction": None, "pendingEdits": {},
                 "monotonicClockDomain": CLOCK_DOMAIN,
                 "handoffDeadlineMonotonicNanoseconds": min(self.start_ns + 3540 * NS,
                        state["campaignDeadlineMonotonicNanoseconds"]-60*NS)}
        atomic_json(self.attempt / "HANDOFF-OFFER.json", offer, exclusive=True)
        ready_path = self.root / successor / "HANDOFF-READY.json"
        while time.monotonic() < self.hard_deadline-90:
            self.check()
            if ready_path.exists():
                ready = read_json(ready_path)
                if ready.get("monotonicClockDomain") != CLOCK_DOMAIN:
                    raise RuntimeError("SUCCESSOR_CLOCK_DOMAIN_MISMATCH")
                validate_handoff(offer, ready, current_contract=self.contract_sha,
                                 current_identity=self.current_identity()[0], now_ns=observer_clock_ns())
                break
            time.sleep(.25)
        else:
            self.event("handoff", "SUCCESSOR_NOT_PRESENT_NORMAL_CLOSE")
            return False
        self.stop_observer()
        self.check()
        self.verify_library()
        state = self.journal.snapshot()
        parent_sha = atomic_json(self.attempt / "SEGMENT.json", {"at": now(), "state": state,
                                  "status": "CLEAN_FINITE_OBSERVER_BOUNDARY", "observerID": self.observer_id}, exclusive=True)
        transfer_path = self.attempt / "HANDOFF-TRANSFER.json"
        transfer = {"at": now(), "state": "TRANSFER_PENDING", "readySHA256": file_hash(ready_path),
                    "parentReceiptSHA256": parent_sha, "successorObserverID": successor,
                    "identity": self.identity}
        self.write_owner("TRANSFER_PENDING", successorObserverID=successor)
        atomic_json(transfer_path, transfer, exclusive=True)
        self.unlock()
        self.released_for_handoff, self.owns_app = True, False
        accepted_path = self.root / successor / "HANDOFF-ACCEPTED.json"
        while time.monotonic() < self.hard_deadline-60:
            if accepted_path.exists():
                accepted = read_json(accepted_path)
                if (accepted.get("parentReceiptSHA256") != parent_sha
                        or accepted.get("observerID") != successor or accepted.get("runtimeLockHeld") is not True):
                    raise RuntimeError("INVALID_SUCCESSOR_ACCEPTANCE")
                check_identity(self.identity, accepted["identity"])
                self.owns_app, self.handed_off = False, True
                return True
            time.sleep(.2)
        # A ready-but-never-started successor cannot leave an indefinite app hold.
        # If it took ownership and its acknowledgement is uncertain, do not act
        # under another writer's lease: retain the exact scope for root recovery.
        try:
            self.acquire()
        except BlockingIOError:
            self.transfer_uncertain = True
            self.owns_app = False
            raise RuntimeError("SUCCESSOR_HAS_LOCK_WITHOUT_ACK_ROOT_RECOVERY_REQUIRED")
        owner = read_json(self.root / "OWNERSHIP.json")
        if owner.get("observerID") != self.observer_id or owner.get("state") != "TRANSFER_PENDING":
            self.transfer_uncertain = True
            self.owns_app = False
            raise RuntimeError("SUCCESSOR_OWNERSHIP_CHANGED_WITHOUT_ACK_ROOT_RECOVERY_REQUIRED")
        transfer["state"] = "CANCELLED_NO_SUCCESSOR_ACCEPTANCE"
        atomic_json(self.attempt / "HANDOFF-CANCELLED.json", transfer, exclusive=True)
        self.write_owner("TRANSFER_CANCELLED_NO_SUCCESSOR_ACCEPTANCE")
        self.released_for_handoff, self.owns_app = False, True
        return False

    def execute(self):
        result = {"startedAtUTC": now(), "observerID": self.observer_id, "controllerPID": os.getpid(),
                  "sourceSHA": SOURCE, "status": "RUNNING", "nativeAcceptance": "NOT_COMPLETE"}
        closure = None
        try:
            self.original_preflight()
            if self.args.attach_offer:
                self.attach()
            else:
                self.initial_start()
            self.monitor_thread = threading.Thread(target=self.observe_resources, daemon=True)
            self.monitor_thread.start()
            while True:
                state = self.journal.snapshot()
                if (observer_clock_ns() >= state["campaignDeadlineMonotonicNanoseconds"]-60*NS
                        or time.monotonic() >= self.deadline):
                    result["status"] = "PARTIAL_CAMPAIGN_WALL_BOUND"
                    break
                self.check()
                q = qualification(state)
                if q["currentPhaseComplete"]:
                    self.seal_phase()
                    result["status"] = "PHASE_OBSERVATIONS_COMPLETE_PENDING_OWNERSHIP_DISPOSITION"
                    next_phase = PHASES[state["phase"]]["next"]
                    if next_phase and not (self.root / "STOP.REQUEST").exists():
                        if self.handoff(target_phase=next_phase):
                            result["phaseSuccessorObserverID"] = self.args.successor
                    break
                if (self.root / "STOP.REQUEST").exists():
                    result["status"] = "STOPPED_AT_VERIFIED_BURST_BOUNDARY"
                    break
                if time.monotonic() >= self.offer_after:
                    result["status"] = "HANDED_OFF_SAME_APP" if self.handoff() else "CLOSED_PARTIAL_NO_SUCCESSOR"
                    break
                burst = state["burstsCompleted"]
                if burst < PHASES[state["phase"]]["bursts"] and state["observedNanoseconds"] >= burst * 300 * NS:
                    self.burst(burst+1)
                else:
                    self.done.wait(.5)
        except Exception as exc:
            result.update(status="FAILED_PRESERVED_NO_AUTOMATIC_REPLAY", error=str(exc), traceback=traceback.format_exc())
            # After releasing the runtime lock, the successor owns the mutable
            # campaign ledger. Record this observer's failure only in its own
            # result; never overwrite a successor checkpoint with stale state.
            if self.journal and self.lock_held and not self.released_for_handoff and not self.handed_off:
                with self.journal.lock:
                    self.counts["actionsFailed"] += 1
                    self.counts["verificationFailures"] += 1
                    self.journal.append("OBSERVER_FAILED", error=str(exc), activeAction=self.active_action)
                    self.journal.persist()
        finally:
            try:
                self.stop_observer()
            except Exception as exc:
                result["observerJoinError"] = str(exc)
            if self.released_for_handoff and not self.handed_off:
                self.transfer_uncertain = True
            if self.lock_held and (self.owns_app or self.launch_issued) and not self.handed_off and not self.transfer_uncertain:
                closure = self.final_scope_closure()
                if closure.get("physicallyClosed"):
                    self.write_owner("PHYSICALLY_CLOSED", closure=closure, budgetReleased=True)
                else:
                    self.write_owner("NEEDS_EXPLICIT_ROOT_PHYSICAL_CLOSURE", closure=closure)
            elif not self.launch_issued and not self.owns_app:
                closure = {"physicallyClosed": True, "qualification": "This observer never owned or launched the app"}
            state = self.journal.snapshot() if self.journal else None
            try:
                full_app_unchanged = self.app_identity() == self.base["appMembers"]
            except Exception as exc:
                full_app_unchanged = False
                result["finalAppIdentityObservationError"] = str(exc)
            result.update(endedAtUTC=now(), elapsedSeconds=time.monotonic()-self.start,
                          monotonicClockDomain=CLOCK_DOMAIN,
                          state=state, physicalClosure=closure, handedOff=self.handed_off,
                          transferUncertain=self.transfer_uncertain, peakCombinedRSSBytes=self.peak_rss,
                          actualRunnerSHA256=file_hash(__file__), protocolSHA256=self.plan["protocolSHA256"],
                          originalAppMembersExactAfter=full_app_unchanged,
                          originalHelperSHA256=HELPER_SHA, noUnobservedDurationCredit=True,
                          phaseReceipt=self.phase_receipt,
                          noSaveBoundaryOrACKFaultCredit=True, noOrientationOrSanitizerCredit=True)
            if state:
                result["qualification"] = qualification(state)
            if (result["status"] == "PHASE_OBSERVATIONS_COMPLETE_PENDING_OWNERSHIP_DISPOSITION"
                    and ((closure and closure.get("physicallyClosed")) or self.handed_off)
                    and not self.transfer_uncertain and result["originalAppMembersExactAfter"]
                    and not result.get("observerJoinError")):
                result["status"] = PHASE_STATUS[state["phase"]]
                result["nativeAcceptance"] = "ACTUAL_" + state["phase"].upper() + "_MAC_SCOPE_ONLY"
                result["phaseOwnershipDisposition"] = ("HANDED_OFF_LIVE_SAME_PROCESS" if self.handed_off
                                                       else "NORMALLY_CLOSED_NO_CONTINUATION")
            elif closure and not closure.get("physicallyClosed"):
                result["status"] = "OWN_APP_CLOSURE_INCOMPLETE"
            if self.transfer_uncertain:
                result["status"] = "HANDOFF_UNCERTAIN_EXPLICIT_ROOT_RECOVERY_REQUIRED"
            atomic_json(self.attempt / "RESULT.json", result, exclusive=True)
            self.unlock()
            self.lease.close()
            print(json.dumps(result, ensure_ascii=False))
        return 0 if result["status"] in set(PHASE_STATUS.values()) | {"HANDED_OFF_SAME_APP",
                                          "CLOSED_PARTIAL_NO_SUCCESSOR", "STOPPED_AT_VERIFIED_BURST_BOUNDARY",
                                          "PARTIAL_CAMPAIGN_WALL_BOUND"} else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--observer", required=True)
    parser.add_argument("--successor")
    parser.add_argument("--attach-offer", type=Path)
    parser.add_argument("--offer-sha256")
    args = parser.parse_args()
    if bool(args.attach_offer) != bool(args.offer_sha256):
        parser.error("Attach requires the exact offer path and SHA256")
    plan = read_json(args.plan)
    if plan["phase"] != "2h" and not args.attach_offer:
        parser.error("8h/24h require an exact live predecessor offer; a new launch cannot continue the cohort")
    base = validate_plan(plan)
    spec = importlib.util.spec_from_file_location("qualified_native_recovery_helper", plan["nativeHelperPath"])
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    controller_type = type("QualifiedFiniteSoakObserver", (Observer, native.Recovery), {})
    return controller_type(plan, base, args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
