import datetime,hashlib,json,os,pathlib
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01")
r=json.loads((E/"LAUNCH-PROCESS.json").read_text())
assert r["appPID"]==48377 and not (E/"PHASE-RESULT.json").exists()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat(r["deadlineUTC"])
names=["UI-OBSERVATION-01.json","UI-OBSERVATION-02.json","UI-OBSERVATION-03.json","UI-OBSERVATION-04.json"]
proof=[{"path":str(E/n),"sha256":hashlib.sha256((E/n).read_bytes()).hexdigest()} for n in names]
inputs=[]
for p in sorted(E.glob("UI-INPUT-*-RESULT.json")):
 v=json.loads(p.read_text());assert v["AXError"]==0
 inputs.append({"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
assert len(inputs)==3
out={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":E.name,"appPID":48377,"completedOriginalNormalUIObservations":True,"observations":proof,"inputs":inputs,"observed":["Cold automatic Apple Notes destination and all three note rows before any Settings/ShowImported or other input","Cold initial folder already expanded; exactly three existing PDF,English,Hebrew note selections only","PDF screenshot shows four distinct readable fixture.pdf chips without overlap","English screenshot shows2x2 table with multiline firstcell and bold/italic/underline/blue link","Hebrew note opens with right-aligned mixedHebrew/English text; two tinyfixture placements remain tiny and fontweight differences are not claimedfixed"],"noSettingsOrShowImported":True,"noContentEdit":True,"noShortcutOrAppIntent":True,"noOutboxMutation":True,"requiresLockedPreservationAndPhysicalClosure":True,"notRun":["PDFattachmentOpen","postACKLiveRefresh","unsavedDraftPreservation","physicalIPad"]}
p=E/"UI-DONE.json";raw=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"donePath":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"atUTC":out["atUTC"],"normalRunnerCloseRequested":True,"operatorPID":os.getpid(),"operatorPGID":os.getpgrp()}))
