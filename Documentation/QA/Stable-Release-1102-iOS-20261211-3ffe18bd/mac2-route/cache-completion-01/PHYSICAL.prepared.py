# Independent post-terminal read of only the exact recorded producer identities and locks.
from pathlib import Path
import os,sys,json,time,datetime,hashlib,subprocess,fcntl,socket,stat
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
P=Path(REQUEST["root"]);end=REQUEST["deadlineEpoch"]
assert os.getuid()==0 and socket.gethostname()==REQUEST["hostname"]
def remaining(cap=3):
 r=end-time.time();assert r>0,"Closure deadline exhausted";return min(r,cap)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ev=P/"evidence/cache-completion-01";rp=ev/"RESULT.json"
result=json.loads(rp.read_bytes());assert sha(rp)==REQUEST["resultSHA256"]
pids={result["controllerPID"],REQUEST["launcherPID"],REQUEST["childPID"]}
groups={result["controllerPGID"],REQUEST["launcherPGID"],REQUEST["childPGID"]}
for g in result.get("groups",[]):pids.add(g["pid"]);groups.add(g["pgid"])
observations=[]
for iteration in range(2):
 item={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pids":[],"groups":[],"locks":[]}
 q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],text=True,capture_output=True,timeout=remaining())
 available=q.returncode==0;rows=[]
 if available:
  for line in q.stdout.splitlines():
   fields=line.split(None,3)
   if len(fields)==4:
    pid,ppid,pgid=map(int,fields[:3])
    if pid in pids or pgid in groups:rows.append({"pid":pid,"ppid":ppid,"pgid":pgid,"executable":fields[3]})
 for value in sorted(pids):item["pids"].append({"id":value,"available":available,"absent":available and not any(r["pid"]==value for r in rows)})
 for value in sorted(groups):item["groups"].append({"id":value,"available":available,"absent":available and not any(r["pgid"]==value for r in rows)})
 item["remainingRecordedOwnedRows"]=rows
 for name in result.get("lockPaths",[]):
  p=Path(name);assert p.is_file() and not p.is_symlink()
  historical=result.get("role")=="export" and name=="/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/transport-private-cache-completion-01/operation.lock"
  if historical:
   assert all(not q.is_symlink() for q in [p,*p.parents])
   s=p.lstat()
   assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_dev,s.st_ino,s.st_size)==(0,20,0o644,1,16777232,149466680,0),"Historical transport lock identity changed"
  else:assert p.stat().st_uid==501
  with p.open("rb") as f:
   if historical:
    s=os.fstat(f.fileno())
    assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_dev,s.st_ino,s.st_size)==(0,20,0o644,1,16777232,149466680,0),"Opened historical transport lock identity changed"
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN);free=True
   except BlockingIOError:free=False
  item["locks"].append({"path":name,"free":free})
 observations.append(item)
 if iteration==0:
  assert remaining(3)>2;time.sleep(2)
full=all(x["available"] and x["absent"] for o in observations for k in ("pids","groups") for x in o[k]) and all(x["free"] for o in observations for x in o["locks"])
record={"outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":REQUEST["resultSHA256"],"sourceSHA":result["sourceSHA"],"observations":observations,"noForeignSignals":True,"freeBytes":os.statvfs("/System/Volumes/Data").f_bavail*os.statvfs("/System/Volumes/Data").f_frsize,"retainedBytesNotFreed":True}
q=ev/"PHYSICAL-CLOSURE.json";assert not os.path.lexists(q)
b=(json.dumps(record,indent=2)+"\n").encode()
with q.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","outcome":record["outcome"],"path":str(q),"sha256":hashlib.sha256(b).hexdigest(),"record":record}),flush=True)
sys.exit(0 if full else 1)
