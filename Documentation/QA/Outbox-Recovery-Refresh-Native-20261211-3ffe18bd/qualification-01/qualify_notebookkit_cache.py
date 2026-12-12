"""One bounded read of the original Mac NotebookKit scratch, pins and source donor."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,stat,socket,subprocess,fcntl,traceback,importlib.util
sys.dont_write_bytecode=True
PLAN=Path(sys.argv[1]);AD=Path(sys.argv[2])
P=json.loads(PLAN.read_bytes());A=json.loads(AD.read_bytes());E=PLAN.parent
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
assert os.getuid()==501 and socket.gethostname()==P["hostname"]
assert A["rootAllocationConfirmed"] is True and A["planSHA256"]==sha(PLAN)
assert P["controllerSHA256"]==sha(__file__) and P["observerSHA256"]==sha(E/"finite_observer.py")
end=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
active=end-20
assert 0<active-time.monotonic()<=40
spec=importlib.util.spec_from_file_location("original_finite_observer",E/"finite_observer.py");obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
result={"at":now(),"owner":P["owner"],"phase":"read-only-original-notebookkit-qualification","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceCandidateSHA":P["sourceSHA"],"outcome":"RUNNING","commands":[],"cacheQualified":False,"sourceQualified":False,"sourceWrites":0,"resolverInvoked":False,"compilerInvoked":False,"appLaunched":False,"rootAdmissionReference":A["rootAdmissionReference"]}
locks=[]
def save():
 b=(json.dumps(result,indent=2)+"\n").encode();assert len(b)<2*1024**2
 (E/"RESULT.json").write_bytes(b)
def run(argv,cap=5,allowed=(0,)):
 timeout=obs.bounded_timeout(active,cap)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",PYTHONDONTWRITEBYTECODE="1",DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"))
 row={"argv":argv,"pid":p.pid,"pgid":p.pid,"at":now()};result["commands"].append(row);save()
 try:out,err=p.communicate(timeout=timeout)
 except BaseException:
  row["termination"]=obs.terminate_owned(p,p.pid,end);save();raise
 row.update(exitCode=p.returncode,endedAt=now(),stdoutBytes=len(out),stderrBytes=len(err))
 assert len(out)+len(err)<=4*1024**2,"Read output exceeds finite bound"
 if p.returncode not in allowed:
  row["stderr"]=err.decode(errors="replace")[-500:];save()
  raise AssertionError("Read command failed: "+argv[0])
 return out.decode(errors="replace")
def meta(p):
 p=Path(p)
 if not os.path.lexists(p):return {"path":str(p),"exists":False}
 s=p.lstat()
 return {"path":str(p),"exists":True,"isDirectory":stat.S_ISDIR(s.st_mode),"isRegular":stat.S_ISREG(s.st_mode),"isSymlink":stat.S_ISLNK(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"inode":s.st_ino,"device":s.st_dev,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512}
def safe_dir(p):
 p=Path(p);m=meta(p)
 if not m["exists"]:return False
 assert m["isDirectory"] and not m["isSymlink"] and m["uid"]==501,m
 for a in p.parents:assert not a.is_symlink(),str(a)
 return True
def lock_read(p):
 p=Path(p);m=meta(p);result.setdefault("lockChecks",[]).append(m)
 if not m["exists"]:return
 assert m["isRegular"] and not m["isSymlink"] and m["uid"] in (0,501),m
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BaseException:os.close(fd);raise
 locks.append(fd);m["exclusiveNonblockingReadOpenLockAcquired"]=True
def matches(j,paths):
 if isinstance(j,str):return any(j==p or j.startswith(p+"/") for p in paths)
 if isinstance(j,list):return any(matches(v,paths) for v in j)
 if isinstance(j,dict):return any(matches(v,paths) for v in j.values())
 return False
try:
 save()
 result["toolchain"]=run(["/usr/bin/xcrun","xcodebuild","-version"],5).strip()
 assert result["toolchain"]=="Xcode 27.0\nBuild version 27A266a"
 result["bootstrap"]=run(["/bin/launchctl","managername"],3).strip()
 assert result["bootstrap"]=="Aqua"
 scratch=Path(P["scratch"]);packages=Path(P["packages"]);donor=Path(P["donorSource"])
 result["paths"]={key:meta(P[key]) for key in ("scratch","packages","donorSource","historicalPlan","historicalWorkspace")}
 targets=[str(scratch),str(packages),str(donor),P["historicalWorkspace"]]
 ps=run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm=,args="],3)
 references=[];heavy=[]
 for line in ps.splitlines():
  v=line.strip().split(None,5)
  if len(v)!=6:continue
  pid,ppid,pgid,rss,comm,args=v
  if int(pid)==os.getpid() or int(pgid)==os.getpgrp():continue
  name=Path(comm).name
  if name in ("xcodebuild","swift-frontend","swift-build","swift-package","clang","clang++","ld","XCBBuildService"):
   heavy.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"rssBytes":int(rss)*1024,"name":name})
  hits=[p for p in targets if p in args]
  if hits and name not in ("ps","sshd"):
   references.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"name":name,"paths":hits})
 result["currentHeavyRows"]=heavy;result["currentTargetReferences"]=references
 assert not heavy,"New compiler producer requires authentic peer joining"
 assert not references,"Current exact-target process reference"
 lease_root=Path("/Users/m1/.local/state/mac-storage/leases");matched=[]
 lease_files=list(lease_root.glob("*.json"));assert len(lease_files)<=2048
 total=0
 for p in lease_files:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=262144
  total+=s.st_size;assert total<=8*1024**2
  j=json.loads(p.read_bytes())
  if matches(j,targets):
   matched.append({"path":str(p),"sha256":sha(p),"state":j.get("state"),"finished":j.get("finished"),"pid":j.get("pid"),"workspace":j.get("workspace"),"derived":j.get("derived"),"sources":j.get("sources"),"packages":j.get("packages")})
   assert j.get("state")=="finished" and j.get("finished"),"Matching managed lease is not finished"
 result["matchingLeases"]=matched;result["leaseFileCount"]=len(lease_files)
 lock_read(P["operationLock"])
 result["historicalPlanRecord"]=None
 hp=Path(P["historicalPlan"])
 if hp.is_file() and not hp.is_symlink():
  assert hp.stat().st_size<=65536
  result["historicalPlanRecord"]={"sha256":sha(hp),"data":json.loads(hp.read_bytes())}
 present=safe_dir(scratch) and safe_dir(packages)
 if present:
  ws=scratch/"workspace-state.json";result["workspaceStateMetadata"]=meta(ws)
  assert ws.is_file() and not ws.is_symlink() and ws.stat().st_size<=1024**2
  before=sha(ws);workspace=json.loads(ws.read_bytes());result["workspaceState"]={"sha256":before,"data":workspace}
  found={x["packageRef"]["identity"]:x["state"]["checkoutState"]["revision"] for x in workspace["object"]["dependencies"] if x["state"].get("name")=="sourceControlCheckout"}
  assert found=={x["identity"]:x["revision"] for x in P["pins"]},"Workspace pin mismatch"
  pin_rows=[]
  for pin in P["pins"]:
   path=scratch/"checkouts"/pin["directory"];assert safe_dir(path)
   for suffix in (".git/index.lock",".git/config.lock",".git/packed-refs.lock"):
    assert not os.path.lexists(path/suffix),"Existing Git write lock"
   head=run(["/usr/bin/git","-C",str(path),"rev-parse","HEAD"],3).strip()
   status=run(["/usr/bin/git","-C",str(path),"status","--porcelain=v1","--untracked-files=all"],4)
   assert head==pin["revision"] and not status,"Pin is not exact and clean"
   pin_rows.append({"path":str(path),"head":head,"trackedAndUntrackedClean":True})
  result["pins"]=pin_rows
  result["cacheAllocatedKiB"]=run(["/usr/bin/du","-sk",str(scratch),str(packages)],6).strip()
  assert sha(ws)==before
  result["cacheQualified"]=True
 else:result["cacheBlocker"]="Exact historical scratch and/or package cache is absent; no replacement or cold-build budget inferred."
 if safe_dir(donor):
  manifest=Path(P["donorManifest"]);assert sha(manifest)==P["donorManifestSHA256"]
  fm=json.loads(manifest.read_bytes());assert fm["sourceSHA"]==P["donorSHA"] and len(fm["files"])==710
  assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"],3).strip()==P["donorSHA"]
  assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain=v1","--untracked-files=all"],4)
  mismatch=[]
  for f in fm["files"]:
   obs.bounded_timeout(active,1)
   p=donor/f["path"];s=p.lstat()
   if not stat.S_ISREG(s.st_mode) or p.is_symlink() or s.st_size!=f["bytes"] or stat.S_IMODE(s.st_mode)!=(int(f["mode"],8)&0o777) or sha(p)!=f["sha256"]:mismatch.append(f["path"])
  result["sourceVerification"]={"files":710,"mismatches":mismatch,"manifestSHA256":sha(manifest),"sourceSHA":P["donorSHA"]}
  assert not mismatch
  result["sourceQualified"]=True
 hw=Path(P["historicalWorkspace"])
 if safe_dir(hw):
  result["currentHistoricalManagedPlan"]=json.loads(run(["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(hw),"--project","Notebook","--profile","macOS-sync-quality-d2f85ca0"],5))
 result["outcome"]="QUALIFIED" if result["cacheQualified"] and result["sourceQualified"] else "READ_COMPLETE_NOT_NATIVE_READY"
except Exception as e:
 result["outcome"]="REFUSED_OR_FAILED";result["error"]=str(e);result["exception"]=type(e).__name__;result["traceback"]=traceback.format_exc()
finally:
 for fd in reversed(locks):
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
 result["locksReleased"]=True
 result["endedAt"]=now();result["secondsRemainingForExternalClosure"]=max(0,end-time.monotonic())
 save()
 print(json.dumps({"outcome":result["outcome"],"resultPath":str(E/"RESULT.json"),"resultSHA256":sha(E/"RESULT.json"),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"cacheQualified":result["cacheQualified"],"sourceQualified":result["sourceQualified"],"error":result.get("error"),"secondsRemainingForExternalClosure":result["secondsRemainingForExternalClosure"]}),flush=True)
