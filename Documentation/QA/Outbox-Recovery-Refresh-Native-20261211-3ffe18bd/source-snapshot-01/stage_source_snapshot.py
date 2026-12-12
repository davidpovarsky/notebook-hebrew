"""New finite file-snapshot adapter for the two-test candidate; no Git repository is fabricated."""
from pathlib import Path,PurePosixPath
import os,sys,json,hashlib,stat,time,datetime as dt,subprocess,fcntl,traceback,importlib.util
sys.dont_write_bytecode=True
PFILE=Path(sys.argv[1]);AFILE=Path(sys.argv[2]);P=json.loads(PFILE.read_bytes());A=json.loads(AFILE.read_bytes());E=PFILE.parent
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
assert os.getuid()==501 and A["rootAllocationConfirmed"] is True
assert A["planSHA256"]==sha(PFILE) and P["controllerSHA256"]==sha(__file__)
assert sha(E/"finite_observer.py")==P["observerSHA256"]
end=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds();active=end-20
assert 0<active-time.monotonic()<=100
spec=importlib.util.spec_from_file_location("original_finite",E/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
root=Path(P["root"]);source=root/"source";donor=Path(P["donorSource"])
R={"phase":"independent-file-snapshot","sourceSHA":P["sourceSHA"],"donorSHA":P["donorSHA"],"startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"RUNNING","commands":[],"filesCreated":0,"sourceRepresentation":"710-file snapshot, not a new Git checkout","rootAdmissionReference":A["rootAdmissionReference"],"resolverInvoked":False,"compilerInvoked":False,"appLaunched":False}
lock=None
def save():
 b=(json.dumps(R,indent=2)+"\n").encode();assert len(b)<=2*1024**2
 (E/"RESULT.json").write_bytes(b)
def run(args,cap=5):
 t=H.bounded_timeout(active,cap)
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",PYTHONDONTWRITEBYTECODE="1",DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"))
 row={"argv":args,"pid":p.pid,"pgid":p.pid,"at":now()};R["commands"].append(row);save()
 try:out,err=p.communicate(timeout=t)
 except BaseException:row["termination"]=H.terminate_owned(p,p.pid,end);save();raise
 row.update(exitCode=p.returncode,endedAt=now(),stdoutBytes=len(out),stderrBytes=len(err))
 assert len(out)+len(err)<=1024*1024
 assert p.returncode==0,(args[0],p.returncode,err.decode(errors="replace")[-300:])
 return out.decode()
def lexical(p,uid=501,directory=False):
 p=Path(p);s=p.lstat()
 assert not stat.S_ISLNK(s.st_mode) and s.st_uid==uid,(str(p),s.st_uid)
 assert stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode),str(p)
 for parent in p.parents:assert not parent.is_symlink(),str(parent)
 return s
def verify(base,manifest):
 bad=[]
 for row in manifest["files"]:
  H.bounded_timeout(active,1)
  p=base/row["path"];s=lexical(p)
  if s.st_size!=row["bytes"] or stat.S_IMODE(s.st_mode)!=(int(row["mode"],8)&0o777) or sha(p)!=row["sha256"]:bad.append(row["path"])
 assert not bad,bad
def allocated(base):
 total=0;count=0
 for current,dirs,files in os.walk(base,followlinks=False):
  H.bounded_timeout(active,1)
  for name in dirs+files:
   p=Path(current)/name;s=p.lstat();assert not stat.S_ISLNK(s.st_mode)
   total+=s.st_blocks*512;count+=1;assert count<=2048
 return total
try:
 save()
 assert root==E.parent and not os.path.lexists(source)
 lexical(root,directory=True);lexical(E,directory=True);lexical(donor,directory=True)
 lock=(E/"operation.lock").open("x+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert sha(E/"SOURCE-c8468208.json")==P["manifestSHA256"]
 candidate=json.loads((E/"SOURCE-c8468208.json").read_bytes())
 assert candidate["sourceSHA"]==P["sourceSHA"] and len(candidate["files"])==710
 prior_path=Path(P["donorManifest"]);assert sha(prior_path)==P["donorManifestSHA256"]
 prior=json.loads(prior_path.read_bytes());assert prior["sourceSHA"]==P["donorSHA"]
 expected={x["path"]:x for x in candidate["files"]};base={x["path"]:x for x in prior["files"]}
 assert set(expected)==set(base) and len(expected)==710
 differences={n for n in expected if expected[n]!=base[n]}
 assert differences==set(P["overlay"])
 for name,row in P["overlay"].items():
  p=E/row["file"];lexical(p)
  assert sha(p)==expected[name]["sha256"] and p.stat().st_size==expected[name]["bytes"]
 for n in expected:
  rel=PurePosixPath(n);assert not rel.is_absolute() and all(x not in ("",".","..") for x in rel.parts)
 assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"],3).strip()==P["donorSHA"]
 assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain=v1","--untracked-files=all"],5)
 for name in (".git/index.lock",".git/config.lock",".git/packed-refs.lock"):assert not os.path.lexists(donor/name)
 verify(donor,prior)
 R["donorBeforeVerified"]=True
 source.mkdir(mode=0o755)
 for i,(name,row) in enumerate(expected.items()):
  H.bounded_timeout(active,1)
  dst=source/name;dst.parent.mkdir(parents=True,exist_ok=True,mode=0o755)
  for parent in [dst.parent,*dst.parent.parents]:
   if parent==root.parent:break
   assert parent.is_dir() and not parent.is_symlink() and parent.stat().st_uid==501
  src=E/P["overlay"][name]["file"] if name in P["overlay"] else donor/name
  before=lexical(src);h=hashlib.sha256();written=0
  with src.open("rb") as rd, dst.open("xb") as wr:
   while True:
    H.bounded_timeout(active,1)
    block=rd.read(1024*1024)
    if not block:break
    wr.write(block);h.update(block);written+=len(block)
  assert written==row["bytes"] and h.hexdigest()==row["sha256"],name
  os.chmod(dst,int(row["mode"],8)&0o777)
  after=src.lstat();assert (before.st_dev,before.st_ino,before.st_mtime_ns,before.st_size)==(after.st_dev,after.st_ino,after.st_mtime_ns,after.st_size)
  assert (dst.stat().st_dev,dst.stat().st_ino)!=(after.st_dev,after.st_ino),"Independent destination inode required"
  R["filesCreated"]+=1
  if i%50==0:
   R["allocatedBytes"]=allocated(root)
   assert R["allocatedBytes"]<=P["newDiskForecastBytes"]
   assert os.statvfs("/System/Volumes/Data").f_bavail*os.statvfs("/System/Volumes/Data").f_frsize>=P["operatingMarginBytes"]+A["peerAdditionalBudgetBytes"]
   save()
 verify(source,candidate);verify(donor,prior)
 assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"],3).strip()==P["donorSHA"]
 assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain=v1","--untracked-files=all"],5)
 command=["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(source/"Packages/NotebookKit"),"--project","Notebook","--profile","macOS-outbox-refresh-c8468208","--dependency-file",str(source/"Packages/NotebookKit/Package.resolved"),"--dependency-file",str(source/"Packages/NotesSyncKit/Package.resolved")]
 managed=json.loads(run(command,8))
 (E/"MANAGED-PLAN.json").write_text(json.dumps(managed,indent=2)+"\n")
 R.update(outcome="PASS",sourceVerified=710,donorVerifiedAfter=710,independentFileInodes=710,sourcePath=str(source),manifestSHA256=P["manifestSHA256"],sourceLogicalBytes=sum(x["bytes"] for x in candidate["files"]),managedPlan=managed,managedPlanSHA256=sha(E/"MANAGED-PLAN.json"),allocatedBytes=allocated(root))
 assert R["allocatedBytes"]<=P["newDiskForecastBytes"]
except Exception as e:
 R["outcome"]="FAILED_PARTIAL_PRESERVED";R["error"]=str(e);R["exception"]=type(e).__name__;R["traceback"]=traceback.format_exc()
finally:
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 R["endedAt"]=now();R["secondsRemainingForExternalClosure"]=max(0,end-time.monotonic());save()
 print(json.dumps({"outcome":R["outcome"],"result":str(E/"RESULT.json"),"sha256":sha(E/"RESULT.json"),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"filesCreated":R["filesCreated"],"error":R.get("error")}),flush=True)

sys.exit(0 if R["outcome"]=="PASS" else 1)
