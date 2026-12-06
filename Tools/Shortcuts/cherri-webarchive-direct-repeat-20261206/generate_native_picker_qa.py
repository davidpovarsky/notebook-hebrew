#!/usr/bin/env python3
"""Native local-file proof using exact shipping save/read actions.
Only two pre-existing synthetic Notes; no app writes and no production data.
Supply a newly created dedicated local directory as Shortcut Input.
"""
import copy,importlib.util,plistlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("candidate",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
p=m.p
h,a=m.build()
header=plistlib.loads(json.loads(re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)',h)[1]).encode())
header["WFWorkflowName"]="Notebook QA 1206 picked file handoff"
header["WFWorkflowTypes"]=[]
header["WFWorkflowTriggers"]=[]
header["WFWorkflowInputContentItemClasses"]=[]
header["WFWorkflowHasShortcutInputVariables"]=False
header["WFWorkflowOutputContentItemClasses"]=["WFStringContentItem"]
def locate(uid):
 return next(i for i,(_,q) in enumerate(a) if q.get("UUID")==uid)
act,t,r,v,att=p.act,p.tokens,p.r,p.var,p.attachment
# Use the same two-fixture selection as the earlier observed native QA.
qa_header,qa_actions=None,None
old=(D/"Notebook Mac Direct Entity Export QA 20261206.cherri").read_text().splitlines()
out=[]
for l in old[1:]:
 k=re.fullmatch(r'native\.action\(("(?:[^"\\]|\\.)*"), parameters: native\.plist\((.*)\)\)',l)
 assert k
 out.append((json.loads(k[1]),plistlib.loads(json.loads(k[2]).encode())))
i=next(i for i,(_,q) in enumerate(out) if q.get("UUID")==p.uid("QA empty exported files"))
# The input folder is explicitly supplied by the isolated QA runner.
folder=copy.deepcopy(a[locate("0A5441C6-1DB6-5012-956D-9DDA7A96DC53")])
picker=act("file.select","Select isolated QA folder",SelectMultiple=False,WFPickingMode="Folders")
folder[1]["WFFolder"]=att(r("Select isolated QA folder"))
folder[1]["WFFilePath"]="NativeFileProof-1206"
out[i:i]=[picker,folder]
i=next(i for i,(_,q) in enumerate(out) if q.get("UUID")=="9A0E5762-597E-5C80-A032-D7E490A1FC6B")
j=next(i for i,(_,q) in enumerate(out) if q.get("UUID")==p.uid("QA retain exported archive"))
# Replace conversion-only section with exact production marker, conversion,
# naming, save, read and accumulation (without live heartbeat AppIntent).
out[i:j+1]=copy.deepcopy(a[locate(p.uid("Last local export attempt")):locate("1ECBE393-46C4-57AD-97DA-347DF3BFAEEB")])
# Return text count, not a potentially nonmaterialized multi-file CLI result.
out[-1:]=[
 act("count","QA saved archive count",Input=att(v("Batch files")),WFCountType="Items"),
 act("gettext","QA final receipt",WFTextActionText=t("SAVED_ARCHIVES=",r("QA saved archive count")))
]
m.validate(out)
xml=plistlib.dumps(header,fmt=plistlib.FMT_XML,sort_keys=False).decode()
source=f"native.workflow(native.plist({json.dumps(xml,ensure_ascii=False)}), exact: true)\n"+"\n".join(p.render(*x) for x in out)+"\n"
(D/"Notebook QA 1206 picked file handoff.cherri").write_text(source,encoding="utf-8")
print("actions",len(out))
