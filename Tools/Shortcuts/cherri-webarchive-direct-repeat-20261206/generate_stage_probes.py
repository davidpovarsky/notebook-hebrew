#!/usr/bin/env python3
"""Native stage diagnostics, strictly scoped to a known synthetic fixture.
Different carriers are independent workflows so a native error cannot hide the next result.
No mutation of Apple Notes, no app intent, no production ledger.
"""
import copy,importlib.util,plistlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("candidate",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
p=m.p
h,a=m.build()
header=plistlib.loads(json.loads(re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)',h)[1]).encode())
header["WFWorkflowTypes"]=[]
header["WFWorkflowTriggers"]=[]
header["WFWorkflowInputContentItemClasses"]=[]
header["WFWorkflowHasShortcutInputVariables"]=False
header["WFWorkflowOutputContentItemClasses"]=["WFStringContentItem"]
act,t,r,v,att=p.act,p.tokens,p.r,p.var,p.attachment
find=copy.deepcopy(next(x for x in a if x[1].get("UUID")=="25DCC958-DC51-53EB-B427-14981AF84EE6"))
findref=p.ref(find[1]["UUID"],"Current Notes references")
title={**v("Repeat Item"),"Aggrandizements":[{"PropertyName":"Name","PropertyUserInfo":"title","Type":"WFPropertyVariableAggrandizement"}]}
for mode in ("inventory","direct","index","map"):
 name="Notebook QA 1206 "+mode
 q=copy.deepcopy(header);q["WFWorkflowName"]=name
 loop="Stage fixture scan"
 out=[find,act("nothing","Stage initialize indices"),act("setvariable","Stage index list",WFInput=att(r("Stage initialize indices")),WFVariableName="QA indices"),
      act("repeat.each",loop,GroupingIdentifier=p.uid(loop+" group"),WFControlFlowMode=0,WFInput=att(findref)),
      act("gettext","Stage fixture title",WFTextActionText=t(title)),
      p.condition("Stage exact title",r("Stage fixture title"),4,WFConditionalActionString="Notebook Local QA 08 — PNG image"),
      act("appendvariable","Stage select ordinal",WFInput=att(v("Repeat Index")),WFVariableName="QA indices")]
 if mode=="direct":
  out.extend([act("gettypeaction","Stage direct archive",WFInput=att(v("Repeat Item")),WFFileType="com.apple.webarchive"),
              act("detect.images","Stage direct images",WFInput=att(r("Stage direct archive"))),
              act("count","Stage direct image count",Input=att(r("Stage direct images")),WFCountType="Items"),
              act("gettext","Stage direct result",WFTextActionText=t("DIRECT_IMAGE_COUNT=",r("Stage direct image count"))),
              act("output","Stage direct finish",WFOutput=att(r("Stage direct result")))])
 out.extend([p.branch("Stage exact title",2),act("repeat.each",loop+" end",GroupingIdentifier=p.uid(loop+" group"),WFControlFlowMode=2),
      act("count","Stage matched count",Input=att(v("QA indices")),WFCountType="Items"),
      act("gettext","Stage count result",WFTextActionText=t(r("Stage matched count")))])
 if mode=="inventory":
  out.append(act("gettext","Stage inventory result",WFTextActionText=t("MATCH_COUNT=",r("Stage count result"))))
 elif mode in ("index","map"):
  out.extend([p.condition("Stage exactly one fixture",r("Stage count result"),4,WFConditionalActionString="1"),
      act("getitemfromlist","Stage selected ordinal",WFInput=att(v("QA indices")),WFItemSpecifier="First Item"),
      act("gettext","Stage ordinal as text",WFTextActionText=t(r("Stage selected ordinal")))])
  if mode=="index":
   out.extend([act("getitemfromlist","Stage indexed note",WFInput=att(findref),WFItemSpecifier="Item At Index",WFItemIndex=att(r("Stage selected ordinal"))),
      act("gettypeaction","Stage indexed archive",WFInput=att(r("Stage indexed note")),WFFileType="com.apple.webarchive"),
      act("detect.images","Stage indexed images",WFInput=att(r("Stage indexed archive"))),
      act("count","Stage indexed image count",Input=att(r("Stage indexed images")),WFCountType="Items"),
      act("gettext","Stage indexed result",WFTextActionText=t("INDEX_IMAGE_COUNT=",r("Stage indexed image count"))),
      act("output","Stage indexed finish",WFOutput=att(r("Stage indexed result")))])
  else:
   out.extend([act("dictionary","Stage empty map",WFItems={"Value":{"WFDictionaryFieldValueItems":[]},"WFSerializationType":"WFDictionaryFieldValue"}),
      act("setvalueforkey","Stage map ordinal",WFDictionary=att(r("Stage empty map")),WFDictionaryKey=t(r("Stage ordinal as text")),WFDictionaryValue=t("qa-png")),
      act("getvalueforkey","Stage read map",WFInput=att(r("Stage map ordinal")),WFDictionaryKey=t(r("Stage ordinal as text")),WFGetDictionaryValueType="Value"),
      act("gettext","Stage map result",WFTextActionText=t("MAP_VALUE=",r("Stage read map"))),
      act("output","Stage map finish",WFOutput=att(r("Stage map result")))])
  out.append(p.branch("Stage exactly one fixture",2))
  out.append(act("gettext","Stage fixture failure",WFTextActionText=t("FIXTURE_MATCH_COUNT=",r("Stage count result"))))
 else:
  out.append(act("gettext","Stage direct no fixture",WFTextActionText=t("FIXTURE_NOT_FOUND")))
 m.validate(out)
 xml=plistlib.dumps(q,fmt=plistlib.FMT_XML,sort_keys=False).decode()
 source=f"native.workflow(native.plist({json.dumps(xml,ensure_ascii=False)}), exact: true)\n"+"\n".join(p.render(*x) for x in out)+"\n"
 (D/(name+".cherri")).write_text(source,encoding="utf-8")
 print(name,len(out))
