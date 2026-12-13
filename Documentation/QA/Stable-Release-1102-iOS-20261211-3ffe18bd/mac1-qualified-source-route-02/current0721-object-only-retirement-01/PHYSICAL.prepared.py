"""Close the exact object-retirement processes/locks; partial retirement never gains success credit."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat
sys.dont_write_bytecode=True
ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")
ROOT=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
C=ROOT/"control-current0721-object-only-retirement-01";E=ROOT/"evidence/current0721-object-only-retirement-01"
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert ACTUAL["providerNaturalTerminal"] is True and ACTUAL["providerFinishedAt"]
RESULT_PATH=E/"RESULT.json"
if RESULT_PATH.is_file():
 assert not RESULT_PATH.is_symlink() and sha(RESULT_PATH)==ACTUAL["resultSHA256"]
 R=json.loads(RESULT_PATH.read_bytes());RESULT_ORIGIN="worker evidence file"
else:
 raw=ACTUAL["workerResultRaw"].encode();assert len(raw)<16*1024**2 and hashlib.sha256(raw).hexdigest()==ACTUAL["resultSHA256"]
 R=json.loads(raw);assert R["outcome"] in ("REFUSED","PARTIAL_REQUIRES_ROOT_RECONCILIATION") and R["retirementCompleted"] is False
 RESULT_ORIGIN="actual final worker stdout after natural terminal; worker result file absent"
A=json.loads((C/"ADMISSION.actual.json").read_bytes());ENTRY=json.loads((C/"ENTRY.json").read_bytes());P=json.loads((C/"PLAN.prepared.json").read_bytes())
assert sha(C/"PLAN.prepared.json")==A["planSHA256"]
assert R["controllerPID"]==ACTUAL["actualWorkerPID"] and R["controllerPGID"]==ACTUAL["actualWorkerPGID"]
assert R["deletionAuthorized"] is True and R["archiveAuthorized"] is False
assert R["protectedWrites"]==R["excludedCacheWrites"]==R["deletedDirectories"]==0
assert R["futureOperationFitClaimed"] is False and R["encryptedCustodyClaimed"] is False
assert A["authorizeExactCurrent0721Retirement"] is True and A["authorizeRetirement"] is True
assert R["outcome"] in ("REFUSED","PARTIAL_REQUIRES_ROOT_RECONCILIATION","EXACT_CURRENT_OBJECT_SCOPE_RETIRED")
SUCCESS=R["outcome"]=="EXACT_CURRENT_OBJECT_SCOPE_RETIRED"
if SUCCESS:
 assert R["retirementCompleted"] is True and R["protectedRetentionVerified"] is True
 assert R["deletedFiles"]==R["selectedFiles"]==R["selectedFilesAbsent"]==472
 assert R["protectedNonObjectFiles"]==2405 and R["excludedGeneratedRootsRetained"]==15
 for key,absent,count in [("nonObjectMembershipBefore",False,2877),("nonObjectMembershipAfter",True,2405)]:
  m=R[key]
  assert m["inventorySHA256"]=="6b341aed3da3b0a38dbfce1774a62634f90c825f0b9d3b4a05dc449f5e92b7b2"
  assert m["currentOriginalFileCount"]==2877 and m["selectedObjects"]==472 and m["protectedNonObjectFiles"]==2405
  assert m["currentFileCount"]==count and m["selectedAbsentPhase"] is absent and m["directoriesPreserved"]==5
 assert R["protectedExactFilesStable"] is True and R["protectedTopRootsStable"] is True
 assert R["productsBefore"]==R["productsAfter"] and all(x["entriesChecked"]==260 for x in R["productsAfter"])
 assert R["sourceBefore"]==R["sourceAfter"] and R["sourceAfter"]["filesExact"]==710
 assert R["pinsBefore"]==R["pinsAfter"] and len(R["pinsAfter"])==4
 assert R["excludedRootIdentitiesBefore"]==R["excludedRootIdentitiesAfter"] and R["finishedLeaseUnchanged"] is True
else:
 assert R["retirementCompleted"] is False
assert 0<=R["deletedFiles"]<=472
# On a partial stop, the closed process/result/journal is custody; missing selected files
# cannot be required to match their pre-unlink metadata. No retry or retirement credit follows.
lease=Path(P["finishedLease"]["path"])
assert sha(lease)==P["finishedLease"]["sha256"]=="765a081b8840a553e7b284cf3ebf2919dcaf8e267531c829c052f59536e87136"
lj=json.loads(lease.read_bytes());assert lj["state"]=="finished" and lj["exit_code"]==0 and lj["job_key"]=="0721da7b4bbcb2bb428dd750"
assert sha(C/"finite_observer.py")=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",C/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
deadline=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert deadline-time.monotonic()>6
known={ENTRY["outerPID"],R["controllerPID"],ACTUAL["launcherChildPID"]};groups={ENTRY["outerPGID"],R["controllerPGID"],ACTUAL["launcherChildPGID"]}
for x in ENTRY["guardCommands"]+R["children"]:known.add(x["pid"]);groups.add(x["pgid"])
samples=[]
for i in range(2):
 rows=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,timeout=H.bounded_timeout(deadline,3),check=True).stdout.splitlines()
 matches=[]
 for line in rows:
  v=line.strip().split(None,3)
  if len(v)==4 and (int(v[0]) in known or int(v[2]) in groups):matches.append({"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"executable":v[3]})
 samples.append({"at":H.now(),"matches":matches});assert not matches
 if i==0:
  assert H.bounded_timeout(deadline,5)>=5
  time.sleep(5)
lock_rows=[]
for path in P["lockPaths"]:
 p=Path(path);s=p.lstat();expected=next(x for x in P["locks"] if x["path"]==path)
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid)==(expected["device"],expected["inode"],501,20)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  t=os.fstat(fd);assert (t.st_dev,t.st_ino)==(s.st_dev,s.st_ino)
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);lock_rows.append({"path":path,"state":"FREE","device":s.st_dev,"inode":s.st_ino})
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
if RESULT_PATH.is_file():assert sha(RESULT_PATH)==ACTUAL["resultSHA256"]
assert sha(lease)==P["finishedLease"]["sha256"]
s=os.statvfs("/System/Volumes/Data")
F={"at":H.now(),"owner":"/root/asana_quality_storage","status":"PHYSICALLY_CLOSED","outcome":R["outcome"],"resultSHA256":ACTUAL["resultSHA256"],"resultOrigin":RESULT_ORIGIN,"retirementCompleted":SUCCESS,"protectedRetentionVerified":R["protectedRetentionVerified"],"deletedFilesReportedByWorker":R["deletedFiles"],"deletedDirectories":R["deletedDirectories"],"partialRequiresRootReconciliation":R["outcome"]=="PARTIAL_REQUIRES_ROOT_RECONCILIATION","futureOperationFitClaimed":False,"excludedGeneratedRootsRetained":R.get("excludedGeneratedRootsRetained"),"finishedLeaseSHA256":P["finishedLease"]["sha256"],"journalRetained":str(E/"PATH-OUTCOMES.jsonl"),"physicalClosureConfirmed":True,"providerNaturalTerminal":True,"providerFinishedAt":ACTUAL["providerFinishedAt"],"planSHA256":sha(C/"PLAN.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"locks":lock_rows,"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":268435456,"futureNEWBytes":16777216},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
p=C/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for n in ("ENTRY.json","ADMISSION.actual.json","PHYSICAL-CLOSURE.json"):
 p=C/n
 if p.is_file():files[n]={"bytes":p.stat().st_size,"sha256":sha(p)}
print(json.dumps({"files":files,"physicalSHA256":sha(C/"PHYSICAL-CLOSURE.json"),"physicalPath":str(C/"PHYSICAL-CLOSURE.json"),"freeBytes":F["freeBytes"],"physicalObserverReadOnly":True,"retirementCompleted":SUCCESS,"partialRequiresRootReconciliation":R["outcome"]=="PARTIAL_REQUIRES_ROOT_RECONCILIATION"}))
