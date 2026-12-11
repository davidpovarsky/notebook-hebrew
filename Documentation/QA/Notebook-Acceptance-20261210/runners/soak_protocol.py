#!/usr/bin/env python3
"""Durable accounting for admitted 2h, 8h and 24h phases of ONE real app run.

This module never starts an application or credits simulated native work. The
Mac adapter supplies actual PID/start identity, observations and action proofs.
"""
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import uuid

NS = 1_000_000_000
TARGET_SECONDS = 7200
TARGET_BURSTS = 24
ACTIONS_PER_BURST = 20
# Cumulative targets; continuation adds six then sixteen ACTUALLY observed hours.
# The 240-second campaign allowance never resets at an observer/phase boundary.
PHASES = {
    "2h": {"observedSeconds": 7200, "additionalSeconds": 7200,
           "bursts": 24, "wallSeconds": 7440, "previous": None, "next": "8h"},
    "8h": {"observedSeconds": 28800, "additionalSeconds": 21600,
           "bursts": 96, "wallSeconds": 29040, "previous": "2h", "next": "24h"},
    "24h": {"observedSeconds": 86400, "additionalSeconds": 57600,
            "bursts": 288, "wallSeconds": 86640, "previous": "8h", "next": None},
}
PHASE_STATUS = {"2h": "VERIFIED_TWO_HOUR_MAC_APP_SOAK",
                "8h": "VERIFIED_EIGHT_HOUR_MAC_APP_SOAK",
                "24h": "VERIFIED_TWENTY_FOUR_HOUR_MAC_APP_SOAK"}


def phase_spec(phase):
    if phase not in PHASES:
        raise ValueError("UNKNOWN_OR_SKIPPED_SOAK_PHASE")
    return PHASES[phase]


def phase_baseline(state):
    return {"observedNanoseconds": state["observedNanoseconds"],
            "burstsCompleted": state["burstsCompleted"],
            "activeActionNanoseconds": state["activeActionNanoseconds"],
            "counts": copy.deepcopy(state["counts"]), "gapCount": len(state["gaps"])}


def phase_reference(phase, path, sha256):
    phase_spec(phase)
    if not isinstance(sha256, str) or not re.fullmatch(r"[a-f0-9]{64}", sha256):
        raise ValueError("EXACT_PARENT_PHASE_RECEIPT_SHA_REQUIRED")
    if not isinstance(path, str) or not path:
        raise ValueError("EXACT_PARENT_PHASE_RECEIPT_PATH_REQUIRED")
    return {"phase": phase, "path": path, "sha256": sha256}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest_bytes(value):
    return hashlib.sha256(value).hexdigest()


def digest_json(value):
    return digest_bytes(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=False).encode())


def read_json(path):
    return json.loads(Path(path).read_text())


def checked_json(path, expected):
    raw = Path(path).read_bytes()
    if digest_bytes(raw) != expected:
        raise ValueError("RECEIPT_HASH_MISMATCH: " + str(path))
    return json.loads(raw)


def atomic_json(path, value, *, exclusive=False):
    """Atomic replace with unique temporary file, file fsync and parent fsync."""
    path = Path(path)
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".new")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if exclusive:
            # link creates an immutable receipt without replacing a prior one.
            os.link(temp, path)
            temp.unlink()
        else:
            os.replace(temp, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temp.exists():
            temp.unlink()
    return digest_bytes(raw)


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", value):
        raise ValueError("INVALID_OBSERVER_IDENTIFIER")
    return value


def check_identity(expected, actual):
    required = {"pid", "processStartAbsoluteTicks", "executable", "bundle", "library"}
    if set(expected) != required or set(actual) != required:
        raise ValueError("INCOMPLETE_PROCESS_START_IDENTITY")
    if not isinstance(actual["pid"], int) or actual["pid"] <= 0:
        raise ValueError("INVALID_APP_PID")
    if not isinstance(actual["processStartAbsoluteTicks"], int) or actual["processStartAbsoluteTicks"] <= 0:
        raise ValueError("INVALID_PROCESS_START_IDENTITY")
    if expected != actual:
        raise ValueError("APP_LIFETIME_CHANGED_NO_CONTINUATION")


def fresh_state(contract_sha, identity, bodies, started_at, deadline_at, *, started_ns=0):
    check_identity(identity, identity)
    value = {
        "schema": "NotebookMacSoakState.v2", "contractSHA256": contract_sha,
        "identity": identity, "campaignStartedAtUTC": started_at,
        "campaignDeadlineAtUTC": deadline_at, "observedNanoseconds": 0,
        "campaignStartedMonotonicNanoseconds": started_ns,
        "campaignDeadlineMonotonicNanoseconds": started_ns + 7440 * NS,
        "lastValidSample": None, "lastSampleNanoseconds": None,
        "gapStartNanoseconds": None, "gapReason": None, "gaps": [],
        "burstsCompleted": 0, "expectedBodies": bodies, "unresolvedAction": None,
        "pendingEdits": {},
        "counts": {key: 0 for key in ["actionsSelected", "actionsDispatched", "actionsVerified",
                   "failedDispatches", "verificationFailures", "actionsFailed", "actionsSkipped",
                   "actionsUnhittable"]},
        "observerChain": [], "lastUpdatedAtUTC": now(),
        "phase": "2h", "phaseParentReceipt": None, "phaseReceipts": [],
        "phaseStartedAtUTC": started_at, "phaseStartedMonotonicNanoseconds": started_ns,
        "phaseRequiredObservedNanoseconds": TARGET_SECONDS * NS,
        "activeActionNanoseconds": 0,
    }
    value["phaseBaseline"] = phase_baseline(value)
    return value


def continue_state(parent, contract_sha, identity, *, parent_receipt_sha, observer_id,
                   phase=None, parent_phase_reference=None, parent_phase_receipt=None,
                   accepted_ns=None):
    """Attach a sealed clean boundary; a new phase also needs its exact receipt.

    Receipt bytes are checked by the adapter before passing the decoded value.
    No launch, synthetic time credit, reset, replay or automatic successor occurs.
    """
    if parent.get("schema") != "NotebookMacSoakState.v2":
        raise ValueError("CURRENT_PHASE_ACCOUNTING_SCHEMA_REQUIRED")
    if parent["contractSHA256"] != contract_sha:
        raise ValueError("CAMPAIGN_CONTRACT_CHANGED")
    check_identity(parent["identity"], identity)
    if parent["unresolvedAction"] is not None or parent["pendingEdits"]:
        raise ValueError("UNCERTAIN_ACTION_REQUIRES_EXPLICIT_RECONCILIATION")
    if any(parent["counts"][k] for k in ["failedDispatches", "verificationFailures", "actionsFailed"]):
        raise ValueError("FAILED_OBSERVER_CANNOT_CONTINUE_AS_ACCEPTED")
    phase = parent["phase"] if phase is None else phase
    spec = phase_spec(phase)
    value = copy.deepcopy(parent)
    if any(row["observerID"] == observer_id for row in value["observerChain"]):
        raise ValueError("OBSERVER_ALREADY_CONSUMED")
    if phase == parent["phase"]:
        if parent_phase_reference != parent["phaseParentReceipt"]:
            raise ValueError("SAME_PHASE_PARENT_RECEIPT_CHANGED")
        if any(row["phase"] == phase for row in parent["phaseReceipts"]):
            raise ValueError("SEALED_PHASE_REQUIRES_NEXT_PHASE_OR_NORMAL_CLOSURE")
    else:
        if spec["previous"] != parent["phase"]:
            raise ValueError("UNKNOWN_OR_SKIPPED_SOAK_PHASE")
        if not parent_phase_reference or not parent_phase_receipt:
            raise ValueError("EXACT_PARENT_PHASE_RECEIPT_REQUIRED")
        reference = phase_reference(**parent_phase_reference)
        if (reference["phase"] != parent["phase"]
                or not parent["phaseReceipts"] or parent["phaseReceipts"][-1] != reference):
            raise ValueError("PARENT_PHASE_REFERENCE_DOES_NOT_MATCH_SEALED_STATE")
        receipt = parent_phase_receipt
        if (receipt.get("schema") != "NotebookMacSoakPhaseReceipt.v1"
                or receipt.get("status") != "OBSERVED_PHASE_COMPLETE_PENDING_OWNERSHIP_DISPOSITION"
                or receipt.get("phase") != parent["phase"]
                or receipt.get("contractSHA256") != contract_sha):
            raise ValueError("PARENT_PHASE_RECEIPT_NOT_QUALIFIED")
        check_identity(identity, receipt["identity"])
        sealed_state = receipt["state"]
        expected_parent = copy.deepcopy(sealed_state)
        expected_parent["phaseReceipts"].append(reference)
        # The exclusive receipt is sealed before recording its own hash in STATE.
        # persist() only changes lastUpdatedAtUTC after that operation.
        expected_parent["lastUpdatedAtUTC"] = parent["lastUpdatedAtUTC"]
        if expected_parent != parent or not qualification(sealed_state)["currentPhaseComplete"]:
            raise ValueError("PARENT_PHASE_STATE_CHANGED_OR_INCOMPLETE")
        if not isinstance(accepted_ns, int) or isinstance(accepted_ns, bool) or accepted_ns < max(parent["campaignStartedMonotonicNanoseconds"], parent["lastSampleNanoseconds"] or 0):
            raise ValueError("ACTUAL_PHASE_ATTACH_CLOCK_REQUIRED")
        value["phase"] = phase
        value["phaseParentReceipt"] = reference
        value["phaseBaseline"] = phase_baseline(parent)
        value["phaseRequiredObservedNanoseconds"] = parent["observedNanoseconds"] + spec["additionalSeconds"] * NS
        value["phaseStartedAtUTC"] = now()
        value["phaseStartedMonotonicNanoseconds"] = accepted_ns
        value["campaignDeadlineMonotonicNanoseconds"] = parent["campaignStartedMonotonicNanoseconds"] + spec["wallSeconds"] * NS
        started = dt.datetime.fromisoformat(parent["campaignStartedAtUTC"])
        value["campaignDeadlineAtUTC"] = (started + dt.timedelta(seconds=spec["wallSeconds"])).isoformat()
    if value["lastValidSample"] is not None:
        value["gapStartNanoseconds"] = value["lastValidSample"]["monotonicNanoseconds"]
        value["gapReason"] = "EXPLICIT_FINITE_OBSERVER_HANDOFF"
    value["observerChain"].append({"observerID": identifier(observer_id),
                                   "parentReceiptSHA256": parent_receipt_sha,
                                   "phase": phase, "acceptedAtUTC": now()})
    return value


def accrue_observation(state, sample, maximum_gap_ns):
    stamp = sample["monotonicNanoseconds"]
    if not isinstance(stamp, int) or stamp < 0:
        raise ValueError("INVALID_MONOTONIC_SAMPLE")
    previous_stamp = state["lastSampleNanoseconds"]
    if previous_stamp is not None and stamp <= previous_stamp:
        raise ValueError("NON_MONOTONIC_OBSERVATION")
    state["lastSampleNanoseconds"] = stamp
    previous = state["lastValidSample"]
    if not sample.get("valid"):
        if previous and state["gapStartNanoseconds"] is None:
            state["gapStartNanoseconds"] = previous["monotonicNanoseconds"]
            state["gapReason"] = "RESOURCE_OR_IDENTITY_OBSERVATION_UNAVAILABLE"
        return
    check_identity(state["identity"], sample["identity"])
    if previous:
        elapsed = stamp - previous["monotonicNanoseconds"]
        reason = state["gapReason"]
        if reason or elapsed > maximum_gap_ns:
            start = state["gapStartNanoseconds"]
            if start is None:
                start = previous["monotonicNanoseconds"]
            state["gaps"].append({"fromMonotonicNanoseconds": start,
                                  "toMonotonicNanoseconds": stamp,
                                  "excludedNanoseconds": stamp - start,
                                  "reason": reason or "SAMPLE_INTERVAL_EXCEEDED"})
        else:
            state["observedNanoseconds"] += elapsed
    state["gapStartNanoseconds"] = None
    state["gapReason"] = None
    state["lastValidSample"] = sample


def qualification(state):
    phase = state["phase"]
    spec = phase_spec(phase)
    counts = state["counts"]
    failures = counts["failedDispatches"] + counts["verificationFailures"] + counts["actionsFailed"]
    clean = state["unresolvedAction"] is None and not state["pendingEdits"] and failures == 0
    baseline = state["phaseBaseline"]
    required_ns = baseline["observedNanoseconds"] + spec["additionalSeconds"] * NS
    if state["phaseRequiredObservedNanoseconds"] != required_ns:
        raise ValueError("PHASE_OBSERVED_TARGET_CHANGED")
    complete = (clean and state["observedNanoseconds"] >= required_ns
                and state["observedNanoseconds"] >= spec["observedSeconds"] * NS
                and state["burstsCompleted"] >= spec["bursts"]
                and counts["actionsVerified"] >= spec["bursts"] * ACTIONS_PER_BURST
                and counts["actionsSelected"] == counts["actionsDispatched"] == counts["actionsVerified"])
    event_gate = counts["actionsVerified"] >= 5000 and clean
    if phase == "24h":
        complete = complete and event_gate
    # Earlier immutable phase receipts remain evidence even if a later phase fails.
    # Native acceptance additionally requires the adapter's actual ownership result.
    sealed = {row["phase"] for row in state["phaseReceipts"]}
    return {"phase": phase, "currentPhaseComplete": complete,
            "twoHourPhaseComplete": "2h" in sealed or (phase == "2h" and complete),
            "eightHourPhaseComplete": "8h" in sealed or (phase == "8h" and complete),
            "twentyFourHourPhaseComplete": "24h" in sealed or (phase == "24h" and complete),
            "observedSeconds": state["observedNanoseconds"] / NS,
            "phaseObservedSeconds": (state["observedNanoseconds"]-baseline["observedNanoseconds"]) / NS,
            "phaseObservedSecondsRequired": spec["additionalSeconds"],
            "activeActionSeconds": state["activeActionNanoseconds"] / NS,
            "phaseActiveActionSeconds": (state["activeActionNanoseconds"]-baseline["activeActionNanoseconds"]) / NS,
            "verifiedMeaningfulActions": counts["actionsVerified"],
            "phaseCounts": {key: value-baseline["counts"][key] for key, value in counts.items()},
            "burstsCompleted": state["burstsCompleted"],
            "phaseBurstsCompleted": state["burstsCompleted"]-baseline["burstsCompleted"],
            "cleanActionBoundary": clean, "campaign5000EventGateComplete": event_gate,
            "nativeAcceptance": "REQUIRES_NATIVE_PHASE_RECEIPT_AND_CLOSED_OR_EXACTLY_TRANSFERRED_OWNERSHIP"}


def validate_phase_transfer_result(result, reference, identity, successor_id):
    """The old owner must actually finish its live transfer, not merely offer it."""
    if (result.get("status") != PHASE_STATUS[reference["phase"]]
            or result.get("phaseReceipt") != reference
            or result.get("handedOff") is not True or result.get("transferUncertain") is not False
            or result.get("originalAppMembersExactAfter") is not True
            or result.get("observerJoinError") is not None
            or result.get("phaseSuccessorObserverID") != successor_id):
        raise ValueError("PREVIOUS_PHASE_TRANSFER_NOT_CONFIRMED")
    check_identity(identity, result["state"]["identity"])


def validate_handoff(offer, ready, *, current_contract, current_identity, now_ns):
    if offer["contractSHA256"] != current_contract or ready["contractSHA256"] != current_contract:
        raise ValueError("HANDOFF_CONTRACT_MISMATCH")
    check_identity(offer["identity"], current_identity)
    check_identity(current_identity, ready["identity"])
    phase_spec(offer["phase"])
    phase_spec(offer["successorPhase"])
    if offer["successorPhase"] not in {offer["phase"], PHASES[offer["phase"]]["next"]}:
        raise ValueError("HANDOFF_CANNOT_SKIP_PHASE")
    if (ready["phase"] != offer["successorPhase"]
            or ready.get("phaseParentReceipt") != offer.get("phaseParentReceipt")):
        raise ValueError("HANDOFF_PHASE_OR_PARENT_RECEIPT_MISMATCH")
    if offer["successorPhase"] != offer["phase"]:
        reference = phase_reference(**offer["phaseParentReceipt"])
        if reference["phase"] != offer["phase"]:
            raise ValueError("HANDOFF_PREVIOUS_PHASE_RECEIPT_REQUIRED")
    if offer["successorObserverID"] != ready["observerID"]:
        raise ValueError("WRONG_SUCCESSOR_OBSERVER")
    if ready["offerSHA256"] != digest_json(offer):
        raise ValueError("WRONG_HANDOFF_OFFER")
    if now_ns >= offer["handoffDeadlineMonotonicNanoseconds"]:
        raise ValueError("HANDOFF_DEADLINE_EXPIRED")
    if offer["unresolvedAction"] is not None or offer.get("pendingEdits") != {}:
        raise ValueError("UNCERTAIN_WRITE_FORBIDS_HANDOFF")


class Journal:
    """One process holds runtime.lock; its threads serialize the journal here."""
    def __init__(self, root, state, observer_id):
        self.root = Path(root)
        self.observer_id = identifier(observer_id)
        self.state = state
        self.lock = threading.RLock()
        self.path = self.root / "STATE.json"

    def persist(self):
        self.state["lastUpdatedAtUTC"] = now()
        atomic_json(self.path, self.state)

    def append(self, kind, **facts):
        with self.lock, (self.root / "JOURNAL.jsonl").open("a") as stream:
            stream.write(json.dumps({"at": now(), "observerID": self.observer_id,
                                     "kind": kind, **facts}, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def begin_action(self, kind, **facts):
        with self.lock:
            if self.state["unresolvedAction"] is not None:
                raise ValueError("NO_REPLAY_OF_UNRESOLVED_ACTION")
            action = {"id": uuid.uuid4().hex, "kind": kind, "facts": facts,
                      "selectedAtUTC": now(), "observerID": self.observer_id,
                      "stage": "SELECTED"}
            self.state["counts"]["actionsSelected"] += 1
            self.state["unresolvedAction"] = action
            self.append("ACTION_SELECTED", action=action)
            self.persist()  # The native command is issued only after this returns.
            return action["id"]

    def dispatched(self, action_id):
        with self.lock:
            pending = self.state["unresolvedAction"]
            if not pending or pending["id"] != action_id or pending["stage"] != "SELECTED":
                raise ValueError("DISPATCH_ACK_DOES_NOT_MATCH_ONE_SELECTED_ACTION")
            pending["stage"] = "DISPATCHED"
            pending["dispatchAcknowledgedAtUTC"] = now()
            self.state["counts"]["actionsDispatched"] += 1
            self.append("NATIVE_DISPATCH_ACKNOWLEDGED", actionID=action_id)
            self.persist()

    def finish_action(self, action_id, **proof):
        with self.lock:
            pending = self.state["unresolvedAction"]
            if not pending or pending["id"] != action_id or pending["stage"] != "DISPATCHED" or not proof:
                raise ValueError("ACTION_PROOF_DOES_NOT_MATCH_DISPATCH")
            elapsed = proof.get("elapsedNanoseconds")
            if not isinstance(elapsed, int) or isinstance(elapsed, bool) or elapsed < 0:
                raise ValueError("ACTUAL_ACTION_ELAPSED_TIME_REQUIRED")
            self.append("ACTION_VERIFIED", actionID=action_id, proof=proof)
            self.state["activeActionNanoseconds"] += elapsed
            self.state["counts"]["actionsVerified"] += 1
            self.state["unresolvedAction"] = None
            self.persist()

    def observe(self, sample, maximum_gap_ns):
        with self.lock:
            self.append("RESOURCE_SAMPLE", sample=sample)
            accrue_observation(self.state, sample, maximum_gap_ns)
            self.persist()

    def snapshot(self):
        with self.lock:
            return copy.deepcopy(self.state)
