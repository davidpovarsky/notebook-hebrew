#!/usr/bin/env python3
"""File-provider fallback using only system Shortcuts actions; no Notebook App Intent."""
import argparse
import json
import plistlib
from pathlib import Path
from build_compact_notes_sync import compact
from build_notes_sync import attachment, variable, uid, validate

def build():
    w = compact("import")
    w["WFWorkflowName"] = "Notebook Notes Sync - Files"
    acts = w["WFWorkflowActions"]
    acts[0]["WFWorkflowActionParameters"]["WFCommentActionText"] = (
        "First configure a separate export folder in Notebook settings and an import destination outside it. "
        "This fallback has no Notebook action: it saves a completed batch to a folder, then Notebook imports it on activation. "
        "Before automating, edit the Save File action, turn off Ask Where To Save and select the same export folder. "
        "Keep the export folder dedicated to Apple Notes. Use the folder-import mode only; this shortcut does not send changes back.")
    for a in acts:
        p = a["WFWorkflowActionParameters"]
        if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.filter.notes":
            p["AppIntentDescriptor"] = {"ActionRequiresAppInstallation": True, "AppIntentIdentifier": "NoteEntity",
                                        "BundleIdentifier": "com.apple.mobilenotes", "Name": "Notes", "TeamIdentifier": "0000000000"}
        elif a["WFWorkflowActionIdentifier"] == "is.workflow.actions.count":
            p["Input"] = p.pop("WFInput")
        elif a["WFWorkflowActionIdentifier"].endswith(".AppleNotesSyncIntent"):
            a["WFWorkflowActionIdentifier"] = "is.workflow.actions.documentpicker.save"
            a["WFWorkflowActionParameters"] = {"UUID": uid("Save completed export"),
                "WFInput": attachment(variable("Exported files")), "WFAskWhereToSave": True,
                "WFSaveFileOverwrite": True}
    assert all(a["WFWorkflowActionIdentifier"].startswith("is.workflow.actions.") for a in acts)
    validate(w)
    return w

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    w=build()
    a.output.write_bytes(plistlib.dumps(w,fmt=plistlib.FMT_BINARY,sort_keys=False))
    print(json.dumps({"actions":len(w["WFWorkflowActions"]),"allSystemActions":True}))
