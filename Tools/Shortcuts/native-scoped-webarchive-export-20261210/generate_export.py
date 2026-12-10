#!/usr/bin/env python3
"""QA-only native WebArchive export with the accepted three-note scope.

File data passes only through Apple's original conversion, naming, file-list and
Save File actions. Final text is a status receipt, never the WebArchive payload.
Native field, destination and file-byte gates remain mandatory.
"""
import copy
import hashlib
import importlib.util
import json
import plistlib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "scope_v2", D.parent / "native-scoped-qa-v2-20261210" / "generate.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
p = g.p
NAME = "Notebook QA edd324e7 raw WebArchive export v1"
CONVERTER = "9A0E5762-597E-5C80-A032-D7E490A1FC6B"
NAME_TEXT = "34031291-34FB-557C-A595-40B213E0B49F"
SET_NAME = "125EB4B2-106F-552B-8B05-7A269EE1604A"
APPEND_FILE = "C01EC69F-1EEE-52C9-A115-B2A267E86961"
EXPECTED_NAMES = tuple(title + ".rich.webarchive" for title in g.TITLES)
SCOPE_SOURCE_SHA256 = "339628d34931e1d472b95554500854f0864441c8ff29e54275fe0874f469bd2b"
SINK_METADATA_SHA256 = "6c84d38793e4c789b1da10fdb327d1d8c90d1b65718268c686ed115683c714ed"


def build():
    assert hashlib.sha256((D.parent / "native-scoped-qa-v2-20261210" /
                           "generate.py").read_bytes()).hexdigest() == SCOPE_SOURCE_SHA256
    evidence = (D / "native-action-provenance.json").read_bytes()
    assert hashlib.sha256(evidence).hexdigest() == SINK_METADATA_SHA256
    proof = json.loads(evidence)
    save_metadata = proof["actions"]["is.workflow.actions.documentpicker.save"]
    assert save_metadata["metadata"]["actionClass"] == "WFSaveFileAction"
    states = {q["key"]: q["singleStateClass"] for q in save_metadata["parameters"]}
    assert states["WFInput"] == "WFFileParameterState"
    assert states["WFAskWhereToSave"] == "WFBooleanSubstitutableState"
    assert states["WFSaveFileOverwrite"] == "WFBooleanSubstitutableState"
    assert save_metadata["verification"]["WFFileParameterState"]["attachment(variable)"] == "roundtrip"

    header, original = g.production()
    by = {q.get("UUID"): (identifier, q) for identifier, q in original}
    out = g.preflight(original)
    assert len(out) == 41
    out += [
        g.act("nothing", "Raw export empty file collection"),
        g.act("setvariable", "Raw export initialize file collection",
              WFInput=p.attachment(g.ref("Raw export empty file collection")),
              WFVariableName="Batch files"),
    ]
    loop = "Export only qualified original native Note entities"
    out.append(g.act("repeat.each", loop,
                     GroupingIdentifier=g.uid(loop + " group"),
                     WFControlFlowMode=0,
                     WFInput=p.attachment(p.ref(g.INVENTORY, "Scoped Find Notes"))))
    # Original native conversion and data-flow UUIDs are retained verbatim.
    out.append(copy.deepcopy(by[CONVERTER]))
    name = copy.deepcopy(by[NAME_TEXT])
    title = {**p.var("Repeat Item"), "Aggrandizements": [
        {"PropertyName": "Name", "PropertyUserInfo": "title",
         "Type": "WFPropertyVariableAggrandizement"}]}
    name[1]["WFTextActionText"] = p.tokens(title, ".rich.webarchive")
    out += [name, copy.deepcopy(by[SET_NAME]), copy.deepcopy(by[APPEND_FILE])]
    out.append(g.act("repeat.each", loop + " end",
                     GroupingIdentifier=g.uid(loop + " group"),
                     WFControlFlowMode=2))
    out += [
        g.act("count", "Raw export file count",
              Input=p.attachment(p.var("Batch files")), WFCountType="Items"),
        g.act("gettext", "Raw export count text",
              WFTextActionText=p.tokens(g.ref("Raw export file count"))),
        *g.require_equal("Raw export must contain three File items",
                         g.ref("Raw export count text"), "3"),
        g.act("documentpicker.save", "Save original Apple WebArchive files",
              WFInput=p.attachment(p.var("Batch files")),
              WFAskWhereToSave=True, WFSaveFileOverwrite=False),
        g.act("count", "Saved raw export returned file count",
              Input=p.attachment(g.ref("Save original Apple WebArchive files")),
              WFCountType="Items"),
        g.act("gettext", "Saved raw export count text",
              WFTextActionText=p.tokens(g.ref("Saved raw export returned file count"))),
        *g.require_equal("Save File must return three items",
                         g.ref("Saved raw export count text"), "3"),
        g.stop("Raw export Save File returned",
               "QA_WEBARCHIVE_SAVE_RETURNED " + g.SCOPE +
               " returnedFiles=3 nativeFileReadback=REQUIRED"),
    ]
    g.validate(out)
    assert len(out) == 61
    assert all(identifier.startswith("is.workflow.actions.") for identifier, _ in out)
    assert not any("AppleNotesSyncIntent" in identifier for identifier, _ in out)
    assert sum(identifier == "is.workflow.actions.filter.notes" for identifier, _ in out) == 1
    assert sum(identifier == "is.workflow.actions.documentpicker.save" for identifier, _ in out) == 1
    assert not any(identifier in {"is.workflow.actions.appendnote",
                                  "com.apple.mobilenotes.SharingExtension",
                                  "is.workflow.actions.runworkflow",
                                  "is.workflow.actions.openurl"}
                   for identifier, _ in out)
    return g.header_for(header, NAME), out


if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions),
                      "sourceSHA256": hashlib.sha256(data).hexdigest(),
                      "expectedFilenames": EXPECTED_NAMES,
                      "nativeExecution": "NOT_RUN"}, ensure_ascii=False))
