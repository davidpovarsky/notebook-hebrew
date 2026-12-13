from pathlib import Path
import os,sys,stat,json,time,datetime,hashlib,fcntl,socket,traceback,subprocess,re
started=time.monotonic();end=started+40
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-native-mac1-02")
result_raw=(ev/"RESULT.json").read_bytes()
assert hashlib.sha256(result_raw).hexdigest()=="ROOT_FILL_ACTUAL_RESULT_SHA256"
r=json.loads(result_raw);o=json.loads((ev/"OWNERSHIP.json").read_text());li=json.loads((ev/"LAUNCH-INTENT.json").read_text());lr=json.loads((ev/"LAUNCH-RESULT.json").read_text())
assert r["outcome"] in ["PASS","FAILED","HANDOFF_REQUIRED","FAILED_OPERATION_BOUND_EXCEEDED"] and lr["state"]=="WRAPPER_TERMINAL" and lr["exitCode"]==ROOT_FILL_PROVIDER_EXIT_CODE
assert not r["sourceMismatchesAfter"] and not r["appProductMismatchesAfter"]
assert r["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert r["admission"]["planSHA256"]=="07bd75e0f7040e7c820e0f0cfcd48f621b99d3a96d70154f211414e040625033"
absolute=datetime.datetime.fromisoformat(r["admission"]["absoluteDeadlineUTC"])
end=min(end,started+(absolute-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
assert time.monotonic()<end
qualified=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-qualification-mac1-02")
actual_inputs={"RESULT.json":"3f1e1701cab49f191dda33dccb81758d924991319b47d848e64a40b974d5ab34","PHYSICAL-CLOSURE.json":"7b93024acab0d681506be762a76979dae8751dcce37b2ae536b040514ff2726a","ARTIFACT-CHECKS.json":"031b7de08974470445c1f76de946400d03ca9f74987ac7fa42d6c9ea7ec21873","PRODUCT-FILES.json":"74890416edbf080a3d8331cfd4f564c53eba70ff863411c133adfe61149adf8d"}
for name,digest in actual_inputs.items():assert hashlib.sha256((qualified/name).read_bytes()).hexdigest()==digest
qresult=json.loads((qualified/"RESULT.json").read_text())
qfull=json.loads((qualified/"PHYSICAL-CLOSURE.json").read_text())
assert qresult["outcome"]=="PASS" and qfull["physicalClosureConfirmed"] is True and qresult["sourceSHA"]==r["sourceSHA"]
cache=qresult["cachePlan"]
if o["cachePlan"] is not None:
 assert cache==o["cachePlan"]==r["cachePlan"]==json.loads((ev/"MANAGED-PLAN.json").read_text())
else:
 assert not any((ev/n).exists() for n in ["DEVICE-CREATE-DISPATCH.json","TEST-RUN.json","BOOTSTATUS-RUN.json"])
assert cache["job_key"]=="0721da7b4bbcb2bb428dd750" and cache["package_key"]=="e4c21eb7ee12213e52f381db"
assert not (ev/"BUILD-RUN.json").exists() and not (ev/"BUILD-RESULT.json").exists()
lease_path=Path("/Users/m1/.local/state/mac-storage/leases")/(cache["job_key"]+".json")
lease_stat=lease_path.lstat()
assert stat.S_ISREG(lease_stat.st_mode) and not stat.S_ISLNK(lease_stat.st_mode) and lease_stat.st_uid==501 and lease_stat.st_nlink==1
lease_raw=lease_path.read_bytes();lease=json.loads(lease_raw)
assert all(lease[k]==v for k,v in cache.items())
assert lease["state"]=="finished" and isinstance(lease["child_pid"],int) and lease["child_pid"]>1
test=None
if (ev/"TEST-RUN.json").exists():
 test_run=json.loads((ev/"TEST-RUN.json").read_text())
 test=json.loads((ev/"TEST-RESULT.json").read_text())
 assert lease["pid"]==test_run["pid"] and lease["exit_code"]==test["exitCode"]
 assert test["command"]==test_run["command"] and test["command"][-1]=="test-without-building"
 assert "-only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure" in test["command"]
 assert "-only-testing:NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence" in test["command"]
else:
 assert hashlib.sha256(lease_raw).hexdigest()==qfull["managedLease"]["sha256"],"Native command absent but prior finished lease changed"
artifact_links={}
for name in ["ARTIFACT-CHECKS.json","PRODUCT-FILES.json","PRODUCT-CUSTODY.json"]:
 raw=(qualified/name).read_bytes()
 artifact_links[name]={"path":str(qualified/name),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
files=json.loads((qualified/"PRODUCT-FILES.json").read_text())
custody=json.loads((qualified/"PRODUCT-CUSTODY.json").read_text())
checks=json.loads((qualified/"ARTIFACT-CHECKS.json").read_text())
products=Path(cache["derived"])/"Build/Products";preserved=qualified/"preserved-products"
assert files["path"]==str(products) and custody["products"]==str(products) and custody["preservedProducts"]==str(preserved)
assert custody["exactBytesModesLinks"] is True and custody["archiveClaimed"] is False
assert custody["xctestrunSHA256"]==checks["xctestrun"]["sha256"] and checks["sourceSHA"]==r["sourceSHA"] and checks["cachePlan"]==cache
for path in [Path(cache["sources"]),Path(cache["derived"]),products,preserved]:
 metadata=path.lstat();assert stat.S_ISDIR(metadata.st_mode) and not stat.S_ISLNK(metadata.st_mode) and metadata.st_uid==501
artifact_links["currentProducts"]={"path":str(products),"preservedProducts":str(preserved),"manifestEntries":len(files["entries"]),"exactBytesModesLinksFromQualifier":True,"nativeControllerProductEqualityRequiredOnPASS":True,"externalRehashClaimed":False}
summary_sha=None
if r["outcome"]=="PASS":
 assert r["runtimeExecuted"] is True and test is not None and test["exitCode"]==0 and test["stopReason"] is None
 summary_raw=(ev/"TEST-SUMMARY.json").read_bytes();summary=json.loads(summary_raw);summary_sha=hashlib.sha256(summary_raw).hexdigest()
 assert summary==r["testSummary"] and summary["totalTestCount"]==summary["passedTests"]==2
 assert summary["failedTests"]==summary["skippedTests"]==summary["expectedFailures"]==0
 assert set(r["passedTestNames"])=={"NotesSyncLiveControlTests.testLivePauseIntentForwardsExactFenceAndPropagatesFailure","NotesSyncLiveControlTests.testLiveCancelIntentOnlyForwardsRequestWithExactFence"} and len(r["passedTestNames"])==2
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
for name in ["BOOTSTATUS-RESULT.json","TEST-RESULT.json"]:
 if not (ev/name).exists():continue
 command_result=json.loads((ev/name).read_text())
 for sample in command_result["samples"]:
  observation=sample["processObservation"]
  if observation["available"]:
   for row in observation["rows"]:
    assert isinstance(row["pid"],int) and row["pid"]>1 and isinstance(row["pgid"],int) and row["pgid"]>1
    pids.add(row["pid"]);groups.add(row["pgid"])
device=None;device_read=None
if o["deviceUDID"] is not None:
 owned=json.loads((ev/"DEVICE-OWNERSHIP.json").read_text());dispatched=json.loads((ev/"DEVICE-CREATE-DISPATCH.json").read_text());shutdown=json.loads((ev/"DEVICE-SHUTDOWN.json").read_text())
 udid=owned["udid"];assert re.fullmatch(r"[A-Fa-f0-9]{8}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{12}",udid) and udid==o["deviceUDID"]
 assert owned["owner"]==dispatched["owner"]=="/root/asana_quality_storage"
 assert owned["name"]==dispatched["name"]=="Notebook-1102-Callbacks-iPhone-Mac1-source03-3ffe18bd-02"
 assert owned["runtime"]==dispatched["runtime"]=="com.apple.CoreSimulator.SimRuntime.iOS-27-0"
 assert owned["deviceType"]==dispatched["deviceType"]=="com.apple.CoreSimulator.SimDeviceType.iPhone-18-Pro"
 assert owned["dataErased"] is False and shutdown["udid"]==udid and shutdown["exitCode"]==0 and shutdown["dataRetained"] is True
 observer=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/control-callback-qualification-mac1-02/callback-qualification/finite_observer.py")
 assert hashlib.sha256(observer.read_bytes()).hexdigest()=="e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5"
 sys.dont_write_bytecode=True;sys.path.insert(0,str(observer.parent))
 from finite_observer import terminate_owned
 command=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/xcrun","simctl","list","devices","--json"]
 left=end-time.monotonic();assert left>8
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 pids.add(p.pid);groups.add(p.pid)
 try:stdout,stderr=p.communicate(timeout=min(10,left-6))
 except BaseException:
  if p.poll() is None:terminate_owned(p,p.pid,end)
  raise
 assert p.returncode==0 and not stderr and len(stdout)<=262144
 listing=json.loads(stdout)["devices"]
 matches=[{**x,"runtime":runtime} for runtime,values in listing.items() for x in values if x.get("udid")==udid]
 assert len(matches)==1
 device=matches[0]
 assert device["name"]==owned["name"] and device["runtime"]==owned["runtime"] and device["deviceTypeIdentifier"]==owned["deviceType"] and device["state"]=="Shutdown"
 device_read={"command":command,"pid":p.pid,"pgid":p.pid,"exitCode":p.returncode,"stdoutBytes":len(stdout),"stdoutSHA256":hashlib.sha256(stdout).hexdigest(),"stderrSHA256":hashlib.sha256(stderr).hexdigest(),"onlyExactOwnedDeviceRetainedInReceipt":True}
 if r["outcome"]=="PASS":
  assert r["testSummary"]["devicesAndConfigurations"][0]["device"]["deviceId"]==udid
else:
 assert not (ev/"DEVICE-CREATE-DISPATCH.json").exists(),"Uncertain original create must remain HANDOFF; no replay or erase"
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
 if i==0:time.sleep(5)
compiler_absences={str(ev/x):not os.path.lexists(ev/x) for x in ["BUILD-RUN.json","BUILD-RESULT.json"]}
assert all(compiler_absences.values())
assert lease_path.read_bytes()==lease_raw
current_lease_stat=lease_path.lstat()
assert (current_lease_stat.st_dev,current_lease_stat.st_ino)==(lease_stat.st_dev,lease_stat.st_ino)
assert time.monotonic()<end
s=os.statvfs("/System/Volumes/Data")
out={"schema":"NotebookCallback.ExternalPhysicalClosure.v1","owner":"/root/asana_quality_storage","at":now(),"host":"Mac1","sourceSHA":r["sourceSHA"],"providerJob":"ROOT_FILL_ACTUAL_PROVIDER_JOB","providerNaturalTerminal":{"exitCode":ROOT_FILL_PROVIDER_EXIT_CODE,"finishedAt":"ROOT_FILL_PROVIDER_FINISHED_AT"},"resultSHA256":hashlib.sha256(result_raw).hexdigest(),"launchResultSHA256":hashlib.sha256((ev/"LAUNCH-RESULT.json").read_bytes()).hexdigest(),"outcome":"FULL_RECORDED_PROCESS_RETURN","physicalClosureConfirmed":True,"recordedPIDs":sorted(pids),"recordedPGIDs":sorted(groups),"samples":samples,"managedLease":{"path":str(lease_path),"sha256":hashlib.sha256(lease_raw).hexdigest(),"value":lease,"unchangedAcrossClosure":True},"artifactLinks":artifact_links,"compilerCommandAbsences":compiler_absences,"ownedDevice":device,"ownedDeviceRead":device_read,"deviceDataRetained":device is not None,"testSummarySHA256":summary_sha,"sourceMismatchesAfterFromResult":[],"appProductMismatchesAfterFromResult":[],"compilerInvoked":False,"cacheCopyInvoked":False,"nativeInvoked":(ev/"DEVICE-CREATE-DISPATCH.json").exists(),"testCommandInvoked":test is not None,"runtimeExecutedFromResult":r["runtimeExecuted"],"freeBytes":s.f_bavail*s.f_frsize,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerReturnRequiresProviderNaturalTerminal":True,"elapsedSeconds":time.monotonic()-started,"originalFailed01EvidencePreserved":True,"originalFailedBFT02EvidencePreserved":True,"actualResultOutcome":r["outcome"],"testResultSHA256":hashlib.sha256((ev/"TEST-RESULT.json").read_bytes()).hexdigest() if test is not None else None,"originalAbsoluteDeadlineUTC":absolute.isoformat()}
b=(json.dumps(out,indent=2)+"\n").encode()
p=ev/"PHYSICAL-CLOSURE.json"
with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"physicalPath":str(p),"physicalSHA256":hashlib.sha256(b).hexdigest(),"physical":out}))
