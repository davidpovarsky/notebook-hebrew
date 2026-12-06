#!/usr/bin/env python3
"""Use a single host receiver, then return primitive route text for sync only."""
import copy,importlib.util,json
from pathlib import Path
DIRECTORY=Path(__file__).resolve().parent
BASE=DIRECTORY.parent/"cherri-webarchive-primitive-20261206"/"generate.py"
SPEC=importlib.util.spec_from_file_location("primitive",BASE)
primitive=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(primitive)
p=primitive.p

def build():
    header,old=primitive.build()
    actions=copy.deepcopy(old)
    def index(label):
        return next(i for i,(_,v) in enumerate(actions) if v.get("UUID")==p.uid(label))
    i=index("Receive Notebook sync notification")
    ident,params=actions[i]
    assert params["operation"]=="receive"
    desc=copy.deepcopy(params["AppIntentDescriptor"])
    desc["AppIntentIdentifier"]="AppleNotesNotificationIntent"
    actions[i]=(desc["BundleIdentifier"]+".AppleNotesNotificationIntent",{
        "UUID":params["UUID"],"AppIntentDescriptor":desc,"OpenWhenRun":False,"request":params["request"]
    })
    route=p.r("Receive Notebook sync notification")
    # Replace every reference to the deferred-property text projection with a direct String result.
    old_uuid=p.uid("Read Notebook request JSON")
    new_uuid=p.uid("Receive Notebook sync notification")
    def rewire(x):
        if isinstance(x,dict):
            if x.get("Type")=="ActionOutput" and x.get("OutputUUID")==old_uuid:
                x["OutputUUID"]=new_uuid;x["OutputName"]="Receive Notes sync notification"
            for v in x.values():rewire(v)
        elif isinstance(x,list):
            for v in x:rewire(v)
    for _,v in actions:rewire(v)
    remove=[index("Read Notebook request JSON"),index("Notebook connection check 0 answer"),index("Notebook connection check 1 answer")]
    for i in sorted(remove,reverse=True):del actions[i]
    assert len(actions)==160
    assert sum(1 for ident,_ in actions if ident.endswith(".AppleNotesNotificationIntent"))==1
    assert not any(ident.endswith(".iTorahBridgeIntent") for ident,_ in actions)
    assert sum(1 for ident,v in actions if v.get("action")=="finishNotification")==2
    return header,actions

if __name__=="__main__":
    header,actions=build()
    (DIRECTORY/"Notebook Notes Sync.cherri").write_text(header+"\n"+"\n".join(p.render(*a) for a in actions)+"\n",encoding="utf-8")
    print(json.dumps({"actions":len(actions),"singleNativeReceiver":True,"connectionCompleteActions":0}))
