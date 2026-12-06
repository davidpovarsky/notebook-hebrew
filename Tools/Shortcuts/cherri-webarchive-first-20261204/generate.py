#!/usr/bin/env python3
"""Compile archive-first inbound transport using the verified Fix3 source graph.
The source note entity (not its body) is the input witnessed by the physical
iPad export lab. Outbox, reservation, lease, ACK and continue are unchanged.
"""
import copy, importlib.util, json, hashlib, re
from pathlib import Path

DIR=Path(__file__).resolve().parent
BASE=DIR.parent/"cherri-markdown-fallback-20261203/generate_cherri_source.py"
spec=importlib.util.spec_from_file_location("fix3",BASE)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p=m.p
def build():
    header,old,_=m.build()
    a=copy.deepcopy(old)
    assert len(a)==167
    assert a[113][0].endswith("getitemfromlist")
    assert a[151][1]["action"]=="commitSync" and a[153][1]["action"]=="continueSync"
    a[0][1]["WFCommentActionText"]="Notebook archive-first sync v1. Requires the matching Notebook app. Original Apple Notes are never changed by inbound export. The app owns receipts and progress. If a source cannot export WebArchive, the batch stays unacknowledged; never silently substitute plain text."
    fields=a[10][1]["WFItems"]["Value"]["WFDictionaryFieldValueItems"]
    fields.append({"WFItemType":0,"WFKey":p.tokens("captureFormat"),"WFValue":p.tokens("webarchive-v1")})
    act,t,ref,att=p.act,p.tokens,p.ref,p.attachment
    def oldref(index,label):return ref(a[index][1]["UUID"],label)
    selected=oldref(113,"Selected Notes reference")
    name=oldref(112,"Selected export basename")
    folder=oldref(101,"exportFolder")
    archive=act("gettypeaction","Export whole note archive",WFInput=att(selected),WFFileType="com.apple.webarchive")
    filename=act("gettext","Rich archive filename",WFTextActionText=t(name,".rich.webarchive"))
    named=act("setitemname","Name rich archive",WFInput=att(p.r("Export whole note archive")),WFName=t(p.r("Rich archive filename")))
    save=act("documentpicker.save","Save rich archive",WFInput=att(p.r("Name rich archive")),WFFolder=att(folder),
             WFAskWhereToSave=False,WFFileDestinationPath=t(p.r("Rich archive filename")),WFSaveFileOverwrite=True)
    read=act("documentpicker.open","Read rich archive",WFFile=att(folder),WFGetFilePath=t(p.r("Rich archive filename")),WFFileErrorIfNotFound=True,WFShowFilePicker=False)
    collect=act("appendvariable","Collect rich archive",WFVariableName="Batch files",WFInput=att(p.r("Read rich archive")))
    # Reserve and process exactly the selected note references. Do not coerce
    # images or Markdown, and do not emit success/failure notification banners.
    b=a[:104]+[a[109]]+a[110:114]+[archive,filename,named,save,read,collect,a[145],a[147]]+a[150:154]+a[164:167]
    b=[x for x in b if x[0]!="is.workflow.actions.notification"]
    # Durable app commit itself rejects missing/extra exports; remove the old
    # untrusted numeric conditional and all lossy inbound conversion steps.
    seen=set();stack=[]
    def refs(value):
        if isinstance(value,dict):
            if value.get("Type")=="ActionOutput":yield value["OutputUUID"]
            for v in value.values():yield from refs(v)
        elif isinstance(value,list):
            for v in value:yield from refs(v)
    for ident,params in b:
        assert set(refs(params))<=seen,(ident,set(refs(params))-seen)
        if "UUID" in params:
            assert params["UUID"] not in seen
            seen.add(params["UUID"])
        mode=params.get("WFControlFlowMode")
        if "GroupingIdentifier" in params:
            key=(ident,params["GroupingIdentifier"])
            if mode==0:stack.append(key)
            elif mode==1:assert stack[-1]==key
            elif mode==2:assert stack.pop()==key
    assert not stack
    assert sum(1 for ident,params in b if ident.endswith("gettypeaction") and params.get("WFFileType")=="com.apple.webarchive")==1
    assert not any(params.get("WFCondition")==1000 for _,params in b)
    return header,b

if __name__=="__main__":
    h,a=build()
    target=DIR/"Notebook Notes Sync.cherri"
    target.write_text(h+"\n"+"\n".join(p.render(*x) for x in a)+"\n")
    print(json.dumps({"actions":len(a),"sourceSHA256":hashlib.sha256(target.read_bytes()).hexdigest(),"transport":"webarchive-v1","nativeExecution":"NOT_RUN"}))
