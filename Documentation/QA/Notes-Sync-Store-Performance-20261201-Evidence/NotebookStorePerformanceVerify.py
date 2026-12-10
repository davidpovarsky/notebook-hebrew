"""Read a completed NotesSyncLargeInventoryTests fixture, checking bytes independently of Swift."""
import hashlib
import json
import sys
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    # This synthetic fixture uses plain ASCII fields without slashes or control characters.
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def identity(item):
    return "legacy:" + digest("\0".join(item[key] for key in ("createdAt", "folder", "title")).encode())


def note(item):
    return dict(id=identity(item), title=item["title"], folder=item["folder"], assets=[],
                markdown="Synthetic content for " + item["title"], legacyCreatedAt=item["createdAt"])


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root):
    ledger_data = (root / "State/session-v2.json").read_bytes()
    state_data = (root / "State/state.json").read_bytes()
    ledger = json.loads(ledger_data)
    state = json.loads(state_data)
    records = ledger["receipts"]
    check(ledger["status"] == "completed" and ledger.get("claim") is None and not ledger["deferred"], "active claim or incomplete")
    check(len(records) == ledger["batchNumber"] == 100, "unexpected batch count")
    check(state["version"] == 1 and state.get("entryJournalID") is None, "uncompacted state")
    check(not any((root / "State" / name).exists() for name in ("entry-window.json", "pending.json")), "outstanding journals")
    expected_titles = {f"Stress {i:05}" for i in range(10_000)}
    check({item["title"] for item in ledger["manifest"]} == expected_titles, "unexpected manifest")
    entries = state["entries"]
    ids = {identity(item) for item in ledger["manifest"]}
    check(len(ledger["manifest"]) == len(entries) == len(ledger["committed"]) == 10_000, "unexpected import count")
    check(set(ledger["committed"]) == set(entries) == ids, "identity mismatch")
    check({p.name for p in (root / "Notes/QA").iterdir()} == {t + ".md" for t in expected_titles}, "unexpected file names")
    check(len(list((root / "Notes").rglob("*.md"))) == 10_000, "unexpected physical file count")
    for item in ledger["manifest"]:
        body = note(item)
        entry = entries[body["id"]]
        path = "QA/" + item["title"] + ".md"
        check(entry["path"] == path and entry["sourceTitle"] == item["title"] and entry["sourceFolder"] == "QA", "entry metadata mismatch")
        data = (root / "Notes" / path).read_bytes()
        check(data == body["markdown"].encode() and digest(data) == entry["importedHash"], "physical content mismatch")
        check(digest(canonical(body)) == entry["remoteHash"], "source hash mismatch")
    cursors = set()
    covered = []
    for batch_id, record in records.items():
        ack = record["envelope"]
        check(ack["batchID"] == batch_id == ack["checkpoint"]["receiptID"] == ack["receipt"]["runID"], "receipt identity mismatch")
        check(ack["checkpoint"]["sessionID"] == ledger["sessionID"] and ack["checkpoint"]["manifestRevision"] == ledger["manifestRevision"], "receipt session mismatch")
        check(ack["checkpoint"]["cursor"] == ack["progress"]["committedCount"], "acknowledged cursor mismatch")
        cursors.add(ack["checkpoint"]["cursor"])
        content = [note(item) for item in record["items"]]
        covered.extend(n["id"] for n in content)
        check(len(content) == len(record["selection"]) == ack["receipt"]["created"] == 100, "unexpected batch contents")
        snapshot = dict(version=1, runID=batch_id, sourceID="apple-notes-shortcuts", complete=True, completeInventory=False, notes=content)
        check(digest(canonical(snapshot)) == record["contentHash"] == state["completedRuns"][batch_id], "snapshot digest mismatch")
        check(state["completedReceipts"][batch_id] == ack["receipt"], "stored receipt mismatch")
    check(len(covered) == len(set(covered)) == 10_000 and set(covered) == ids, "missing or duplicate batch identities")
    check(cursors == set(range(100, 10_001, 100)), "checkpoint sequence mismatch")
    files = [p for p in root.rglob("*") if p.is_file()]
    return dict(result="PASSED", fixture=str(root), manifestIdentities=len(ids), physicalMarkdownFiles=10_000,
                importedAndSourceHashesVerified=10_000, distinctAcknowledgedIdentities=len(set(covered)), durableReceipts=len(records),
                verifiedSnapshotHashes=len(records), stateVersion=state["version"], sessionID=ledger["sessionID"],
                sessionLedgerSHA256=digest(ledger_data), stateSHA256=digest(state_data), fixtureFiles=len(files),
                fixtureLogicalBytes=sum(p.stat().st_size for p in files), fixtureAllocatedFileBytes=sum(p.stat().st_blocks*512 for p in files))


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
