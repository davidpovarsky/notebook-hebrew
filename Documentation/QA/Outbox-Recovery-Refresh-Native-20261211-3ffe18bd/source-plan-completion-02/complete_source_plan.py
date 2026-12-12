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
prior_lock=None
R.update(phase="metadata-only-source-plan-completion",sourceWrites=0,priorFailurePreserved=True)
try:
 save()
 assert root==E.parent and source.is_dir()
 lexical(root,directory=True);lexical(E,directory=True);lexical(source,directory=True);lexical(donor,directory=True)
 previous=root/"control-source-01"
 assert sha(previous/"RESULT.json")==P["priorResultSHA256"] and sha(previous/"PHYSICAL-CLOSURE.json")==P["priorPhysicalSHA256"]
 before=json.loads((previous/"RESULT.json").read_bytes());closed=json.loads((previous/"PHYSICAL-CLOSURE.json").read_bytes())
 assert before["outcome"]=="FAILED_PARTIAL_PRESERVED" and before["filesCreated"]==710
 assert closed["status"]=="PHYSICALLY_CLOSED" and closed["resultSHA256"]==P["priorResultSHA256"]
 prior_lock=(previous/"operation.lock").open("r");fcntl.flock(prior_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 lock=(E/"operation.lock").open("x+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert sha(previous/"SOURCE-c8468208.json")==P["manifestSHA256"]
 candidate=json.loads((previous/"SOURCE-c8468208.json").read_bytes())
 assert candidate["sourceSHA"]==P["sourceSHA"] and len(candidate["files"])==710
 prior_path=Path(P["donorManifest"]);assert sha(prior_path)==P["donorManifestSHA256"]
 prior=json.loads(prior_path.read_bytes());assert prior["sourceSHA"]==P["donorSHA"]
 assert {x["path"] for x in candidate["files"]}=={x["path"] for x in prior["files"]}
 verify(source,candidate);verify(donor,prior)
 assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"],3).strip()==P["donorSHA"]
 assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain=v1","--untracked-files=all"],5)
 command=["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(source/"Packages/NotebookKit"),"--project","Notebook","--profile","macOS-outbox-refresh-c8468208","--dependency-file",str(source/"Packages/NotebookKit/Package.resolved")]
 managed=json.loads(run(command,8))
 assert managed["workspace"]==str(source/"Packages/NotebookKit") and managed["project"]=="Notebook" and managed["profile"]=="macOS-outbox-refresh-c8468208"
 (E/"MANAGED-PLAN.json").write_text(json.dumps(managed,indent=2)+"\n")
 verify(source,candidate);verify(donor,prior)
 assert sha(previous/"RESULT.json")==P["priorResultSHA256"] and sha(previous/"PHYSICAL-CLOSURE.json")==P["priorPhysicalSHA256"]
 R.update(outcome="PASS",sourceVerified=710,donorVerifiedAfter=710,filesCreated=0,sourcePath=str(source),manifestSHA256=P["manifestSHA256"],sourceLogicalBytes=sum(x["bytes"] for x in candidate["files"]),managedPlan=managed,managedPlanSHA256=sha(E/"MANAGED-PLAN.json"),allocatedNewControlBytes=allocated(E),retainedSnapshotAllocatedBytes=allocated(root))
 assert R["allocatedNewControlBytes"]<=P["newDiskForecastBytes"] and R["retainedSnapshotAllocatedBytes"]<=P["retainedSnapshotCapBytes"]
except Exception as e:
 R["outcome"]="FAILED_PARTIAL_PRESERVED";R["error"]=str(e);R["exception"]=type(e).__name__;R["traceback"]=traceback.format_exc()
finally:
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 if prior_lock:fcntl.flock(prior_lock,fcntl.LOCK_UN);prior_lock.close()
 R["endedAt"]=now();R["secondsRemainingForExternalClosure"]=max(0,end-time.monotonic());save()
 print(json.dumps({"outcome":R["outcome"],"result":str(E/"RESULT.json"),"sha256":sha(E/"RESULT.json"),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"filesCreated":R["filesCreated"],"error":R.get("error")}),flush=True)
sys.exit(0 if R["outcome"]=="PASS" else 1)
