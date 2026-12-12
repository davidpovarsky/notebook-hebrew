"""Independent bounded read of only this Archive's recorded PIDs, groups, locks and lease."""
from pathlib import Path
import os,sys,json,time,datetime,hashlib,subprocess,fcntl,socket,stat,base64
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
CFG=ROOT_FILL_EXECUTION_BINDING
end=REQUEST["deadlineEpoch"]
assert os.getuid()==0 and socket.gethostname()==CFG["hostname"]
def left(cap=3):
 r=end-time.time();assert r>0,"Original closure deadline exhausted";return min(r,cap)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,limit=2097152):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_size<=limit
 return json.loads(p.read_bytes())
mode=REQUEST["mode"];assert mode in ("stage","archive")
ev=Path(CFG["stageEvidencePath"] if mode=="stage" else CFG["archivePlan"]["evidencePath"])
rp=ev/"RESULT.json";result=read(rp);result_sha=sha(rp)
assert result["sourceSHA"]==CFG["sourceSHA"] and result["owner"]==CFG["owner"]
if mode=="stage":assert result_sha==REQUEST["resultSHA256"]
pids={REQUEST["rootPID"],result["controllerPID"]}
groups={x for x in (REQUEST.get("rootPGID"),result.get("controllerPGID")) if type(x) is int and x>1}
complete=REQUEST.get("rootTerminalObserved") is True
custody={"resultOutcome":result["outcome"],"sourceSHA":result["sourceSHA"]}
lease_path=None;lease_sha=None;locks=[];inventory=[]
if mode=="stage":
 for g in result.get("groups",[]):
  assert type(g["pid"]) is int and type(g["pgid"]) is int and g["pid"]>1 and g["pgid"]>1
  pids.add(g["pid"]);groups.add(g["pgid"])
 locks=list(CFG["stageLocks"])
else:
 complete=complete and REQUEST.get("launcherTerminalObserved") is True
 for key in ("childPID","childPGID"):
  assert type(REQUEST[key]) is int and REQUEST[key]>1
 pids.add(REQUEST["childPID"]);groups.add(REQUEST["childPGID"])
 for value in result.get("observedProcessGroups",[]):
  assert type(value) is int and value>1;groups.add(value);pids.add(value)
 for obs in result.get("processGroupClosure",[]):
  for row in obs.get("rows",[]):
   if type(row.get("pid")) is int:pids.add(row["pid"])
   if type(row.get("pgid")) is int and row["pgid"]>1:groups.add(row["pgid"])
 for q in sorted(ev.glob("[0-9][0-9][0-9]-*.json")):
  j=read(q)
  if all(k in j for k in ("argv","pid","pgid","exitCode")):
   pids.add(j["pid"]);groups.add(j["pgid"]);inventory.append({"path":str(q),"sha256":sha(q)})
 if result.get("archiveDispatched"):
  run=read(ev/"BUILD-RUN.json");assert run["command"]==CFG["archivePlan"]["command"]
  pids.add(run["pid"]);groups.add(run["pgid"])
  build=read(ev/"BUILD-RESULT.json",8388608)
  for sample in build.get("samples",[]):
   obs=sample.get("processObservation",{})
   for row in obs.get("rows",[]):
    if type(row.get("pid")) is int:pids.add(row["pid"])
    if type(row.get("pgid")) is int and row["pgid"]>1:groups.add(row["pgid"])
  lease_path=Path(CFG["archivePlan"]["managedLeasePath"])
  lease=read(lease_path)
  assert lease["job_key"]==CFG["archivePlan"]["cachePlan"]["job_key"] and lease["workspace"]==CFG["archivePlan"]["sourcePath"]
  lease_sha=sha(lease_path)
  for key in ("pid","child_pid"):
   if type(lease.get(key)) is int and lease[key]>1:pids.add(lease[key])
 elif os.path.lexists(CFG["archivePlan"]["managedLeasePath"]):
  complete=False
 locks=[str(Path(CFG["stageRoot"])/"archive.operation.lock"),"/Users/m1/.local/state/mac-storage/locks/"+CFG["archivePlan"]["cachePlan"]["workspace_lock_key"]]
 for name in ("SOURCE-BEFORE.json","SOURCE-AFTER.json","PINS-BEFORE.json","PINS-AFTER.json","PACKAGE-CACHE-BEFORE.json","PACKAGE-CACHE-AFTER.json"):
  q=ev/name
  custody[name]={"exists":q.is_file(),"sha256":sha(q) if q.is_file() and not q.is_symlink() else None}
observations=[]
for iteration in range(2):
 item={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pids":[],"groups":[],"locks":[]}
 allowance=left()
 q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],text=True,capture_output=True,timeout=allowance)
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
 for name in locks:
  p=Path(name);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_gid==20
  with p.open("rb") as f:
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN);free=True
   except BlockingIOError:free=False
  item["locks"].append({"path":name,"free":free})
 if lease_path is not None:
  lease=read(lease_path)
  assert lease["job_key"]==CFG["archivePlan"]["cachePlan"]["job_key"] and lease["workspace"]==CFG["archivePlan"]["sourcePath"]
  item["managedLease"]={"path":str(lease_path),"sha256":sha(lease_path),"state":lease.get("state"),"exit_code":lease.get("exit_code"),"pid":lease.get("pid"),"child_pid":lease.get("child_pid")}
  complete=complete and lease.get("state")=="finished" and sha(lease_path)==lease_sha
  for key in ("pid","child_pid"):
   if type(lease.get(key)) is int and lease[key] not in pids:
    complete=False
 observations.append(item)
 if iteration==0:
  assert left(3)>2;time.sleep(2)
full=complete and all(x["available"] and x["absent"] for o in observations for k in ("pids","groups") for x in o[k]) and all(x["free"] for o in observations for x in o["locks"])
full=full and time.time()<=end
record={"schema":"NotebookOriginalArchiveIndependentPhysical.v1","outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":result_sha,"sourceSHA":result["sourceSHA"],"mode":mode,"completeRecordedInventory":complete,"observations":observations,"probeInventory":inventory,"custody":custody,"noForeignSignals":True,"freeBytes":os.statvfs("/System/Volumes/Data").f_bavail*os.statvfs("/System/Volumes/Data").f_frsize,"retainedBytesNotFreed":True,"withinOriginalWholeDeadline":time.time()<=end}
q=ev/"PHYSICAL-CLOSURE.json";assert not os.path.lexists(q);left()
b=(json.dumps(record,indent=2,sort_keys=True)+"\n").encode()
with q.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","outcome":record["outcome"],"path":str(q),"sha256":hashlib.sha256(b).hexdigest(),"resultPath":str(rp),"resultSHA256":result_sha,"recordedPIDs":len(pids),"recordedGroups":len(groups),"rawPhysicalBase64":base64.b64encode(b).decode(),"rawResultBase64":base64.b64encode(rp.read_bytes()).decode()}),flush=True)
sys.exit(0 if full else 1)
