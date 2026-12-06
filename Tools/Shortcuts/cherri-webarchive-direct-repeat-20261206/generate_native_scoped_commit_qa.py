#!/usr/bin/env python3
"""Isolated current-source Mac app and two known synthetic Notes only.
Exercise exact current prepare, reserve, export, commit and continue actions
without Shortcuts filesystem staging. Never target the normal Notebook app.
"""
import copy,importlib.util,plistlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("candidate",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
p=m.p
h,a=m.build()
header=plistlib.loads(json.loads(re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)',h)[1]).encode())
name="Notebook QA 1206 scoped commit"
header.update(WFWorkflowName=name,WFWorkflowTypes=[],WFWorkflowTriggers=[],WFWorkflowInputContentItemClasses=[],WFWorkflowHasShortcutInputVariables=False,WFWorkflowOutputContentItemClasses=["WFStringContentItem"])
act,t,r,v,att=p.act,p.tokens,p.r,p.var,p.attachment
original=copy.deepcopy(a)
title={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Name","PropertyUserInfo":"title","Type":"WFPropertyVariableAggrandizement"}]}
folder={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Folder","PropertyUserInfo":"folder","Type":"WFPropertyVariableAggrandizement"}]}
loop="QA inventory original metadata"
out=[original[37],original[38]]
# Native Find Notes predicate, before any Note is transferred to the QA app.
# NoteEntity toolkit declares WFCompoundType 0=Any, 1=All.
original[38][1]["WFContentItemFilter"]={
 "Value":{"WFActionParameterFilterPrefix":1,"WFContentPredicateBoundedDate":False,
 "WFActionParameterFilterTemplates":[{"Property":"Name","Operator":4,"Values":{"String":n},"Removable":True} for n in ("Notebook Local QA 01 — English","Notebook Local QA 08 — PNG image")]},
 "WFSerializationType":"WFContentPredicateTableTemplate"}
original[38][1]["WFCompoundType"]="0"
out.extend([act("count","Scoped inventory count",Input=att(p.ref(original[38][1]["UUID"],"Scoped Find Notes")),WFCountType="Items"),
act("gettext","Scoped count text",WFTextActionText=t(r("Scoped inventory count"))),
p.condition("Native filter exact",r("Scoped count text"),4,WFConditionalActionString="2")])
for var in ["QA metadata","QA ordinals"]:
 out.extend([act("nothing","Empty "+var),act("setvariable","Initialize "+var,WFInput=att(r("Empty "+var)),WFVariableName=var)])
out.extend([act("repeat.each",loop,GroupingIdentifier=p.uid(loop+" group"),WFControlFlowMode=0,WFInput=original[39][1]["WFInput"]),
 act("gettext","QA title",WFTextActionText=t(title)),act("gettext","QA folder",WFTextActionText=t(folder)),
 p.condition("QA fixture folder",r("QA folder"),4,WFConditionalActionString="Notebook Local QA 20261130"),
 p.condition("QA title is English",r("QA title"),4,WFConditionalActionString="Notebook Local QA 01 — English"),
 act("gettext","QA English selected",WFTextActionText=t("yes")),
 p.branch("QA title is English",1),
 p.condition("QA title is PNG",r("QA title"),4,WFConditionalActionString="Notebook Local QA 08 — PNG image"),
 act("gettext","QA PNG selected",WFTextActionText=t("yes")),p.branch("QA title is PNG",1),act("gettext","QA other",WFTextActionText=t("no")),
 p.branch("QA title is PNG",2),p.branch("QA title is English",2),
 p.condition("QA is selected",r("QA title is English"),4,WFConditionalActionString="yes"),
 original[40],original[41],act("appendvariable","Append QA metadata",WFInput=att(r("Metadata record") if False else p.ref(original[41][1]["UUID"],"Metadata JSON record")),WFVariableName="QA metadata"),
 act("appendvariable","Append original ordinal",WFInput=att(v("Repeat Index")),WFVariableName="QA ordinals"),
 p.branch("QA is selected",2),p.branch("QA fixture folder",2),
 act("repeat.each",loop+" end",GroupingIdentifier=p.uid(loop+" group"),WFControlFlowMode=2)])
# IF result is addressed by its end action, not the opening condition.
for ident,q in out:
 if q.get("UUID")==p.uid("QA is selected"):
  q["WFInput"]["Variable"]=att(p.ref(p.branch("QA title is English",2)[1]["UUID"],"If Result"))
# Confirm exactly two fixtures before preparing any write.
out.extend([act("count","QA metadata count",Input=att(v("QA metadata")),WFCountType="Items"),act("gettext","QA count text",WFTextActionText=t(r("QA metadata count"))),
 p.condition("QA count exact",r("QA count text"),4,WFConditionalActionString="2")])
join=original[43];join[1]["text"]=att(v("QA metadata"))
prepare=original[45]
prepare[1]["WFItems"]["Value"]["WFDictionaryFieldValueItems"]=[x for x in prepare[1]["WFItems"]["Value"]["WFDictionaryFieldValueItems"] if x["WFKey"]["Value"]["string"]!="triggerJSON"]
out.extend([join,original[44],prepare,*original[46:51],original[135],original[136],original[139],original[140],*original[142:147]])
# Reservation indices refer to the filtered synthetic inventory. Convert only
# numeric metadata ordinal to original Find Notes ordinal; do not subscript Note.
ix=act("getitemfromlist","QA original ordinal for reservation",WFInput=att(v("QA ordinals")),WFItemSpecifier="Item At Index",WFItemIndex=att(p.ref(original[145][1]["UUID"],"Selected index")))
out.append(ix)
original[148][1]["WFDictionaryKey"]=t(r("QA original ordinal for reservation"))
out.extend(original[148:158])
out.extend(original[160:163])
original[165][1]["WFInput"]=att(p.ref(original[162][1]["UUID"],"Name rich archive"))
out.extend([original[165],original[166],original[167],original[168],original[169],original[170],original[171],original[172],original[173],original[178],p.branch("QA count exact",1),act("gettext","QA fixture failure",WFTextActionText=t("FIXTURE_COUNT_MISMATCH")),p.branch("QA count exact",2)])
# All app operations are bound to the separate test app's bundle ID.
for i,(ident,q) in enumerate(out):
 if ident.endswith(".AppleNotesSyncIntent"):
  ident="com.davidpovarsky.NotebookHebrew.NativeQA0606.AppleNotesSyncIntent"
  q["AppIntentDescriptor"]["BundleIdentifier"]="com.davidpovarsky.NotebookHebrew.NativeQA0606"
  q["AppIntentDescriptor"]["Name"]="Notebook Native QA 0606"
  out[i]=(ident,q)
out.extend([p.branch("Native filter exact",1),act("gettext","Native filter rejected",WFTextActionText=t("NATIVE_FILTER_COUNT_MISMATCH")),p.branch("Native filter exact",2)])
m.validate(out)
xml=plistlib.dumps(header,fmt=plistlib.FMT_XML,sort_keys=False).decode()
source=f"native.workflow(native.plist({json.dumps(xml,ensure_ascii=False)}), exact: true)\n"+"\n".join(p.render(*x) for x in out)+"\n"
(D/(name+".cherri")).write_text(source,encoding="utf-8")
print("actions",len(out))
