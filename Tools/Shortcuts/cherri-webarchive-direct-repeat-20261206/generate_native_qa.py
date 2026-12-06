#!/usr/bin/env python3
"""Read-only native QA for exactly two existing synthetic Notes fixtures.
No Notebook intent, no production ledger, no Notes mutation, no notification.
Run on the dedicated Mac QA account only.
"""
import copy,importlib.util,plistlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("candidate",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
p=m.p
h,a=m.build()
header=plistlib.loads(json.loads(re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)',h)[1]).encode())
header["WFWorkflowName"]="Notebook Mac Direct Entity Export QA 20261206"
header["WFWorkflowTypes"]=[]
header["WFWorkflowTriggers"]=[]
header["WFWorkflowInputContentItemClasses"]=[]
header["WFWorkflowOutputContentItemClasses"]=["WFFileContentItem"]
header["WFWorkflowHasShortcutInputVariables"]=False
def locate(uid):
 return next(i for i,(_,q) in enumerate(a) if q.get("UUID")==uid)
act,t,r,v,att=p.act,p.tokens,p.r,p.var,p.attachment
find=copy.deepcopy(a[locate("25DCC958-DC51-53EB-B427-14981AF84EE6")])
findref=p.ref(find[1]["UUID"],"Current Notes references")
folder={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Folder","PropertyUserInfo":"folder","Type":"WFPropertyVariableAggrandizement"}]}
title={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Name","PropertyUserInfo":"title","Type":"WFPropertyVariableAggrandizement"}]}
qa="Read-only synthetic inventory"
arr="Exact synthetic QA entries"
out=[find,act("nothing","QA empty selection"),act("setvariable","QA initialize selection",WFInput=att(r("QA empty selection")),WFVariableName=arr),
act("repeat.each",qa,GroupingIdentifier=p.uid(qa+" group"),WFControlFlowMode=0,WFInput=att(findref)),
act("gettext","QA fixture title",WFTextActionText=t(title)),
act("gettext","QA fixture folder",WFTextActionText=t(folder)),
p.condition("QA exact fixture folder",r("QA fixture folder"),4,WFConditionalActionString="Notebook Local QA 20261130")]
for n,slug in [("Notebook Local QA 01 — English","qa-text"),("Notebook Local QA 08 — PNG image","qa-png")]:
 label="QA exact "+slug
 def field(k,val):
  return {"WFItemType":0,"WFKey":t(k),"WFValue":t(val)}
 out.extend([p.condition(label,r("QA fixture title"),4,WFConditionalActionString=n),
 act("dictionary","QA entry "+slug,WFItems={"Value":{"WFDictionaryFieldValueItems":[field("index",v("Repeat Index")),field("exportBasename",slug)]},"WFSerializationType":"WFDictionaryFieldValue"}),
 act("appendvariable","QA select "+slug,WFInput=att(r("QA entry "+slug)),WFVariableName=arr),p.branch(label,2)])
out.extend([p.branch("QA exact fixture folder",2),act("repeat.each",qa+" end",GroupingIdentifier=p.uid(qa+" group"),WFControlFlowMode=2),
 act("count","QA exact fixture count",WFInput=att(v(arr)),WFCountType="Items"),
 act("gettext","QA count as text",WFTextActionText=t(r("QA exact fixture count"))),
 p.condition("QA exactly two fixtures",r("QA count as text"),4,WFConditionalActionString="2"),
 ("is.workflow.actions.getvariable",{"UUID":"EA7F2F96-606B-5C7E-BF14-B19031B2B317","WFVariable":att(v(arr))}),
 act("nothing","QA empty exported files"),
 act("setvariable","QA initialize exported files",WFInput=att(r("QA empty exported files")),WFVariableName="Batch files")])
# Reuse the exact shipping-candidate map and selection loop. No fixture body
# is read until a selected original Note passes the ordinal-membership check.
out+=copy.deepcopy(a[locate(p.uid("Empty reserved export map")):locate(p.uid("Last local export attempt"))])
# The selected source comes directly from the live native Note Repeat Item.
out+=copy.deepcopy(a[locate("9A0E5762-597E-5C80-A032-D7E490A1FC6B"):locate("6D28F40E-DBA6-5A07-ABB8-ABED3889D391")])
out += [act("appendvariable","QA retain exported archive",WFInput=att(p.ref("125EB4B2-106F-552B-8B05-7A269EE1604A","Name rich archive")),WFVariableName="Batch files"),
 p.branch("Original note is reserved",2),
 copy.deepcopy(a[locate(p.uid("Repeat original native Note entities end"))]),
 p.branch("QA exactly two fixtures",1),
 act("output","QA stop without exporting if fixtures differ",WFOutput=t("QA fixture mismatch; no Notes exported.")),
 p.branch("QA exactly two fixtures",2),
 act("getvariable","QA exported archives",WFVariable=att(v("Batch files")))]
m.validate(out)
xml=plistlib.dumps(header,fmt=plistlib.FMT_XML,sort_keys=False).decode()
source=f"native.workflow(native.plist({json.dumps(xml,ensure_ascii=False)}), exact: true)\n"+"\n".join(p.render(*x) for x in out)+"\n"
(D/"Notebook Mac Direct Entity Export QA 20261206.cherri").write_text(source,encoding="utf-8")
print("read-only QA actions",len(out))
