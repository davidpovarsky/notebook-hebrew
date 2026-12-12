from pathlib import Path
import os,stat,socket,json,hashlib,time,datetime,fcntl
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
actual=json.loads("{\"providerNaturalTerminal\":true,\"providerNaturalExit\":0,\"providerJob\":\"job_2eb4763d196b\",\"providerFinishedAt\":\"2026-12-12T04:17:51.434928+00:00\",\"resultSHA256\":\"f2c4e7dfcb61858ae3070afe947a6bdb19c68a40de8411fa2faa8d9fb61bb06d\",\"absoluteDeadlineUTC\":\"2026-12-12T04:19:47.550770+00:00\",\"supervisorPIDs\":[38326,38327],\"supervisorPGIDs\":[38325,38327]}")
assert actual["providerNaturalTerminal"] is True and actual["providerNaturalExit"] in [0,1,124]
absolute=datetime.datetime.fromisoformat(actual["absoluteDeadlineUTC"].replace("Z","+00:00")).timestamp()
assert time.time()<absolute
start=time.monotonic();now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-static-five-read-01")
rb=(ev/"RESULT.json").read_bytes();assert hashlib.sha256(rb).hexdigest()==actual["resultSHA256"]
r=json.loads(rb);o=json.loads((ev/"OWNERSHIP.json").read_text())
assert r["outcome"] in ["STATIC_LINK_READ_COMPLETE","INCOMPLETE"]
pids=sorted(set(actual["supervisorPIDs"])|{o["workerPID"]}|set(o["commandPIDs"]))
groups=sorted(set(actual["supervisorPGIDs"])|{o["workerPGID"]}|set(o["commandPGIDs"]))
assert actual["supervisorPIDs"] and actual["supervisorPGIDs"] and all(type(x) is int and x>1 for x in pids+groups)
locks=["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock","/Users/m1/.local/state/mac-storage/locks/0dd3a18084e38571f15567f7.workspace.lock"]
lease=Path("/Users/m1/.local/state/mac-storage/leases/0721da7b4bbcb2bb428dd750.json")
assert hashlib.sha256(lease.read_bytes()).hexdigest()=="765a081b8840a553e7b284cf3ebf2919dcaf8e267531c829c052f59536e87136"
lv=json.loads(lease.read_text());assert lv["state"]=="finished" and lv["exit_code"]==0
def absent(x,group=False):
 try:(os.killpg if group else os.kill)(x,0)
 except ProcessLookupError:return True
 return False
samples=[]
for i in range(2):
 assert time.monotonic()-start<20 and time.time()<absolute
 ps=[{"pid":x,"absent":absent(x)} for x in pids];gs=[{"pgid":x,"absent":absent(x,True)} for x in groups];ls=[]
 for path in locks:
  p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20
  with p.open("rb") as f:
   t=os.fstat(f.fileno());assert (s.st_dev,s.st_ino)==(t.st_dev,t.st_ino)
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN)
  ls.append({"path":path,"free":True,"device":s.st_dev,"inode":s.st_ino})
 samples.append({"at":now(),"pids":ps,"groups":gs,"locks":ls})
 assert all(x["absent"] for x in ps+gs)
 if i==0:time.sleep(.5)
assert hashlib.sha256(lease.read_bytes()).hexdigest()=="765a081b8840a553e7b284cf3ebf2919dcaf8e267531c829c052f59536e87136"
if r.get("proof"):
 assert hashlib.sha256(Path(r["proof"]["path"]).read_bytes()).hexdigest()==r["proof"]["sha256"]
v=os.statvfs("/System/Volumes/Data")
out={"owner":"/root/asana_quality_storage","at":now(),"outcome":"FULL_RECORDED_PROCESS_RETURN","physicalClosureConfirmed":True,"resultSHA256":hashlib.sha256(rb).hexdigest(),"providerJob":actual["providerJob"],"providerNaturalExit":actual["providerNaturalExit"],"providerFinishedAt":actual["providerFinishedAt"],"samples":samples,"recordedPIDs":pids,"recordedPGIDs":groups,"inputMutations":0,"cacheCopies":0,"compilerInvocations":0,"runtimeExecuted":False,"preservationScope":"Source710, four pins and static input hashes are the worker RESULT before/after observations, not a new external product rehash.","finishedLeaseSHA256":"765a081b8840a553e7b284cf3ebf2919dcaf8e267531c829c052f59536e87136","observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerReturnRequiresNaturalProviderTerminal":True,"freeBytes":v.f_bavail*v.f_frsize}
b=(json.dumps(out,indent=2)+"\n").encode()
assert len(b)<256*1024 and sum(p.stat().st_blocks*512 for p in ev.iterdir() if p.is_file())+len(b)+65536<16*1024**2
with (ev/"PHYSICAL-CLOSURE.json").open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(ev/"PHYSICAL-CLOSURE.json",501,20)
print(json.dumps({"physicalSHA256":hashlib.sha256(b).hexdigest(),"physicalRaw":b.decode(),"resultRaw":rb.decode(),"entryRaw":(ev/"ENTRY.json").read_text(),"ownershipRaw":(ev/"OWNERSHIP.json").read_text(),"proofRaw":(ev/"STATIC-LINK-READONLY.json").read_text() if r.get("proof") else None}))
