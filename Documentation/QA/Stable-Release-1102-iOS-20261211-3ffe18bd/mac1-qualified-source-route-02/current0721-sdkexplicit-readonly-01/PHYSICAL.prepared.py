"""Observe only current0721 read processes and three existing exact locks; no retirement."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat
sys.dont_write_bytecode=True
ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")
ROOT=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
C=ROOT/"control-current0721-sdkexplicit-readonly-01";E=ROOT/"evidence/current0721-sdkexplicit-readonly-01"
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert ACTUAL["providerNaturalTerminal"] is True and ACTUAL["providerFinishedAt"]
RESULT_PATH=E/"RESULT.json"
if RESULT_PATH.is_file():
 assert not RESULT_PATH.is_symlink() and sha(RESULT_PATH)==ACTUAL["resultSHA256"]
 R=json.loads(RESULT_PATH.read_bytes());RESULT_ORIGIN="worker evidence file"
else:
 raw=ACTUAL["workerResultRaw"].encode();assert len(raw)<16*1024**2 and hashlib.sha256(raw).hexdigest()==ACTUAL["resultSHA256"]
 R=json.loads(raw);assert R["outcome"]=="INCOMPLETE" and R["eligibility"]=="NOT_QUALIFIED"
 RESULT_ORIGIN="actual final worker stdout after natural terminal; worker result file absent"
RESULT_RAW=RESULT_PATH.read_bytes() if RESULT_PATH.is_file() else raw
assert hashlib.sha256(RESULT_RAW).hexdigest()==ACTUAL["resultSHA256"]
A=json.loads((C/"ADMISSION.actual.json").read_bytes());ENTRY=json.loads((C/"ENTRY.json").read_bytes());P=json.loads((C/"PLAN.prepared.json").read_bytes())
assert sha(C/"PLAN.prepared.json")==A["planSHA256"]
assert R["controllerPID"]==ACTUAL["actualWorkerPID"] and R["controllerPGID"]==ACTUAL["actualWorkerPGID"]
assert R["deletionAuthorized"] is False and R["archiveAuthorized"] is False and R["protectedWrites"]==0
assert R["eligibility"]=="NOT_QUALIFIED" and R["retirementCompleted"] is False and R["actualReclaimClaimed"] is False
lease=Path(P["finishedLease"]["path"]);assert sha(lease)==P["finishedLease"]["sha256"]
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
# Recover this one bounded candidate manifest in the same physical phase.
# Metadata custody failure cannot suppress process/lock return or create inventory credit.
manifest=None;manifest_error=None
try:
 if R["outcome"]=="READ_ONLY_CURRENT_INVENTORY_COMPLETE":
  assert len(R["candidates"])==1
  b=R["candidates"][0]["manifest"];mp=Path(b["path"])
  assert mp==E/"CANDIDATE-00.json"
  ms=mp.lstat();assert stat.S_ISREG(ms.st_mode) and not mp.is_symlink()
  assert (ms.st_uid,ms.st_gid,ms.st_nlink)==(501,20,1) and ms.st_size<=1024**2
  ident=lambda z:(z.st_dev,z.st_ino,z.st_uid,z.st_gid,stat.S_IMODE(z.st_mode),z.st_size,z.st_nlink,z.st_mtime_ns)
  H.bounded_timeout(deadline,1)
  fd=os.open(mp,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,"rb") as f:
   assert ident(os.fstat(f.fileno()))==ident(ms)
   mr=f.read(1024**2+1)
   assert ident(os.fstat(f.fileno()))==ident(ms)
  assert ident(mp.lstat())==ident(ms) and len(mr)==ms.st_size==b["bytes"]
  assert hashlib.sha256(mr).hexdigest()==b["sha256"]
  mj=json.loads(mr);assert mj["path"]==P["inventoryScope"]["typedCacheRoots"][0] and mj["objectOnly"] is False
  manifest={"path":str(mp),"bytes":len(mr),"sha256":b["sha256"],"raw":mr.decode()}
except BaseException as ex:
 manifest_error={"type":type(ex).__name__,"message":str(ex)[:1024]}
s=os.statvfs("/System/Volumes/Data")
F={"at":H.now(),"owner":"/root/asana_quality_storage","status":"PHYSICALLY_CLOSED","outcome":R["outcome"],"resultSHA256":ACTUAL["resultSHA256"],"resultOrigin":RESULT_ORIGIN,"readOnlyInventoryComplete":R["outcome"]=="READ_ONLY_CURRENT_INVENTORY_COMPLETE","eligibility":"NOT_QUALIFIED","finishedLeaseSHA256":P["finishedLease"]["sha256"],"physicalClosureConfirmed":True,"providerNaturalTerminal":True,"providerFinishedAt":ACTUAL["providerFinishedAt"],"planSHA256":sha(C/"PLAN.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"locks":lock_rows,"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":268435456,"futureNEWBytes":16777216},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
F.update(candidateMetadataCustodyComplete=manifest is not None,candidateMetadataError=manifest_error)
p=C/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for n in ("ENTRY.json","ADMISSION.actual.json","PHYSICAL-CLOSURE.json"):
 p=C/n
 if p.is_file():files[n]={"bytes":p.stat().st_size,"sha256":sha(p)}
print(json.dumps({"files":files,"physicalSHA256":sha(C/"PHYSICAL-CLOSURE.json"),"physicalPath":str(C/"PHYSICAL-CLOSURE.json"),"freeBytes":F["freeBytes"],"metadataOnly":True,"deletionAuthorized":False,"physicalRaw":(C/"PHYSICAL-CLOSURE.json").read_text(),"workerResultRaw":RESULT_RAW.decode(),"candidateManifest":manifest}))
