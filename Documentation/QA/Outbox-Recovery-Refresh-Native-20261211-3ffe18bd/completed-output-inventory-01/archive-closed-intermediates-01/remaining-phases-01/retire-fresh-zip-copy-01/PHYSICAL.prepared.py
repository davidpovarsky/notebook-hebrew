"""Close the exact C846 one-copy operation; a partial result never gains retirement credit."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat,pathlib
sys.dont_write_bytecode=True
ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")
ROOT=Path("/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd")
C=ROOT/"control-c846-fresh-zip-duplicate-retirement-01";E=ROOT/"c846-fresh-zip-duplicate-retirement-01"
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
assert R["protectedWrites"]==R["networkCommands"]==R["deletedDirectories"]==0
assert R["futureOperationFitClaimed"] is False and R["actualReclaimClaimed"] is False
assert A["authorizeExactC846FreshZipDuplicateRetirement"] is True and A["authorizeRetirement"] is True
assert R["outcome"] in ("REFUSED","PARTIAL_REQUIRES_ROOT_RECONCILIATION","EXACT_FRESH_ZIP_DUPLICATE_RETIRED")
SUCCESS=R["outcome"]=="EXACT_FRESH_ZIP_DUPLICATE_RETIRED"
if SUCCESS:
 assert R["retirementCompleted"] is True and R["protectedRetentionVerified"] is True
 assert R["deletedFiles"]==1 and R["selectedCopyAbsent"] is True
 assert R["selectedCopyPath"]==P["selection"]["paths"][0]
 assert R["originalLocalZipPreserved"] and R["allProductsKeptLocal"] and R["metadataSidecarsPreserved"]
 assert R["verifiedEncryptedCustodyPreserved"] and R["allDirectoriesPreserved"]
 assert R["preservedBefore"]==R["preservedAfter"]
 assert R["preservedAfter"]["sourceFiles"]==710 and R["preservedAfter"]["retainedOutsideTargetEntries"]==7627
 assert len(R["preservedAfter"]["fourPins"])==4 and R["preservedAfter"]["allProductsLocal"]
 assert R["immutableBefore"]==R["immutableAfter"]
 assert R["finishedMatchingLeases"]==P["expectedFinishedMatchingLeases"]
 assert len(R["copyCustodyBefore"])==4 and len(R["copyCustodyAfter"])==3
else:
 assert R["retirementCompleted"] is False
assert 0<=R["deletedFiles"]<=1
# On a partial stop, the closed process/result/journal is custody; missing selected files
# cannot be required to match their pre-unlink metadata. No retry or retirement credit follows.
assert sha(C/"finite_observer.py")=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",C/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
deadline=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert deadline-time.monotonic()>6
D=Path(P["scratch"])
def budget(cap):
 return H.bounded_timeout(deadline,cap)
def lease_snapshot():
 def match(v):
  if isinstance(v,str):return any(v==x or v.startswith(x+'/') for x in [str(ROOT),str(D),P['packages']])
  if isinstance(v,list):return any(match(x) for x in v)
  if isinstance(v,dict):return any(match(x) for x in v.values())
  return False
 paths=list(pathlib.Path('/Users/m1/.local/state/mac-storage/leases').glob('*.json'));assert len(paths)<=2048
 rows=[];total=0
 for p in paths:
  budget(1);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=262144
  total+=s.st_size;assert total<=8*1024**2
  b=p.read_bytes();v=json.loads(b)
  if match(v):
   assert v.get('state')=='finished' and v.get('finished'),'Managed source/cache lease is not returned'
   rows.append({'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'state':v['state'],'finished':v['finished']})
 return sorted(rows,key=lambda r:r['path'])
lease_rows=lease_snapshot()
assert lease_rows==P["expectedFinishedMatchingLeases"],"Finished source/shared-package lease custody changed"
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
 assert (s.st_ino,s.st_uid,s.st_gid)==(expected["inode"],501,20)
 prior=next((x for x in R["locks"] if x["path"]==path),None)
 if prior is not None:assert (s.st_dev,s.st_ino)==(prior["device"],prior["inode"])
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  t=os.fstat(fd);assert (t.st_dev,t.st_ino)==(s.st_dev,s.st_ino)
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);lock_rows.append({"path":path,"state":"FREE","device":s.st_dev,"inode":s.st_ino})
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
if RESULT_PATH.is_file():assert sha(RESULT_PATH)==ACTUAL["resultSHA256"]
assert lease_snapshot()==lease_rows
selected=Path(P["selection"]["paths"][0])
def retained_copy(expected):
 q=Path(expected["path"])
 for x in reversed((q,)+tuple(q.parents)):
  assert not stat.S_ISLNK(x.lstat().st_mode),str(x)
 s=q.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and (s.st_uid,s.st_gid)==(501,20)
 assert (s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_mtime_ns)==(expected["device"],expected["inode"],expected["bytes"],expected["mode"],expected["mtimeNS"])
 h=hashlib.sha256()
 with q.open("rb") as f:
  while True:
   H.bounded_timeout(deadline,1)
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 assert h.hexdigest()==expected["sha256"]
 t=q.lstat();assert (t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_nlink)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,1)
 return expected
retained=[retained_copy(x) for x in P["historicalCopies"] if x["path"]!=str(selected)]
assert len(retained)==3
selected_state={"path":str(selected),"exists":os.path.lexists(selected)}
if selected_state["exists"]:
 t=selected.lstat()
 selected_state["lstat"]={"device":t.st_dev,"inode":t.st_ino,"uid":t.st_uid,"gid":t.st_gid,"mode":stat.S_IMODE(t.st_mode),"bytes":t.st_size,"mtimeNS":t.st_mtime_ns,"nlink":t.st_nlink}
if SUCCESS:assert selected_state["exists"] is False
assert not selected.parent.is_symlink() and selected.parent.is_dir()
assert lease_snapshot()==lease_rows
total=8192
for root in (C,E):
 if root.exists():
  for q in root.iterdir():
   t=q.lstat();assert stat.S_ISREG(t.st_mode);total+=t.st_blocks*512
assert total+65536<=16777216
s=os.statvfs("/System/Volumes/Data")
F={"at":H.now(),"owner":"/root/native_quality","status":"PHYSICALLY_CLOSED","outcome":R["outcome"],"resultSHA256":ACTUAL["resultSHA256"],"resultOrigin":RESULT_ORIGIN,"retirementCompleted":SUCCESS,"protectedRetentionVerified":R["protectedRetentionVerified"],"deletedFilesReportedByWorker":R["deletedFiles"],"deletedDirectories":R["deletedDirectories"],"partialRequiresRootReconciliation":R["outcome"]=="PARTIAL_REQUIRES_ROOT_RECONCILIATION","futureOperationFitClaimed":False,"actualReclaimClaimed":False,"finishedMatchingLeases":lease_rows,"originalLocalZIPAndBothMetadataCopies":retained,"originalLocalZipPreserved":True,"selectedCopyState":selected_state,"journalRetained":str(E/"PATH-OUTCOMES.jsonl"),"physicalClosureConfirmed":True,"providerNaturalTerminal":True,"providerFinishedAt":ACTUAL["providerFinishedAt"],"planSHA256":sha(C/"PLAN.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"locks":lock_rows,"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":268435456,"futureNEWBytes":16777216},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
p=C/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for n in ("ENTRY.json","ADMISSION.actual.json","PHYSICAL-CLOSURE.json"):
 p=C/n
 if p.is_file():files[n]={"bytes":p.stat().st_size,"sha256":sha(p)}
print(json.dumps({"files":files,"physicalSHA256":sha(C/"PHYSICAL-CLOSURE.json"),"physicalPath":str(C/"PHYSICAL-CLOSURE.json"),"freeBytes":F["freeBytes"],"physicalObserverReadOnly":True,"retirementCompleted":SUCCESS,"partialRequiresRootReconciliation":R["outcome"]=="PARTIAL_REQUIRES_ROOT_RECONCILIATION"}))
