#!/usr/bin/env python3
"""Synthetic v4 uses three actual native-authored Notes carriers.

No native capability is accepted by generating or signing this graph. The native
operator must inspect the exact input, Ask folder and created-note output links.
"""
import copy
import hashlib
import json
import plistlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
PREVIOUS = D.parent / "native-scoped-qa-v2-20261210"
sys.path.insert(0, str(PREVIOUS))
import generate as g
import generate_probe_v3 as previous
import generate_probe as constants

NAME = "Notebook QA edd324e7 create append v4"
EXPECTED_V3_SOURCE_SHA256 = "def018614ecdc09af65517ee2361824a1601f55d1696bfa4706cee0f3d99d774"
CARDS = (
    ("create-text.bin", "92078d2e38de2db988eeb89c11b27040d98b6d9411969d19d5a21962d0ae94ae"),
    ("create-note.bin", "7a4451b7866608c8f0121e82f95cc5e1f536ff0872a5cf6f3b62c79b596dc80f"),
    ("append-note.bin", "b62ae8f2204daed3b71a403360ab21d86592de0ff571aa0e098b6d5ced0ca32a"),
)
NATIVE_IDS = (
    "83857D13-1C84-4A0E-8A8C-B2984CC4205A",
    "1281D941-7667-4BBA-939A-29DA19CBC231",
    "FCE28463-A0A3-4E18-970B-A7CCF6656E0F",
)
LABELS = (
    "Native creation contents v4",
    "Create synthetic probe once",
    "Append once to created native note",
)
UUID_MAP = {old: g.uid(label) for old, label in zip(NATIVE_IDS, LABELS)}


def native_cards():
    cards = []
    for filename, expected in CARDS:
        data = (D / "native-carriers" / filename).read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected, filename
        cards.append(plistlib.loads(data))
    assert [c["WFWorkflowActionParameters"]["UUID"] for c in cards] == list(NATIVE_IDS)
    assert [c["WFWorkflowActionIdentifier"] for c in cards] == [
        "is.workflow.actions.gettext", "com.apple.mobilenotes.SharingExtension",
        "is.workflow.actions.appendnote"]
    text, create, append = [c["WFWorkflowActionParameters"] for c in cards]
    assert text["WFTextActionText"] == constants.TITLE + "\n" + constants.CREATE
    assert create["folder"] == g.p.attachment({"Type": "Ask"})
    assert set(create) == {"UUID", "WFCreateNoteInput", "folder", "AppIntentDescriptor"}
    assert create["WFCreateNoteInput"]["Value"]["attachmentsByRange"]["{0, 1}"] == {
        "OutputUUID": NATIVE_IDS[0], "Type": "ActionOutput", "OutputName": "Text"}
    assert create["WFCreateNoteInput"]["Value"]["string"] == "\ufffc"
    assert create["WFCreateNoteInput"]["WFSerializationType"] == "WFTextTokenString"
    assert set(append) == {"UUID", "WFNote", "WFInput", "AppIntentDescriptor"}
    assert append["WFInput"] == constants.APPEND
    assert append["WFNote"] == g.p.attachment({
        "OutputUUID": NATIVE_IDS[1], "Type": "ActionOutput", "OutputName": "Create Note"})
    for q in [create, append]:
        assert q["AppIntentDescriptor"]["BundleIdentifier"] == "com.apple.Notes"
        assert q["AppIntentDescriptor"]["TeamIdentifier"] == "0000000000"
    return cards


def remap_card(card):
    result = copy.deepcopy(card)
    params = result["WFWorkflowActionParameters"]
    params["UUID"] = UUID_MAP[params["UUID"]]
    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "OutputUUID":
                    assert child in UUID_MAP, "Foreign native output reference"
                    value[key] = UUID_MAP[child]
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(params)
    return result["WFWorkflowActionIdentifier"], params


def build():
    header, old = previous.build()
    assert hashlib.sha256(g.render(header, old).encode()).hexdigest() == EXPECTED_V3_SOURCE_SHA256
    text, create, append = [remap_card(c) for c in native_cards()]
    actions = []
    create_matches = append_matches = 0
    for identifier, params in old:
        if params.get("UUID") == g.uid(LABELS[1]):
            actions.extend([text, create])
            create_matches += 1
        elif params.get("UUID") == g.uid(LABELS[2]):
            actions.append(append)
            append_matches += 1
        else:
            actions.append((identifier, copy.deepcopy(params)))
    assert create_matches == append_matches == 1
    validate(actions)
    return g.header_for(header, NAME), actions


def validate(actions):
    g.shipping.base.validate(actions)
    assert len(actions) == 70
    ids = [q["UUID"] for _, q in actions]
    assert len(ids) == len(set(ids))
    native = [remap_card(c) for c in native_cards()]
    assert [actions[ids.index(g.uid(label))] for label in LABELS] == native
    assert ids.index(g.uid(LABELS[0])) + 1 == ids.index(g.uid(LABELS[1]))
    assert ids.index(g.uid("Stop existing probe")) < ids.index(g.uid(LABELS[0]))
    assert ids.index(g.uid("Created native title matches end")) < ids.index(g.uid("Created native body readback"))
    assert ids.index(g.uid("Created native folder matches end")) < ids.index(g.uid("Created native body readback"))
    assert ids.index(g.uid("Created native body readback")) < ids.index(g.uid(LABELS[2]))
    assert ids.index(g.uid("Final native title matches end")) < ids.index(g.uid("Final native body"))
    assert ids.index(g.uid("Final native folder matches end")) < ids.index(g.uid("Final native body"))
    assert sum(i == "com.apple.mobilenotes.SharingExtension" for i, _ in actions) == 1
    assert sum(i == "is.workflow.actions.appendnote" for i, _ in actions) == 1
    assert not any("NotebookHebrew" in i or "delete" in i or "settings" in i or "runworkflow" in i or "openurl" in i for i, _ in actions)


if __name__ == "__main__":
    header, actions = build()
    source = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(source)
    print(json.dumps({"name": NAME, "actions": len(actions),
                      "sourceSHA256": hashlib.sha256(source).hexdigest(),
                      "nativeCarrierActions": 3,
                      "addedTextActions": 1,
                      "nativeExecution": "NOT_RUN",
                      "originalV3Preserved": True}))
