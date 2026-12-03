#!/usr/bin/env python3
"""Fix2 diagnostic branch -> use original Notes body text when Markdown is absent.
Keep the precise per-file handoff, reservation fence, heartbeat and durable ACK.
"""
import copy, hashlib, importlib.util, json
from pathlib import Path

DIR=Path(__file__).resolve().parent
PARENT=DIR.parent/"cherri-verified-handoff-20261203"
EXPECTED="01cc1e40ea1103f9e18afa9512ae996dd0479df20f6b2d801532e4a9810a6319"
assert hashlib.sha256((PARENT/"Notebook Notes Sync.cherri").read_bytes()).hexdigest()==EXPECTED
spec=importlib.util.spec_from_file_location("fix2_generator", PARENT/"generate_cherri_source.py")
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)

def build():
    header,previous=p.build()
    assert len(previous)==160
    assert (header+"\n"+"\n".join(p.render(*a) for a in previous)+"\n").encode()==(PARENT/"Notebook Notes Sync.cherri").read_bytes()
    _,original=p.read()
    markdown=original[104][1]
    assert markdown["WFInput"]["Value"]["Aggrandizements"][0]["PropertyUserInfo"]=="body"
    body=copy.deepcopy(markdown["WFInput"]["Value"])
    markdown_ref=p.ref(markdown["UUID"],"Selected Markdown")
    a=p.act;t=p.tokens;r=p.r;v=p.var;att=p.attachment
    before=next(i for i,(_,q) in enumerate(previous) if q.get("UUID")==p.uid("Markdown present"))
    after=next(i for i,(_,q) in enumerate(previous) if q.get("UUID")==p.uid("Explicit Markdown text"))+1
    assert after>before
    # Count characters in concrete text rather than testing optional rich content.
    # Always produce a nonempty text carrier (newline) for blank notes. In the
    # fallback, use the exact same Body property, not the entire Notes entity.
    replace=[
      a("gettext","Materialized Markdown",WFTextActionText=t(markdown_ref)),
      a("count","Markdown characters",Input=att(r("Materialized Markdown")),WFCountType="Characters"),
      p.condition("Markdown text available",r("Markdown characters"),1000,WFNumberValue=0),
      a("gettext","Formatted export body",WFTextActionText=t(r("Materialized Markdown"),"\n")),
      a("setvariable","Use formatted export body",WFInput=att(r("Formatted export body")),WFVariableName="Export text"),
      p.branch("Markdown text available",1),
      a("gettext","Original body text",WFTextActionText=t(body)),
      a("gettext","Plain fallback export",WFTextActionText=t(r("Original body text"),"\n")),
      a("setvariable","Use plain fallback body",WFInput=att(r("Plain fallback export")),WFVariableName="Export text"),
      a("gettext","Fallback marker",WFTextActionText=t("1")),
      a("appendvariable","Track plain fallback",WFVariableName="Plain fallback notes",WFInput=att(r("Fallback marker"))),
      p.branch("Markdown text available",2),
      ("is.workflow.actions.gettext",{"UUID":p.uid("Explicit Markdown text"),"WFTextActionText":t(v("Export text"))})
    ]
    new=copy.deepcopy(previous[:before])+replace+copy.deepcopy(previous[after:])
    init=next(i for i,(_,q) in enumerate(new) if q.get("UUID")==p.uid("Start export heartbeat"))
    new[init:init]=[
      a("nothing","Empty plain fallback notes"),
      a("setvariable","Initialize plain fallback notes",WFInput=att(r("Empty plain fallback notes")),WFVariableName="Plain fallback notes")
    ]
    notify=next(i for i,(_,q) in enumerate(new) if q.get("UUID")==p.uid("Durable progress notification"))
    new[notify:notify]=[a("count","Plain fallback count",Input=att(v("Plain fallback notes")),WFCountType="Items")]
    new[notify+1][1]["WFNotificationActionBody"]=t(
      "Saved ",r("ACK committed count")," / ",r("ACK total count"),
      " notes in Notebook. Plain-text fallback or blank notes in this batch: ",r("Plain fallback count"),".")
    # The existing source/continuation/attachment contract verifier deliberately
    # checks all retained actions except the scoped export region.
    proof=p.verify(header,new)
    proof.update(fallback="Original Body property text",markdownCharacterCount=True,
                 nativeExecution="NOT_RUN",previousActions=len(previous))
    assert not any("could not convert a nonempty note" in str(q) for _,q in new)
    return header,new,proof
if __name__=="__main__":
    h,actions,receipt=build()
    s=h+"\n"+"\n".join(p.render(*a) for a in actions)+"\n"
    (DIR/"Notebook Notes Sync.cherri").write_text(s)
    receipt["sourceSHA256"]=hashlib.sha256(s.encode()).hexdigest()
    print(json.dumps(receipt,indent=2))
