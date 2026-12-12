from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,re,traceback,contextlib
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
src=root/"source";ev=root/"evidence/notebookkit-native-02"
manifest_path=root/"inputs/SOURCE-f0b1de97.json"
manifest=json.loads(manifest_path.read_text())
plan=json.loads((root/"evidence/NOTEBOOKKIT-PLAN.json").read_text())
scratch=Path("/Users/m1/caches/managed/derived/8db0194e6b35b088f68a9e54")
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0")
expected_tests={
"NotesSyncLiveControlTests.testFencedHostPausePublishesPendingPauseThenActualCommittedCount",
"NotesSyncLiveControlTests.testLiveControlStateUsesRealPhaseAndPublishesPauseImmediately",
"NotesSyncActivityPublicationTests.testOnlyAnUnfinishedWriterHasAStaleDeadline",
"NotesSyncActivityPublicationTests.testNewLeasePublishesImmediatelyWhileHeartbeatRemainsThrottled",
"NextcloudSyncManagerTests.testPauseRetainsOwnershipUntilCompletionAndResumesExplicitly",
"NextcloudSyncManagerTests.testParentCancellationReachesOwnedWorkAndCannotReleaseItEarly",
"LocationTests.testAChosenMarkdownFileOpensWithoutAddingAFolder",
"LocationTests.testAFolderThatIsAFileIsNotAdded",
"LocationTests.testAChosenFolderKeepsTheBookmarkMadeFromThePickersURL",
"LocationTests.testAnUnreadableLocationsAlertRemovesIt"}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 bad=[]
 for f in manifest["files"]:
  p=src/f["path"]
  if not p.is_file() or p.stat().st_size!=f["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=f["sha256"] or stat.S_IMODE(p.stat().st_mode)!=(int(f["mode"],8)&0o777):bad.append(f["path"])
 return bad
def write(name,data):
 (ev/name).write_text(json.dumps(data,indent=2)+"\n")
def processes():
 q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="],text=True,capture_output=True,timeout=10,check=True)
 rows=[]
 for line in q.stdout.splitlines():
  v=line.split(None,4)
  if len(v)==5:
   rows.append({"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"rssBytes":int(v[3])*1024,"executable":v[4]})
 return rows
phase_groups=[]
absolute_deadline=time.monotonic()+800
def run_phase(name,args,timeout):
 started=now();log=ev/(name+".log");samples=[];reason=None;p=None
 with log.open("wb") as out:
  p=subprocess.Popen(args,cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  phase_groups.append(p.pid)
  write(name+"-RUN.json",{"command":args,"pid":p.pid,"pgid":p.pid,"startedAt":started})
  until=min(time.monotonic()+timeout,absolute_deadline);peak=0
  try:
   while p.poll() is None:
    owned=[x for x in processes() if x["pgid"]==p.pid]
    rss=sum(x["rssBytes"] for x in owned);peak=max(peak,rss);available=free()
    samples.append({"at":now(),"rssBytes":rss,"pids":[x["pid"] for x in owned],"freeBytes":available})
    if time.monotonic()>until:reason="TIMEOUT"
    if available<768*1024**2:reason="MATERIAL_ENOSPC_RISK"
    if reason:
     os.killpg(p.pid,signal.SIGTERM)
     try:p.wait(timeout=12)
     except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
     break
    time.sleep(2)
   rc=p.wait()
  except BaseException:
   if p.poll() is None:
    with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=12)
    except subprocess.TimeoutExpired:
     with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGKILL)
     p.wait()
   raise
 result={"startedAt":started,"endedAt":now(),"exitCode":rc,"stopReason":reason,"peakObservedGroupRSSBytes":peak,"samples":samples,"logBytes":log.stat().st_size,"logSHA256":hashlib.sha256(log.read_bytes()).hexdigest(),"command":args}
 write(name+"-RESULT.json",result)
 return result
result={"sourceSHA":manifest["sourceSHA"],"sourceManifestSHA256":hashlib.sha256(manifest_path.read_bytes()).hexdigest(),"startedAt":now(),"runnerPID":os.getpid(),"outcome":"NOT_RUN","phases":[],"scope":"Actual macOS focused NotebookKit tests; does not include iOS-only intent test bodies or full app UI","priorFailureEvidence":"../notebookkit-native-01"}
lock=None
try:
 assert not (ev/"RESULT.json").exists()
 assert manifest["sourceSHA"]=="f0b1de974750e5430bdfc747a3568e60aaba4f57"
 assert not verify(),"Frozen source mismatch"
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 gui=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip();assert gui=="Aqua",gui
 xcode=subprocess.check_output(["/usr/bin/xcrun","xcodebuild","-version"],text=True,env=env).strip();assert xcode=="Xcode 27.0\nBuild version 27A266a",xcode
 result.update({"bootstrap":gui,"toolchain":xcode,"freeBytesBefore":free(),"sourceFileCount":len(manifest["files"]),"scratch":str(scratch),"packages":plan["packages"],"estimatedIncrementalBytes":805306368,"operatingMarginBytes":1073741824,"peerAdditionalBudgetBytes":1610612736,"estimateIsEnforcedAllocation":False,"enforcedAdmissionBytes":3489660928,"runtimeEmergencyDiskFloorBytes":805306368,"memoryIsObservedNotCapped":True,"owner":"/root/native_quality","operationBoundSeconds":800,"expectedTests":sorted(expected_tests)})
 assert result["freeBytesBefore"]>3489660928,"Insufficient measured capacity for current warm package phase"
 write("PREFLIGHT.json",result)
 common=["--package-path",str(src/"Packages/NotebookKit"),"--scratch-path",str(scratch),"--cache-path",plan["packages"],"--skip-update"]
 resolve=run_phase("resolve",["/usr/bin/xcrun","swift","package",*common,"resolve","--force-resolved-versions"],120);result["phases"].append(resolve)
 assert resolve["exitCode"]==0 and not resolve["stopReason"],"Dependency resolve failed"
 assert not verify(),"Source changed during resolution"
 write("WORKSPACE-STATE.json",json.loads((scratch/"workspace-state.json").read_text()))
 selectors="NotesSyncLiveControlTests|NotesSyncActivityPublicationTests|NextcloudSyncManagerTests|LocationTests/(testAChosenMarkdownFileOpensWithoutAddingAFolder|testAFolderThatIsAFileIsNotAdded|testAChosenFolderKeepsTheBookmarkMadeFromThePickersURL|testAnUnreadableLocationsAlertRemovesIt)"
 test=run_phase("native",["/usr/bin/xcrun","swift","test",*common,"--disable-automatic-resolution","--jobs","2","--filter",selectors],650);result["phases"].append(test)
 raw=(ev/"native.log").read_text(errors="replace")
 passed=re.findall(r"Test Case '([^']+)' passed",raw)
 failed=re.findall(r"Test Case '([^']+)' failed",raw)
 skipped=re.findall(r"Test Case '([^']+)' skipped",raw)
 normalized=[re.sub(r"^-\[([^ ]+) ([^\]]+)\]$",r"\1.\2",x).replace("NotebookKitTests.","") for x in passed]
 result.update({"passedCases":passed,"normalizedPassedCases":normalized,"failedCases":failed,"skippedCases":skipped,"sourceMismatches":verify(),"nativeExitCode":test["exitCode"]})
 assert test["exitCode"]==0 and not test["stopReason"],"Native command failed"
 assert set(normalized)==expected_tests and len(normalized)==10 and not failed and not skipped and not result["sourceMismatches"],"Missing/failed/skipped native assertions or source mismatch"
 result["outcome"]="PASS"
except Exception as e:
 result["outcome"]="FAILED";result["error"]=str(e);result["traceback"]=traceback.format_exc()
finally:
 result["sourceMismatchesAfter"]=verify()
 closure=[]
 for i in range(2):
  closure.append({"at":now(),"remainingOwnedProcessGroups":[x for x in processes() if x["pgid"] in phase_groups]})
  if i==0:time.sleep(5)
 result["childClosureSamples"]=closure
 if any(x["remainingOwnedProcessGroups"] for x in closure):
  result["outcome"]="FAILED";result["closureError"]="Owned child process remains; operator follow-up required"
 if lock:
  fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result["endedAt"]=now();result["freeBytesAfter"]=free();write("RESULT.json",result)
 print(json.dumps({k:v for k,v in result.items() if k not in ["phases","traceback"]}))
