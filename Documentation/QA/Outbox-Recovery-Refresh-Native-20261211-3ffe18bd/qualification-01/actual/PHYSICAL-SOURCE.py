from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util
sys.dont_write_bytecode=True
E=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/outbox-refresh-native-read-01")
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(E/"RESULT.json")=="fa97918323655682d14ee219eada9c895f0e1dc5fcf0f150b506af0f90c4a729"
R=json.loads((E/"RESULT.json").read_bytes());A=json.loads((E/"ADMISSION.actual.json").read_bytes());ENTRY=json.loads((E/"ENTRY.json").read_bytes())
assert sha(E/"finite_observer.py")=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",E/"finite_observer.py");M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
deadline=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert deadline-time.monotonic()>6,"Original whole deadline expired before physical observation"
known={ENTRY["outerPID"],R["controllerPID"],67692}
groups={ENTRY["outerPGID"],R["controllerPGID"]}
for c in R["commands"]:known.add(c["pid"]);groups.add(c["pgid"])
samples=[]
for i in range(2):
 rows=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,timeout=M.bounded_timeout(deadline,3),check=True).stdout.splitlines()
 matches=[]
 for line in rows:
  v=line.strip().split(None,3)
  if len(v)==4 and (int(v[0]) in known or int(v[2]) in groups):matches.append({"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"executable":v[3]})
 samples.append({"at":M.now(),"matches":matches});assert not matches,"Recorded PID/group still present"
 if i==0:
  assert M.bounded_timeout(deadline,5)>=5
  time.sleep(5)
lock=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock")
lock_state={"path":str(lock),"exists":os.path.lexists(lock)}
if lock_state["exists"]:
 assert not lock.is_symlink()
 fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);lock_state["state"]="FREE"
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
else:lock_state["state"]="ABSENT_NO_CREATION"
assert sha(E/"RESULT.json")=="fa97918323655682d14ee219eada9c895f0e1dc5fcf0f150b506af0f90c4a729"
s=os.statvfs("/System/Volumes/Data")
F={"at":M.now(),"owner":"/root/native_quality","status":"PHYSICALLY_CLOSED","resultSHA256":sha(E/"RESULT.json"),"planSHA256":sha(E/"PLAN.read.prepared.json"),"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"samples":samples,"originalOperationLock":lock_state,"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=deadline,"freeBytes":s.f_bavail*s.f_frsize,"cacheQualified":R["cacheQualified"],"sourceQualified":R["sourceQualified"],"noAutomaticSuccessor":True,"budgetReturned":{"RAMBytes":268435456,"futureNEWBytes":16777216},"physicalObserverPID":os.getpid(),"physicalObserverProviderTerminalStillRequired":True}
p=E/"PHYSICAL-CLOSURE.json"
with p.open("x") as f:f.write(json.dumps(F,indent=2)+"\n")
os.chown(p,501,20);os.chmod(p,0o644)
files={}
for name in ("RESULT.json","ENTRY.json","ADMISSION.actual.json","PHYSICAL-CLOSURE.json"):
 b=(E/name).read_bytes();files[name]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"text":b.decode()}
print(json.dumps({"files":files,"receiptPath":str(p),"physicalSHA256":sha(p),"freeBytes":F["freeBytes"]}))
