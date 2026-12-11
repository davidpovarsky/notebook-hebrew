from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,re,socket,plistlib
from finite_observer import observe_groups,memory_observation,require_admission,require_resource_fit,bounded_timeout,terminate_owned
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0");src=root/"source"
ev=root/"recovery-3ffe18bd/ios-ui-four-02";built=root/"recovery-3ffe18bd/ios-bft-01"
PLAN_PATH=Path(__file__).parent/"PLAN.ui.continuation02.prepared.json"
plan=json.loads(PLAN_PATH.read_text())
source_manifest=root/"inputs/SOURCE-f0b1de97.json";manifest=json.loads(source_manifest.read_text())
app_plan=json.loads((Path(__file__).parent/"PLAN.bft.prepared.json").read_text())
checks=json.loads((built/"ARTIFACT-CHECKS.json").read_text())
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0")
selectors=[
"NotebookUITests/NotesSyncWave3UITests/testEnglishSettingsAndCommittedProgress",
"NotebookUITests/NotesSyncWave3UITests/testHebrewSettingsAndRecoveryControls",
"NotebookUITests/HebrewLocalizationUITests/testMixedHebrewEnglishNoteSurvivesEditingAndReopening",
"NotebookUITests/ShortcutsDiscoveryUITests/testSyncActionIsDiscoverableInSystemEditor"]
device_name="Notebook-PRO02-Sync-iPhone-3ffe18bd-01"
device_type="com.apple.CoreSimulator.SimDeviceType.iPhone-18-Pro"
runtime="com.apple.CoreSimulator.SimRuntime.iOS-27-0"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,v):(ev/name).write_text(json.dumps(v,indent=2)+"\n")
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def source_verify():
 bad=[]
 for f in manifest["files"]:
  p=src/f["path"]
  if not p.is_file() or p.stat().st_size!=f["bytes"] or sha(p)!=f["sha256"] or stat.S_IMODE(p.stat().st_mode)!=(int(f["mode"],8)&0o777):bad.append(f["path"])
 return bad
def product_verify():
 bad=[]
 for name in ["APP-FILES.json","UITEST-RUNNER-FILES.json"]:
  listing=json.loads((built/name).read_text());base=Path(listing["path"])
  for f in listing["files"]:
   p=base/f["path"]
   if not p.is_file() or p.stat().st_size!=f["bytes"] or sha(p)!=f["sha256"]:bad.append(str(p))
  for link in listing["symlinks"]:
   p=base/link["path"]
   if not p.is_symlink() or os.readlink(p)!=link["target"]:bad.append(str(p))
 xctestrun=Path(checks["xctestrun"]["path"])
 if sha(xctestrun)!=checks["xctestrun"]["sha256"]:bad.append(str(xctestrun))
 return bad
def device_context(stage):
 base=Path("/Users/m1/Library/Developer/CoreSimulator/Devices")/plan["reuseDeviceUDID"]
 assert base.is_dir() and not base.is_symlink(),"Owned device root unavailable"
 config=plistlib.loads((base/"device.plist").read_bytes())
 assert config["UDID"]==plan["reuseDeviceUDID"] and config["name"]==device_name
 assert config["runtime"]==plan["runtime"] and config["deviceType"]==plan["deviceType"],"Owned device runtime/type differs from plan"
 preferences=base/"data/Library/Preferences/.GlobalPreferences.plist"
 preferences_bytes=preferences.read_bytes()
 values=plistlib.loads(preferences_bytes);languages=values.get("AppleLanguages")
 assert isinstance(languages,list) and languages and isinstance(languages[0],str),"Global preferred language unobserved"
 assert languages[0].replace("_","-").split("-")[0].lower()=="en","System Shortcuts requires an observed English language family"
 containers=[];bundles=[];inspected=0
 for relative in ["data/Containers/Data/Application","data/Containers/Shared/AppGroup"]:
  for meta in (base/relative).glob("*/.com.apple.mobile_container_manager.metadata.plist"):
   bounded_timeout(deadline,1,reserve=60)
   value=plistlib.loads(meta.read_bytes());identifier=value.get("MCMMetadataIdentifier");inspected+=1
   assert isinstance(identifier,str) and identifier,"Container identifier unavailable"
   if any(marker in identifier.lower() for marker in ["notebookhebrew","notebookuitests"]):containers.append(identifier)
 for info in (base/"data/Containers/Bundle/Application").glob("*/*.app/Info.plist"):
  bounded_timeout(deadline,1,reserve=60)
  value=plistlib.loads(info.read_bytes());identifier=value.get("CFBundleIdentifier")
  assert isinstance(identifier,str) and identifier,"Installed bundle identifier unavailable"
  if any(marker in identifier.lower() for marker in ["notebookhebrew","notebookuitests"]):bundles.append(identifier)
 assert not containers and not bundles,"Reused device already has Notebook installation/data"
 observation={"at":now(),"stage":stage,"udid":plan["reuseDeviceUDID"],"globalPreferencesSHA256":hashlib.sha256(preferences_bytes).hexdigest(),"observedAppleLanguages":languages,"observedAppleLocale":values.get("AppleLocale"),"englishFamilyObserved":True,"containerMetadataChecked":inspected,"notebookContainers":containers,"notebookBundles":bundles,"setupWriteProvenance":"No pre-write snapshot; prior timed-out defaults write effect remains unproven","xctestConfiguration":{"testLanguage":"en","testRegion":"US"},"externalApplicationLocaleGuaranteedByFlags":False}
 write("DEVICE-CONTEXT-"+stage+".json",observation)
 return observation

def memory(sample_deadline=None):
 v=memory_observation(deadline=sample_deadline);v["freeBytes"]=free();return v
assert not (ev/"PREFLIGHT.json").exists() and not (ev/"ui-RUN.json").exists(), "Prior dispatch must be reconciled, never replayed"
admission=json.loads((ev/"ADMISSION.json").read_text())
deadline=require_admission(PLAN_PATH,admission,"ui");groups=[];device=None;lock=None
assert plan["selectedTests"]==selectors
def command(name,args,limit=60,monitor=False):
 log=ev/(name+".log");started=now();samples=[];reason=None;critical_since=None;missing_since=None
 with log.open("wb") as out:
  bounded_timeout(deadline,limit,reserve=plan["closureReserveSeconds"])
  p=subprocess.Popen(args,cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  groups.append(p.pid);write(name+"-RUN.json",{"startedAt":started,"pid":p.pid,"pgid":p.pid,"command":args})
  until=min(deadline-plan["closureReserveSeconds"],time.monotonic()+limit)
  try:
   while p.poll() is None:
    sample_deadline=min(until,time.monotonic()+6)
    sample=memory(sample_deadline) if monitor else {"at":now(),"freeBytes":free()}
    observation=observe_groups([p.pid],deadline=sample_deadline);owned=observation["rows"]
    sample.update({"ownedGroupRSSBytes":observation["rssBytes"],"ownedPIDs":[x["pid"] for x in owned] if owned is not None else None,"processObservation":observation})
    observations_available=observation["available"] and (not monitor or sample["available"])
    missing_since=(missing_since or time.monotonic()) if not observations_available else None
    if missing_since is not None and time.monotonic()-missing_since>=30:reason="OBSERVATION_UNAVAILABLE_30S"
    samples.append(sample)
    if monitor:
     critical=sample.get("pressure")==4
     critical_since=(critical_since or time.monotonic()) if critical else None
     if critical_since is not None and time.monotonic()-critical_since>=30:reason="SUSTAINED_CURRENT_CRITICAL_MEMORY_PRESSURE"
    if time.monotonic()>until:reason="TIMEOUT"
    if sample["freeBytes"]<805306368:reason="MATERIAL_ENOSPC_RISK"
    if reason:
     sample["termination"]=terminate_owned(p,p.pid,deadline)
     if not sample["termination"]["terminalObserved"]:reason="OWN_COMMAND_TERMINATION_UNOBSERVED"
     break
    time.sleep(3)
   rc=p.poll()
  except BaseException as monitor_error:
   if p.poll() is None:
    termination=terminate_owned(p,p.pid,deadline)
    samples.append({"at":now(),"termination":termination})
   write(name+"-RESULT.json",{"startedAt":started,"endedAt":now(),"exitCode":p.poll(),"stopReason":"MONITOR_EXCEPTION","error":str(monitor_error),"command":args,"samples":samples,"logBytes":log.stat().st_size,"logSHA256":sha(log)})
   raise
 v={"startedAt":started,"endedAt":now(),"exitCode":rc,"stopReason":reason,"command":args,"logBytes":log.stat().st_size,"logSHA256":sha(log),"samples":samples}
 write(name+"-RESULT.json",v)
 return v,log.read_text(errors="replace")
def required(name,args,limit=60,monitor=False):
 v,raw=command(name,args,limit,monitor);assert v["exitCode"]==0 and v["stopReason"] is None,(name,v["exitCode"],raw[-2500:])
 return raw
result={"owner":"/root/asana_quality_storage","sourceSHA":manifest["sourceSHA"],"sourceManifestSHA256":sha(source_manifest),"startedAt":now(),"runnerPID":os.getpid(),"outcome":"NOT_RUN","selectedTests":selectors,"appearance":"light","deviceName":device_name,"runtime":runtime,"operationBoundSeconds":1500,"estimatedNewDiskBytes":2147483648,"estimatedAdditionalMemoryBytes":3221225472,"memoryEstimateIsHardCap":False,"scope":"Actual original app EN/HE sync settings, mixed-language edit/save/reopen, actual Shortcuts discovery/insertion on one isolated simulator; no Apple Notes shortcut execution, physical device or release acceptance"}
try:
 assert not (ev/"RESULT.json").exists()
 admission=json.loads((ev/"ADMISSION.json").read_text())
 assert admission["owner"]=="/root/asana_quality_storage" and admission["rootNativeGranted"] is True
 assert socket.gethostname()==plan["host"] and os.getuid()==501
 assert subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=bounded_timeout(deadline,10,reserve=60)).strip()=="Aqua"
 assert subprocess.check_output(["/usr/bin/xcrun","xcodebuild","-version"],text=True,env=env,timeout=bounded_timeout(deadline,15,reserve=60)).strip()=="Xcode 27.0\nBuild version 27A266a"
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="f0b1de974750e5430bdfc747a3568e60aaba4f57"
 assert sha(built/"PHYSICAL-CLOSURE.json")==admission["bftPhysicalClosureSHA256"]
 assert sha(built/"RESULT.json")==admission["bftResultSHA256"]
 assert json.loads((built/"RESULT.json").read_text())["outcome"]=="PASS"
 bft_closure=json.loads((built/"PHYSICAL-CLOSURE.json").read_text())
 assert bft_closure["physicallyClosed"] is True and bft_closure["twoExternalChecks"] is True and bft_closure["sourceLockFree"] is True
 assert sha(source_manifest)==plan["sourceManifestSHA256"] and len(manifest["files"])==plan["sourceInputCount"],"Frozen source manifest changed"
 for item in plan["managedToolFiles"]:assert sha(Path(item["path"]))==item["sha256"],"Managed tool source changed"
 assert not source_verify() and not product_verify(),"Frozen source/product changed"
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 required_bytes=2147483648+1073741824+admission["peerAdditionalBudgetBytes"]
 result.update({"admission":admission,"freeBytesBefore":free(),"requiredAdmissionBytes":required_bytes,"memoryBefore":memory(min(deadline-60,time.monotonic()+6))})
 write("PRE-ENTRY-RESOURCES.json",{"at":now(),"memory":result["memoryBefore"],"freeBytes":result["freeBytesBefore"],"admission":admission})
 result["resourceFit"]=require_resource_fit(plan,admission,result["memoryBefore"],result["freeBytesBefore"])
 assert free()>required_bytes,"Insufficient current capacity"
 write("PREFLIGHT.json",result)
 devices=json.loads(required("device-inventory",["/usr/bin/xcrun","simctl","list","devices","--json"],30))
 assert admission["reuseOwnedUntestedDevice"] is True and admission["createFreshDevice"] is False
 prior=Path(plan["priorAttempt"]["evidenceRoot"])
 for name,expected_hash in plan["priorAttempt"]["receiptSHA256"].items():
  assert sha(prior/name)==expected_hash,"Prior attempt receipt changed: "+name
 assert admission["priorResultSHA256"]==plan["priorAttempt"]["receiptSHA256"]["RESULT.json"]
 assert admission["priorPhysicalClosureSHA256"]==plan["priorAttempt"]["receiptSHA256"]["PHYSICAL-CLOSURE.json"]
 assert admission["reuseDeviceUDID"]==plan["reuseDeviceUDID"]
 previous=json.loads((prior/"RESULT.json").read_text());previous_owner=json.loads((prior/"DEVICE-OWNERSHIP.json").read_text())
 previous_closure=json.loads((prior/"PHYSICAL-CLOSURE.json").read_text())
 assert previous["outcome"]=="FAILED" and previous["sourceSHA"]==manifest["sourceSHA"]
 assert previous["newDeviceCreated"] is True and previous["deviceUDID"]==plan["reuseDeviceUDID"]
 assert previous_owner["owner"]=="/root/asana_quality_storage" and previous_owner["udid"]==plan["reuseDeviceUDID"]
 assert previous_owner["newDeviceCreated"] is True and previous_owner["dataErased"] is False
 assert previous_closure["physicallyClosed"] is True and previous_closure["actualProductTestCount"]==0 and previous_closure["uiCommandDispatched"] is False
 assert not (prior/"ui-RUN.json").exists() and not previous["sourceMismatchesAfter"] and not previous["productMismatchesAfter"]
 actual_device=[d for items in devices["devices"].values() for d in items if d["udid"]==plan["reuseDeviceUDID"]]
 assert len(actual_device)==1 and actual_device[0]["name"]==device_name and actual_device[0]["state"]=="Shutdown"
 assert actual_device[0]["deviceTypeIdentifier"]==device_type and actual_device[0]["isAvailable"]
 runtime_list=json.loads(required("runtime-inventory",["/usr/bin/xcrun","simctl","list","runtimes","--json"],30))
 matches=[r for r in runtime_list["runtimes"] if r["identifier"]==runtime and r["isAvailable"]]
 assert len(matches)==1 and "arm64" in matches[0]["supportedArchitectures"]
 assert any(t["identifier"]==device_type for t in matches[0]["supportedDeviceTypes"])
 before_boot=device_context("before-boot")
 write("REUSE-QUALIFICATION.json",{"at":now(),"priorAttempt":plan["priorAttempt"],"deviceObservation":actual_device[0],"context":before_boot,"neverTested":True,"neverBooted":False,"newDeviceCreated":False,"dataErased":False})
 device=plan["reuseDeviceUDID"]
 result["deviceUDID"]=device;result["newDeviceCreated"]=False;result["reusedOwnedNeverTestedDevice"]=True
 write("DEVICE-OWNERSHIP.json",{"owner":"/root/asana_quality_storage","qualifiedAt":now(),"originalCreatedAt":previous_owner["createdAt"],"udid":device,"name":device_name,"deviceType":device_type,"runtime":runtime,"sourceSHA":manifest["sourceSHA"],"newDeviceCreated":False,"reusedFrom":str(prior/"DEVICE-OWNERSHIP.json"),"dataErased":False,"testData":"Same owned previously booted, never-Notebook-installed and never-tested synthetic device; fresh UUID app fixtures remain in the original tests"})
 required("boot",["/usr/bin/xcrun","simctl","boot",device],30)
 required("bootstatus",["/usr/bin/xcrun","simctl","bootstatus",device,"-b"],240,True)
 result["deviceContextAfterBoot"]=device_context("after-boot")
 required("appearance-set",["/usr/bin/xcrun","simctl","ui",device,"appearance","light"],30)
 appearance=required("appearance-read",["/usr/bin/xcrun","simctl","ui",device,"appearance"],30).strip()
 assert appearance=="light",appearance
 args=["/Users/m1/.local/bin/mac-storage","build","--workspace",str(src),"--project","Notebook","--profile","ios-simulator-sync-quality-3ffe18bd","--dependency-file",str(src/"Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"),"--need-gib","2","--margin-gib","1","--","-xctestrun",checks["xctestrun"]["path"],"-destination","platform=iOS Simulator,id="+device,"-testLanguage","en","-testRegion","US","-parallel-testing-enabled","NO","-maximum-concurrent-test-simulator-destinations","1","-test-timeouts-enabled","YES","-default-test-execution-time-allowance","240","-maximum-test-execution-time-allowance","300","-resultBundlePath",str(ev/"result.xcresult"),*["-only-testing:"+s for s in selectors],"test-without-building"]
 test,raw=command("ui",args,1080,True)
 result["uiCommand"]={k:v for k,v in test.items() if k!="samples"}
 if (ev/"result.xcresult").exists():
  report=required("test-summary",["/usr/bin/xcrun","xcresulttool","get","test-results","summary","--path",str(ev/"result.xcresult")],45)
  summary=json.loads(report);write("TEST-SUMMARY.json",summary);result["testSummary"]=summary
  exported,_=command("attachments",["/usr/bin/xcrun","xcresulttool","export","attachments","--path",str(ev/"result.xcresult"),"--output-path",str(ev/"attachments")],60)
  result["attachmentExport"]={k:v for k,v in exported.items() if k!="samples"}
 passed=re.findall(r"Test Case '([^']+)' passed",raw)
 normalized=[re.sub(r"^-\[([^ ]+) ([^\]]+)\]$",r"\1.\2",x).replace("NotebookUITests.","") for x in passed]
 result["passedTestNames"]=normalized
 assert test["exitCode"]==0 and test["stopReason"] is None,"Actual UI command failed"
 summary=result["testSummary"]
 assert summary["totalTestCount"]==4 and summary["passedTests"]==4 and summary["failedTests"]==0 and summary["skippedTests"]==0 and summary["expectedFailures"]==0,"Missing/failed/skipped UI cases"
 expected={s.split("/",1)[1].replace("/",".") for s in selectors}
 assert set(normalized)==expected and len(normalized)==4,"Unexpected actual UI case list"
 result["outcome"]="PASS"
except Exception as exc:
 result.update({"outcome":"FAILED","error":str(exc),"traceback":traceback.format_exc()})
finally:
 if device:
  try:
   p=subprocess.run(["/usr/bin/xcrun","simctl","shutdown",device],env=env,capture_output=True,text=True,timeout=bounded_timeout(deadline,45,reserve=17))
   write("DEVICE-SHUTDOWN.json",{"at":now(),"udid":device,"exitCode":p.returncode,"stdout":p.stdout,"stderr":p.stderr,"dataRetained":True})
   if p.returncode:result["deviceClosureError"]="Shutdown command failed"
  except (subprocess.TimeoutExpired,OSError,TimeoutError) as exc:
   result["deviceClosureError"]=str(exc)
   write("DEVICE-SHUTDOWN.json",{"at":now(),"udid":device,"exitCode":None,"error":str(exc),"dataRetained":True})
 result["sourceMismatchesAfter"]=source_verify();result["productMismatchesAfter"]=product_verify()
 if result["sourceMismatchesAfter"] or result["productMismatchesAfter"]:result["outcome"]="FAILED"
 closure=[]
 for i in range(2):
  observed=observe_groups(groups,deadline=min(deadline,time.monotonic()+6))
  closure.append({"at":now(),"observationAvailable":observed["available"],"remainingCommandGroups":observed["rows"],"observation":observed})
  if i==0:time.sleep(min(5,max(0,deadline-time.monotonic())))
 result["childClosureSamples"]=closure
 if any(not x["observationAvailable"] or x["remainingCommandGroups"] for x in closure) or result.get("deviceClosureError"):result["outcome"]="HANDOFF_REQUIRED";result["closureError"]="Owned scope remains or closure unobserved"
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 if time.monotonic()>deadline:result["outcome"]="FAILED_OPERATION_BOUND_EXCEEDED"
 result["endedAt"]=now();result["freeBytesAfter"]=free();result["controllerClosureRequiresExternalTwoChecks"]=True;result["budgetsReleased"]=False;write("RESULT.json",result)
 write("OWNERSHIP.json",{"at":now(),"state":"HANDOFF_REQUIRED" if result.get("closureError") else "CONTROLLER_EXTERNAL_CLOSURE_PENDING","owner":"/root/asana_quality_storage","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"commandPGIDs":groups,"deviceUDID":device,"budgetsReleased":False})
 print(json.dumps({k:v for k,v in result.items() if k not in ["traceback","admission"]}))
