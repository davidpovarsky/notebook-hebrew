#!/usr/bin/env python3
"""Native macOS Notes capability probe, independent of Notebook/ACKs.

The real native editor must show Folder = Ask Each Time. The authorized native
operator must choose the exact fresh probe folder; do not run if the folder
parameter is absent, unsupported or defaults. A scripting CoreData ID is not
serialized as a guessed FolderEntity. The compiler only preserves the known
native action schema; actual picker, create, append and readback remain native
acceptance gates.
"""
import copy
import hashlib
import json
from pathlib import Path
import generate as g

D = Path(__file__).resolve().parent
NAME = "Notebook QA edd324e7 create append v2"
FOLDER = "Notebook Synthetic Probe " + g.SCOPE
TITLE = "NBQ edd324e7 04 Outbound text"
CREATE = "NOTEBOOK_SYNTHETIC_" + g.SCOPE + "_CREATE_PROBE"
APPEND = "NOTEBOOK_SYNTHETIC_" + g.SCOPE + "_APPEND_ONCE"
p = g.p


def native(identifier, intent, label, **parameters):
    return (identifier, {"UUID": g.uid(label), "AppIntentDescriptor": {
        "ActionRequiresAppInstallation": True, "AppIntentIdentifier": intent,
        "BundleIdentifier": "com.apple.Notes", "Name": "Notes", "TeamIdentifier": "0000000000"}, **parameters})


def find(label, original):
    action = g.scope_find(original, (TITLE,))
    action[1]["UUID"] = g.uid(label)
    # Keep the Find descriptor actually recognized by the native editor.
    return action


def count(label, value, expected):
    return [g.act("count", label, Input=p.attachment(value), WFCountType="Items"),
            g.act("gettext", label + " text", WFTextActionText=p.tokens(g.ref(label))),
            *g.require_equal(label + " verified", g.ref(label + " text"), str(expected))]


def property_text(label, value, prop, info):
    return g.act("gettext", label, WFTextActionText=p.tokens({**value, "Aggrandizements": [
        {"PropertyName": prop, "PropertyUserInfo": info, "Type": "WFPropertyVariableAggrandizement"}]}))


def exact_marker(label, body, marker, expected):
    # Key names come from the approved compiler's matchText action schema.
    return [g.act("text.match", label + " matches", WFMatchTextPattern=marker,
                  text=p.tokens(body), WFMatchTextCaseSensitive=True),
            *count(label + " count", g.ref(label + " matches"), expected)]


def build():
    header, original = g.production()
    inventory = next(x for x in original if x[1].get("UUID") == g.INVENTORY)
    out = [g.act("comment", "Probe scope comment", WFCommentActionText=(
        "Native synthetic capability test only: " + g.SCOPE + ". Before Run, inspect Create Note: "
        "Folder must be Ask Each Time. Choose only " + FOLDER + ". No default folder. "
        "Preexisting target causes readback and refusal, never another create or append. "
        "No Notebook action, ACK, ledger, notification, delete or settings change.")),
        find("Probe preflight Find Notes", inventory),
        g.act("count", "Probe preflight count", Input=p.attachment(g.ref("Probe preflight Find Notes")), WFCountType="Items"),
        g.act("gettext", "Probe preflight count text", WFTextActionText=p.tokens(g.ref("Probe preflight count"))),
        g.condition("Probe already exists", g.ref("Probe preflight count text"), 5, WFConditionalActionString="0"),
        g.act("getmarkdownfromrichtext", "Existing probe readback", WFInput=p.attachment(g.ref("Probe preflight Find Notes"))),
        g.act("gettext", "Existing probe refusal", WFTextActionText=p.tokens(
            "QA_PROBE_ALREADY_EXISTS; no mutation. count=", g.ref("Probe preflight count text"),
            "\n", g.ref("Existing probe readback"))),
        g.act("output", "Stop existing probe", WFOutput=p.tokens(g.ref("Existing probe refusal"))),
        g.end("Probe already exists")]
    # Exact current Mac27 toolkit native parameter keys, not invented entity IDs.
    out.append(native("com.apple.mobilenotes.SharingExtension", "CreateNoteLinkAction", "Create synthetic probe once",
                      name=p.tokens(TITLE), contents=p.tokens(TITLE + "\n" + CREATE), folder=p.attachment({"Type": "Ask"}),
                      interpretAsMarkdown=False, OpenWhenRun=False))
    created = g.ref("Create synthetic probe once")
    out += count("Created native note count", created, 1)
    out += [property_text("Created native title", created, "Name", "title"),
            *g.require_equal("Created native title matches", g.ref("Created native title"), TITLE),
            property_text("Created native folder", created, "Folder", "folder"),
            *g.require_equal("Created native folder matches", g.ref("Created native folder"), FOLDER),
            g.act("getmarkdownfromrichtext", "Created native body readback", WFInput=p.attachment(created))]
    out += exact_marker("Before append create marker", g.ref("Created native body readback"), CREATE, 1)
    out += exact_marker("Before append append marker", g.ref("Created native body readback"), APPEND, 0)
    out.append(native("is.workflow.actions.appendnote", "AppendToNoteLinkAction", "Append once to created native note",
                      operation="append", entity=p.attachment(created), text=p.tokens("\n" + APPEND),
                      interpretAsMarkdown=False))
    # A fresh scoped native query supplies independent post-write readback.
    out.append(find("Probe final Find Notes", inventory))
    out += count("Final native probe count", g.ref("Probe final Find Notes"), 1)
    loop = "Read final native probe"
    out.append(g.act("repeat.each", loop, GroupingIdentifier=g.uid(loop + " group"), WFControlFlowMode=0,
                     WFInput=p.attachment(g.ref("Probe final Find Notes"))))
    out += [property_text("Final native title", p.var("Repeat Item"), "Name", "title"),
            *g.require_equal("Final native title matches", g.ref("Final native title"), TITLE),
            property_text("Final native folder", p.var("Repeat Item"), "Folder", "folder"),
            *g.require_equal("Final native folder matches", g.ref("Final native folder"), FOLDER),
            g.act("getmarkdownfromrichtext", "Final native body", WFInput=p.attachment(p.var("Repeat Item"))),
            g.act("setvariable", "Retain final native readback", WFInput=p.attachment(g.ref("Final native body")),
                  WFVariableName="QA native probe final readback"),
            g.act("repeat.each", loop + " end", GroupingIdentifier=g.uid(loop + " group"), WFControlFlowMode=2)]
    body = p.var("QA native probe final readback")
    out += exact_marker("Final create marker", body, CREATE, 1)
    out += exact_marker("Final append marker", body, APPEND, 1)
    out += [g.act("gettext", "Verified native probe receipt", WFTextActionText=p.tokens(
        "QA_NATIVE_CREATE_APPEND_PASS scope=" + g.SCOPE + " count=1 createMarker=1 appendMarker=1\n", body)),
        g.act("output", "Return verified native probe receipt", WFOutput=p.tokens(g.ref("Verified native probe receipt")))]
    validate(out)
    return g.header_for(header, NAME), out


def validate(actions):
    g.shipping.base.validate(actions)
    finds = [q for ident, q in actions if ident == "is.workflow.actions.filter.notes"]
    assert len(finds) == 2
    for q in finds:
        filters = q["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"]
        assert filters == [{"Property": "Name", "Operator": 99, "Values": {"String": TITLE, "Unit": 4}, "Removable": True}]
        assert q["WFContentItemFilter"]["Value"]["WFActionParameterFilterPrefix"] == 0
        assert "WFCompoundType" not in q
    creates = [q for ident, q in actions if ident == "com.apple.mobilenotes.SharingExtension"]
    appends = [q for ident, q in actions if ident == "is.workflow.actions.appendnote"]
    assert len(creates) == len(appends) == 1
    assert creates[0]["folder"] == p.attachment({"Type": "Ask"})
    assert appends[0]["entity"] == p.attachment(g.ref("Create synthetic probe once"))
    assert not any("NotebookHebrew" in ident or "delete" in ident or "settings" in ident for ident, _ in actions)


if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions), "sourceSHA256": hashlib.sha256(data).hexdigest(),
                      "scope": g.SCOPE, "nativeFolderBinding": "ASK_EACH_TIME_REQUIRES_NATIVE_EDITOR_AND_PICKER_ACCEPTANCE",
                      "nativeExecution": "NOT_RUN"}, ensure_ascii=False))
