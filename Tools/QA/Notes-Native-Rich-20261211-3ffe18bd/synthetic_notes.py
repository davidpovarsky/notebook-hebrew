#!/usr/bin/env python3
"""Scoped derivative of 1871's native synthetic Notes producer.
One explicitly selected Notes write per invocation; original 25s/32s calls.
Interrupted or mismatched writes are journaled and never automatically replayed.
"""
import argparse, datetime, hashlib, json, os, pathlib, subprocess, sys, time, uuid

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

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["create-folder", "inspect-folder", "create-note", "attach-one", "readback-one", "snapshot-one"])
parser.add_argument("--fixtures", type=pathlib.Path, required=True)
parser.add_argument("--evidence", type=pathlib.Path, required=True)
parser.add_argument("--account-id", required=True)
parser.add_argument("--fixture", choices=["F-RICH", "F-PNG", "F-PDF3", "F-ATTACH24"])
parser.add_argument("--asset")
parser.add_argument("--deadline-utc", required=True)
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
evidence.mkdir(parents=True, exist_ok=True)
invocation = uuid.uuid4().hex
calls = 0
write_dispatch_attempts = 0
record(evidence / ("INVOKE-" + invocation + ".json"), {
    "scopeUUID": scope, "atUTC": stamp(), "deadlineUTC": deadline.isoformat(),
    "mode": args.mode, "fixture": args.fixture, "asset": args.asset,
    "accountID": args.account_id, "manifestSHA256": manifest_hash,
    "nativeScriptSHA256": manifest["nativeScriptSHA256"],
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
        result = write_once("folder-main", {"accountID": args.account_id, "folderName": name}, create)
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
record(evidence / ("INVOCATION-" + invocation + "-RESULT.json"),
       {"scopeUUID": scope, "atUTC": stamp(), "mode": args.mode, "nativeCalls": calls,
        "nativeWriteDispatchAttempts": write_dispatch_attempts, "result": result})
print(json.dumps({"scopeUUID": scope, "mode": args.mode, "invocation": invocation,
                  "nativeCalls": calls, "nativeWriteDispatchAttempts": write_dispatch_attempts, "result": result}, ensure_ascii=False))
