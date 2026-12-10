#!/usr/bin/env python3
"""Native synthetic Notes fixture. Every Notes query is folder/ID scoped.
Use only in the assigned Aqua session. Native write intents persist before I/O.
An interrupted write must be inspected; rerunning never repeats that write.
"""
import argparse, datetime, hashlib, json, pathlib, subprocess, sys

def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def record(path, value):
    assert not path.exists(), "Existing evidence must be retained: " + str(path)
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
        out.flush()

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["create-folders", "inspect-folders", "create-notes", "attach-assets", "snapshot"])
parser.add_argument("--fixtures", type=pathlib.Path, required=True)
parser.add_argument("--evidence", type=pathlib.Path, required=True)
args = parser.parse_args()
fixtures = args.fixtures.resolve()
evidence = args.evidence.resolve()
evidence.mkdir(parents=True, exist_ok=True)
manifest = json.loads((fixtures / "FIXTURE-MANIFEST.json").read_text())
scope = manifest["scopeUUID"]
assert scope == "edd324e7-2d29-453a-8f02-740d0aff92e7"
assert manifest["folderName"] == "Notebook Synthetic QA " + scope
assert len(manifest["titles"]) == 3 and len(set(manifest["titles"])) == 3
assert all(title.startswith("NBQ edd324e7 ") for title in manifest["titles"])
for item in manifest["assets"] + manifest["html"]:
    data = (fixtures / item["name"]).read_bytes()
    assert len(data) == item["bytes"] and digest(data) == item["sha256"]
script = fixtures / "native-notes.applescript"
assert script.is_file()

def call(mode, account="", folder="", folder_id="", title="", note_id="", *extra):
    cmd = ["/usr/bin/osascript", str(script), mode, account, folder, folder_id]
    if title or note_id or extra:
        cmd += [title, note_id, *map(str, extra)]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=32)
    if result.returncode:
        raise RuntimeError(json.dumps({"mode": mode, "exit": result.returncode, "stderr": result.stderr}, ensure_ascii=False))
    return result.stdout.rstrip("\n")

def write_once(key, operation):
    intent = evidence / (key + "-INTENT.json")
    outcome = evidence / (key + "-RESULT.json")
    assert not intent.exists() and not outcome.exists(), "Prior write intent exists; inspect, never blindly replay"
    record(intent, {"scopeUUID": scope, "atUTC": stamp(), "operation": key, "status": "DISPATCHING"})
    try:
        value = operation()
        record(outcome, {"scopeUUID": scope, "atUTC": stamp(), "operation": key, "status": "OBSERVED_SUCCESS", "value": value})
        return value
    except BaseException as error:
        record(evidence / (key + "-ERROR.json"), {"scopeUUID": scope, "atUTC": stamp(), "operation": key, "status": "UNCERTAIN_DO_NOT_RETRY_WRITE", "error": str(error)})
        raise

def saved(key):
    value = json.loads((evidence / (key + "-RESULT.json")).read_text())
    assert value["scopeUUID"] == scope and value["status"] == "OBSERVED_SUCCESS"
    return value["value"]

def folder(which="main"):
    return saved("folder-" + which)

def note(number):
    return saved("note-%02d" % number)

def scope_call(mode, number, *extra):
    f, n = folder(), note(number)
    assert n["title"] == manifest["titles"][number - 1]
    return call(mode, f["accountID"], f["name"], f["folderID"], n["title"], n["noteID"], *extra)

if args.mode == "create-folders":
    for which, name in [("main", manifest["folderName"]), ("probe", "Notebook Synthetic Probe " + scope)]:
        account = "" if which == "main" else folder()["accountID"]
        def create(name=name, account=account):
            value = call("create-folder", account, name).split("\t")
            assert len(value) == 3 and value[2] == "0"
            return {"name": name, "folderID": value[0], "accountID": value[1], "noteCount": 0}
        write_once("folder-" + which, create)
    print(json.dumps({"mode": args.mode, "main": folder(), "probe": folder("probe")}, ensure_ascii=False))

elif args.mode == "inspect-folders":
    values = []
    for which, name in [("main", manifest["folderName"]), ("probe", "Notebook Synthetic Probe " + scope)]:
        result = call("inspect-folder", "", name).split("\t")
        values.append({"which": which, "folderName": name, "native": result})
    out = evidence / ("INSPECT-" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S") + ".json")
    record(out, {"atUTC": stamp(), "scopeUUID": scope, "observations": values, "readOnly": True})
    print(json.dumps({"mode": args.mode, "observations": values}, ensure_ascii=False))

elif args.mode == "create-notes":
    f = folder()
    for number, title in enumerate(manifest["titles"], 1):
        if (evidence / ("note-%02d-RESULT.json" % number)).exists():
            prior = note(number)
            assert prior["title"] == title and prior["folderID"] == f["folderID"] and prior["accountID"] == f["accountID"]
            continue
        def create(number=number, title=title):
            value = call("create-note", f["accountID"], f["name"], f["folderID"], title, str(fixtures / ("note-%02d.html" % number))).split("\t")
            assert len(value) == 3 and value[1] == title and 0 <= int(value[2]) <= 3
            return {"noteID": value[0], "title": value[1], "attachmentCount": int(value[2]), "folderID": f["folderID"], "accountID": f["accountID"]}
        write_once("note-%02d" % number, create)
    print(json.dumps({"mode": args.mode, "notes": [note(n) for n in range(1, 4)]}, ensure_ascii=False))

elif args.mode == "attach-assets":
    results = []
    for number, filename in [(2, "fixture.png"), (3, "fixture.pdf")]:
        def attach(number=number, filename=filename):
            value = scope_call("attach", number, fixtures / filename).split("\t")
            assert len(value) == 2
            return {"attachmentID": value[0], "name": value[1], "noteID": note(number)["noteID"]}
        attached = write_once("attach-%02d" % number, attach)
        destination = evidence / ("native-readback-" + filename)
        assert not destination.exists()
        scope_call("save-attachment", number, attached["attachmentID"], destination)
        original = (fixtures / filename).read_bytes()
        actual = destination.read_bytes()
        receipt = {"file": filename, "nativeAttachmentID": attached["attachmentID"], "nativeNoteID": note(number)["noteID"], "originalSHA256": digest(original), "readbackSHA256": digest(actual), "originalBytes": len(original), "readbackBytes": len(actual), "byteIdentical": actual == original}
        record(evidence / ("native-readback-" + filename + ".json"), receipt)
        results.append(receipt)
    print(json.dumps({"mode": args.mode, "attachments": results}, ensure_ascii=False))
    assert all(r["byteIdentical"] for r in results), "Native attachment differs; retained raw bytes"

elif args.mode == "snapshot":
    result = {"atUTC": stamp(), "scopeUUID": scope, "sourceSHA": manifest["sourceSHA"], "notes": []}
    token = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")
    for number in range(1, 4):
        body = scope_call("body", number)
        plain = scope_call("plaintext", number)
        suffix = ["EN_CREATE", "HE_CREATE", "PDF_CREATE"][number - 1]
        marker = manifest["marker"] + "_" + suffix
        for kind, value in [("body.html", body), ("plain.txt", plain)]:
            path = evidence / ("note-%02d-%s-%s" % (number, token, kind))
            assert not path.exists()
            path.write_text(value, encoding="utf-8")
        result["notes"].append({"noteID": note(number)["noteID"], "title": note(number)["title"], "bodySHA256": digest(body.encode()), "plaintextSHA256": digest(plain.encode()), "creationMarkerCount": plain.count(marker), "hasHTMLTable": "<table" in body.lower(), "hasHebrew": "שלום מחברת" in plain, "containsOriginalTitle": note(number)["title"] in plain})
    record(evidence / ("SNAPSHOT-" + token + ".json"), result)
    print(json.dumps(result, ensure_ascii=False))
    assert all(n["creationMarkerCount"] == 1 for n in result["notes"]), "Creation marker readback mismatch"
