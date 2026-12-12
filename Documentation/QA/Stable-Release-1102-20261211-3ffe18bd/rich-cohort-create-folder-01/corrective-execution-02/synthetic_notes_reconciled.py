#!/usr/bin/env python3
"""Explicit corrective derivative of 8d12 after one pinned compiler failure and genuine absence reconciliation.
Original staged inputs and failed canonical journals remain untouched. A separate fresh Root grant is required.
One fixed append-only corrective folder attempt; original write_once and native25s/32s bounds retained.
"""
import argparse, datetime, hashlib, json, os, pathlib, stat, subprocess, sys, time, uuid

# Explicit correction lineage; the original input manifest and files are never overridden.
COHORT_ROOT = pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c")
CORRECTION_ROOT = COHORT_ROOT / "create-folder-corrective-control-02"
ATTEMPT_KEY = "folder-main-corrective-02"
RECONCILIATION_KEY = "folder-main-RECONCILIATION-01.json"
FAILED_INVOCATION = "0631eea0c8354fcba8d19afe9c2482ad"
ORIGINAL_PRODUCER_SHA256 = "8d128b664b5e8b3c7e1f89d1d848c4f5e88cefcb4356e994e016c4288d9faace"
ORIGINAL_NATIVE_SHA256 = "06bb217c042b563156c7eac009e347e24d04977ff15b8e2164ed19c8eed89ab2"
CORRECTED_NATIVE_SHA256 = "a429660eb41a91edb544c78e4fbf5a34c660cca67f596b37d7c5a8e3e2827ca3"
FAILED_FILES = json.loads("{\"INVOKE-0631eea0c8354fcba8d19afe9c2482ad.json\":{\"bytes\":628,\"sha256\":\"9db9f5e1551420592b715a05d86578b5b6f24e2576d68eebb4a3cadbcddb8dcc\"},\"CALL-0631eea0c8354fcba8d19afe9c2482ad-01-INTENT.json\":{\"bytes\":524,\"sha256\":\"9d7fc81bf26a245fbd1f56038cfeb9fc2f3f3612cca07aa6ef85917f11b50809\"},\"CALL-0631eea0c8354fcba8d19afe9c2482ad-01-RESULT.json\":{\"bytes\":404,\"sha256\":\"de815e7e5778227b90606dd11d1fb4667988a4632f5c906daf9570add75ea1c2\"},\"folder-main-ERROR.json\":{\"bytes\":536,\"sha256\":\"b6d7ffedb6e804150094e191ea50228b74bc4cede44f4ddbad0b0ccbfe9a1ac9\"},\"folder-main-INTENT.json\":{\"bytes\":423,\"sha256\":\"911cb6cfe3db7b13b2540906105605bd3dc991dde0c0112f5ab9500b2d29efaf\"}}")
PROOFS = json.loads("{\"failure\":{\"result\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/create-folder-control-01/RESULT.mac-raw.json\",\"sha256\":\"1b3067afc3e8f487f88a5263bc7791f0ad54dfaed420d1a19776c82cbc5a8210\",\"bytes\":6126},\"physical\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/create-folder-control-01/PHYSICAL-CLOSURE.mac-raw.json\",\"sha256\":\"d605e08b6fe626efb5357d955833a95bcba56154fd12128e1f61794d4ede8e09\",\"bytes\":1002},\"aggregate\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/create-folder-control-01/PHYSICAL-CLOSURE.json\",\"sha256\":\"8b8caad9758c0f86ba7582e01c17b934a9e1dee69cef5a0aeafd30a639c477d7\",\"bytes\":1379},\"provider\":{\"sha256\":\"640d66aef8f2f9006e90ee953ff4ac97b8e1d61deef29da78c39ee3d844e26f2\",\"bytes\":5927,\"jobID\":\"job_a27cfac714ed\"}},\"absence\":{\"result\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/folder-reconcile-control-01/RESULT.mac-raw.json\",\"sha256\":\"9cd72970a14c03216961b3f3f2119a302f6ff73df30feea656c82e3d6b79285b\",\"bytes\":7490},\"physical\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/folder-reconcile-control-01/PHYSICAL-CLOSURE.mac-raw.json\",\"sha256\":\"d0a23dab0a47914185da32f4611fcafbc4c985267d0cacd8201e5abaebc9185e\",\"bytes\":918},\"aggregate\":{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/folder-reconcile-control-01/PHYSICAL-CLOSURE.json\",\"sha256\":\"9dffd997639dc0ea7faa57efbf1a3582de0b946a0d073284761b28dd9e206716\",\"bytes\":1382},\"provider\":{\"sha256\":\"25218c30513101337e522e921991bb14fec2f872d4bb9df598df67ec8f4bbeba\",\"bytes\":5720,\"jobID\":\"job_4fdf1f1e0f66\"}}}")


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def record(path, value):
    assert not os.path.lexists(path), "Existing evidence must be retained: " + str(path)
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    parent_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(parent_fd)
    finally:
        os.close(parent_fd)


def correction_raw(path, expected=None):
    path = pathlib.Path(path)
    assert path.is_absolute() and all(not p.is_symlink() for p in (path, *path.parents))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        assert stat.S_ISREG(before.st_mode) and before.st_uid == 501 and before.st_gid == 20
        assert before.st_nlink == 1 and 0 <= before.st_size <= 65536
        with os.fdopen(os.dup(fd), "rb") as f:
            raw = f.read(65537)
        after = os.fstat(fd)
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        assert len(raw) == before.st_size
        if expected is not None:
            assert len(raw) == expected["bytes"] and digest(raw) == expected["sha256"]
        return raw
    finally:
        os.close(fd)

def failed_journal():
    return {name: json.loads(correction_raw(evidence / name, expected))
            for name, expected in FAILED_FILES.items()}

def proof_set(kind, provider_text):
    expected = PROOFS[kind]
    values = {name: json.loads(correction_raw(row["path"], row))
              for name, row in expected.items() if name != "provider"}
    raw = provider_text.encode("utf-8")
    assert len(raw) == expected["provider"]["bytes"] and digest(raw) == expected["provider"]["sha256"]
    envelope = json.loads(raw)
    job = envelope["job"]
    assert envelope["ok"] is True and job["id"] == expected["provider"]["jobID"]
    assert job["status"] == "succeeded" and job["exit_code"] == 0 and job["error"] is None and job["output_truncated"] is False
    terminal = json.loads(job["output"].splitlines()[-1])
    physical, aggregate = values["physical"], values["aggregate"]
    assert physical["outcome"] == "FULL_PHYSICAL_RETURN" and physical["resultSHA256"] == expected["result"]["sha256"]
    assert len(physical["samples"]) == 2 and all(not item["remaining"] for item in physical["samples"])
    assert physical["ledgerReadOnlyLockFree"] is True
    assert aggregate["outcome"] == "FULL_RECORDED_CHILD_RETURN" and aggregate["withinOriginalWholeDeadline"] is True
    assert aggregate["remote"]["externalReadNaturalExit"] == 0 and aggregate["remote"]["receipt"]["sha256"] == expected["physical"]["sha256"]
    assert len(aggregate["directKnownChildObservations"]) == 2 and all(item["available"] and not item["remainingRecordedOwnedRows"] for item in aggregate["directKnownChildObservations"])
    assert terminal["physicalSHA256"] == expected["aggregate"]["sha256"] and terminal["workerResultSHA256"] == expected["result"]["sha256"] and terminal["macPhysicalSHA256"] == expected["physical"]["sha256"]
    assert datetime.datetime.fromisoformat(job["finished_at"]) < datetime.datetime.fromisoformat(physical["absoluteDeadlineUTC"])
    values["terminal"] = terminal
    return values

def original_inputs_unchanged():
    for name, expected in original_input_records.items():
        correction_raw(fixtures / name, expected)
    correction_raw(script, {"bytes": 7725, "sha256": CORRECTED_NATIVE_SHA256})
    failed_journal()

def corrected_folder_result():
    raw = correction_raw(evidence / "folder-main-RESULT.json")
    canonical = json.loads(raw)
    attempt_raw = correction_raw(evidence / (ATTEMPT_KEY + "-RESULT.json"))
    attempt = json.loads(attempt_raw)
    link_raw = correction_raw(evidence / RECONCILIATION_KEY)
    link = json.loads(link_raw)
    lineage = canonical["correction"]
    assert link["schema"] == "NotebookRichFolderReconciliationLink.v1" and link["sourceLineage"] == source_lineage
    assert link["failedFiles"] == FAILED_FILES and link["attemptKey"] == ATTEMPT_KEY and link["failedInvocation"] == FAILED_INVOCATION
    assert link["absenceResultSHA256"] == PROOFS["absence"]["result"]["sha256"]
    assert lineage["schema"] == "NotebookCorrectiveFolderLineage.v1" and lineage["sourceLineage"] == source_lineage
    assert lineage["attemptKey"] == ATTEMPT_KEY and lineage["attemptResultSHA256"] == digest(attempt_raw)
    assert lineage["reconciliationLinkSHA256"] == digest(link_raw) and lineage["failedInvocation"] == FAILED_INVOCATION
    assert canonical["scopeUUID"] == attempt["scopeUUID"] == scope
    assert canonical["manifestSHA256"] == attempt["manifestSHA256"] == manifest_hash
    assert canonical["operation"] == "folder-main" and attempt["operation"] == ATTEMPT_KEY
    assert canonical["status"] == attempt["status"] == "OBSERVED_SUCCESS" and canonical["value"] == attempt["value"]
    value = canonical["value"]
    assert value["accountID"] == args.account_id and value["name"] == manifest["folderName"]
    assert value["folderID"] and value["noteCountAtCreation"] == 0
    return value

def create_reconciled_folder(details, operation):
    assert args.mode == "create-folder" and args.fixture is None and args.asset is None
    assert sorted(p.name for p in evidence.iterdir()) == sorted([*FAILED_FILES, "INVOKE-" + invocation + ".json"])
    assert all(not os.path.lexists(evidence / name) for name in (
        RECONCILIATION_KEY, ATTEMPT_KEY + "-INTENT.json", ATTEMPT_KEY + "-RESULT.json",
        ATTEMPT_KEY + "-ERROR.json", "folder-main-RESULT.json"))
    original_inputs_unchanged()
    assert left() >= 34
    link = {"schema": "NotebookRichFolderReconciliationLink.v1", "atUTC": stamp(),
            "scopeUUID": scope, "failedInvocation": FAILED_INVOCATION, "failedFiles": FAILED_FILES,
            "sourceLineage": source_lineage, "absenceResultSHA256": PROOFS["absence"]["result"]["sha256"],
            "reconciliationProofs": PROOFS["absence"], "attemptKey": ATTEMPT_KEY,
            "invocation": invocation, "executionPlanSHA256": correction_plan_hash,
            "rootAuthority": correction_plan["rootAuthority"], "deadlineUTC": deadline.isoformat()}
    record(evidence / RECONCILIATION_KEY, link)
    link_hash = digest(correction_raw(evidence / RECONCILIATION_KEY))
    linked_details = dict(details, reconciliationLinkSHA256=link_hash,
                          failedInvocation=FAILED_INVOCATION, actualNativeSHA256=CORRECTED_NATIVE_SHA256)
    try:
        value = write_once(ATTEMPT_KEY, linked_details, operation)
    finally:
        original_inputs_unchanged()
    attempt_raw = correction_raw(evidence / (ATTEMPT_KEY + "-RESULT.json"))
    attempt = json.loads(attempt_raw)
    assert attempt["status"] == "OBSERVED_SUCCESS" and attempt["operation"] == ATTEMPT_KEY and attempt["value"] == value
    assert not os.path.lexists(evidence / "folder-main-RESULT.json")
    record(evidence / "folder-main-RESULT.json", {
        "scopeUUID": scope, "manifestSHA256": manifest_hash, "atUTC": stamp(),
        "operation": "folder-main", "status": "OBSERVED_SUCCESS", "value": value,
        "correction": {"schema": "NotebookCorrectiveFolderLineage.v1", "sourceLineage": source_lineage,
                       "attemptKey": ATTEMPT_KEY, "attemptResultSHA256": digest(attempt_raw),
                       "reconciliationLinkSHA256": link_hash, "failedInvocation": FAILED_INVOCATION,
                       "executionPlanSHA256": correction_plan_hash}})
    assert corrected_folder_result() == value
    return value


parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["create-folder", "inspect-folder", "create-note", "attach-one", "readback-one", "snapshot-one"])
parser.add_argument("--fixtures", type=pathlib.Path, required=True)
parser.add_argument("--evidence", type=pathlib.Path, required=True)
parser.add_argument("--account-id", required=True)
parser.add_argument("--fixture", choices=["F-RICH", "F-PNG", "F-PDF3", "F-ATTACH24"])
parser.add_argument("--asset")
parser.add_argument("--deadline-utc", required=True)
parser.add_argument("--correction-plan", type=pathlib.Path, required=True)
parser.add_argument("--correction-plan-sha256", required=True)
args = parser.parse_args()
started = datetime.datetime.now(datetime.timezone.utc)
deadline = datetime.datetime.fromisoformat(args.deadline_utc.replace("Z", "+00:00"))
assert deadline.tzinfo is not None
whole = (deadline - started).total_seconds()
assert 0 < whole <= 120, "Fresh finite <=120-second operation required"
stop = time.monotonic() + whole
def left():
    return stop - time.monotonic()

fixtures = args.fixtures.resolve(strict=True)
evidence = args.evidence
assert evidence.is_absolute() and not evidence.is_symlink()
assert all(not p.is_symlink() for p in [evidence, *evidence.parents])
manifest_raw = (fixtures / "FIXTURE-MANIFEST.json").read_bytes()
manifest = json.loads(manifest_raw)
manifest_hash = digest(manifest_raw)
assert manifest_hash == "4e261c35e4792f8707da58f643000d250dccac7ea185b0289143d7d5989ba65b"
scope = manifest["scopeUUID"]
assert scope == "283615b0-6031-4a7d-b555-bb2f9fc22b2c"
assert manifest["folderName"] == "NSQ-20261210-" + scope
assert scope in evidence.name
assert manifest["actualAccountID"] is None and manifest["actualFolderID"] is None and manifest["actualSourceIDs"] == []
assert args.account_id and not any(c in args.account_id for c in "\t\r\n")
assert [n["fixtureID"] for n in manifest["notes"]] == ["F-RICH", "F-PNG", "F-PDF3", "F-ATTACH24"]
assert len({n["title"] for n in manifest["notes"]}) == 4
notes = {n["fixtureID"]: n for n in manifest["notes"]}
assets = {a["assetID"]: a for a in manifest["assets"]}
assert len(assets) == 26 and len(notes["F-ATTACH24"]["assetIDs"]) == 24
assert len({a["sha256"] for a in manifest["assets"]}) == 26
for item in [notes["F-RICH"], *manifest["assets"]]:
    relative = pathlib.PurePosixPath(item["inputPath"])
    assert not relative.is_absolute() and ".." not in relative.parts
    path = fixtures / relative
    assert path.is_file() and not path.is_symlink() and all(not p.is_symlink() for p in path.parents if p != fixtures.parent)
    raw = path.read_bytes()
    assert len(raw) == item["bytes"] and digest(raw) == item["sha256"]
script = fixtures / "native-notes.applescript"
assert script.is_file() and not script.is_symlink()
assert digest(script.read_bytes()) == manifest["nativeScriptSHA256"]

# The original manifest remains 4e26 and still authenticates the untouched 06bb input.
assert fixtures == COHORT_ROOT / "inputs" and evidence == COHORT_ROOT / ("rich-native-" + scope)
assert pathlib.Path(__file__).resolve() == CORRECTION_ROOT / "synthetic_notes_reconciled.py"
assert args.fixture is None or args.asset is None, "Only one original operation identifier may name a plan"
assert args.asset is None or args.asset in assets, "Unknown asset cannot name an operation plan"
operation_plan_key = args.mode + ("-" + args.fixture if args.fixture is not None else "-" + args.asset if args.asset is not None else "")
plan_name = "CORRECTION-PLAN.actual.json" if args.mode == "create-folder" else "CORRECTION-PLAN." + operation_plan_key + ".actual.json"
assert args.correction_plan == CORRECTION_ROOT / plan_name
correction_plan_raw = correction_raw(args.correction_plan)
assert digest(correction_plan_raw) == args.correction_plan_sha256
correction_plan_hash = digest(correction_plan_raw)
correction_plan = json.loads(correction_plan_raw)
assert correction_plan["schema"] == "NotebookRichProducerCorrectionPlan.v1"
assert correction_plan["runtimeAdmission"] is True, "Prepared source is not a write grant"
assert correction_plan["owner"] == "/root/apple_notes_sync"
assert isinstance(correction_plan["rootAuthority"], str) and correction_plan["rootAuthority"].strip()
assert correction_plan["operation"] == {"mode": args.mode, "fixture": args.fixture, "asset": args.asset, "deadlineUTC": deadline.isoformat()}
assert correction_plan["canonicalJournal"] == str(evidence) and correction_plan["explicitAccountID"] == args.account_id
assert correction_plan["attemptKey"] == ATTEMPT_KEY and correction_plan["reconciliationKey"] == RECONCILIATION_KEY
assert correction_plan["knownFailureInvocation"] == FAILED_INVOCATION
assert correction_plan["proofs"] == PROOFS and correction_plan["failedFiles"] == FAILED_FILES
assert correction_plan["reconciliationSourceCommit"] == "974c4367452294561959f8a7e1756a0097df6940"
assert correction_plan["reconciliationActualCommit"] == "0b443f71a1e041a2e30c067a6a31aa6b2ae4cd0b"
assert correction_plan["producerSHA256"] == digest(pathlib.Path(__file__).read_bytes())
assert evidence.is_dir()
old_script_raw = correction_raw(script, {"bytes": 7707, "sha256": ORIGINAL_NATIVE_SHA256})
assert manifest["nativeScriptSHA256"] == ORIGINAL_NATIVE_SHA256
assert old_script_raw.count(b"repeat with offset from 1 to expectedCount") == 1
assert old_script_raw.count(b"item (8 + offset) of argv") == 1
script = COHORT_ROOT / "folder-reconcile-control-01" / "native-notes.corrected.applescript"
corrected_raw = correction_raw(script, {"bytes": 7725, "sha256": CORRECTED_NATIVE_SHA256})
assert corrected_raw == old_script_raw.replace(b"repeat with offset from 1 to expectedCount", b"repeat with attachmentIndex from 1 to expectedCount").replace(b"item (8 + offset) of argv", b"item (8 + attachmentIndex) of argv")
original_input_records = {item["inputPath"]: {"bytes": item["bytes"], "sha256": item["sha256"]}
                          for item in [notes["F-RICH"], *manifest["assets"]]}
original_input_records.update({
    "FIXTURE-MANIFEST.json": {"bytes": 12316, "sha256": manifest_hash},
    "native-notes.applescript": {"bytes": 7707, "sha256": ORIGINAL_NATIVE_SHA256},
    "synthetic_notes.py": {"bytes": 15275, "sha256": ORIGINAL_PRODUCER_SHA256}})
assert len(original_input_records) == 30 and sum(item["bytes"] for item in original_input_records.values()) == 42161
original_inputs_unchanged()
old = failed_journal()
assert old["folder-main-INTENT.json"]["status"] == "DISPATCHING"
assert old["folder-main-ERROR.json"]["status"] == "UNCERTAIN_DO_NOT_RETRY_WRITE" and old["folder-main-ERROR.json"]["nativeWriteDispatchAttempts"] == 1
failed_call = old["CALL-" + FAILED_INVOCATION + "-01-RESULT.json"]
assert failed_call["exit"] == 1 and failed_call["stdout"] == ""
assert ":5343:5349: script error: Expected variable name or property but found command name. (-2741)\n" in failed_call["stderr"]
failure = proof_set("failure", correction_plan["failureProviderRaw"])
fr = failure["result"]
assert fr["outcome"] == "UNCERTAIN_DO_NOT_RETRY_WRITE" and fr["invocation"] == FAILED_INVOCATION
assert fr["folderCreationObserved"] is False and fr["originalFolderResult"] is None
assert fr["entryDirectChildExitCode"] == 1 and fr["entryWasStopped"] is False and fr["nativeWriteDispatchAttempts"] == 1
assert fr["sourceInputsUnchanged"] is True and fr["protectedSnapshotUnchanged"] is True and fr["errors"] == []
assert failure["terminal"]["status"] == "COMPLETED_WITHOUT_ACCEPTED_FOLDER"
absence = proof_set("absence", correction_plan["absenceProviderRaw"])
ar = absence["result"]
assert ar["schema"] == "NotebookExactFolderReconciliationResult.v1"
assert ar["outcome"] == "OBSERVED_EXACT_FOLDER_ABSENT" and ar["inspectionQualified"] is True
assert ar["folderMultiplicity"] == "zero" and ar["folderID"] is None and ar["noteCount"] == 0
assert ar["explicitAccountID"] == args.account_id and ar["folderName"] == manifest["folderName"] and ar["canonicalJournal"] == str(evidence)
assert ar["priorWriteResultSHA256"] == PROOFS["failure"]["result"]["sha256"] and ar["priorIntentDisposition"] == "RETAINED_NO_RETRY_AUTHORITY"
assert ar["permissionGrantedAtCheck"] is True and ar["nativeReadCommandAttempts"] == 1 and ar["notesWrites"] == 0 and ar["producerInvoked"] is False
assert ar["originalInputsUnchanged"] is True and ar["priorJournalUnchanged"] is True and ar["protectedSnapshotUnchanged"] is True
assert ar["correctedScriptSHA256"] == CORRECTED_NATIVE_SHA256 and ar["entryDirectChildExitCode"] == 0 and ar["entryWasStopped"] is False and ar["errors"] == []
assert absence["physical"]["inspectionQualifiedFromBoundEvidence"] is True and absence["physical"]["priorCanonicalJournalPreserved"] is True
assert absence["physical"]["sourceAndOriginalInputsUnchanged"] is True and absence["physical"]["protectedRetentionVerified"] is True
assert absence["terminal"]["status"] == "COMPLETED_FOLDER_RECONCILIATION" and absence["terminal"]["inspectionOutcome"] == "OBSERVED_EXACT_FOLDER_ABSENT"
source_lineage = {"originalProducerSHA256": ORIGINAL_PRODUCER_SHA256,
                  "correctiveProducerSHA256": digest(pathlib.Path(__file__).read_bytes()),
                  "originalManifestSHA256": manifest_hash, "originalNativeSHA256": ORIGINAL_NATIVE_SHA256,
                  "actualNativeSHA256": CORRECTED_NATIVE_SHA256,
                  "failureResultSHA256": PROOFS["failure"]["result"]["sha256"],
                  "absenceResultSHA256": PROOFS["absence"]["result"]["sha256"]}
if args.mode == "create-folder":
    assert args.fixture is None and args.asset is None
    assert sorted(p.name for p in evidence.iterdir()) == sorted(FAILED_FILES), "Only exact original failed journal; no corrective attempt or unknown file"
    assert not os.path.lexists(evidence / "folder-main-RESULT.json")
else:
    corrected_folder_result()
assert left() > 0

evidence.mkdir(parents=True, exist_ok=True)
invocation = uuid.uuid4().hex
calls = 0
write_dispatch_attempts = 0
record(evidence / ("INVOKE-" + invocation + ".json"), {
    "scopeUUID": scope, "atUTC": stamp(), "deadlineUTC": deadline.isoformat(),
    "mode": args.mode, "fixture": args.fixture, "asset": args.asset,
    "accountID": args.account_id, "manifestSHA256": manifest_hash,
    "nativeScriptSHA256": CORRECTED_NATIVE_SHA256,
    "originalNativeScriptSHA256": manifest["nativeScriptSHA256"], "sourceCorrection": source_lineage,
    "producerSHA256": digest(pathlib.Path(__file__).read_bytes()),
    "pid": os.getpid(), "pgid": os.getpgrp(), "maximumNotesWrites": 1})

def call(mode, account="", folder="", folder_id="", title="", note_id="", *extra):
    global calls, write_dispatch_attempts
    assert calls < 3 and left() > 0.1, "Original call/deadline bound"
    cmd = ["/usr/bin/osascript", str(script), mode, account, folder, folder_id]
    if title or note_id or extra:
        cmd += [title, note_id, *map(str, extra)]
    is_write = mode in ["create-folder", "create-note", "create-note-inline", "attach-sequential"]
    if is_write:
        assert write_dispatch_attempts == 0 and left() >= 32, "One full native write budget"
    calls += 1
    record(evidence / ("CALL-" + invocation + "-%02d-INTENT.json" % calls),
           {"atUTC": stamp(), "scopeUUID": scope, "mode": mode, "argv": cmd,
            "write": is_write, "remainingSeconds": left()})
    assert left() > 0.1
    if is_write:
        assert left() >= 32
        write_dispatch_attempts += 1
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=min(32, left()))
    record(evidence / ("CALL-" + invocation + "-%02d-RESULT.json" % calls),
           {"atUTC": stamp(), "scopeUUID": scope, "mode": mode, "exit": result.returncode,
            "stdout": result.stdout, "stderr": result.stderr})
    if result.returncode:
        raise RuntimeError(json.dumps({"mode": mode, "exit": result.returncode, "stderr": result.stderr}, ensure_ascii=False))
    return result.stdout.rstrip("\n")

def write_once(key, details, operation, reserve=34):
    intent = evidence / (key + "-INTENT.json")
    outcome = evidence / (key + "-RESULT.json")
    assert not os.path.lexists(intent) and not os.path.lexists(outcome), "Prior intent exists; inspect, never blindly replay"
    assert left() >= reserve, "Insufficient original native/readback window"
    record(intent, {"scopeUUID": scope, "manifestSHA256": manifest_hash,
                    "atUTC": stamp(), "operation": key, "status": "DISPATCHING", "details": details})
    try:
        value = operation()
        record(outcome, {"scopeUUID": scope, "manifestSHA256": manifest_hash,
                         "atUTC": stamp(), "operation": key, "status": "OBSERVED_SUCCESS", "value": value})
        return value
    except BaseException as error:
        record(evidence / (key + "-ERROR.json"), {
            "scopeUUID": scope, "atUTC": stamp(), "operation": key,
            "status": "UNCERTAIN_DO_NOT_RETRY_WRITE" if write_dispatch_attempts else "REFUSED_BEFORE_NATIVE_WRITE",
            "nativeWriteDispatchAttempts": write_dispatch_attempts, "error": repr(error)})
        raise

def saved(key):
    value = json.loads((evidence / (key + "-RESULT.json")).read_bytes())
    assert value["scopeUUID"] == scope and value["manifestSHA256"] == manifest_hash
    assert value["operation"] == key and value["status"] == "OBSERVED_SUCCESS"
    return value["value"]

def folder():
    value = saved("folder-main")
    assert value["accountID"] == args.account_id and value["name"] == manifest["folderName"]
    assert value["folderID"] and value["noteCountAtCreation"] == 0
    return value

def note(fixture):
    value = saved("note-" + fixture)
    f = folder()
    assert value["fixtureID"] == fixture and value["title"] == notes[fixture]["title"]
    assert value["accountID"] == f["accountID"] and value["folderID"] == f["folderID"]
    assert value["noteID"] and value["attachmentCountAtCreation"] == 0
    return value

def scope_call(mode, fixture, *extra):
    f, n = folder(), note(fixture)
    return call(mode, f["accountID"], f["name"], f["folderID"], n["title"], n["noteID"], *extra)

def attachment(asset_id):
    asset = assets[asset_id]
    value = saved("attach-" + asset_id)
    assert value["assetID"] == asset_id and value["sourceSHA256"] == asset["sha256"]
    assert value["sourceBytes"] == asset["bytes"] and value["noteID"] == note(asset["fixtureID"])["noteID"]
    assert value["attachmentID"] and value["nativeName"]
    return value

def prior_attachments(asset_id):
    asset = assets[asset_id]
    order = notes[asset["fixtureID"]]["assetIDs"]
    index = order.index(asset_id)
    result = []
    for prior in order[:index]:
        value = attachment(prior)
        verified = saved("readback-" + prior)
        assert verified["nativeAttachmentID"] == value["attachmentID"] and verified["nativeNoteID"] == value["noteID"]
        assert verified["byteIdentical"] is True
        assert verified["sourceSHA256"] == assets[prior]["sha256"] == verified["readbackSHA256"]
        path = evidence / verified["relativePath"]
        raw = path.read_bytes()
        assert path.parent == evidence and not path.is_symlink()
        assert len(raw) == assets[prior]["bytes"] and digest(raw) == assets[prior]["sha256"]
        result.append(value["attachmentID"])
    assert len(result) == len(set(result)) == index
    for later in order[index:]:
        assert not any(os.path.lexists(evidence / (stem + later + suffix))
                       for stem in ["attach-", "readback-"] for suffix in ["-INTENT.json", "-RESULT.json", "-ERROR.json"]), "Non-sequential or uncertain prior operation"
    return result

def readback(asset_id):
    asset = assets[asset_id]
    value = attachment(asset_id)
    key = "readback-" + asset_id
    destination = evidence / ("native-readback-" + asset_id + pathlib.Path(asset["inputPath"]).suffix)
    assert not os.path.lexists(destination), "Never overwrite partial/native readback"
    assert not any(os.path.lexists(evidence / (key + suffix)) for suffix in ["-INTENT.json", "-RESULT.json", "-ERROR.json"])
    assert left() >= 33
    record(evidence / (key + "-INTENT.json"), {
        "scopeUUID": scope, "atUTC": stamp(), "operation": key, "readOnlyNotes": True,
        "nativeAttachmentID": value["attachmentID"], "nativeNoteID": value["noteID"], "output": str(destination)})
    try:
        observed = scope_call("save-attachment", asset["fixtureID"], value["attachmentID"], destination).split("\t")
        assert observed == [value["attachmentID"], value["nativeName"]]
        actual = destination.read_bytes()
        assert not destination.is_symlink()
        receipt = {"assetID": asset_id, "nativeAttachmentID": value["attachmentID"], "nativeNoteID": value["noteID"],
                   "sourceSHA256": asset["sha256"], "readbackSHA256": digest(actual),
                   "sourceBytes": asset["bytes"], "readbackBytes": len(actual),
                   "relativePath": destination.name, "byteIdentical": len(actual) == asset["bytes"] and digest(actual) == asset["sha256"]}
        assert receipt["byteIdentical"], "Native attachment differs; retain raw bytes and do not reattach"
        record(evidence / (key + "-RESULT.json"), {"scopeUUID": scope, "manifestSHA256": manifest_hash,
               "atUTC": stamp(), "operation": key, "status": "OBSERVED_SUCCESS", "value": receipt})
        return receipt
    except BaseException as error:
        record(evidence / (key + "-ERROR.json"), {"scopeUUID": scope, "atUTC": stamp(), "operation": key,
               "status": "READBACK_NOT_ACCEPTED_DO_NOT_REATTACH", "error": repr(error)})
        raise

if args.mode in ["create-folder", "inspect-folder"]:
    assert args.fixture is None and args.asset is None
    name = manifest["folderName"]
    if args.mode == "create-folder":
        def create():
            value = call("create-folder", args.account_id, name).split("\t")
            assert len(value) == 3 and value[0] and value[1] == args.account_id and value[2] == "0"
            return {"name": name, "folderID": value[0], "accountID": value[1], "noteCountAtCreation": 0}
        result = create_reconciled_folder({"accountID": args.account_id, "folderName": name}, create)
    else:
        result = {"native": call("inspect-folder", args.account_id, name).split("\t"), "readOnly": True}
elif args.mode == "create-note":
    assert args.fixture is not None and args.asset is None
    fixture = notes[args.fixture]
    f = folder()
    def create():
        mode = "create-note" if "inputPath" in fixture else "create-note-inline"
        body = str(fixtures / fixture["inputPath"]) if "inputPath" in fixture else fixture["inlineBody"]
        value = call(mode, f["accountID"], f["name"], f["folderID"], fixture["title"], body).split("\t")
        assert len(value) == 3 and value[0] and value[1] == fixture["title"] and value[2] == "0"
        return {"fixtureID": args.fixture, "noteID": value[0], "title": value[1], "attachmentCountAtCreation": 0,
                "folderID": f["folderID"], "accountID": f["accountID"]}
    result = write_once("note-" + args.fixture, {"fixtureID": args.fixture, "input": fixture, "folder": f}, create)
elif args.mode in ["attach-one", "readback-one"]:
    assert args.fixture is None and args.asset in assets
    asset = assets[args.asset]
    n = note(asset["fixtureID"])
    if args.mode == "attach-one":
        prior = prior_attachments(args.asset)
        def attach():
            value = scope_call("attach-sequential", asset["fixtureID"],
                               fixtures / asset["inputPath"], len(prior), *prior).split("\t")
            assert len(value) == 3 and value[0] and value[0] not in prior and value[1]
            assert int(value[2]) == len(prior) + 1
            return {"assetID": args.asset, "attachmentID": value[0], "nativeName": value[1], "noteID": n["noteID"],
                    "sourceSHA256": asset["sha256"], "sourceBytes": asset["bytes"],
                    "priorAttachmentIDs": prior, "postAttachmentCount": int(value[2])}
        write_once("attach-" + args.asset, {"note": n, "asset": asset, "expectedPriorIDs": prior}, attach, reserve=67)
    result = readback(args.asset)
else:
    assert args.mode == "snapshot-one" and args.fixture is not None and args.asset is None
    assert left() >= 98
    n = note(args.fixture)
    inventory = scope_call("inspect-attachments", args.fixture).splitlines()
    assert inventory and inventory[0].split("\t")[:2] == [n["noteID"], n["title"]]
    items = [line.split("\t") for line in inventory[1:]]
    assert all(len(x) == 2 for x in items)
    assert len(items) == int(inventory[0].split("\t")[2]) == len({x[0] for x in items})
    body = scope_call("body", args.fixture)
    plain = scope_call("plaintext", args.fixture)
    result = {"fixtureID": args.fixture, "nativeNoteID": n["noteID"], "title": n["title"],
              "attachments": items, "bodyHTML": body, "plaintext": plain,
              "bodySHA256": digest(body.encode("utf-8")), "plaintextSHA256": digest(plain.encode("utf-8")),
              "readOnly": True, "richFidelityAccepted": False}
original_inputs_unchanged()
record(evidence / ("INVOCATION-" + invocation + "-RESULT.json"),
       {"scopeUUID": scope, "atUTC": stamp(), "mode": args.mode, "nativeCalls": calls,
        "nativeWriteDispatchAttempts": write_dispatch_attempts, "result": result})
print(json.dumps({"scopeUUID": scope, "mode": args.mode, "invocation": invocation,
                  "nativeCalls": calls, "nativeWriteDispatchAttempts": write_dispatch_attempts, "result": result}, ensure_ascii=False))
