import datetime,fcntl,hashlib,json,os,pathlib,plistlib,subprocess,time
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-01")
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(E/"PHASE-RESULT.json")=="c005c2ca18362f884b7bbc1c898bb86a09b999c273f23451c3430297af16cfc8"
result=json.loads((E/"PHASE-RESULT.json").read_text());assert result["appAbsent"] and result["notesPreserved"] and result["closureError"] is None and result["notesPreservationError"] is None
pids={82069,82120,82402,82423,82480,82705,82882,83078};pgids={82068,82119,82401,82423,82479,82702,82881,83077}
stage=json.loads((E/'FILE-STAGE-RESULT.json').read_text())
for child in stage['children']:pids.add(child['pid']);pgids.add(child['pgid'])
assert not list(E.glob('UI-INPUT-*-INTENT.json')) and not (E/'PDF-OPEN-INTENT.json').exists()
for p in sorted(E.glob("UI-CALL-*.json")):
 v=json.loads(p.read_text())
 for k in ["PID"]: 
  if v.get(k):pids.add(v[k])
 if v.get("PGID"):pgids.add(v["PGID"])
 for x in v.get("finishedHelperPIDs",[]):pids.add(x);pgids.add(x)
for p in sorted(E.glob("UI-OBSERVATION-*.json")):
 v=json.loads(p.read_text());pids.add(v["observerPID"]);pgids.add(v["observerPGID"])
 for x in v.get("finishedHelperPIDs",[]):pids.add(x);pgids.add(x)
for p in sorted(E.glob("UI-INPUT-*.json")):
 v=json.loads(p.read_text())
 for k in ["operatorPID","controllerPID","appPID"]:
  if v.get(k):pids.add(v[k])
 if v.get("operatorPGID"):pgids.add(v["operatorPGID"])
 for x in v.get("finishedHelperPIDs",[]):pids.add(x);pgids.add(x)
for n in ["NORMAL-OPEN-RESULT.json","NORMAL-TERMINATE.json"]:
 v=json.loads((E/n).read_text())
 if v.get("pid"):pids.add(v["pid"]);pgids.add(v["pid"])
samples=[]
for i in range(2):
 remaining=[]
 for line in subprocess.check_output(["/bin/ps","-axo","pid=,pgid="],text=True,timeout=4).splitlines():
  x=line.split()
  if len(x)==2 and (int(x[0]) in pids or int(x[1]) in pgids):remaining.append([int(x[0]),int(x[1])])
 samples.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"remaining":remaining})
 assert not remaining,remaining
 if i==0:time.sleep(5)
plan=json.loads((E/"UI-PLAN.json").read_text())
L=pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7")
managed=pathlib.Path("/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes")
library=E.parent.parent/"library"
fd=os.open(L/"sync.lock",os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
try:
 states={}
 for n,v in plan["protectedState"].items():assert not (L/n).is_symlink() and h(L/n)==v;states[n]=v
 files=[]
 for p in sorted(managed.rglob("*")):
  assert not p.is_symlink()
  if p.is_file():files.append({"name":str(p.relative_to(managed)),"bytes":p.stat().st_size,"sha256":h(p)})
 assert files==plan["managedFiles"]
 local=[]
 for v in plan["protectedLocalFiles"]:
  p=library
  for part in pathlib.PurePosixPath(v["name"]).parts:p=p/part;assert not p.is_symlink()
  assert p.stat().st_size==v["bytes"] and h(p)==v["sha256"];local.append(v)
 pre=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
 q=subprocess.run(pre+["/usr/bin/defaults","export","com.davidpovarsky.NotebookHebrew.QA.d2f85ca0","-"],capture_output=True,text=True,timeout=4,check=True)
 pref=plistlib.loads(q.stdout.encode())
 config={"configuration":json.loads(pref["AppleNotesSync.configuration.v1"]),"direction":pref["AppleNotesSync.direction.v2"],"batchSize":pref["AppleNotesSync.batchSize.v2"]}
 assert config==plan["configuration"]
 assert all(not os.path.lexists(L/n) for n in ["pending.json","entry-window.json"])
 locked={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"protectedState":states,"managedFiles":files,"protectedLocalFiles":local,"configuration":config,"readOnlyExistingLock":True,"unchanged":True}
finally:os.close(fd)
def save(n,v):
 raw=(json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode()
 with (E/n).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chown(E/n,501,20);return {"path":str(E/n),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
lockedReceipt=save("LOCKED-AFTER-PHYSICAL.json",locked)
out={"schema":"NotebookPDF1102ExternalPhysicalClosure.v1","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":h(E/"PHASE-RESULT.json"),"outcome":"FULL_PHYSICAL_RETURN","recordedPIDs":sorted(pids),"recordedPrivatePGIDs":sorted(pgids),"samples":samples,"allRecordedProcessesAndGroupsAbsentTwice":True,"normalOwnAppTerminationOnly":True,"noSignalsByExternalObserver":True,"existingLedgerLockFree":True,"lockedAfter":lockedReceipt,"provider":{"job":"job_763984c2c441","status":"succeeded","exitCode":0,"finishedAtUTC":"2026-12-12T01:02:31.689845+00:00"},"runtimeSampleScope":"App+controller only; original64MiB helper forecast retained","ownScopeFutureRAMBytes":0,"ownScopeFutureNewDiskBytes":0,"noAutomaticSuccessor":True,"actualFunctionalOutcome":"OBSERVATION_REFUSED_AXSUBROLE_FAILURE","PDFPresses":0,"targetedPDFInspectionCompleted":False}
receipt=save("PHYSICAL-CLOSURE.json",out)
print(json.dumps({"receipt":receipt,"locked":lockedReceipt,"atUTC":out["atUTC"],"PIDCount":len(pids),"privatePGCount":len(pgids),"observerPID":os.getpid(),"observerPGID":os.getpgrp()}))
