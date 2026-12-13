from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,re,traceback,contextlib,sys,importlib.util
sys.dont_write_bytecode=True
execution_path=Path(sys.argv[1]);admission_path=Path(sys.argv[2])
execution=json.loads(execution_path.read_bytes());admission=json.loads(admission_path.read_bytes())
assert admission["rootAllocationConfirmed"] is True and hashlib.sha256(execution_path.read_bytes()).hexdigest()==admission["planSHA256"]
assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==execution["controllerSHA256"]
assert hashlib.sha256((execution_path.parent/"finite_observer.py").read_bytes()).hexdigest()==execution["observerSHA256"]
sp=importlib.util.spec_from_file_location("original_finite",execution_path.parent/"finite_observer.py");H=importlib.util.module_from_spec(sp);sp.loader.exec_module(H)
whole_deadline=time.monotonic()+(datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"])-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
assert 60<whole_deadline-time.monotonic()<=860
signal.signal(signal.SIGTERM,lambda *_:(_ for _ in ()).throw(SystemExit(143)))
root=Path("/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd")
src=root/"source";ev=root/"evidence/notebookkit-c846-native-01"
manifest_path=root/"control-source-01/SOURCE-c8468208.json"
manifest=json.loads(manifest_path.read_text())
managed_path=root/"control-source-plan-02/MANAGED-PLAN.json"
assert hashlib.sha256(managed_path.read_bytes()).hexdigest()==execution["managedPlanSHA256"]
plan=json.loads(managed_path.read_text())
scratch=Path("/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a")
assert str(scratch)==plan["derived"]==execution["scratch"] and plan["packages"]==execution["packages"]
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0")
expected_tests={"AppleNotesSyncCheckpointBridgeTests.testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry","AppleNotesSyncCheckpointBridgeTests.testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions"}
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
absolute_deadline=min(time.monotonic()+800,whole_deadline-60)
assert absolute_deadline>time.monotonic()
allocation_baseline=None
extra_locks=[]
def allocated():
 paths=[str(p) for p in (scratch,Path(plan["packages"]),ev) if p.exists()]
 q=subprocess.run(["/usr/bin/du","-sk",*paths],capture_output=True,text=True,timeout=H.bounded_timeout(absolute_deadline,6),check=True)
 return sum(int(x.split(None,1)[0])*1024 for x in q.stdout.splitlines())
def take_lock(path):
 path=Path(path)
 if os.path.lexists(path):
  s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_uid in (0,501)
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 else:
  assert path.parent.is_dir() and not path.parent.is_symlink()
  fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BaseException:os.close(fd);raise
 extra_locks.append(fd)
def verify_pins():
 workspace=json.loads((scratch/"workspace-state.json").read_bytes())
 actual={x["packageRef"]["identity"]:x["state"]["checkoutState"]["revision"] for x in workspace["object"]["dependencies"] if x["state"].get("name")=="sourceControlCheckout"}
 assert actual=={x["identity"]:x["revision"] for x in execution["pins"]},"Resolved pin set differs"
 rows=[]
 for pin in execution["pins"]:
  p=scratch/"checkouts"/pin["directory"];assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501
  head=subprocess.check_output(["/usr/bin/git","-C",str(p),"rev-parse","HEAD"],text=True,env=dict(env,GIT_OPTIONAL_LOCKS="0"),timeout=H.bounded_timeout(absolute_deadline,4)).strip()
  clean=subprocess.check_output(["/usr/bin/git","-C",str(p),"status","--porcelain=v1","--untracked-files=all"],text=True,env=dict(env,GIT_OPTIONAL_LOCKS="0"),timeout=H.bounded_timeout(absolute_deadline,4))
  assert head==pin["revision"] and not clean,"Resolved checkout is not exact and clean"
  rows.append({"identity":pin["identity"],"path":str(p),"revision":head,"trackedAndUntrackedClean":True})
 return rows
def run_phase(name,args,timeout):
 started=now();log=ev/(name+".log");samples=[];reason=None;p=None
 with log.open("wb") as out:
  allowance=H.bounded_timeout(absolute_deadline,timeout)
  p=subprocess.Popen(args,cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  phase_groups.append(p.pid)
  write(name+"-RUN.json",{"command":args,"pid":p.pid,"pgid":p.pid,"startedAt":started})
  until=min(time.monotonic()+allowance,absolute_deadline);peak=0;last_allocation=0;growth=None
  try:
   while p.poll() is None:
    owned=[x for x in processes() if x["pgid"]==p.pid]
    rss=sum(x["rssBytes"] for x in owned);peak=max(peak,rss);available=free()
    samples.append({"at":now(),"rssBytes":rss,"pids":[x["pid"] for x in owned],"freeBytes":available})
    if time.monotonic()>until:reason="TIMEOUT"
    if available<768*1024**2:reason="MATERIAL_ENOSPC_RISK"
    if available<execution["operatingMarginBytes"]+admission["peerAdditionalBudgetBytes"]:reason="CURRENT_OS_AND_PEER_DISK_FLOOR"
    if rss>execution["monitoredOwnedRSSLimitBytes"]:reason="OWNED_RSS_FORECAST_EXCEEDED"
    if time.monotonic()-last_allocation>=10:
     measured=allocated();growth=max(0,measured-allocation_baseline);last_allocation=time.monotonic()
     samples[-1]["workingGrowthBytes"]=growth
     if growth>execution["newDiskEstimateBytes"]:reason="OWNED_NEW_DISK_FORECAST_EXCEEDED"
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
result={"sourceSHA":manifest["sourceSHA"],"sourceManifestSHA256":hashlib.sha256(manifest_path.read_bytes()).hexdigest(),"startedAt":now(),"runnerPID":os.getpid(),"outcome":"NOT_RUN","phases":[],"scope":"Actual macOS focused NotebookKit tests; does not include iOS-only intent test bodies or full app UI","priorFailureEvidence":str(root/"control-source-01/RESULT.json"),"sourceStageResultSHA256":execution["sourceStageReceiptSHA256"],"sourceStageClosureSHA256":execution["sourceStageClosureSHA256"]}
lock=None
try:
 assert not (ev/"RESULT.json").exists()
 assert manifest["sourceSHA"]=="c84682089f25ce6381a93765da13bb0c55dea557"
 assert hashlib.sha256(manifest_path.read_bytes()).hexdigest()==execution["sourceManifestSHA256"]
 assert hashlib.sha256(Path(execution["sourceStageReceiptPath"]).read_bytes()).hexdigest()==execution["sourceStageReceiptSHA256"]
 assert hashlib.sha256(Path(execution["sourceStageClosurePath"]).read_bytes()).hexdigest()==execution["sourceStageClosureSHA256"]
 assert json.loads(Path(execution["sourceStageReceiptPath"]).read_bytes())["outcome"]=="PASS"
 assert json.loads(Path(execution["sourceStageClosurePath"]).read_bytes())["status"]=="PHYSICALLY_CLOSED"
 assert not verify(),"Frozen source mismatch"
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert not os.path.lexists(scratch),"Distinct cold scratch must be absent before its first resolve"
 assert Path(plan["packages"]).is_dir() and not Path(plan["packages"]).is_symlink() and Path(plan["packages"]).stat().st_uid==501
 for path in execution["managedLockPaths"]:take_lock(path)
 allocation_baseline=allocated();result["allocationBaselineBytes"]=allocation_baseline
 gui=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip();assert gui=="Aqua",gui
 xcode=subprocess.check_output(["/usr/bin/xcrun","xcodebuild","-version"],text=True,env=env).strip();assert xcode=="Xcode 27.0\nBuild version 27A266a",xcode
 result.update({"bootstrap":gui,"toolchain":xcode,"freeBytesBefore":free(),"sourceFileCount":len(manifest["files"]),"scratch":str(scratch),"packages":plan["packages"],"estimatedIncrementalBytes":execution["newDiskEstimateBytes"],"estimateBasis":"Distinct cold forecast; historical original1GiB was not measured cold growth","operatingMarginBytes":execution["operatingMarginBytes"],"peerAdditionalBudgetBytes":admission["peerAdditionalBudgetBytes"],"estimateIsEnforcedAllocation":False,"enforcedAdmissionBytes":execution["newDiskEstimateBytes"]+execution["operatingMarginBytes"]+admission["peerAdditionalBudgetBytes"],"runtimeEmergencyDiskFloorBytes":805306368,"memoryIsObservedNotCapped":True,"monitoredOwnedRSSLimitBytes":execution["monitoredOwnedRSSLimitBytes"],"owner":"/root/native_quality","operationBoundSeconds":800,"expectedTests":sorted(expected_tests)})
 assert result["freeBytesBefore"]>result["enforcedAdmissionBytes"],"Insufficient current capacity for the distinct cold phase"
 write("PREFLIGHT.json",result)
 common=["--package-path",str(src/"Packages/NotebookKit"),"--scratch-path",str(scratch),"--cache-path",plan["packages"],"--skip-update"]
 resolve=run_phase("resolve",["/usr/bin/xcrun","swift","package",*common,"resolve","--force-resolved-versions"],120);result["phases"].append(resolve)
 assert resolve["exitCode"]==0 and not resolve["stopReason"],"Dependency resolve failed"
 assert not verify(),"Source changed during resolution"
 write("WORKSPACE-STATE.json",json.loads((scratch/"workspace-state.json").read_text()))
 result["resolvedPinChecks"]=verify_pins()
 selectors="AppleNotesSyncCheckpointBridgeTests/(testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry|testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions)"
 test=run_phase("native",["/usr/bin/xcrun","swift","test",*common,"--disable-automatic-resolution","--jobs","2","--filter",selectors],650);result["phases"].append(test)
 raw=(ev/"native.log").read_text(errors="replace")
 passed=re.findall(r"Test Case '([^']+)' passed",raw)
 failed=re.findall(r"Test Case '([^']+)' failed",raw)
 skipped=re.findall(r"Test Case '([^']+)' skipped",raw)
 normalized=[re.sub(r"^-\[([^ ]+) ([^\]]+)\]$",r"\1.\2",x).replace("NotebookKitTests.","") for x in passed]
 result.update({"passedCases":passed,"normalizedPassedCases":normalized,"failedCases":failed,"skippedCases":skipped,"sourceMismatches":verify(),"nativeExitCode":test["exitCode"]})
 assert test["exitCode"]==0 and not test["stopReason"],"Native command failed"
 assert set(normalized)==expected_tests and len(normalized)==2 and not failed and not skipped and not result["sourceMismatches"],"Missing/failed/skipped native assertions or source mismatch"
 result["resolvedPinChecksAfter"]=verify_pins()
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
 for fd in reversed(extra_locks):fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
 if lock:
  fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result["endedAt"]=now();result["freeBytesAfter"]=free();write("RESULT.json",result)
 print(json.dumps({k:v for k,v in result.items() if k not in ["phases","traceback"]}))

sys.exit(0 if result["outcome"]=="PASS" else 1)
