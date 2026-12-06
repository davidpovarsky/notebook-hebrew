#!/usr/bin/env python3
"""Preserve the native Note entity by exporting Repeat Item from Find Notes.
The app's reserved ordinal -> opaque basename map is only a selector into the
same inventory, never a durable identity. No text fallback or false ACK.
"""
import copy, importlib.util, json, hashlib
from pathlib import Path
DIRECTORY=Path(__file__).resolve().parent
BASE=DIRECTORY.parent/"cherri-webarchive-native-v3-20261206"/"generate.py"
SPEC=importlib.util.spec_from_file_location("native_v3",BASE)
native=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(native)
p=native.p
MAP="Notebook reserved export names"
def build():
    header,old=native.build()
    actions=copy.deepcopy(old)
    assert len(actions)==164
    def index(label):
        return next(i for i,(_,v) in enumerate(actions) if v.get("UUID")==p.uid(label))
    start=next(i for i,(_,q) in enumerate(actions) if q.get("UUID")=="47B826F2-1D77-5B84-A200-54185E9BD9D3")
    end=next(i for i,(_,q) in enumerate(actions) if q.get("UUID")=="708F3C72-37DC-575E-80CA-58297BA07617")
    # A separate metadata-only loop builds a map; no Note goes through a
    # dictionary, list indexing action or text conversion on its export path.
    original=actions[start:end+1]
    assert len(original)==12
    assert original[1][1]["WFDictionaryKey"]=="index"
    assert original[2][1]["WFDictionaryKey"]=="exportBasename"
    assert original[3][0].endswith(".getitemfromlist")
    assert original[4][1]["WFFileType"]=="com.apple.webarchive"
    act,t,r,v,att=p.act,p.tokens,p.r,p.var,p.attachment
    note_ref=original[3][1]["WFInput"]["Value"]
    folder=original[7][1]["WFFolder"]
    index_ref=p.ref(original[1][1]["UUID"],"Selected index")
    basename_ref=p.ref(original[2][1]["UUID"],"Selected export basename")
    name_lookup="Reserved basename for original note"
    map_loop="Build reserved export name map"
    note_loop="Repeat original native Note entities"
    empty=act("dictionary","Empty reserved export map",
              WFItems={"Value":{"WFDictionaryFieldValueItems":[]},"WFSerializationType":"WFDictionaryFieldValue"})
    mapping=[
      empty,
      act("setvariable","Initialize reserved export map",WFInput=att(r("Empty reserved export map")),WFVariableName=MAP),
      act("repeat.each",map_loop,GroupingIdentifier=p.uid(map_loop+" group"),WFControlFlowMode=0,WFInput=original[0][1]["WFInput"]),
      original[1],original[2],
      act("gettext","Reserved ordinal text",WFTextActionText=t(index_ref)),
      act("setvalueforkey","Map reserved ordinal to basename",WFDictionary=att(v(MAP)),WFDictionaryKey=t(r("Reserved ordinal text")),WFDictionaryValue=t(basename_ref)),
      act("setvariable","Retain reserved export map",WFInput=att(r("Map reserved ordinal to basename")),WFVariableName=MAP),
      act("repeat.each",map_loop+" end",GroupingIdentifier=p.uid(map_loop+" group"),WFControlFlowMode=2),
      act("getvalueforkey","Reserved ordinal keys",WFInput=att(v(MAP)),WFGetDictionaryValueType="All Keys"),
      act("text.combine","Combine reserved ordinal keys",text=att(r("Reserved ordinal keys")),WFTextSeparator="Custom",WFTextCustomSeparator="|"),
      act("gettext","Delimited reserved ordinals",WFTextActionText=t("|",r("Combine reserved ordinal keys"),"|")),
    ]
    scan=[
      act("repeat.each",note_loop,GroupingIdentifier=p.uid(note_loop+" group"),WFControlFlowMode=0,WFInput=att(note_ref)),
      act("gettext","Original note ordinal text",WFTextActionText=t(v("Repeat Index"))),
      p.condition("Original note is reserved",r("Delimited reserved ordinals"),99,WFConditionalActionString=t("|",r("Original note ordinal text"),"|")),
      act("getvalueforkey",name_lookup,WFInput=att(v(MAP)),WFDictionaryKey=t(r("Original note ordinal text")),WFGetDictionaryValueType="Value"),
    ]
    title={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Name","PropertyUserInfo":"title","Type":"WFPropertyVariableAggrandizement"}]}
    # Local-only breadcrumb in the existing staging folder, never included
    # in the app's Batch files. The marker remains if Apple's action aborts.
    marker=[
      act("gettext","Last local export attempt",WFTextActionText=t("Index: ",r("Original note ordinal text"),"\nReserved file: ",r(name_lookup),"\nNote: ",title,"\n")),
      act("documentpicker.save","Save local export attempt marker",WFInput=att(r("Last local export attempt")),WFFolder=folder,WFAskWhereToSave=False,WFFileDestinationPath="last-export-attempt.txt",WFSaveFileOverwrite=True),
    ]
    export=copy.deepcopy(original[4:11])
    export[0][1]["WFInput"]=att(v("Repeat Item"))
    export[1][1]["WFTextActionText"]=t(r(name_lookup),".rich.webarchive")
    updated=actions[:start]+mapping+scan+marker+export+[p.branch("Original note is reserved",2),act("repeat.each",note_loop+" end",GroupingIdentifier=p.uid(note_loop+" group"),WFControlFlowMode=2)]+actions[end+1:]
    # Maintain all prior non-export actions, protocol, triggers, outbound
    # guards, checkpoint and durable commit/continue ordering byte-exactly.
    assert updated[:start]==old[:start] and updated[-len(old[end+1:]):]==old[end+1:]
    assert len([1 for i,q in updated if i.endswith(".gettypeaction") and q.get("WFFileType")=="com.apple.webarchive"])==1
    assert not any(q.get("UUID")==original[3][1]["UUID"] for _,q in updated)
    validate(updated)
    return header,updated

def validate(actions):
    seen=set();stack=[]
    def refs(value):
        if isinstance(value,dict):
            if value.get("Type")=="ActionOutput":yield value["OutputUUID"]
            for x in value.values():yield from refs(x)
        elif isinstance(value,list):
            for x in value:yield from refs(x)
    for ident,q in actions:
        assert set(refs(q))<=seen,(ident,set(refs(q))-seen)
        if "UUID" in q:
            assert q["UUID"] not in seen;seen.add(q["UUID"])
        if "GroupingIdentifier" in q:
            key=(ident,q["GroupingIdentifier"]);mode=q["WFControlFlowMode"]
            if mode==0:stack.append(key)
            elif mode==1:assert stack[-1]==key
            elif mode==2:assert stack.pop()==key
    assert not stack
if __name__=="__main__":
    h,a=build()
    target=DIRECTORY/"Notebook Notes Sync.cherri"
    target.write_text(h+"\n"+"\n".join(p.render(*x) for x in a)+"\n",encoding="utf-8")
    print(json.dumps({"actions":len(a),"sourceSHA256":hashlib.sha256(target.read_bytes()).hexdigest(),"nativeExecution":"NOT_RUN"}))
