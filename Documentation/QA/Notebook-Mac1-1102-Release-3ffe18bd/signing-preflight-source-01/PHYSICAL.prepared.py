from pathlib import Path
import os,socket,json,hashlib,datetime,time,subprocess,fcntl
REQ=ROOT_FILL_EXACT_TERMINAL_RECEIPTS
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/signing-preflight-mac1-01")
def read(n,expected):
 p=ev/n;assert p.is_file() and not p.is_symlink()
 b=p.read_bytes();assert len(b)<1048576 and hashlib.sha256(b).hexdigest()==expected
 return json.loads(b)
r=read("RESULT.json",REQ["resultSHA256"]);w=read("WRAPPER-RESULT.json",REQ["wrapperSHA256"])
entry=json.loads((ev/"ENTRY.json").read_bytes())
assert REQ["providerNaturalExit"]==w["exitCode"] and REQ["providerFinishedAt"]
end=datetime.datetime.fromisoformat(entry["absoluteDeadlineUTC"]).timestamp()
assert end-time.time()>3
pids={entry["controllerPID"],entry["workerPID"],r["controllerPID"]}
pgs={entry["controllerPGID"],entry["workerPGID"],r["controllerPGID"]}
for x in r["groups"]:pids.add(x["pid"]);pgs.add(x["pgid"])
plan=read("PLAN.prepared.json",entry["planSHA256"])
custody=plan["step"]["existingLaneLockCustody"]
expected=[] if custody is None else [custody["path"],plan["step"]["workspaceLockPath"]]
assert r.get("lockPaths",[]) in ([],expected[:1],expected)
samples=[]
for i in range(2):
 remaining=end-time.time();assert remaining>1
 cp=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,check=True,timeout=min(2,remaining))
 rows=[]
 for line in cp.stdout.splitlines():
  f=line.split(None,3)
  if len(f)==4 and (int(f[0]) in pids or int(f[2]) in pgs):rows.append(line.strip())
 lock_rows=[]
 for name in r.get("lockPaths",[]):
  path=Path(name);assert path.is_file() and not path.is_symlink() and path.stat().st_uid==501
  with path.open("rb") as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
   lock_rows.append({"path":name,"free":True})
   fcntl.flock(f,fcntl.LOCK_UN)
 samples.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"knownPIDAndPGRows":rows,"locks":lock_rows})
 if i==0:time.sleep(1)
full=all(not s["knownPIDAndPGRows"] for s in samples)
out={"outcome":"FULL_PHYSICAL_RETURN" if full else "OWNED_SCOPE_NOT_PROVEN_CLOSED","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":REQ["resultSHA256"],"wrapperSHA256":REQ["wrapperSHA256"],"observations":samples,"knownPIDs":sorted(pids),"knownPGIDs":sorted(pgs),"providerNaturalExit":REQ["providerNaturalExit"],"providerFinishedAt":REQ["providerFinishedAt"],"withinOriginalWholeDeadline":time.time()<=end,"profilePayloadPrinted":False,"noSignalsOrExistingFileWrites":True,"freeBytes":os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize}
b=(json.dumps(out,indent=2)+"\n").encode()
with (ev/"PHYSICAL-CLOSURE.json").open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(ev/"PHYSICAL-CLOSURE.json",501,20)
print(json.dumps({"path":str(ev/"PHYSICAL-CLOSURE.json"),"sha256":hashlib.sha256(b).hexdigest(),"record":out}))
