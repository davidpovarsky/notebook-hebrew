#!/usr/bin/env python3
"""Patch the exact signed 127-action SDK-checkpoint Cherri source for iPadOS.

Get File of Type com.apple.webarchive fails on some real Notes entities.
Avoid that mandatory conversion, preserve the canonical SDK checkpoint,
lease/ACK/outbox graph, and use the note directly for optional image discovery.
"""
from __future__ import annotations
import hashlib
import json
import plistlib
import re
from pathlib import Path

SHORTCUTS = Path(__file__).resolve().parents[1]
BASE = SHORTCUTS / "cherri-sdk-checkpoint-20261201/Notebook Notes Sync.cherri"
TARGET = Path(__file__).with_name("Notebook Notes Sync.cherri")
BASE_SHA = "56d6aefa56b5c53b9065024defc171a875009ced0dd2149b0037de4b6a0cb145"
PATTERN = re.compile(r'native.action\("([^"]+)", parameters: native.plist\(("(?:\\.|[^"\\])*")\)\)')
REMOVED = {"D9FF7EAD-A60F-549A-BB06-EFD492DAA14F", "E92BDC2C-F492-5E3B-8C13-5A6EE0BAE141",
           "F3A05957-04A2-5818-989C-1E402F2FFE3C", "01264291-E629-576F-8404-3698D5AC1463"}
IMAGE_ACTION = "9B84E830-5C21-5E4F-B14E-C2DBE9777056"

def parse(line: str):
    match = PATTERN.fullmatch(line)
    if match is None: raise ValueError("Invalid native Cherri action")
    return match.group(1), plistlib.loads(json.loads(match.group(2)).encode("utf-8"))

def make():
    raw=BASE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASE_SHA: raise ValueError("Shipped 127-action source was modified")
    lines=raw.decode("utf-8").splitlines()
    if len(lines)!=128: raise ValueError(f"Expected 127 actions, found {len(lines)-1}")
    prior=[]; output=[lines[0]]
    archive_note=None
    for line in lines[1:]:
        ident, params=parse(line)
        if params.get("UUID") == "D9FF7EAD-A60F-549A-BB06-EFD492DAA14F":
            if ident != "is.workflow.actions.gettypeaction" or params.get("WFFileType") != "com.apple.webarchive":
                raise ValueError("Unexpected archive action")
            archive_note=params["WFInput"]
        if params.get("UUID") in REMOVED: continue
        if params.get("UUID")==IMAGE_ACTION:
            if ident!="is.workflow.actions.detect.images" or archive_note is None:
                raise ValueError("Unexpected image detection")
            params["WFInput"]=archive_note
            encoded=json.dumps(plistlib.dumps(params,fmt=plistlib.FMT_XML,sort_keys=False).decode("utf-8"),ensure_ascii=False)
            line=f'native.action({json.dumps(ident)}, parameters: native.plist({encoded}))'
        output.append(line)
        prior.append(params.get("UUID"))
    if len(prior)!=123 or len({x for x in prior if x})!=len([x for x in prior if x]): raise ValueError("Unexpected count / duplicate UUID")
    compiled="\n".join(output)+"\n"
    if "com.apple.webarchive" in compiled: raise ValueError("Mandatory WebArchive conversion survived")
    return compiled

if __name__ == "__main__":
    result=make()
    TARGET.write_text(result,encoding="utf-8")
    print(json.dumps({"actions":123,"sha256":hashlib.sha256(result.encode()).hexdigest(),"path":str(TARGET)},ensure_ascii=False))
