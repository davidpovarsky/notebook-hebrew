#!/usr/bin/env python3
"""Notebook 1.4.1 bridge: preserve the prior compact export and correct native descriptors."""
import argparse
import json
import plistlib
from pathlib import Path
from build_compact_notes_sync import compact
from build_notes_sync import validate

def build(mode):
    w = compact(mode)
    for a in w["WFWorkflowActions"]:
        ident = a["WFWorkflowActionIdentifier"]
        p = a["WFWorkflowActionParameters"]
        if ident == "is.workflow.actions.filter.notes":
            p["AppIntentDescriptor"] = {"ActionRequiresAppInstallation": True,
                "AppIntentIdentifier": "NoteEntity", "BundleIdentifier": "com.apple.mobilenotes",
                "Name": "Notes", "TeamIdentifier": "0000000000"}
        elif ident == "is.workflow.actions.count":
            p["Input"] = p.pop("WFInput")
        elif ident.endswith(".AppleNotesSyncIntent"):
            p["AppIntentDescriptor"]["Name"] = "Notebook Hebrew"
            p["AppIntentDescriptor"]["ActionRequiresAppInstallation"] = True
        elif ident.startswith("com.apple.mobilenotes.") and "AppIntentDescriptor" in p:
            p["AppIntentDescriptor"]["ActionRequiresAppInstallation"] = True
    validate(w)
    return w

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["import","full"],required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--check",action="store_true")
    a=p.parse_args();w=build(a.mode)
    b=plistlib.dumps(w,fmt=plistlib.FMT_BINARY,sort_keys=False)
    if a.check:assert a.output.read_bytes()==b
    else:a.output.write_bytes(b)
    print(json.dumps({"name":w["WFWorkflowName"],"actions":len(w["WFWorkflowActions"])}))
