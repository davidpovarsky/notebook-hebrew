#!/usr/bin/env python3
"""Exercise every manual-path production action on the isolated Mac QA app.
Only iOS-only notification branches are removed. Never use on a personal library.
"""
import copy,importlib.util,plistlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("handoff",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
p=m.p
h,a=m.build()
header=plistlib.loads(json.loads(re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)',h)[1]).encode())
name="Notebook QA 1207 full manual"
header.update(WFWorkflowName=name,WFWorkflowTriggers=[],WFWorkflowHasShortcutInputVariables=False)
assert a[36][1]["action"]=="checkpointSync" and a[52][1]["action"]=="finishNotification" and a[169][1]["action"]=="finishNotification"
out=[p.act("gettext","QA empty manual request",WFTextActionText=p.tokens("")),p.act("setvariable","QA initialize manual request",WFInput=p.attachment(p.r("QA empty manual request")),WFVariableName="Notebook sync request JSON")]
out+=copy.deepcopy(a[36:51]+a[54:168]+a[171:])
for n,(ident,q) in enumerate(out):
 if ident.endswith(".AppleNotesSyncIntent"):
  ident="com.davidpovarsky.NotebookHebrew.NativeQA0606.AppleNotesSyncIntent"
  q["AppIntentDescriptor"]["BundleIdentifier"]="com.davidpovarsky.NotebookHebrew.NativeQA0606"
  q["AppIntentDescriptor"]["Name"]="Notebook Native QA 0606"
  out[n]=(ident,q)
assert all("finishNotification"!=q.get("action") for _,q in out)
assert not any("AppleNotesNotificationIntent" in i for i,_ in out)
m.base.validate(out)
xml=plistlib.dumps(header,fmt=plistlib.FMT_XML,sort_keys=False).decode()
(D/(name+".cherri")).write_text(f"native.workflow(native.plist({json.dumps(xml,ensure_ascii=False)}), exact: true)\n"+"\n".join(p.render(*x) for x in out)+"\n",encoding="utf-8")
print("manual QA actions",len(out))
