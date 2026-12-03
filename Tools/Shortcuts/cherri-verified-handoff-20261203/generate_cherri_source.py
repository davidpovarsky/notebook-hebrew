#!/usr/bin/env python3
"""Generate verified-file-handoff Notebook shortcut from the exact iPad-fix1 source.
The application remains authoritative for reservations, commit ACKs and recovery.
"""
import copy, hashlib, json, plistlib, re, uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"cherri-ipad-safe-20261203/Notebook Notes Sync.cherri"
EXPECTED="85e54e218cecfe6a83309928f908c294f3469dec236f391f3d132436bc85e952"
DIR=Path(__file__).resolve().parent
TARGET=DIR/"Notebook Notes Sync.cherri"
PATTERN=re.compile(r'native.action\("([^"]+)", parameters: native.plist\(("(?:\\.|[^"\\])*")\)\)')
NS=uuid.UUID("d95d7b1d-024b-4aa2-a76f-6cfa1e8197d1")

def uid(label):return str(uuid.uuid5(NS,label)).upper()
def read():
    raw=BASE.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXPECTED
    lines=raw.decode().splitlines()
    actions=[]
    for line in lines[1:]:
        m=PATTERN.fullmatch(line);assert m,line[:80]
        actions.append((m[1],plistlib.loads(json.loads(m[2]).encode())))
    assert len(actions)==123
    return lines[0],actions
def render(ident,params):
    xml=plistlib.dumps(params,fmt=plistlib.FMT_XML,sort_keys=False).decode()
    return f"native.action({json.dumps(ident)}, parameters: native.plist({json.dumps(xml,ensure_ascii=False)}))"
def ref(id,name):return {"Type":"ActionOutput","OutputUUID":id,"OutputName":name}
def var(name):return {"Type":"Variable","VariableName":name}
def attachment(v):return {"Value":v,"WFSerializationType":"WFTextTokenAttachment"}
def tokens(*parts):
    string="";refs={}
    for p in parts:
        if isinstance(p,dict):
            refs["{%d, 1}"%(len(string.encode("utf-16-le"))//2)]=p;string+="\ufffc"
        else:string+=p
    return {"Value":{"string":string,"attachmentsByRange":refs},"WFSerializationType":"WFTextTokenString"}
def act(ident,label,**p):
    return ("is.workflow.actions."+ident,{"UUID":uid(label),**p})
def r(label):return ref(uid(label),label)
def condition(label,value,code=100,**extras):
    return act("conditional",label,GroupingIdentifier=uid(label+" group"),WFControlFlowMode=0,
       WFConditionalLegacyComparisonBehavior=True,WFCondition=code,
       WFInput={"Type":"Variable","Variable":attachment(value)},**extras)
def branch(label,mode):
    return act("conditional",label+(" else" if mode==1 else " end"),
        GroupingIdentifier=uid(label+" group"),WFControlFlowMode=mode)
def fail(label,message):
    return [act("notification",label+" notify",WFNotificationActionTitle="Notebook Notes Sync",
                WFNotificationActionBody=message),
            act("output",label+" stop",WFOutput=tokens(message))]
def build():
    header,a=read()
    old=lambda i:copy.deepcopy(a[i])
    aid=lambda i:a[i][1]["UUID"]
    name=lambda i,n:ref(aid(i),n)
    folder=name(97,"exportFolder")
    prepared=name(11,"Prepare next batch")
    selected=name(95,"Selected entries")
    mdname=name(105,"markdownName")
    imagename=name(110,"imageName")
    descriptor=copy.deepcopy(a[11][1]["AppIntentDescriptor"])
    bridge=a[11][0]
    def heartbeat(label):
        return (bridge,{"UUID":uid(label),"AppIntentDescriptor":descriptor,"OpenWhenRun":False,
                        "action":"heartbeatSync","payload":tokens(prepared)})
    def save_read(label,value,filename):
        return [
          act("documentpicker.save",label+" save",WFAskWhereToSave=False,
              WFFileDestinationPath=tokens(filename),WFFolder=attachment(folder),
              WFInput=attachment(value),WFSaveFileOverwrite=True),
          act("documentpicker.open",label+" verified file",WFFile=attachment(folder),
              WFGetFilePath=tokens(filename),WFFileErrorIfNotFound=True,WFShowFilePicker=False),
          act("appendvariable",label+" collect",WFVariableName="Batch files",
              WFInput=attachment(r(label+" verified file")))]
    # All original outbound operation guards are preserved. Explain a blocked
    # reservation rather than silently finishing. Never release a prior claim.
    b=[old(i) for i in range(16)]
    b[0][1]["WFCommentActionText"]=(
      "Notebook 1.5.2 or later. Verified file handoff, December 3 2026. "
      "Notebook owns the durable checkpoint. Each selected export is saved and read back by its exact reserved filename; "
      "the app receives those files, not a folder listing. Heartbeats occur before export, every ten notes and before commit. "
      "The committed count changes only after durable ACK. If the app reports an interrupted run, stop the previous shortcut "
      "and confirm recovery in Notebook. No checkpoint reset. Keep the main name Notebook Notes Sync. "
      "PDFs requiring WebArchive are not supported by this fallback; preserve original Apple Notes.")
    b += [condition("Wait explanation",name(15,"nextActionText"),4,WFConditionalActionString="wait"),
          *fail("Wait explanation","Notebook is waiting for an existing sync or recovery. Stop any older run and use Resume / confirm interrupted-run recovery in Notebook."),
          branch("Wait explanation",2)]
    b += [old(i) for i in range(16,100)]
    b += [act("count","Expected Markdown count",Input=attachment(selected),WFCountType="Items"),
          act("nothing","Empty verified Markdown"),
          act("setvariable","Initialize verified Markdown",WFInput=attachment(r("Empty verified Markdown")),WFVariableName="Verified Markdown"),
          heartbeat("Start export heartbeat")]
    b += [old(i) for i in range(100,105)]
    # A genuinely blank note still needs one .md file. If a body has text
    # but Markdown conversion produced nothing, fail instead of importing a blank note.
    b += [condition("Markdown present",name(104,"Selected Markdown")),
          branch("Markdown present",1),
          act("gettext","Plain body check",WFTextActionText=tokens(a[104][1]["WFInput"]["Value"])),
          condition("Nonempty unconverted body",r("Plain body check")),
          *fail("Nonempty unconverted body","Notebook could not convert a nonempty note to Markdown. Nothing from this batch was acknowledged."),
          branch("Nonempty unconverted body",2),branch("Markdown present",2),
          act("gettext","Explicit Markdown text",WFTextActionText=tokens(name(104,"Selected Markdown"),"\n"))]
    b += [old(105)]
    md=old(106);md[1]["WFInput"]=attachment(r("Explicit Markdown text"));b.append(md)
    b += save_read("Markdown",name(106,"namedMarkdown"),mdname)
    b += [act("appendvariable","Collect verified Markdown count",WFVariableName="Verified Markdown",
              WFInput=attachment(r("Markdown verified file")))]
    b += [old(108),old(109)]
    # Never interpolate the image itself as a filename.
    b += [act("getitemname","Original attachment filename",WFInput=attachment(var("Repeat Item 2")))]
    image=old(110);image[1]["WFTextActionText"]=tokens(name(102,"Selected export basename"),"^",var("Repeat Index 2"),"-",r("Original attachment filename"));b.append(image)
    b += [old(111)]
    b += save_read("Image",name(111,"namedImage"),imagename)
    b += [old(113),
          act("math","Export heartbeat modulus",WFInput=attachment(var("Repeat Index")),WFMathOperation="…",
              WFScientificMathOperation="Modulus",WFScientificMathOperand=10),
          condition("Every tenth note",r("Export heartbeat modulus"),4,WFNumberValue=0),
          heartbeat("Periodic export heartbeat"),branch("Every tenth note",2),old(114)]
    b += [act("count","Verified Markdown count",Input=attachment(var("Verified Markdown")),WFCountType="Items"),
          condition("Complete Markdown batch",r("Verified Markdown count"),4,WFNumberValue=attachment(r("Expected Markdown count"))),
          heartbeat("Before commit heartbeat")]
    commit=old(117);commit[1]["files"]=attachment(var("Batch files"));b.append(commit)
    b += [old(118),old(119),
          act("detect.dictionary","Decode durable ACK",WFInput=attachment(name(117,"Commit selected batch"))),
          act("getvalueforkey","ACK progress",WFInput=attachment(r("Decode durable ACK")),WFDictionaryKey="progress",WFGetDictionaryValueType="Value"),
          act("getvalueforkey","ACK committed count",WFInput=attachment(r("ACK progress")),WFDictionaryKey="committedCount",WFGetDictionaryValueType="Value"),
          act("getvalueforkey","ACK total count",WFInput=attachment(r("ACK progress")),WFDictionaryKey="totalCount",WFGetDictionaryValueType="Value"),
          act("notification","Durable progress notification",WFNotificationActionTitle="Notebook Notes Sync",
              WFNotificationActionBody=tokens("Saved ",r("ACK committed count")," / ",r("ACK total count")," notes in Notebook.")),
          branch("Complete Markdown batch",1),
          *fail("Incomplete batch","Notebook export verification failed: missing Markdown files. No batch was acknowledged. Use interrupted-run recovery in Notebook."),
          branch("Complete Markdown batch",2)]
    b += [old(i) for i in range(120,123)]
    return header,b
def verify(header,actions):
    old_header,old=read()
    assert header==old_header
    assert len(actions)>123
    ids=set()
    stack=[]
    def refs(obj):
        if isinstance(obj,dict):
            if obj.get("Type")=="ActionOutput" and "OutputUUID" in obj:yield obj["OutputUUID"]
            for v in obj.values():yield from refs(v)
        if isinstance(obj,list):
            for v in obj:yield from refs(v)
    for ident,p in actions:
        missing=set(refs(p))-ids
        assert not missing,(ident,missing)
        if "UUID" in p:
            assert p["UUID"] not in ids;ids.add(p["UUID"])
        if "WFControlFlowMode" in p:
            group=p["GroupingIdentifier"];mode=p["WFControlFlowMode"]
            if mode==0:stack.append(group)
            elif mode==1:assert stack[-1]==group
            elif mode==2:assert stack.pop()==group
    assert not stack
    byuuid={p.get("UUID"):(i,p) for i,p in actions if p.get("UUID")}
    for i in range(1,100):
        ident,p=old[i]
        if p.get("UUID"):assert byuuid[p["UUID"]]==old[i],i
    # Preserve terminal actions without alteration.
    assert actions[-3:]==old[-3:]
    bridge=[p for i,p in actions if i.endswith(".AppleNotesSyncIntent")]
    ops=[p["action"] for p in bridge]
    assert ops.count("heartbeatSync")==3
    assert ops.count("commitSync")==ops.count("continueSync")==1
    assert ops.count("acknowledgeChanges")==3
    commit=next(p for p in bridge if p["action"]=="commitSync")
    assert commit["files"]==attachment(var("Batch files"))
    assert commit["payload"]==old[117][1]["payload"]
    assert byuuid[old[119][1]["UUID"]]==old[119]
    assert all(p["payload"]==old[117][1]["payload"] for p in bridge if p["action"]=="heartbeatSync")
    assert not any(i=="is.workflow.actions.file.getfoldercontents" for i,p in actions)
    assert not any("com.apple.webarchive" in str(p) for i,p in actions)
    reads=[p for i,p in actions if i=="is.workflow.actions.documentpicker.open"]
    assert len(reads)==2 and all(p["WFFileErrorIfNotFound"] and not p["WFShowFilePicker"] for p in reads)
    saves=[p for i,p in actions if i=="is.workflow.actions.documentpicker.save"]
    assert len(saves)==2 and all(p["WFSaveFileOverwrite"] for p in saves)
    for s,rp in zip(saves,reads):
        assert s["WFFileDestinationPath"]==rp["WFGetFilePath"]
        assert s["WFFolder"]==rp["WFFile"]
    append=[p for i,p in actions if i=="is.workflow.actions.appendvariable" and p.get("WFVariableName")=="Batch files"]
    assert len(append)==2
    assert {p["WFInput"]["Value"]["OutputUUID"] for p in append}=={p["UUID"] for p in reads}
    return {"status":"PASS","actions":len(actions),"originalActions":123,
            "exactFilenameSaveReadPairs":2,"heartbeatSites":3,"danglingReferences":0,
            "commitEnvelopePreserved":True,"nativeExecution":"NOT_RUN"}
if __name__=="__main__":
    header,actions=build()
    receipt=verify(header,actions)
    result=header+"\n"+"\n".join(render(*x) for x in actions)+"\n"
    TARGET.write_text(result)
    receipt["sourceSHA256"]=hashlib.sha256(result.encode()).hexdigest()
    print(json.dumps(receipt,indent=2))
