#!/usr/bin/env python3
"""Deterministic Notebook 1.5 bridge: metadata -> leased selection -> files -> durable ACK.

Swift owns batching, identity, journal, leases, migration, checkpoint reconciliation and
continuation. This workflow only accesses Notes and mirrors the acknowledged checkpoint
through Shortcuts' Files actions. It never serializes the entire library's note bodies.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import plistlib
from pathlib import Path

from build_notes_sync import uid, output, variable, attachment, tokens, property_value, formatted_date, validate
from build_registered_notes_sync import build as registered

BUNDLE = "com.davidpovarsky.NotebookHebrew"
TEAM = "NA6HPWARQ2"
CONTRACT = 2
MAIN_NAME = "Notebook Notes Sync"
DISPATCHER_NAME = "Notebook Notes Resume"
CHECKPOINT_FOLDER = "NotebookSync"
CHECKPOINT_FILENAME = "checkpoint.json"


class Workflow:
    def __init__(self, name):
        self.name = name
        self.actions = []

    def action(self, identifier, label, **parameters):
        self.actions.append({"WFWorkflowActionIdentifier": identifier,
                             "WFWorkflowActionParameters": {"UUID": uid(label), **parameters}})
        return output(label)

    def builtin(self, identifier, label, **parameters):
        return self.action("is.workflow.actions." + identifier, label, **parameters)

    def text(self, label, *parts):
        return self.builtin("gettext", label, WFTextActionText=tokens(*parts))

    def set(self, name, value, label=None):
        return self.builtin("setvariable", label or ("Set " + name), WFVariableName=name, WFInput=attachment(value))

    def get(self, label, value, key):
        return self.builtin("getvalueforkey", label, WFDictionaryKey=key,
                            WFGetDictionaryValueType="Value", WFInput=attachment(value))

    def condition(self, name, value, code, comparison=None):
        parameters = {"GroupingIdentifier": uid(name + " group"), "WFControlFlowMode": 0,
                      "WFCondition": code, "WFInput": {"Type": "Variable", "Variable": attachment(value)}}
        if comparison is not None:
            parameters["WFConditionalActionString"] = comparison
        self.builtin("conditional", name, **parameters)

    def end_if(self, name):
        self.builtin("conditional", name + " end", GroupingIdentifier=uid(name + " group"), WFControlFlowMode=2)

    def repeat(self, name, value):
        return self.builtin("repeat.each", name, GroupingIdentifier=uid(name + " group"),
                            WFControlFlowMode=0, WFInput=attachment(value))

    def end_repeat(self, name):
        return self.builtin("repeat.each", name + " end", GroupingIdentifier=uid(name + " group"), WFControlFlowMode=2)

    def bridge(self, operation, label, **parameters):
        return self.action(BUNDLE + ".AppleNotesSyncIntent", label,
                           AppIntentDescriptor=descriptor("AppleNotesSyncIntent"),
                           OpenWhenRun=False, action=operation, **parameters)

    def dictionary(self, label, values):
        items = [{"WFItemType": 0, "WFKey": tokens(key), "WFValue": tokens(value)}
                 for key, value in values.items()]
        return self.builtin("dictionary", label, WFItems={
            "WFSerializationType": "WFDictionaryFieldValue",
            "Value": {"WFDictionaryFieldValueItems": items}})

    def finish(self):
        workflow = {
            "WFWorkflowName": self.name, "WFWorkflowClientVersion": "5114.0.8.3",
            "WFWorkflowMinimumClientVersion": 1113, "WFWorkflowMinimumClientVersionString": "1113",
            "WFWorkflowIcon": {"WFWorkflowIconStartColor": 4282601983, "WFWorkflowIconGlyphNumber": 61440},
            "WFWorkflowActions": self.actions, "WFWorkflowTypes": [], "WFWorkflowImportQuestions": [],
            "WFWorkflowInputContentItemClasses": [], "WFWorkflowOutputContentItemClasses": [],
            "WFWorkflowHasOutputFallback": False, "WFWorkflowHasShortcutInputVariables": True,
            "WFQuickActionSurfaces": [],
        }
        validate(workflow)
        validate_references(workflow)
        return workflow


def descriptor(identifier):
    return {"ActionRequiresAppInstallation": True, "AppIntentIdentifier": identifier,
            "BundleIdentifier": BUNDLE, "Name": "Notebook Hebrew", "TeamIdentifier": TEAM}


def refs(value):
    if isinstance(value, dict):
        if value.get("Type") == "ActionOutput":
            yield value["OutputUUID"]
        for item in value.values():
            yield from refs(item)
    elif isinstance(value, list):
        for item in value:
            yield from refs(item)


def validate_references(workflow):
    earlier = set()
    for action in workflow["WFWorkflowActions"]:
        params = action["WFWorkflowActionParameters"]
        missing = set(refs(params)) - earlier
        if missing:
            raise ValueError("Forward/missing output reference: " + repr(missing))
        earlier.add(params["UUID"])


def build(mode="full"):
    if mode not in ("full", "import"):
        raise ValueError(mode)
    w = Workflow(MAIN_NAME if mode == "full" else "Notebook Notes Import")
    w.builtin("comment", "Wave 3 setup", WFCommentActionText=(
        "Notebook 1.5 or later. One run processes at most 100 selected notes; Notebook owns the durable ledger. "
        "Choose a destination in Notebook, run once manually and grant access. Keep the main name Notebook Notes Sync. "
        "Replace the old shortcut and disable duplicate automations. The checkpoint contains IDs/counts, not note text. "
        "For interruption, stop the old run then Resume in Notebook. Notification continuation requires the one-time "
        "Notebook notification automation and Notebook Notes Resume dispatcher. See the supplied installation guide."))

    # Create Folder is idempotent and returns the actual Shortcuts-owned directory;
    # all later file actions use that same reference instead of an absolute device path.
    folder = w.builtin("file.createfolder", "Checkpoint folder", WFFilePath=CHECKPOINT_FOLDER)
    checkpoint_file = w.builtin("documentpicker.open", "Read acknowledged checkpoint", WFFile=attachment(folder),
                                WFGetFilePath=CHECKPOINT_FILENAME, WFFileErrorIfNotFound=False,
                                WFShowFilePicker=False)
    shortcut_input = {"Type": "ExtensionInput"}

    notes = w.builtin("filter.notes", "Current Notes references", WFContentItemLimitEnabled=False,
                      AppIntentDescriptor={"ActionRequiresAppInstallation": True,
                                           "AppIntentIdentifier": "NoteEntity", "BundleIdentifier": "com.apple.mobilenotes",
                                           "Name": "Notes", "TeamIdentifier": "0000000000"})
    # Metadata only. The title/folder/date property wrappers preserve the released Notes
    # descriptor, and Dictionary -> Text performs native JSON escaping (no string joining
    # of raw user titles, filenames, quote characters or line breaks).
    w.repeat("Inventory metadata", notes)
    metadata = w.dictionary("Metadata record", {
        "title": property_value("Repeat Item", "title", "Name"),
        "folder": property_value("Repeat Item", "folder", "Folder"),
        "createdAt": formatted_date(property_value("Repeat Item", "creationDate", "Creation Date")),
        "modifiedAt": formatted_date(property_value("Repeat Item", "modificationDate", "Last Modified Date")),
    })
    w.text("Metadata JSON", metadata)
    inventory = w.end_repeat("Inventory metadata")
    joined = w.builtin("text.combine", "Metadata array items", text=attachment(inventory),
                       WFTextSeparator="Custom", WFTextCustomSeparator=",")
    manifest_json = w.text("Manifest JSON array", "[", joined, "]")
    # Alternate JSON-string transport is parsed and validated entirely in Swift. Native
    # Dictionary serialization escapes all strings, including quotes/newlines in names.
    # Missing files/input become empty optional strings; nonempty corruption is rejected.
    payload = w.dictionary("Prepare transport", {
        "manifestJSON": manifest_json,
        "checkpointJSON": checkpoint_file,
        "triggerJSON": shortcut_input,
    })
    w.actions[-1]["WFWorkflowActionParameters"]["WFItems"]["Value"]["WFDictionaryFieldValueItems"].insert(0, {
        "WFItemType": 3, "WFKey": tokens("schemaVersion"), "WFValue": tokens("2")})
    prepared = w.bridge("prepareSync", "Prepare next batch", payload=tokens(payload))
    w.set("Sync result", prepared)
    prepared_dict = w.builtin("detect.dictionary", "Prepared batch", WFInput=attachment(prepared))
    next_action = w.get("Next action", prepared_dict, "nextAction")
    w.condition("Run accepted", next_action, 5, "wait")

    if mode == "full":
        # Preserve the shipped non-expiring outbox claim, per-operation marker check and
        # per-operation ACK. Swift caps the claim to <=100. In particular there is no
        # timeout that can turn an uncertain external Notes write into a second write.
        previous = copy.deepcopy(registered("full")["WFWorkflowActions"])
        boundary = next(i for i, a in enumerate(previous)
                        if a["WFWorkflowActionParameters"]["UUID"] == uid("Completed export boundary"))
        # Duplicate markers are ambiguous. A single match is a receipt; zero permits a
        # write. More than one retains the claim for explicit recovery without a write.
        for old in previous[1:boundary]:
            old_params = old["WFWorkflowActionParameters"]
            if old_params["UUID"] == uid("Already applied"):
                marker_count = w.builtin("count", "Saved marker count", Input=attachment(variable("Already applied")),
                                         WFCountType="Items")
                old_params["WFInput"] = {"Type": "Variable", "Variable": attachment(marker_count)}
                old_params["WFCondition"] = 4
                old_params["WFNumberValue"] = 1
            if old_params["UUID"] == uid("Already applied end"):
                w.end_if("No saved marker")
            w.actions.append(old)
            if old_params["UUID"] == uid("Already applied otherwise"):
                w.condition("No saved marker", marker_count, 4)
                w.actions[-1]["WFWorkflowActionParameters"]["WFNumberValue"] = 0

    w.condition("Export selected batch", next_action, 4, "export")
    selected = w.get("Selected entries", prepared_dict, "selectedEntries")
    nothing = w.builtin("nothing", "Empty batch files")
    w.set("Batch files", nothing)
    w.repeat("Export selected entries", selected)
    index = w.get("Selected index", variable("Repeat Item"), "index")
    basename = w.get("Selected export basename", variable("Repeat Item"), "exportBasename")
    note = w.builtin("getitemfromlist", "Selected Notes reference", WFInput=attachment(notes),
                     WFItemSpecifier="Item At Index", WFItemIndex=attachment(index))
    markdown = w.builtin("getmarkdownfromrichtext", "Selected Markdown", WFInput=attachment(note))
    named = w.builtin("setitemname", "Selected Markdown file", WFInput=attachment(markdown), WFName=tokens(basename, ".md"))
    w.builtin("appendvariable", "Collect selected Markdown", WFVariableName="Batch files", WFInput=attachment(named))
    images = w.builtin("detect.images", "Selected images", WFInput=attachment(note))
    w.repeat("Selected note images", images)
    image_name = w.builtin("getitemname", "Selected image name", WFInput=attachment(variable("Repeat Item 2")))
    named_image = w.builtin("setitemname", "Selected image file", WFInput=attachment(variable("Repeat Item 2")),
                            WFName=tokens(basename, "^", variable("Repeat Index 2"), "-", image_name))
    w.builtin("appendvariable", "Collect selected image", WFVariableName="Batch files", WFInput=attachment(named_image))
    w.end_repeat("Selected note images")
    w.end_repeat("Export selected entries")

    # The exact prepared envelope is passed unchanged; app-side hash/lease/identity
    # validation happens before the existing file journal can mutate the destination.
    committed = w.bridge("commitSync", "Commit selected batch", files=attachment(variable("Batch files")), payload=tokens(prepared))
    w.set("Sync result", committed, "Use durable receipt")
    receipt = w.builtin("detect.dictionary", "Durable receipt", WFInput=attachment(committed))
    checkpoint = w.get("Durable checkpoint", receipt, "checkpoint")
    checkpoint_json = w.text("Durable checkpoint JSON", checkpoint)
    named_checkpoint = w.builtin("setitemname", "Checkpoint file", WFInput=attachment(checkpoint_json), WFName=CHECKPOINT_FILENAME)
    w.builtin("documentpicker.save", "Save acknowledged checkpoint", WFInput=attachment(named_checkpoint),
              WFFolder=attachment(folder), WFFileDestinationPath=CHECKPOINT_FILENAME,
              WFAskWhereToSave=False, WFSaveFileOverwrite=True)
    w.bridge("continueSync", "Continue after checkpoint", payload=tokens(committed))
    w.end_if("Export selected batch")
    w.end_if("Run accepted")
    w.builtin("getvariable", "Return sync receipt", WFVariable=attachment(variable("Sync result")))
    return w.finish()


def dispatcher():
    """Fixed destination, original native root association, explicit JSON input."""
    w = Workflow(DISPATCHER_NAME)
    w.builtin("comment", "Resume setup", WFCommentActionText=(
        "Notebook 1.5 or later. In a personal automation for notifications from Notebook, "
        "pass Notification > Associated Content (the native request) as this shortcut's input. "
        "Run immediately if the system offers it. Do not pass the notification title/body. "
        "This fixed dispatcher runs only Notebook Notes Sync. It does not route to arbitrary shortcuts."))
    received = w.action(BUNDLE + ".iTorahBridgeIntent", "Receive exact Notebook request",
                        AppIntentDescriptor=descriptor("iTorahBridgeIntent"), OpenWhenRun=False,
                        operation="receive", request=attachment({"Type": "ExtensionInput"}),
                        removeNotification=True, shortcutName=MAIN_NAME, shortcutInputKind="json")
    json_value = copy.deepcopy(received)
    json_value["Aggrandizements"] = [{"Type": "WFPropertyVariableAggrandizement",
                                      "PropertyUserInfo": "json", "PropertyName": "JSON"}]
    result = w.builtin("runworkflow", "Run fixed Notes sync", WFWorkflowName=MAIN_NAME,
                       WFInput=attachment(json_value))
    w.action(BUNDLE + ".iTorahBridgeIntent", "Complete exact Notebook request",
             AppIntentDescriptor=descriptor("iTorahBridgeIntent"), OpenWhenRun=False,
             operation="complete", request=attachment(received), text=tokens(result))
    return w.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["full", "import", "dispatcher"], default="full")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    workflow = dispatcher() if args.mode == "dispatcher" else build(args.mode)
    data = plistlib.dumps(workflow, fmt=plistlib.FMT_BINARY, sort_keys=False)
    if args.check:
        if args.output.read_bytes() != data:
            raise SystemExit("Generated shortcut differs: " + str(args.output))
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(data)
    if args.json:
        args.json.write_text(json.dumps(workflow, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"name": workflow["WFWorkflowName"], "schemaVersion": CONTRACT,
                      "nativeActionCount": len(workflow["WFWorkflowActions"]),
                      "unsignedSHA256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}))


if __name__ == "__main__":
    main()
