#!/usr/bin/env python3
"""Complete exact transport requests using primitive JSON and the Notebook host.
Do not serialize an AppEntity into a second AppIntent parameter.
"""
import copy, importlib.util, json
from pathlib import Path
DIRECTORY = Path(__file__).resolve().parent
BASE = DIRECTORY.parent / "cherri-webarchive-typed-20261206" / "generate.py"
SPEC = importlib.util.spec_from_file_location("typed", BASE)
typed = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(typed)
p = typed.p

def build():
    header, original = typed.build()
    actions = copy.deepcopy(original)
    route = p.r("Read Notebook request JSON")
    descriptor = next(v["AppIntentDescriptor"] for ident,v in actions if ident.endswith(".AppleNotesSyncIntent"))
    # The named flag must contain plain text, not the native request object.
    i = next(i for i,(_,v) in enumerate(actions) if v.get("UUID")==p.uid("Keep Notebook notification request"))
    j = next(i for i,(_,v) in enumerate(actions) if v.get("UUID")==p.uid("Read Notebook request JSON"))
    assert j==i+1
    flag=actions.pop(i)
    flag[1]["WFInput"]=p.attachment(route)
    actions.insert(j,flag)
    changed=[]
    for i,(ident,params) in enumerate(actions):
        if ident.endswith(".iTorahBridgeIntent") and params.get("operation")=="complete":
            actions[i]=(descriptor["BundleIdentifier"]+".AppleNotesSyncIntent", {
                "UUID":params["UUID"], "AppIntentDescriptor":copy.deepcopy(descriptor),
                "OpenWhenRun":False, "action":"finishNotification", "payload":p.tokens(route)
            })
            changed.append(i)
    assert changed==[18,22,52,160], changed
    assert sum(1 for ident,v in actions if ident.endswith(".iTorahBridgeIntent"))==1
    return header, actions

if __name__=="__main__":
    header,actions=build()
    (DIRECTORY/"Notebook Notes Sync.cherri").write_text(header+"\n"+"\n".join(p.render(*a) for a in actions)+"\n",encoding="utf-8")
    print(json.dumps({"actions":len(actions),"primitiveReceipts":4}))
