"""Observe only the original two-test phase's recorded processes and owned locks."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat
sys.dont_write_bytecode=True
ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")
ROOT=Path("/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd")
C=ROOT/"control-notebookkit-native-01";E=ROOT/"evidence/notebookkit-c846-native-01"
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(E/"RESULT.json")==ACTUAL["resultSHA256"]
R=json.loads((E/"RESULT.json").read_bytes());A=json.loads((C/"ADMISSION.actual.json").read_bytes());ENTRY=json.loads((C/"ENTRY.json").read_bytes());P=json.loads((C/"PLAN.native.prepared.json").read_bytes())
assert sha(C/"finite_observer.py")=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",C/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
deadline=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert deadline-time.monotonic()>6
known={ENTRY["outerPID"],R["runnerPID"],ACTUAL["launcherChildPID"]};groups={ENTRY["outerPGID"],ACTUAL["launcherChildPGID"]}
for x in ENTRY["guardCommands"]:known.add(x["pid"]);groups.add(x["pgid"])
for name in ("resolve","native"):
 p=E/(name+"-RUN.json")
 if p.exists():
  run=json.loads(p.read_bytes());known.add(run["pid"]);groups.add(run["pgid"])
 result=E/(name+"-RESULT.json")
 if result.exists():
  for sample in json.loads(result.read_bytes())["samples"]:known.update(sample["pids"])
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
for path in [str(ROOT/"notebookkit.operation.lock"),*P["managedLockPaths"]]:
 p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid in (0,501) and not p.is_symlink()
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);lock_rows.append({"path":path,"state":"FREE"})
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
assert sha(E/"RESULT.json")==ACTUAL["resultSHA256"]
s=os.statvfs("/System/Volumes/Data")
F={"at":H.now(),"owner":"/root/native_quality","status":"PHYSICALLY_CLOSED","outcome":R["outcome"],"resultSHA256":sha(E/"RESULT.json"),"planSHA256":sha(C/"PLAN.native.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"locks":lock_rows,"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":1610612736,"futureNEWBytes":2147483648},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
p=E/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for base,names in ((E,["RESULT.json","PHYSICAL-CLOSURE.json","PREFLIGHT.json","resolve-RUN.json","resolve-RESULT.json","native-RUN.json","native-RESULT.json","WORKSPACE-STATE.json"]),(C,["ENTRY.json","ADMISSION.actual.json"])):
 for n in names:
  p=base/n
  if p.is_file():
   b=p.read_bytes();files[n]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"text":b.decode()}
print(json.dumps({"files":files,"physicalSHA256":sha(E/"PHYSICAL-CLOSURE.json"),"physicalPath":str(E/"PHYSICAL-CLOSURE.json"),"freeBytes":F["freeBytes"]}))
