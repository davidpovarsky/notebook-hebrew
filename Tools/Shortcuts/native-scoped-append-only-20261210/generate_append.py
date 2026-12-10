#!/usr/bin/env python3
"""One guarded append to one existing synthetic native Note; no create/retry."""
import base64
import copy
import hashlib
import importlib.util
import json
import plistlib
import sys
from pathlib import Path
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("comparison30", D.parent /
    "native-scoped-marker-comparison-v2-20261210" / "generate_comparison.py")
comparison = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comparison)
g, p, probe = comparison.g, comparison.p, comparison.probe
NAME = "Notebook QA edd324e7 append existing v1"
PREFIX = "Append existing v1 "
PROOF_SHA256 = "1d7fa0f71dad60ce41d91b1b6a93dfbc8c3b216ef30b3b8e7fc31191c092d35e"
CARRIER_SHA256 = "b62ae8f2204daed3b71a403360ab21d86592de0ff571aa0e098b6d5ced0ca32a"
def label(s): return PREFIX + s
def ref(s): return g.ref(label(s))

def evidence():
    blob = (D / "native-provenance.json").read_bytes()
    assert hashlib.sha256(blob).hexdigest() == PROOF_SHA256
    result = json.loads(blob)
    body = base64.b64decode(result["expectedBodyMarkdownUTF8Base64"], validate=True)
    assert hashlib.sha256(body).hexdigest() == result["expectedBodyMarkdownSHA256"]
    assert len(body) == result["expectedBodyMarkdownBytes"]
    assert hashlib.sha256((comparison.D / "generate_comparison.py").read_bytes()).hexdigest() == result["comparisonGeneratorSHA256"]
    return result, body.decode("utf-8")

def native_append():
    path = D.parent / "native-scoped-qa-v4-20261210" / "native-carriers" / "append-note.bin"
    blob = path.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == CARRIER_SHA256
    card = plistlib.loads(blob)
    assert card["WFWorkflowActionIdentifier"] == "is.workflow.actions.appendnote"
    q = card["WFWorkflowActionParameters"]
    assert set(q) == {"UUID", "WFNote", "WFInput", "AppIntentDescriptor"}
    assert q["WFInput"] == probe.APPEND
    assert q["AppIntentDescriptor"] == {
        "TeamIdentifier": "0000000000", "BundleIdentifier": "com.apple.Notes",
        "Name": "Notes", "AppIntentIdentifier": "AppendToNoteLinkAction"}
    assert q["WFNote"] == p.attachment({
        "OutputUUID": "1281D941-7667-4BBA-939A-29DA19CBC231",
        "Type": "ActionOutput", "OutputName": "Create Note"})
    q["UUID"] = g.uid(label("Append once to the qualified native Note"))
    # The existing native ActionOutput attachment carrier is retained. Its
    # producer becomes Get Variable(Repeat Item), still the one native Note.
    q["WFNote"] = p.attachment(ref("qualified native Note"))
    return card["WFWorkflowActionIdentifier"], q

def scope_stage(stage, inventory):
    found = label(stage + " Find candidate")
    loop = label(stage + " exact candidate loop")
    out = [probe.find(found, inventory)]
    out += probe.count(label(stage + " candidate count"), g.ref(found), 1)
    out.append(g.act("repeat.each", loop, GroupingIdentifier=g.uid(loop + " group"),
        WFControlFlowMode=0, WFInput=p.attachment(g.ref(found))))
    out += [
        probe.property_text(label(stage + " native title"), p.var("Repeat Item"), "Name", "title"),
        *g.require_equal(label(stage + " title matches"), ref(stage + " native title"), probe.TITLE),
        probe.property_text(label(stage + " native folder"), p.var("Repeat Item"), "Folder", "folder"),
        *g.require_equal(label(stage + " folder matches"), ref(stage + " native folder"), probe.FOLDER),
        g.act("getmarkdownfromrichtext", label(stage + " Body Markdown"),
            WFInput=p.attachment({**p.var("Repeat Item"),
                "Aggrandizements": comparison.projection()})),
    ]
    return out, loop

def end_loop(loop):
    return g.act("repeat.each", loop + " end",
        GroupingIdentifier=g.uid(loop + " group"), WFControlFlowMode=2)

def build():
    _, expected_body = evidence()
    header, shipping = g.production()
    inventory = next(x for x in shipping if x[1].get("UUID") == g.INVENTORY)
    out = [g.act("comment", label("one-dispatch contract"), WFCommentActionText=(
        "ONE APPEND ONLY to existing synthetic p67 in p42, scope " + g.SCOPE +
        ". Native operator must independently verify exact Note/folder IDs and raw HTML SHA "
        "b19f9214c6085a199ca98bc766f1a20608fd5ece30d68ed820147225e6d99f80 before one journaled Run. "
        "This graph verifies count1/exact title/exact folder, the actual Body projection and CREATE1/APPEND0. "
        "No Create, Notebook, Notes settings, delete, retry or other workflow call. "
        "After any uncertain result preserve evidence and inspect p67; never automatically dispatch again."))]
    before, before_loop = scope_stage("Before", inventory)
    out += before
    out += g.require_equal(label("exact observed before Body matches"), ref("Before Body Markdown"), expected_body)
    out += probe.exact_marker(label("Before CREATE"), ref("Before Body Markdown"), probe.CREATE, 1)
    out += probe.exact_marker(label("Before APPEND"), ref("Before Body Markdown"), probe.APPEND, 0)
    out += [
        g.act("getvariable", label("qualified native Note"), WFVariable=p.attachment(p.var("Repeat Item"))),
        native_append(),
        end_loop(before_loop),
    ]
    after, after_loop = scope_stage("After", inventory)
    out += after
    out += probe.exact_marker(label("After CREATE"), ref("After Body Markdown"), probe.CREATE, 1)
    out += probe.exact_marker(label("After APPEND"), ref("After Body Markdown"), probe.APPEND, 1)
    out += [
        g.act("gettext", label("postflight observation"), WFTextActionText=p.tokens(
            "QA_APPEND_ONLY_READBACK scope=" + g.SCOPE +
            " count=1 createMarker=1 appendMarker=1 independentNativeIDReadback=REQUIRED\n",
            ref("After Body Markdown"))),
        g.act("setvariable", label("retain postflight observation"),
            WFInput=p.attachment(ref("postflight observation")),
            WFVariableName=label("postflight result")),
        end_loop(after_loop),
        g.stop(label("return postflight observation"), p.var(label("postflight result"))),
    ]
    validate(out)
    return g.header_for(header, NAME), out

def validate(actions):
    g.shipping.base.validate(actions)
    allowed = {"is.workflow.actions.comment", "is.workflow.actions.filter.notes",
        "is.workflow.actions.count", "is.workflow.actions.gettext",
        "is.workflow.actions.conditional", "is.workflow.actions.output",
        "is.workflow.actions.repeat.each", "is.workflow.actions.getmarkdownfromrichtext",
        "is.workflow.actions.text.match", "is.workflow.actions.getvariable",
        "is.workflow.actions.setvariable", "is.workflow.actions.appendnote"}
    assert all(i in allowed for i, _ in actions)
    ids = [q["UUID"] for _, q in actions]
    appends = [(i, q) for i, q in actions if i == "is.workflow.actions.appendnote"]
    assert appends == [native_append()]
    finds = [q for i, q in actions if i == "is.workflow.actions.filter.notes"]
    assert len(finds) == 2
    for q in finds:
        rows = q["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"]
        assert len(rows) == 1 and rows[0]["Values"]["String"] == probe.TITLE
    append_index = ids.index(g.uid(label("Append once to the qualified native Note")))
    assert ids.index(g.uid(label("Before APPEND count verified end"))) < append_index
    assert append_index < ids.index(g.uid(label("Before exact candidate loop end")))
    assert ids.index(g.uid(label("Before exact candidate loop end"))) < ids.index(g.uid(label("After Find candidate")))
    for stage in ["Before", "After"]:
        assert ids.index(g.uid(label(stage + " candidate count verified end"))) < ids.index(g.uid(label(stage + " Body Markdown")))
        assert ids.index(g.uid(label(stage + " folder matches end"))) < ids.index(g.uid(label(stage + " Body Markdown")))
    assert ids.index(g.uid(label("After Find candidate"))) > append_index
    assert ids.index(g.uid(label("After APPEND count verified end"))) < ids.index(g.uid(label("postflight observation")))

if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions),
        "sourceSHA256": hashlib.sha256(data).hexdigest(),
        "appendActions": 1, "createActions": 0, "nativeExecution": "NOT_RUN"}))
