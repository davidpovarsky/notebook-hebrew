import datetime,hashlib,json,os,pathlib
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02")
r=json.loads((E/"LAUNCH-PROCESS.json").read_text())
assert r["appPID"]==90296 and not (E/"PHASE-RESULT.json").exists()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat(r["deadlineUTC"])
assert not list(E.glob("UI-INPUT-*-INTENT.json")) and not (E/"PDF-OPEN-INTENT.json").exists()
ret=E/"UI-CALL-02-RETURN.json";v=json.loads(ret.read_text());assert v["completedWithoutException"] is False
assert json.loads((E/"UI-CALL-01-RETURN.json").read_text())["completedWithoutException"] is True
obs=E/"UI-OBSERVATION-01.json";assert hashlib.sha256(obs.read_bytes()).hexdigest()=="ecb265e51b8268a7c90a1250b4b0da508d6be802ec1ffd9e09dd43fc0a331cb4"
seen=json.loads(obs.read_text());assert len(seen["windows"])==1 and seen["windows"][0]["PDFInspection"]["status"]=="EXACT_PDF_NOTE_NOT_SELECTED"
out={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":E.name,"appPID":90296,"outcome":"INPUT_REFUSED_TARGET_OBSCURED","completedOriginalNormalUIObservations":False,"completedObservationCount":1,"firstGeneralObservationCompleted":True,"sourceSelectionSucceeded":False,"actualFailure":{"source":"UI-INPUT.py","line":66,"predicate":"found and not blockers","targetPath":[0,0,0,0,0,0,0,9],"obstructingWindowNumbersFromActualProviderTrace":[51,37,2991],"originalTraceRetainedInProvider":True,"callReturnSHA256":hashlib.sha256(ret.read_bytes()).hexdigest()},"observationSHA256":hashlib.sha256(obs.read_bytes()).hexdigest(),"inputs":0,"PDFPresses":0,"targetedPDFInspectionCompleted":False,"noContentEdit":True,"noShortcutOrAppIntent":True,"noOutboxMutation":True,"noRetry":True,"requiresLockedPreservationAndPhysicalClosure":True,"operatorPID":os.getpid(),"operatorPGID":os.getpgrp()}
p=E/"UI-DONE.json";raw=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"donePath":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"atUTC":out["atUTC"],"normalRunnerCloseRequested":True,"operatorPID":os.getpid(),"operatorPGID":os.getpgrp()}))
