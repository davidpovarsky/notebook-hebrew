#!/usr/bin/env python3
"""Generate compact import and optional two-way workflows for Notebook Hebrew 1.4.0.
Reuse the released bridge and native action descriptors; no new app code or private data.
"""
import argparse
import copy
import json
import plistlib
from pathlib import Path
from build_notes_sync import build, validate, uid, output

TEAM = "NA6HPWARQ2"
BUNDLE = "com.davidpovarsky.NotebookHebrew"

def compact(mode):
    workflow = copy.deepcopy(build(BUNDLE, TEAM, "com.apple.mobilenotes"))
    actions = workflow["WFWorkflowActions"]
    if mode == "import":
        actions = actions[next(i for i,a in enumerate(actions) if a["WFWorkflowActionParameters"]["UUID"] == uid("Completed export boundary")):]
        actions[0]["WFWorkflowActionParameters"]["WFCommentActionText"] = (
            "Notebook Notes Sync — import only. Choose an import destination in Notebook Settings. "
            "Run once manually, allow Notes and Notebook access, then create a personal App > Notes > Is Closed automation (Run Immediately). "
            "Imports accessible Notes and images in one completed batch. No note deletion or outgoing changes. "
            "For queued create/append use the separately supplied two-way shortcut.")
        workflow["WFWorkflowName"] = "Notebook Notes Sync"
    elif mode == "full":
        workflow["WFWorkflowName"] = "Notebook Notes Sync Two-Way"
        actions[0]["WFWorkflowActionParameters"]["WFCommentActionText"] = (
            "Notebook Notes Sync Two-Way. Configure the import destination in Notebook. "
            "Processes queued creates and explicit appends, then imports. Use either this automation or the import-only one, not both. "
            "Run manually once and grant permissions. Never deletes or replaces complete Notes bodies. "
            "If interrupted, end the previous run before choosing Resume interrupted send in Notebook. Keep retry markers until acknowledged.")
    else:
        raise ValueError(mode)
    # Inline immutable title/folder results and the six extracted per-operation fields.
    # Keep mutable collection variables, the conditional date variable and nested-loop basename.
    aliases = {"Export title": "Visible Export title", "Export folder": "Visible Export folder"}
    if mode == "full":
        aliases.update(dict(zip(
            ["Operation ID", "Operation kind", "Source identity", "Operation title", "Operation text", "Operation marker"],
            ["Get id", "Get kind", "Get sourceNoteID", "Get title", "Get markdown", "Get marker"])))
    removed = {uid("Set " + name) for name in aliases}
    def rewrite(x):
        if isinstance(x,dict):
            if x.get("Type")=="Variable" and x.get("VariableName") in aliases:
                r=output(aliases[x["VariableName"]])
                if "Aggrandizements" in x:r["Aggrandizements"]=x["Aggrandizements"]
                return r
            return {k:rewrite(v) for k,v in x.items()}
        if isinstance(x,list):return [rewrite(v) for v in x]
        return x
    actions = [rewrite(a) for a in actions if a["WFWorkflowActionParameters"]["UUID"] not in removed]
    # Keep the exact existing two-stage sanitation, filename convention, image association,
    # conditional export guard, and all nonexpiring outbox/retry/acknowledgement semantics.
    workflow["WFWorkflowActions"]=actions
    validate(workflow)
    earlier=set()
    def references(x):
        if isinstance(x,dict):
            if x.get("Type")=="ActionOutput":yield x["OutputUUID"]
            for v in x.values():yield from references(v)
        elif isinstance(x,list):
            for v in x:yield from references(v)
    for a in actions:
        assert set(references(a["WFWorkflowActionParameters"])) <= earlier, "Forward or missing reference"
        earlier.add(a["WFWorkflowActionParameters"]["UUID"])
    return workflow

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["import","full"],required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    w=compact(a.mode)
    b=plistlib.dumps(w,fmt=plistlib.FMT_BINARY,sort_keys=False)
    if a.check:assert a.output.read_bytes()==b
    else:a.output.write_bytes(b)
    print(json.dumps({"name":w["WFWorkflowName"],"actions":len(w["WFWorkflowActions"]),"path":str(a.output)}))
if __name__=="__main__":main()
