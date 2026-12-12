"""Small file-only binding of the retained Archive route; no compiler or app entry."""
from pathlib import Path
import os,sys,json,hashlib,base64,socket,datetime,time,stat,subprocess,signal,fcntl
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
CFG=ROOT_FILL_EXECUTION_BINDING
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
active=end-20
assert os.getuid()==0 and socket.gethostname()==CFG["hostname"]
assert AD["phase"]=="archive-control-stage" and AD["rootAllocationConfirmed"] is True
assert AD["owner"]==CFG["owner"]=="/root/apple_notes_sync" and AD["rootAdmissionReference"]
assert AD["sourceSHA"]==CFG["sourceSHA"] and AD["executionBindingSHA256"]==CFG["_sha256"]
assert 20<end-time.time()<=120 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
for key in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):
 assert type(AD[key]) is int and AD[key]>=0
assert AD["peerJoinReference"] and isinstance(AD["peerScopes"],list)
base=Path(CFG["stageRoot"]);ctrl=Path(CFG["controlRoot"]);ev=Path(CFG["stageEvidencePath"])
assert base.is_dir() and not base.is_symlink() and base.stat().st_uid==501 and base.stat().st_gid==20
assert all(p.is_dir() and not p.is_symlink() for p in [base,*base.parents])
assert not os.path.lexists(ctrl) and not os.path.lexists(ev)
assert set(FILES)==set(CFG["archiveFiles"])
data={}
for name,row in FILES.items():
 assert Path(name).name==name
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"]==CFG["archiveFiles"][name]["bytes"]
 assert hashlib.sha256(b).hexdigest()==CFG["archiveFiles"][name]["sha256"]
 data[name]=b
assert sum(map(len,data.values()))<131072
def left(cap=3,work=True):
 r=(active if work else end)-time.time();assert r>0,"Original stage deadline";return min(cap,r)
def write(path,obj):
 b=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
 with path.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(path,501,20);return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
procs=[];groups=[];locks=[]
ev.mkdir(mode=0o755);os.chown(ev,501,20)
write(ev/"ADMISSION.json",AD)
entry={"phase":"ROOT_STAGE_ENTRY","at":now(),"rootPID":os.getpid(),"rootPGID":os.getpgrp(),"sourceSHA":CFG["sourceSHA"]}
write(ev/"ENTRY.json",entry);print(json.dumps(entry),file=sys.stderr,flush=True)
result={"outcome":"FAILED","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceSHA":CFG["sourceSHA"],"owner":CFG["owner"],"startedAt":now(),"stageStarted":False,"archiveDispatched":False,"automaticRetry":False,"automaticSuccessor":False,"groups":groups,"lockPaths":CFG["stageLocks"],"controlRoot":str(ctrl)}
def probe(argv,cap=4):
 allowance=left(cap);p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(p);groups.append({"pid":p.pid,"pgid":p.pid,"argv":argv})
 try:a,b=p.communicate(timeout=allowance)
 except BaseException:
  for sig in (signal.SIGTERM,signal.SIGKILL):
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=left(.5,False))
   except subprocess.TimeoutExpired:pass
  raise
 assert p.returncode in (0,1),(argv[0],p.returncode,b[-160:])
 return p.returncode,a
try:
 for name in CFG["stageLocks"]:
  p=Path(name);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and not p.is_symlink()
  f=p.open("rb");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 for key in ("copyResult","copyPhysical","managedPlan"):
  row=CFG[key];p=Path(row["path"]);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and not p.is_symlink() and s.st_size<2097152
  assert all(not q.is_symlink() for q in p.parents) and sha(p)==row["sha256"]
 cr=json.loads(Path(CFG["copyResult"]["path"]).read_bytes())
 cp=json.loads(Path(CFG["copyPhysical"]["path"]).read_bytes())
 assert cr["outcome"]=="PASS" and cr["sourceSHA"]==CFG["sourceSHA"] and cp["outcome"]=="FULL_PHYSICAL_RETURN"
 assert cp["resultSHA256"]==CFG["copyResult"]["sha256"]
 assert cr["sourceUnchanged"] and cr["independentFileInodes"] and cr["alternateTargetsOwned"]
 assert sha(Path(CFG["sourceManifestPath"]))==CFG["sourceManifestSHA256"]
 assert not os.path.lexists(CFG["archivePlan"]["archivePath"]) and not os.path.lexists(CFG["archivePlan"]["evidencePath"])
 assert not os.path.lexists(CFG["archivePlan"]["cachePlan"]["derived"]) and not os.path.lexists(CFG["archivePlan"]["managedLeasePath"])
 for name in ("xcodebuild","swift-frontend","clang","xctest"):
  rc,out=probe(["/usr/bin/pgrep","-x",name],2);assert rc==1 and not out,"A named producer is active: "+name
 rc,out=probe(["/usr/sbin/sysctl","-n","hw.memsize"]);assert rc==0;capacity=int(out)
 rc,out=probe(["/usr/bin/memory_pressure","-Q"]);assert rc==0
 import re
 m=re.search(rb"System-wide memory free percentage:\s*(\d+)%",out);assert m,"Memory observation missing"
 available=capacity*int(m.group(1))//100
 rc,out=probe(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]);assert rc==0;pressure=int(out)
 free=os.statvfs(base).f_bavail*os.statvfs(base).f_frsize
 need_disk=CFG["stage"]["newDiskForecastBytes"]+CFG["stage"]["operatingDiskMarginBytes"]+AD["peerAdditionalBudgetBytes"]
 need_ram=CFG["stage"]["ownRAMForecastBytes"]+CFG["stage"]["operatingRAMMarginBytes"]+AD["peerAdditionalRAMBytes"]
 assert free>=need_disk and available>=need_ram and pressure!=4,"Current stage capacity refusal"
 write(ev/"FRESH-ADMISSION.json",{"at":now(),"freeBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram,"pressure":pressure,"peerScopes":AD["peerScopes"]})
 write(ev/"STAGE-INTENT.json",{"at":now(),"controlRoot":str(ctrl),"files":CFG["archiveFiles"],"noCompilerOrAppEntry":True})
 left();ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20);result["stageStarted"]=True
 for name,b in data.items():
  left();p=ctrl/name
  with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  os.chmod(p,0o644);os.chown(p,501,20)
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and stat.S_IMODE(s.st_mode)==0o644 and sha(p)==CFG["archiveFiles"][name]["sha256"]
 assert sorted(x.name for x in ctrl.iterdir())==sorted(data)
 result.update(outcome="PASS_ARCHIVE_CONTROL_STAGE",files=CFG["archiveFiles"],sourceManifestSHA256=CFG["sourceManifestSHA256"])
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc),partialControlPreserved=os.path.lexists(ctrl))
finally:
 for p in procs:
  if p.poll() is None:
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
   try:p.wait(timeout=left(1,False))
   except BaseException:result["unknownProbeReturn"]=True
 for f in locks:
  fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),elapsedWithinWhole=time.time()<=end,physicalClosureRequired=True,budgetsReleased=False)
 if time.time()>end:result["outcome"]="FAILED_OPERATION_BOUND_EXCEEDED"
 digest=write(ev/"RESULT.json",result)
 print(json.dumps({"phase":"STAGE_TERMINAL","outcome":result["outcome"],"path":str(ev/"RESULT.json"),"sha256":digest}),file=sys.stderr,flush=True)
sys.exit(0 if result["outcome"]=="PASS_ARCHIVE_CONTROL_STAGE" else 1)
