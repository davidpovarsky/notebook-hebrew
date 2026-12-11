#!/usr/bin/env python3
"""Durable accounting for the finite observers of ONE real two-hour app run.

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
    return {
        "schema": "NotebookMacSoakState.v1", "contractSHA256": contract_sha,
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
    }


def continue_state(parent, contract_sha, identity, *, parent_receipt_sha, observer_id):
    """Only a sealed clean action boundary may be attached. Never replay a write."""
    if parent["contractSHA256"] != contract_sha:
        raise ValueError("CAMPAIGN_CONTRACT_CHANGED")
    check_identity(parent["identity"], identity)
    if parent["unresolvedAction"] is not None or parent["pendingEdits"]:
        raise ValueError("UNCERTAIN_ACTION_REQUIRES_EXPLICIT_RECONCILIATION")
    if any(parent["counts"][k] for k in ["failedDispatches", "verificationFailures", "actionsFailed"]):
        raise ValueError("FAILED_OBSERVER_CANNOT_CONTINUE_AS_ACCEPTED")
    value = copy.deepcopy(parent)
    if any(row["observerID"] == observer_id for row in value["observerChain"]):
        raise ValueError("OBSERVER_ALREADY_CONSUMED")
    if value["lastValidSample"] is not None:
        value["gapStartNanoseconds"] = value["lastValidSample"]["monotonicNanoseconds"]
        value["gapReason"] = "EXPLICIT_FINITE_OBSERVER_HANDOFF"
    value["observerChain"].append({"observerID": identifier(observer_id),
                                   "parentReceiptSHA256": parent_receipt_sha,
                                   "acceptedAtUTC": now()})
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
    counts = state["counts"]
    failures = counts["failedDispatches"] + counts["verificationFailures"] + counts["actionsFailed"]
    clean = state["unresolvedAction"] is None and not state["pendingEdits"] and failures == 0
    complete = (clean and state["observedNanoseconds"] >= TARGET_SECONDS * NS
                and state["burstsCompleted"] >= TARGET_BURSTS
                and counts["actionsVerified"] >= TARGET_BURSTS * ACTIONS_PER_BURST
                and counts["actionsSelected"] == counts["actionsDispatched"] == counts["actionsVerified"])
    return {"twoHourPhaseComplete": complete, "observedSeconds": state["observedNanoseconds"] / NS,
            "verifiedMeaningfulActions": counts["actionsVerified"],
            "burstsCompleted": state["burstsCompleted"], "cleanActionBoundary": clean,
            "campaign5000EventGateComplete": counts["actionsVerified"] >= 5000 and clean,
            "eightHourPhaseComplete": False, "twentyFourHourPhaseComplete": False,
            "nativeAcceptance": "REQUIRES_NATIVE_RECEIPT_AND_PHYSICAL_CLOSURE"}


def validate_handoff(offer, ready, *, current_contract, current_identity, now_ns):
    if offer["contractSHA256"] != current_contract or ready["contractSHA256"] != current_contract:
        raise ValueError("HANDOFF_CONTRACT_MISMATCH")
    check_identity(offer["identity"], current_identity)
    check_identity(current_identity, ready["identity"])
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
            self.append("ACTION_VERIFIED", actionID=action_id, proof=proof)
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
