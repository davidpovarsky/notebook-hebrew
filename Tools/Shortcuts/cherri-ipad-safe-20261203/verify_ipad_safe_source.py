#!/usr/bin/env python3
"""Review exact Cherri source and native unsigned compilation for iPad WebArchive regression."""
import argparse
import hashlib
import importlib.util
import json
import plistlib
from pathlib import Path

DIR=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("generator", DIR / "generate_cherri_source.py")
generator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

def check(artifact: Path):
    original=generator.BASE.read_text().splitlines()
    fixed=generator.TARGET.read_text().splitlines()
    assert generator.make()==generator.TARGET.read_text(), "Generated source mismatch"
    old=[generator.parse(line) for line in original[1:]]
    new=[generator.parse(line) for line in fixed[1:]]
    assert len(old)==127 and len(new)==123
    assert original[0]==fixed[0]
    removed=[(name,params) for name,params in old if params.get("UUID") in generator.REMOVED]
    assert len(removed)==4
    expected=[(name,params) for name,params in old if params.get("UUID") not in generator.REMOVED]
    rewired=[]
    for i,((prior_name,prior_params),(new_name,new_params)) in enumerate(zip(expected,new)):
        assert prior_name==new_name
        if prior_params.get("UUID")==generator.IMAGE_ACTION:
            assert new_name=="is.workflow.actions.detect.images"
            note=removed[0][1]["WFInput"]
            assert new_params["WFInput"]==note
            assert {k:v for k,v in prior_params.items() if k!="WFInput"}=={k:v for k,v in new_params.items() if k!="WFInput"}
            rewired.append(i)
        else:assert prior_params==new_params, "Non-image action mutated at %d"%i
    assert len(rewired)==1
    found={p.get("UUID") for _,p in new if p.get("UUID")}
    def references(x):
        if isinstance(x,dict):
            if x.get("Type")=="ActionOutput" and "OutputUUID" in x: yield x["OutputUUID"]
            for v in x.values():yield from references(v)
        elif isinstance(x,list):
            for v in x:yield from references(v)
    used=[u for _,p in new for u in references(p)]
    assert not generator.REMOVED.intersection(used), "Dangling removed WebArchive reference"
    assert not any("com.apple.webarchive" in str(p) for _,p in new)
    assert all(u in found for u in used), "Unresolved action output reference"
    actions=[name for name,_ in new]
    bridge=[p.get("action") for name,p in new if name=="com.davidpovarsky.NotebookHebrew.AppleNotesSyncIntent"]
    assert "checkpointSync" in bridge and "prepareSync" in bridge and "commitSync" in bridge and "continueSync" in bridge
    assert bridge.index("checkpointSync")<bridge.index("prepareSync")<bridge.index("commitSync")<bridge.index("continueSync")
    assert bridge.count("acknowledgeChanges")==3
    compiled=plistlib.loads(artifact.read_bytes())
    assert len(compiled["WFWorkflowActions"])==123
    assert compiled["WFWorkflowName"]=="Notebook Notes Sync"
    assert compiled["WFWorkflowActions"]==[dict(WFWorkflowActionIdentifier=name,WFWorkflowActionParameters=param) for name,param in new]
    return {"status":"PASS","baselineActions":127,"candidateActions":123,"removedActions":4,"rewiredImages":len(rewired),"unresolvedReferences":0,"compilerSemanticDiffs":0,"unsignedSHA256":hashlib.sha256(artifact.read_bytes()).hexdigest(),"sourceSHA256":hashlib.sha256(generator.TARGET.read_bytes()).hexdigest(),"physicaliPadAcceptance":"NOT_RUN"}

if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("artifact",type=Path);args=cli.parse_args()
    print(json.dumps(check(args.artifact),ensure_ascii=False,indent=2))
