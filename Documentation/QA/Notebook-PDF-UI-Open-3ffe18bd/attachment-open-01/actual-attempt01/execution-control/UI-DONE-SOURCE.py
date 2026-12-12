import datetime,hashlib,json,os,pathlib
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-01")
r=json.loads((E/"LAUNCH-PROCESS.json").read_text())
assert r["appPID"]==82423 and not (E/"PHASE-RESULT.json").exists()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat(r["deadlineUTC"])
assert not list(E.glob("UI-INPUT-*-INTENT.json")) and not (E/"PDF-OPEN-INTENT.json").exists()
ret=E/"UI-CALL-01-RETURN.json";v=json.loads(ret.read_text());assert v["completedWithoutException"] is False
out={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":E.name,"appPID":82423,"outcome":"OBSERVATION_REFUSED_AXSUBROLE_FAILURE","completedOriginalNormalUIObservations":False,"actualFailure":{"source":"OBSERVE-OWN-UI.py","function":"pdf_subrole","line":109,"attribute":"AXSubrole","AXError":-25200,"originalTraceRetainedInProvider":True,"callReturnSHA256":hashlib.sha256(ret.read_bytes()).hexdigest()},"inputs":0,"PDFPresses":0,"targetedPDFInspectionCompleted":False,"noContentEdit":True,"noShortcutOrAppIntent":True,"noOutboxMutation":True,"noRetry":True,"requiresLockedPreservationAndPhysicalClosure":True,"operatorPID":os.getpid(),"operatorPGID":os.getpgrp()}
p=E/"UI-DONE.json";raw=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"donePath":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"atUTC":out["atUTC"],"normalRunnerCloseRequested":True,"operatorPID":os.getpid(),"operatorPGID":os.getpgrp()}))
