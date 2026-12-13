#!/usr/bin/env python3
"""Render Sync174 with the original shipping generator and two proved native actions.

This writes Cherri source and review JSON only. The approved Cherri compiler
must produce the unsigned shortcut separately; this is not a plist compiler.
"""
import copy
import difflib
import hashlib
import importlib.util
import json
import plistlib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DIRECTORY = Path(__file__).resolve().parent
ORIGINAL = DIRECTORY.parent / "cherri-webarchive-direct-handoff-20261206"
EXPECTED_GENERATOR = "caa45b59bd9d4e05c0af02cd82ab5aa5ec8893831641355f72dc4a7a69eeb5b1"
EXPECTED_SOURCE = "1b4ed7c2a3356e0e8a545d0e1f7d16faf11d85562e92970ab773cdc2e00a7707"
EXPECTED_MATERIALIZATION = "93cad7872d410062d3b714f617588a66d05b5d64866ee8e33323d6c75fcada16"
EXPORT = "9A0E5762-597E-5C80-A032-D7E490A1FC6B"
ENCODE = "7FB1DC84-C10B-5580-83DC-5DC14A80B71E"
DECODE = "45ACCA91-2F99-5946-BD03-C6B498469AE9"
NAMED = "125EB4B2-106F-552B-8B05-7A269EE1604A"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

assert sha((ORIGINAL / "generate.py").read_bytes()) == EXPECTED_GENERATOR
SPEC = importlib.util.spec_from_file_location("shipping172", ORIGINAL / "generate.py")
shipping = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(shipping)

def source(header, actions):
    return (header + "\n" + "\n".join(shipping.p.render(*a) for a in actions) + "\n").encode()

def graph(header, actions):
    match = re.fullmatch(r'native\.workflow\(native\.plist\((".*")\), exact: true\)', header)
    assert match
    result = plistlib.loads(json.loads(match[1]).encode())
    result["WFWorkflowActions"] = [
        {"WFWorkflowActionIdentifier": ident, "WFWorkflowActionParameters": params}
        for ident, params in actions
    ]
    return result

def build():
    header, old = shipping.build()
    original_source = (ORIGINAL / "Notebook Notes Sync.cherri").read_bytes()
    assert sha(original_source) == EXPECTED_SOURCE
    assert source(header, old) == original_source and len(old) == 172
    carrier_bytes = (DIRECTORY / "MATERIALIZATION-ACTIONS.json").read_bytes()
    assert sha(carrier_bytes) == EXPECTED_MATERIALIZATION
    additions = json.loads(carrier_bytes)
    assert len(additions) == 2
    added = [(a["WFWorkflowActionIdentifier"], a["WFWorkflowActionParameters"]) for a in additions]
    assert [p["UUID"] for _, p in added] == [ENCODE, DECODE]
    assert all(i == "is.workflow.actions.base64encode" for i, _ in added)
    assert not {ENCODE, DECODE} & {p.get("UUID") for _, p in old}
    assert added[0][1]["WFInput"] == shipping.p.attachment(shipping.p.ref(EXPORT, "Export whole note archive"))
    assert added[0][1]["WFEncodeMode"] == added[0][1]["input"] == "Encode"
    assert added[0][1]["WFBase64LineBreakMode"] == "None"
    assert added[1][1]["WFInput"] == shipping.p.attachment(shipping.p.ref(ENCODE, "Encoded original rich archive"))
    assert added[1][1]["WFEncodeMode"] == "Decode"
    actions = copy.deepcopy(old)
    export_index = next(i for i, (_, p) in enumerate(actions) if p.get("UUID") == EXPORT)
    assert actions[export_index][0] == "is.workflow.actions.gettypeaction"
    assert actions[export_index][1]["WFFileType"] == "com.apple.webarchive"
    actions[export_index + 1:export_index + 1] = copy.deepcopy(added)
    named = next(p for _, p in actions if p.get("UUID") == NAMED)
    old_input = copy.deepcopy(named["WFInput"])
    assert old_input == shipping.p.attachment(shipping.p.ref(EXPORT, "Export whole note archive"))
    named["WFInput"] = shipping.p.attachment(shipping.p.ref(DECODE, "Materialized original rich archive"))
    shipping.base.validate(actions)
    assert len(actions) == 174
    inverse = copy.deepcopy(actions)
    del inverse[export_index + 1:export_index + 3]
    next(p for _, p in inverse if p.get("UUID") == NAMED)["WFInput"] = old_input
    assert inverse == old and source(header, inverse) == original_source
    notebook = lambda a: [(i, p) for i, p in a if i.startswith("com.davidpovarsky.")]
    assert notebook(actions) == notebook(old)
    assert all("QA." not in i and ".QA." not in json.dumps(p) for i, p in actions)
    return header, actions, old, {
        "status": "SOURCE_GRAPH_MATCH",
        "originalActions": 172, "candidateActions": 174,
        "insertedAfterOriginalIndex": export_index,
        "newIndices": [export_index + 1, export_index + 2],
        "modifiedOriginalUUID": NAMED, "modifiedParameterOnly": "WFInput",
        "allOriginalActionsRecoveredByExactInverse": True,
        "originalSourceRecoveredByteExactByInverse": True,
        "workflowHeaderUnchanged": True,
        "productionAppIntentDictionariesUnchanged": len(notebook(old)),
        "existingUUIDPresenceOrderAndControlGroupsPreserved": True,
        "danglingActionOutputReferences": 0,
        "nativeExecution": "NOT_RUN",
        "catalogChanged": False,
    }

if __name__ == "__main__":
    h, actions, old, proof = build()
    candidate = source(h, actions)
    expected = (json.dumps(graph(h, actions), ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    proof.update(sourceSHA256=sha(candidate), expectedGraphSHA256=sha(expected),
                 originalSourceSHA256=EXPECTED_SOURCE,
                 materializationActionsSHA256=sha((DIRECTORY / "MATERIALIZATION-ACTIONS.json").read_bytes()))
    delta = "".join(difflib.unified_diff(
        source(h, old).decode().splitlines(keepends=True),
        candidate.decode().splitlines(keepends=True),
        fromfile="Sync172/Notebook Notes Sync.cherri",
        tofile="Sync174/Notebook Notes Sync.cherri"))
    outputs = {
        "Notebook Notes Sync.cherri": candidate,
        "EXPECTED-GRAPH.json": expected,
        "SOURCE-GRAPH-COMPARISON.json": (json.dumps(proof, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode(),
        "SYNC172-TO174.diff": delta.encode(),
    }
    for name, raw in outputs.items():
        with (DIRECTORY / name).open("xb") as stream:
            stream.write(raw)
    print(json.dumps(proof, ensure_ascii=False, sort_keys=True))
