#!/usr/bin/env python3
"""Validate only the SDK-checkpoint Shortcut source delta; native execution is separate."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "Tools/Shortcuts/cherri-webarchive-pdf-20261201/Notebook Notes Sync.cherri"
SOURCE = Path(__file__).with_name("Notebook Notes Sync.cherri")
PATTERN = re.compile(r'native.action\("([^"]+)", parameters: native.plist\(("(?:\\.|[^"\\])*")\)\)')
READER = "9395A055-C1D9-5DB5-90BE-FD7736A0C064"
COMMIT = "5BFECD20-9D09-550B-96F8-3FE11184C97C"
CONTINUE = "88AA76BF-99B6-5716-92F4-AD0CDCEBA2EA"
NAMED_CHECKPOINT = "676F33CF-BCF7-5E1D-8B58-010A07FFF8BB"
REMOVED = {
    "3D2E250F-2EFF-5B25-A429-3C413471925F",
    "2CE67DFF-316C-5E1C-B393-545C366BF428",
    "D17A3610-135A-5F2D-B946-0CE5778A882F",
    "5D8753D8-723D-5811-B423-A4A9A6EA343C",
    NAMED_CHECKPOINT,
    "04F832EB-AB1A-56B8-8CB6-A12332A075ED",
}

def actions(path):
    lines = path.read_text().splitlines()
    result = []
    for line in lines[1:]:
        match = PATTERN.fullmatch(line)
        if not match:
            raise AssertionError("Unexpected source syntax in " + path.name)
        result.append((match[1], plistlib.loads(json.loads(match[2]).encode())))
    return lines[0], result

def old_checkpoint_action(action):
    name, params = action
    return params.get("UUID") in REMOVED or (
        name == "is.workflow.actions.documentpicker.save"
        and params.get("WFInput", {}).get("Value", {}).get("OutputUUID") == NAMED_CHECKPOINT
    )

def output_refs(value):
    if isinstance(value, dict):
        if "OutputUUID" in value:
            yield value["OutputUUID"]
        for child in value.values():
            yield from output_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from output_refs(child)

def check():
    before_header, before = actions(BASE)
    header, after = actions(SOURCE)
    checks = []
    def require(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append({"name": name, "status": "PASS"})
    sha = lambda value: hashlib.sha256(value).hexdigest()
    require("exact previously accepted PDF source",
            sha(BASE.read_bytes()) == "c9b50b84645b5c499a230c5f44a97210c054beba651853e6ca3381678f244a4c")
    require("workflow identity and bounded action delta",
            before_header == header and len(before) == 134 and len(after) == 127)
    require("exactly seven external-checkpoint plumbing actions retired",
            sum(old_checkpoint_action(action) for action in before) == 7
            and not any(old_checkpoint_action(action) for action in after))
    expected = [action for action in before if not old_checkpoint_action(action)]
    require("all other Notes selection, outbound, PDF, PNG, commit and continuation actions unchanged",
            [(a, p) for a, p in after if p.get("UUID") != READER and a != "is.workflow.actions.comment"]
            == [(a, p) for a, p in expected if p.get("UUID") != READER and a != "is.workflow.actions.comment"])
    readers = [(a, p) for a, p in after if p.get("UUID") == READER]
    require("one read-only SDK checkpoint action without Files input",
            len(readers) == 1
            and readers[0][0] == "com.davidpovarsky.NotebookHebrew.AppleNotesSyncIntent"
            and readers[0][1].get("action") == "checkpointSync"
            and "files" not in readers[0][1] and "payload" not in readers[0][1]
            and readers[0][1].get("OpenWhenRun") is False)
    descriptor = readers[0][1]["AppIntentDescriptor"]
    require("same discoverable installed application intent descriptor",
            descriptor == next(p["AppIntentDescriptor"] for a, p in before if p.get("UUID") == COMMIT))
    prepare = next(p for a, p in after if p.get("UUID") == "6CADE90C-FF08-5A5A-8684-500A160C433A")
    fields = prepare["WFItems"]["Value"]["WFDictionaryFieldValueItems"]
    checkpoint = next(p for p in fields if p["WFKey"]["Value"]["string"] == "checkpointJSON")
    require("prepare uses the SDK metadata string",
            list(output_refs(checkpoint["WFValue"])) == [READER])
    require("no persistent external checkpoint path or file reader",
            not any(a == "is.workflow.actions.documentpicker.open" for a, _ in after)
            and not any("checkpoint.json" in json.dumps(p) for _, p in after))
    saves = [p for a, p in after if a == "is.workflow.actions.documentpicker.save"]
    require("only batched export staging uses Save File",
            len(saves) == 1 and saves[0]["WFInput"]["Value"]["VariableName"] == "Batch files")
    continuation = next(p for a, p in after if p.get("UUID") == CONTINUE)
    require("continuation still receives the exact committed envelope",
            continuation["action"] == "continueSync"
            and list(output_refs(continuation["payload"])) == [COMMIT])
    seen = set()
    for _, params in after:
        require_name = params.get("UUID", "action-without-output")
        for reference in output_refs(params):
            if reference not in seen:
                raise AssertionError("Unresolved/forward output: " + require_name + " -> " + reference)
        identity = params.get("UUID")
        if identity:
            if identity in seen:
                raise AssertionError("Duplicate output UUID")
            seen.add(identity)
    require("all output references resolve to prior retained actions", True)
    require("no generated or signed artifact claimed on Google",
            not list(SOURCE.parent.glob("*.shortcut")))
    return {
        "scope": "Source structure only; Swift tests, native signed import and checkpoint replay NOT_RUN",
        "baseAppSource": "c562bac5bfa2f68468a610430833eae3876faa7d",
        "source": str(SOURCE.relative_to(ROOT)), "sourceSHA256": sha(SOURCE.read_bytes()),
        "baselineSHA256": sha(BASE.read_bytes()), "baselineActions": len(before),
        "candidateActions": len(after), "checkpointOwner": "existing NotesSyncKit durable session ledger",
        "passed": len(checks), "failed": 0, "checks": checks,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    receipt = check()
    text = json.dumps(receipt, indent=2, ensure_ascii=False) + "\n"
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(text)
    print(text, end="")
