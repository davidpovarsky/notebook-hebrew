"""External observed closure for the source snapshot only; no successor dispatch."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat
sys.dont_write_bytecode=True
ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")
E=Path("/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd/control-source-plan-02")
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(E/"RESULT.json")==ACTUAL["resultSHA256"]
R=json.loads((E/"RESULT.json").read_bytes());A=json.loads((E/"ADMISSION.actual.json").read_bytes());ENTRY=json.loads((E/"ENTRY.json").read_bytes())
assert sha(E/"finite_observer.py")=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",E/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
deadline=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert deadline-time.monotonic()>6,"Original whole deadline expired before physical observation"
known={ENTRY["outerPID"],R["controllerPID"],ACTUAL["launcherChildPID"]};groups={ENTRY["outerPGID"],R["controllerPGID"],ACTUAL["launcherChildPGID"]}
for c in R["commands"]+ENTRY["guardCommands"]:known.add(c["pid"]);groups.add(c["pgid"])
samples=[]
for i in range(2):
 rows=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,timeout=H.bounded_timeout(deadline,3),check=True).stdout.splitlines()
 matches=[]
 for line in rows:
  v=line.strip().split(None,3)
  if len(v)==4 and (int(v[0]) in known or int(v[2]) in groups):matches.append({"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"executable":v[3]})
 samples.append({"at":H.now(),"matches":matches});assert not matches,"Recorded PID/group still present"
 if i==0:
  assert H.bounded_timeout(deadline,5)>=5
  time.sleep(5)
lock=E/"operation.lock"
for checked_lock in (lock,E.parent/"control-source-01/operation.lock"):
 s=checked_lock.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and not checked_lock.is_symlink()
 fd=os.open(checked_lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
assert sha(E/"RESULT.json")==ACTUAL["resultSHA256"]
s=os.statvfs("/System/Volumes/Data")
F={"at":H.now(),"owner":"/root/native_quality","status":"PHYSICALLY_CLOSED","outcome":R["outcome"],"resultSHA256":sha(E/"RESULT.json"),"planSHA256":sha(E/"PLAN.source-plan.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"operationLock":{"path":str(lock),"state":"FREE"},"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":268435456,"futureNEWBytes":16777216},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
p=E/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for n in ("RESULT.json","ENTRY.json","ADMISSION.actual.json","PHYSICAL-CLOSURE.json","MANAGED-PLAN.json"):
 if not (E/n).is_file():continue
 b=(E/n).read_bytes();files[n]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"text":b.decode()}
print(json.dumps({"files":files,"receiptPath":str(p),"physicalSHA256":sha(p),"freeBytes":F["freeBytes"]}))
