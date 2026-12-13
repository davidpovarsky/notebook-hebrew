from pathlib import Path
import os,sys,stat,json,time,datetime,hashlib,fcntl,socket,traceback
started=time.monotonic();end=started+40
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-bft-mac1-01")
result_raw=(ev/"RESULT.json").read_bytes()
assert hashlib.sha256(result_raw).hexdigest()=="5052dd83f1deddf380325289993f1c8b7db317f307aa9942a0cf24b4bb18abf7"
r=json.loads(result_raw);o=json.loads((ev/"OWNERSHIP.json").read_text());li=json.loads((ev/"LAUNCH-INTENT.json").read_text());lr=json.loads((ev/"LAUNCH-RESULT.json").read_text())
assert r["outcome"]=="FAILED" and lr["state"]=="WRAPPER_TERMINAL" and lr["exitCode"]==1
assert not r["sourceMismatchesAfter"] and not r["appProductMismatchesAfter"] and r["runtimeExecuted"] is False
assert "owned-pin-tree-0" in r["error"]
pids={li["launcherPID"],lr["wrapperPID"],o["controllerPID"]};groups={li["launcherPGID"],lr["wrapperPGID"],o["controllerPGID"]}
for p in ev.glob("*-RUN.json"):
 assert time.monotonic()<end
 row=json.loads(p.read_text())
 for k in ["pid","wrapperPID","runnerPID"]:
  if isinstance(row.get(k),int):pids.add(row[k])
 for k in ["pgid","wrapperPGID"]:
  if isinstance(row.get(k),int):groups.add(row[k])
groups.update(o["commandPGIDs"])
locks=[
"/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock",
"/Users/m1/.local/state/mac-storage/locks/0dd3a18084e38571f15567f7.workspace.lock",
"/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock"]
def absent(n,group=False):
 try:(os.killpg if group else os.kill)(n,0)
 except ProcessLookupError:return True
 return False
def lockfree(path):
 p=Path(path);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode)
 with p.open("rb") as f:
  t=os.fstat(f.fileno());assert (s.st_dev,s.st_ino)==(t.st_dev,t.st_ino)
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN)
 return {"path":path,"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"free":True}
samples=[]
for i in range(2):
 assert time.monotonic()<end
 ps=[{"pid":x,"absent":absent(x)} for x in sorted(pids)]
 gs=[{"pgid":x,"absent":absent(x,True)} for x in sorted(groups)]
 ls=[lockfree(p) for p in locks]
 samples.append({"at":now(),"pids":ps,"groups":gs,"locks":ls})
 assert all(x["absent"] for x in ps+gs)
 if i==0:time.sleep(.6)
absences={str(ev/x):not os.path.lexists(ev/x) for x in ["BUILD-RUN.json","CACHE-COPY-PLAN.json","SHARED-PACKAGE-REUSE.json","DEVICE-CREATE-DISPATCH.json","TEST-RUN.json","result.xcresult"]}
absences.update({o["cachePlan"][x]:not os.path.lexists(o["cachePlan"][x]) for x in ["sources","derived"]})
assert all(absences.values())
s=os.statvfs("/System/Volumes/Data")
out={"schema":"NotebookCallback.ExternalPhysicalClosure.v1","owner":"/root/asana_quality_storage","at":now(),"host":"Mac1","sourceSHA":r["sourceSHA"],"providerJob":"job_c77b28c7580e","providerNaturalTerminal":{"exitCode":1,"finishedAt":"2026-12-12T03:13:51.149315+00:00"},"resultSHA256":hashlib.sha256(result_raw).hexdigest(),"launchResultSHA256":hashlib.sha256((ev/"LAUNCH-RESULT.json").read_bytes()).hexdigest(),"outcome":"FULL_RECORDED_PROCESS_RETURN","physicalClosureConfirmed":True,"recordedPIDs":sorted(pids),"recordedPGIDs":sorted(groups),"samples":samples,"sharedPackageLeaseRequalification":"Not claimed by external closure; the admitted controller checked existing e4c leases before the donor-tree failure.","freshTargetAndCommandAbsences":absences,"sourceMismatchesAfterFromResult":[],"appProductMismatchesAfterFromResult":[],"compilerInvoked":False,"cacheCopyInvoked":False,"nativeInvoked":False,"freeBytes":s.f_bavail*s.f_frsize,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerReturnRequiresProviderNaturalTerminal":True,"elapsedSeconds":time.monotonic()-started,"priorClosureObservation":{"providerScript":"script_job_23858d943b2048b3975009eb20f651cf","exitCode":1,"beforePhysicalFile":True,"reason":"Optional existing-lease read exceeded local 65536-byte metadata assertion; no process/lock closure was claimed."}}
b=(json.dumps(out,indent=2)+"\n").encode()
p=ev/"PHYSICAL-CLOSURE.json"
with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"physicalPath":str(p),"physicalSHA256":hashlib.sha256(b).hexdigest(),"physical":out}))
