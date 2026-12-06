#!/usr/bin/env python3
"""Fence new connection and batch notifications from old installed automations."""
import copy,importlib.util,json
from pathlib import Path
DIRECTORY=Path(__file__).resolve().parent
BASE=DIRECTORY.parent/"cherri-webarchive-native-receive-20261206"/"generate.py"
SPEC=importlib.util.spec_from_file_location("native_receive",BASE)
native_receive=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(native_receive)
p=native_receive.p
PROBE_TITLES=("Notebook connection verification v3","בדיקת חיבור למחברת v3")
SYNC_TITLES=("Notebook sync request v3","בקשת סנכרון מחברת v3","Notes sync","סנכרון פתקים")
def build():
    header,old=native_receive.build()
    actions=copy.deepcopy(old)
    def index(label):
        return next(i for i,(_,v) in enumerate(actions) if v.get("UUID")==p.uid(label))
    title=p.r("Read Notebook notification title")
    i=index("Outside allowed Notebook notification title 0")
    j=index("Notebook linked content available")
    labels=[f"Outside allowed Notebook notification title {i}" for i in range(6)]
    actions[i:j]=[
        *(p.condition(label,title,5,WFConditionalActionString=value) for label,value in zip(labels,(*SYNC_TITLES,*PROBE_TITLES))),
        p.act("output","Ignore other Notebook notifications"),
        *(p.branch(label,2) for label in reversed(labels)),
    ]
    for i,accepted_title in enumerate(PROBE_TITLES):
        actions[index(f"Notebook connection check {i}")][1]["WFConditionalActionString"]=accepted_title
    assert len(actions)==164
    assert sum(1 for ident,_ in actions if ident.endswith(".AppleNotesNotificationIntent"))==1
    assert sum(1 for ident,v in actions if v.get("action")=="finishNotification")==2
    assert not any(v.get("WFConditionalActionString") in ("Notebook connection check","בדיקת חיבור למחברת") for _,v in actions)
    return header,actions
if __name__=="__main__":
    header,actions=build()
    (DIRECTORY/"Notebook Notes Sync.cherri").write_text(header+"\n"+"\n".join(p.render(*a) for a in actions)+"\n",encoding="utf-8")
    print(json.dumps({"actions":len(actions),"probeTitles":PROBE_TITLES,"syncTitles":SYNC_TITLES},ensure_ascii=False))
