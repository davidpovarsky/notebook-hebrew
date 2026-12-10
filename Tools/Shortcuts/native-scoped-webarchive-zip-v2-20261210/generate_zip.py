#!/usr/bin/env python3
"""QA-only: retain accepted scope and raw conversion; return one native ZIP."""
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
spec = importlib.util.spec_from_file_location("raw61", D.parent /
    "native-scoped-webarchive-export-20261210" / "generate_export.py")
raw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(raw)
g, p = raw.g, raw.p
NAME = "Notebook QA edd324e7 raw WebArchive ZIP v2"
ZIP_NAME = "Notebook QA edd324e7 raw WebArchive ZIP v2"
EXPECTED_NAMES = raw.EXPECTED_NAMES
PRIOR_GENERATOR_SHA256 = "4632e9499f92d8270a68ec4126b1bc9f61a2a80fa30c51cc3e7fc79e0ca68b59"
PROVENANCE_SHA256 = "2cd5187b662e65c17cb2fad32a45b24ede6395348ee8fe90b87a6212d5f90aef"

def build():
    assert hashlib.sha256((raw.D / "generate_export.py").read_bytes()).hexdigest() == PRIOR_GENERATOR_SHA256
    evidence = (D / "native-action-provenance.json").read_bytes()
    assert hashlib.sha256(evidence).hexdigest() == PROVENANCE_SHA256
    metadata = json.loads(evidence)["actions"]["is.workflow.actions.makezip"]
    assert metadata["metadata"]["actionClass"] == "WFMakeArchiveAction"
    assert metadata["encodingEvidence"]["outputName"] == "Archive"
    states = {q["key"]: q["singleStateClass"] for q in metadata["parameters"]}
    assert states["WFInput"] == "WFVariableParameterState"
    assert states["WFArchiveFormat"] == "WFArchiveFormatSubstitutableState"
    assert states["WFZIPName"] == "WFVariableStringParameterState"
    assert metadata["verification"]["WFVariableParameterState"]["attachment(variable)"] == "roundtrip"
    assert metadata["verification"]["WFArchiveFormatSubstitutableState"]["string"] == "roundtrip"
    header, original = raw.build()
    save_index = next(i for i, (identifier, _) in enumerate(original)
                      if identifier == "is.workflow.actions.documentpicker.save")
    assert save_index == 54
    out = copy.deepcopy(original[:save_index])
    out.append(g.act("makezip", "Archive the three scoped original WebArchive files",
                     WFInput=p.attachment(p.var("Batch files")),
                     WFArchiveFormat="zip", WFZIPName=ZIP_NAME))
    m = re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)', header)
    assert m
    workflow = plistlib.loads(json.loads(m[1]).encode())
    workflow["WFWorkflowName"] = NAME
    workflow["WFWorkflowOutputContentItemClasses"] = ["WFFileContentItem"]
    header = "native.workflow(native.plist(" + json.dumps(
        plistlib.dumps(workflow, fmt=plistlib.FMT_XML, sort_keys=False).decode(),
        ensure_ascii=False) + "), exact: true)"
    g.validate(out)
    assert len(out) == 55
    assert all(identifier.startswith("is.workflow.actions.") for identifier, _ in out)
    assert not any(identifier in {"is.workflow.actions.documentpicker.save",
        "is.workflow.actions.appendnote", "com.apple.mobilenotes.SharingExtension",
        "is.workflow.actions.runworkflow", "is.workflow.actions.openurl",
        "is.workflow.actions.base64encode", "is.workflow.actions.unzip"}
        or "AppleNotesSyncIntent" in identifier for identifier, _ in out)
    return header, out

if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions),
        "sourceSHA256": hashlib.sha256(data).hexdigest(),
        "expectedRawMembers": EXPECTED_NAMES, "nativeExecution": "NOT_RUN"},
        ensure_ascii=False))
