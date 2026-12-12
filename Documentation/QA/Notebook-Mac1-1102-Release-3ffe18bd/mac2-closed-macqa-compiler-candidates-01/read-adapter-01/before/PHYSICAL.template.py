from pathlib import Path
import os,socket,time,datetime,json,hashlib,subprocess,fcntl,stat
assert os.getuid()==0 and socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/evidence/macqa-intermediates-read-01")
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ev/"RESULT.json")=="95f66999f9b36dfc0a0e95ad9db15c4a6ac11b79e073b54774546a87ba047cd4"
assert sha(ev/"WRAPPER-RESULT.json")=="b704f6fac0261e1db89b78b163a6d394d0077623373a02f1b07d58187d5c642e"
entry=json.loads((ev/"ENTRY.json").read_bytes());r=json.loads((ev/"RESULT.json").read_bytes());w=json.loads((ev/"WRAPPER-RESULT.json").read_bytes())
end=datetime.datetime.fromisoformat(entry["absoluteDeadlineUTC"]).timestamp()
assert end-time.time()>3
pids={entry["controllerPID"],entry["workerPID"],r["pid"]};pgs={entry["controllerPGID"],entry["workerPGID"],r["pgid"]}
for row in r["groups"]+w["rootExtraGroups"]:pids.add(row["pid"]);pgs.add(row["pgid"])
observations=[]
for n in range(2):
 assert end-time.time()>1
 cp=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,check=True,timeout=min(2,end-time.time()))
 remaining=[]
 for line in cp.stdout.splitlines():
  fields=line.split(None,3)
  if len(fields)==4 and (int(fields[0]) in pids or int(fields[2]) in pgs):remaining.append(line.strip())
 checks=[]
 for name in r["lockPaths"]:
  p=Path(name);s=p.lstat();assert stat.S_ISREG(s.st_mode)
  f=p.open("rb")
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);free=True;fcntl.flock(f,fcntl.LOCK_UN)
  except BlockingIOError:free=False
  finally:f.close()
  checks.append({"path":str(p),"free":free})
 observations.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"knownPIDAndPGRows":remaining,"locks":checks})
 if n==0:time.sleep(1)
full=all(not x["knownPIDAndPGRows"] and all(y["free"] for y in x["locks"]) for x in observations)
record={"outcome":"FULL_PHYSICAL_RETURN" if full else "OWNED_SCOPE_NOT_PROVEN_CLOSED","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":sha(ev/"RESULT.json"),"wrapperSHA256":sha(ev/"WRAPPER-RESULT.json"),"knownPIDs":sorted(pids),"knownPGIDs":sorted(pgs),"observations":observations,"providerJob":"job_0f1c20796b1f","providerNaturalExit":1,"providerFinishedAt":"2026-12-11T22:54:22.913045+00:00","withinOriginalWholeDeadline":time.time()<=end,"targetAbsent":not os.path.lexists(r["target"]),"inventoryCreated":os.path.lexists(ev/"INVENTORY.json"),"deletedFiles":0,"noAbsenceCauseOrFreedByteClaim":True,"freeBytes":os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize}
b=(json.dumps(record,indent=2)+"\n").encode()
with (ev/"PHYSICAL-CLOSURE.json").open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(ev/"PHYSICAL-CLOSURE.json",501,20)
print(json.dumps({"path":str(ev/"PHYSICAL-CLOSURE.json"),"sha256":hashlib.sha256(b).hexdigest(),"record":record}))
