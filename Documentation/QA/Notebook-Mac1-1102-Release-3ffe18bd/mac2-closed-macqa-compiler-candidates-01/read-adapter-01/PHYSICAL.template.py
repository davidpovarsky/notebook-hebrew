"""Independent two-observation closure; adapted from retained ee67 physical."""
from pathlib import Path
import os,socket,time,datetime,json,hashlib,subprocess,fcntl,stat,base64
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
CFG=ROOT_FILL_EXECUTION_BINDING
assert os.getuid()==0 and socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae"
ev=Path(CFG["evidenceRoot"]);assert ev.is_dir() and not ev.is_symlink()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(n,digest,cap=65536):
 p=ev/n;s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and not p.is_symlink()
 b=p.read_bytes();assert len(b)<cap and hashlib.sha256(b).hexdigest()==digest
 return b,json.loads(b)
rb,r=read("RESULT.json",REQUEST["resultSHA256"]);wb,w=read("WRAPPER-RESULT.json",REQUEST["wrapperSHA256"])
entry=json.loads((ev/"ENTRY.json").read_bytes());ad=json.loads((ev/"ADMISSION.json").read_bytes())
end=datetime.datetime.fromisoformat(entry["absoluteDeadlineUTC"]).timestamp()
assert end==REQUEST["phaseDeadlineEpoch"] and time.time()<REQUEST["deadlineEpoch"]<=end
assert ad["executionBindingSHA256"]==CFG["_sha256"] and ad["rootAllocationConfirmed"] is True
assert entry["rootPID"]==REQUEST["rootPID"] and entry["rootPGID"]==REQUEST["rootPGID"]==entry["rootPID"]
assert REQUEST["rootTerminalObserved"] and type(REQUEST["remoteNaturalExit"]) is int
assert w["workerExit"] is not None and r["physicalClosureRequired"] is True and "groups" in r
assert r["targets"]==CFG["literalTargets"] and w["evidence"]==str(ev)
pids={entry["rootPID"],entry["workerPID"],r["pid"]};pgs={entry["rootPGID"],entry["workerPGID"],r["pgid"]}
for row in r["groups"]+w["rootExtraGroups"]:
 assert type(row["pid"]) is int and row["pid"]>1 and row["pgid"]==row["pid"]
 pids.add(row["pid"]);pgs.add(row["pgid"])
assert all(x>1 for x in pids|pgs)
# A missing worker terminal/group inventory cannot be promoted to a physical FULL.
assert isinstance(r["groups"],list) and isinstance(w["rootExtraGroups"],list)
assert r.get("lockPaths",[]) in ([],CFG["lockPaths"])
observations=[]
for n in range(2):
 assert REQUEST["deadlineEpoch"]-time.time()>1
 cp=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,check=True,timeout=min(2,REQUEST["deadlineEpoch"]-time.time()))
 remaining=[]
 for line in cp.stdout.splitlines():
  fields=line.split(None,3)
  if len(fields)==4 and (int(fields[0]) in pids or int(fields[2]) in pgs):remaining.append(line.strip())
 checks=[]
 for name in CFG["lockPaths"]:
  p=Path(name);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and not p.is_symlink()
  f=p.open("rb")
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);free=True;fcntl.flock(f,fcntl.LOCK_UN)
  except BlockingIOError:free=False
  finally:f.close()
  checks.append({"path":str(p),"free":free})
 lp=Path(CFG["leasePath"]);assert not lp.is_symlink() and sha(lp)==CFG["leaseSHA256"]
 observations.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"knownPIDAndPGRows":remaining,"locks":checks,"finishedLeaseSHA256":CFG["leaseSHA256"]})
 if n==0:time.sleep(1)
full=all(not x["knownPIDAndPGRows"] and all(y["free"] for y in x["locks"]) for x in observations) and time.time()<=REQUEST["deadlineEpoch"]
record={"outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":REQUEST["resultSHA256"],"wrapperSHA256":REQUEST["wrapperSHA256"],"knownPIDs":sorted(pids),"knownPGIDs":sorted(pgs),"observations":observations,"originalRemoteNaturalExit":REQUEST["remoteNaturalExit"],"withinOriginalWholeDeadline":time.time()<=end,"deletionCalls":0,"noDeletionEligibilityClaim":True,"futureResourceReleaseRequiresOuterNaturalTerminal":True,"freeBytes":os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize}
b=(json.dumps(record,indent=2)+"\n").encode()
assert len(b)<65536 and sum(p.stat().st_size for p in ev.iterdir() if p.is_file())+len(b)<=16*1024**2
with (ev/"PHYSICAL-CLOSURE.json").open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(ev/"PHYSICAL-CLOSURE.json",501,20)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","outcome":record["outcome"],"path":str(ev/"PHYSICAL-CLOSURE.json"),"sha256":hashlib.sha256(b).hexdigest(),"resultSHA256":REQUEST["resultSHA256"],"wrapperSHA256":REQUEST["wrapperSHA256"],"rawPhysicalBase64":base64.b64encode(b).decode(),"rawResultBase64":base64.b64encode(rb).decode(),"rawWrapperBase64":base64.b64encode(wb).decode()}),flush=True)
sys_exit=0 if full else 1
raise SystemExit(sys_exit)
