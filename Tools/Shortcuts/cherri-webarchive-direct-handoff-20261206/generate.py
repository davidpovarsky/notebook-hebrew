#!/usr/bin/env python3
"""Use the tested direct native WebArchive -> named IntentFile handoff.
No extra file staging or user folder grant; durable commit stays in Notebook.
"""
import copy, importlib.util, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("direct_repeat",D.parent/"cherri-webarchive-direct-repeat-20261206"/"generate.py")
base=importlib.util.module_from_spec(S);S.loader.exec_module(base)
p=base.p
REMOVE={
"77E076E7-9177-5353-9EB3-2B5F48D49C8C", # obsolete checkpoint folder; ledger is app-owned
"F0AEC350-11BF-5C81-9835-F090095DA2E4", # batch ID used only for staging directory
"0A5441C6-1DB6-5012-956D-9DDA7A96DC53", # create staging directory
"9C260E3D-AA66-5FC2-AB71-F1F583172B7B", # diagnostic marker text
"86D47779-7332-54BB-8081-DBDDB1219CE5", # diagnostic marker save
"6D28F40E-DBA6-5A07-ABB8-ABED3889D391", # save archive
"71B8C7D6-8867-5771-B8A5-5538C788B952", # reopen archive
}
APPEND="C01EC69F-1EEE-52C9-A115-B2A267E86961"
NAMED="125EB4B2-106F-552B-8B05-7A269EE1604A"
def build():
 h,old=base.build()
 assert len(old)==179
 assert REMOVE <= {q.get("UUID") for _,q in old}
 a=copy.deepcopy([(i,q) for i,q in old if q.get("UUID") not in REMOVE])
 q=next(q for _,q in a if q.get("UUID")==APPEND)
 q["WFInput"]=p.attachment(p.ref(NAMED,"Name rich archive"))
 base.validate(a)
 # Every other action, including connection, guard, heartbeat, commit and
 # continuation, remains identical to the previous generated candidate.
 assert len(a)==172
 assert not any("documentpicker" in i or i.endswith(".file.createfolder") for i,_ in a)
 for i,q in old:
  if q.get("UUID") not in REMOVE|{APPEND}:
   assert (i,q) in a
 return h,a
if __name__=="__main__":
 h,a=build()
 f=D/"Notebook Notes Sync.cherri"
 f.write_text(h+"\n"+"\n".join(p.render(*x) for x in a)+"\n",encoding="utf-8")
 print(json.dumps({"actions":len(a),"sourceSHA256":hashlib.sha256(f.read_bytes()).hexdigest(),"nativeFullWorkflow":"NOT_RUN","nativeDataPathQA":"MAC2_TWO_SYNTHETIC_NOTES_PASS"}))
