from pathlib import Path
import os,stat,socket,json,hashlib,time,datetime,fcntl
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
start=time.monotonic();now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-donor-diagnosis-01")
rb=(ev/"RESULT.json").read_bytes();assert hashlib.sha256(rb).hexdigest()=="bcd4c90ef5dd098f133afcce8e97a9a7c8337bc6037c3918eb83e4f641c15749"
r=json.loads(rb);o=json.loads((ev/"OWNERSHIP.json").read_text())
assert r["outcome"]=="READ_ONLY_DIAGNOSIS_COMPLETE"
pids=sorted({23042,23043,o["workerPID"]}|set(o["commandPIDs"]))
groups=sorted({23041,23043,o["workerPGID"]}|set(o["commandPGIDs"]))
locks=["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock","/Users/m1/.local/state/mac-storage/locks/0dd3a18084e38571f15567f7.workspace.lock"]
def absent(x,group=False):
 try:(os.killpg if group else os.kill)(x,0)
 except ProcessLookupError:return True
 return False
samples=[]
for i in range(2):
 assert time.monotonic()-start<20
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
v=os.statvfs("/System/Volumes/Data")
out={"owner":"/root/asana_quality_storage","at":now(),"outcome":"FULL_RECORDED_PROCESS_RETURN","physicalClosureConfirmed":True,"resultSHA256":hashlib.sha256(rb).hexdigest(),"providerJob":"job_19b0be781c5b","providerNaturalExit":0,"providerFinishedAt":"2026-12-12T03:21:16.545083+00:00","samples":samples,"recordedPIDs":pids,"recordedPGIDs":groups,"inputMutations":0,"cacheCopies":0,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerReturnRequiresNaturalProviderTerminal":True,"freeBytes":v.f_bavail*v.f_frsize}
b=(json.dumps(out,indent=2)+"\n").encode()
with (ev/"PHYSICAL-CLOSURE.json").open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(ev/"PHYSICAL-CLOSURE.json",501,20)
print(json.dumps({"physicalSHA256":hashlib.sha256(b).hexdigest(),"physicalRaw":b.decode(),"resultRaw":rb.decode(),"entryRaw":(ev/"ENTRY.json").read_text(),"ownershipRaw":(ev/"OWNERSHIP.json").read_text()}))
