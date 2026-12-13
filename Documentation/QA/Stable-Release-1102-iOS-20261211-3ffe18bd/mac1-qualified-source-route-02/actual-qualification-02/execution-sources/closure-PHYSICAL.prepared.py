from pathlib import Path
import os,sys,stat,json,time,datetime,hashlib,fcntl,socket,traceback
started=time.monotonic();end=started+40
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-qualification-mac1-02")
result_raw=(ev/"RESULT.json").read_bytes()
assert hashlib.sha256(result_raw).hexdigest()=="ROOT_FILL_ACTUAL_RESULT_SHA256"
r=json.loads(result_raw);o=json.loads((ev/"OWNERSHIP.json").read_text());li=json.loads((ev/"LAUNCH-INTENT.json").read_text());lr=json.loads((ev/"LAUNCH-RESULT.json").read_text())
assert r["outcome"] in ["PASS","FAILED","HANDOFF_REQUIRED","FAILED_OPERATION_BOUND_EXCEEDED"] and lr["state"]=="WRAPPER_TERMINAL" and lr["exitCode"]==ROOT_FILL_PROVIDER_EXIT_CODE
assert not r["sourceMismatchesAfter"] and not r["appProductMismatchesAfter"] and r["runtimeExecuted"] is False
assert r["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert r["admission"]["planSHA256"]=="53e9a5799d49d15936b30cb811243242ba35c25da2f7f205fb1a276026c66a2e"
absolute=datetime.datetime.fromisoformat(r["admission"]["absoluteDeadlineUTC"])
end=min(end,started+(absolute-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
assert time.monotonic()<end
built=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-bft-mac1-02")
build_raw=(built/"BUILD-RESULT.json").read_bytes();build=json.loads(build_raw)
assert hashlib.sha256(build_raw).hexdigest()=="ea272be89aee89fea2183df315bf14a4bc27adedb74690ce0dfc6c45239432c4"
build_run=json.loads((built/"BUILD-RUN.json").read_text())
assert not (ev/"BUILD-RUN.json").exists() and not (ev/"BUILD-RESULT.json").exists()
if r["outcome"]=="PASS":
 assert r["compilerRanThisPhase"] is False and r["compilationReusedFrom"]==str(built)
 assert r["priorBuildResultSHA256"]==hashlib.sha256(build_raw).hexdigest()
cache=o["cachePlan"];assert cache==r["cachePlan"]==json.loads((ev/"MANAGED-PLAN.json").read_text())
assert cache["job_key"]=="0721da7b4bbcb2bb428dd750" and cache["package_key"]=="e4c21eb7ee12213e52f381db"
lease_path=Path("/Users/m1/.local/state/mac-storage/leases")/(cache["job_key"]+".json")
lease_stat=lease_path.lstat()
assert stat.S_ISREG(lease_stat.st_mode) and not stat.S_ISLNK(lease_stat.st_mode) and lease_stat.st_uid==501 and lease_stat.st_nlink==1
lease_raw=lease_path.read_bytes();lease=json.loads(lease_raw)
assert all(lease[k]==v for k,v in cache.items())
assert lease["state"]=="finished" and lease["pid"]==build_run["pid"] and lease["exit_code"]==build["exitCode"]
assert isinstance(lease["child_pid"],int) and lease["child_pid"]>1
artifact_links={}
if r["outcome"]=="PASS":
 for name,key in [("ARTIFACT-CHECKS.json","artifactChecksSHA256"),("PRODUCT-FILES.json","productFilesSHA256")]:
  raw=(ev/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==r[key]
  artifact_links[name]={"sha256":r[key],"bytes":len(raw)}
 files=json.loads((ev/"PRODUCT-FILES.json").read_text())
 custody_raw=(ev/"PRODUCT-CUSTODY.json").read_bytes();custody=json.loads(custody_raw)
 checks=json.loads((ev/"ARTIFACT-CHECKS.json").read_text())
 products=Path(cache["derived"])/"Build/Products";preserved=ev/"preserved-products"
 assert files["path"]==str(products) and custody["products"]==str(products) and custody["preservedProducts"]==str(preserved)
 assert custody["exactBytesModesLinks"] is True and custody["archiveClaimed"] is False
 assert custody["xctestrunSHA256"]==checks["xctestrun"]["sha256"] and checks["sourceSHA"]==r["sourceSHA"] and checks["cachePlan"]==cache
 for path in [Path(cache["sources"]),Path(cache["derived"]),products,preserved]:
  metadata=path.lstat();assert stat.S_ISDIR(metadata.st_mode) and not stat.S_ISLNK(metadata.st_mode) and metadata.st_uid==501
 artifact_links["PRODUCT-CUSTODY.json"]={"sha256":hashlib.sha256(custody_raw).hexdigest(),"bytes":len(custody_raw)}
 artifact_links["currentProducts"]={"path":str(products),"preservedProducts":str(preserved),"manifestEntries":len(files["entries"]),"exactBytesModesLinksFromController":True,"externalRehashClaimed":False}
pids={li["launcherPID"],lr["wrapperPID"],o["controllerPID"]};groups={li["launcherPGID"],lr["wrapperPGID"],o["controllerPGID"]}
for p in ev.glob("*-RUN.json"):
 assert time.monotonic()<end
 row=json.loads(p.read_text())
 for k in ["pid","wrapperPID","runnerPID"]:
  if isinstance(row.get(k),int):pids.add(row[k])
 for k in ["pgid","wrapperPGID"]:
  if isinstance(row.get(k),int):groups.add(row[k])
groups.update(o["commandPGIDs"])
pids.update([lease["pid"],lease["child_pid"]])
for sample in build["samples"]:
 observation=sample["processObservation"]
 if observation["available"]:
  for row in observation["rows"]:
   assert isinstance(row["pid"],int) and row["pid"]>1 and isinstance(row["pgid"],int) and row["pgid"]>1
   pids.add(row["pid"]);groups.add(row["pgid"])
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
native_absences={str(ev/x):not os.path.lexists(ev/x) for x in ["DEVICE-CREATE-DISPATCH.json","TEST-RUN.json"]}
assert all(native_absences.values())
assert lease_path.read_bytes()==lease_raw
current_lease_stat=lease_path.lstat()
assert (current_lease_stat.st_dev,current_lease_stat.st_ino)==(lease_stat.st_dev,lease_stat.st_ino)
assert time.monotonic()<end
s=os.statvfs("/System/Volumes/Data")
out={"schema":"NotebookCallback.ExternalPhysicalClosure.v1","owner":"/root/asana_quality_storage","at":now(),"host":"Mac1","sourceSHA":r["sourceSHA"],"providerJob":"ROOT_FILL_ACTUAL_PROVIDER_JOB","providerNaturalTerminal":{"exitCode":ROOT_FILL_PROVIDER_EXIT_CODE,"finishedAt":"ROOT_FILL_PROVIDER_FINISHED_AT"},"resultSHA256":hashlib.sha256(result_raw).hexdigest(),"launchResultSHA256":hashlib.sha256((ev/"LAUNCH-RESULT.json").read_bytes()).hexdigest(),"outcome":"FULL_RECORDED_PROCESS_RETURN","physicalClosureConfirmed":True,"recordedPIDs":sorted(pids),"recordedPGIDs":sorted(groups),"samples":samples,"managedLease":{"path":str(lease_path),"sha256":hashlib.sha256(lease_raw).hexdigest(),"value":lease,"unchangedAcrossClosure":True},"artifactLinks":artifact_links,"nativeCommandAbsences":native_absences,"sourceMismatchesAfterFromResult":[],"appProductMismatchesAfterFromResult":[],"compilerInvoked":False,"cacheCopyInvoked":False,"nativeInvoked":False,"freeBytes":s.f_bavail*s.f_frsize,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerReturnRequiresProviderNaturalTerminal":True,"elapsedSeconds":time.monotonic()-started,"originalFailed01EvidencePreserved":True,"originalFailedBFT02EvidencePreserved":True,"actualResultOutcome":r["outcome"],"buildResultSHA256":hashlib.sha256(build_raw).hexdigest(),"originalAbsoluteDeadlineUTC":absolute.isoformat()}
b=(json.dumps(out,indent=2)+"\n").encode()
p=ev/"PHYSICAL-CLOSURE.json"
with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"physicalPath":str(p),"physicalSHA256":hashlib.sha256(b).hexdigest(),"physical":out}))
