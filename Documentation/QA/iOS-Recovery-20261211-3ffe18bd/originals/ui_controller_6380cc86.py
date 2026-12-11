from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,re
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0");src=root/"source"
ev=root/"evidence/app-iphone-ui-03";built=root/"evidence/app-ios-bft-01"
source_manifest=root/"inputs/SOURCE-f0b1de97.json";manifest=json.loads(source_manifest.read_text())
app_plan=json.loads((root/"evidence/APP-NATIVE-PLAN-f0b1de97.json").read_text())
checks=json.loads((built/"ARTIFACT-CHECKS.json").read_text())
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0")
selectors=[
"NotebookUITests/NotesSyncWave3UITests/testEnglishSettingsAndCommittedProgress",
"NotebookUITests/NotesSyncWave3UITests/testHebrewSettingsAndRecoveryControls",
"NotebookUITests/HebrewLocalizationUITests/testMixedHebrewEnglishNoteSurvivesEditingAndReopening",
"NotebookUITests/ShortcutsDiscoveryUITests/testSyncActionIsDiscoverableInSystemEditor"]
device_name="Notebook-PRO02-Sync-iPhone-d2f85ca0"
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
def memory():
 q=subprocess.run(["/usr/sbin/sysctl","vm.swapusage","kern.memorystatus_vm_pressure_level"],capture_output=True,text=True,timeout=10)
 return {"at":now(),"sysctl":q.stdout,"sysctlError":q.stderr,"freeBytes":free()}
def procs():
 raw=subprocess.check_output(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,etime=,comm="],text=True,timeout=10)
 result=[]
 for line in raw.splitlines():
  a=line.split(None,5)
  if len(a)==6:result.append({"pid":int(a[0]),"ppid":int(a[1]),"pgid":int(a[2]),"rssBytes":int(a[3])*1024,"elapsed":a[4],"executable":a[5]})
 return result
deadline=time.monotonic()+1500;groups=[];device=None;lock=None
def command(name,args,limit=60,monitor=False):
 log=ev/(name+".log");started=now();samples=[];reason=None;critical_since=None
 with log.open("wb") as out:
  p=subprocess.Popen(args,cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  groups.append(p.pid);write(name+"-RUN.json",{"startedAt":started,"pid":p.pid,"pgid":p.pid,"command":args})
  until=min(deadline,time.monotonic()+limit)
  try:
   while p.poll() is None:
    sample=memory() if monitor else {"at":now(),"freeBytes":free()}
    owned=[x for x in procs() if x["pgid"]==p.pid]
    sample.update({"ownedGroupRSSBytes":sum(x["rssBytes"] for x in owned),"ownedPIDs":[x["pid"] for x in owned]})
    samples.append(sample)
    if monitor:
     critical="kern.memorystatus_vm_pressure_level: 4" in sample.get("sysctl","")
     critical_since=(critical_since or time.monotonic()) if critical else None
     if critical_since is not None and time.monotonic()-critical_since>=30:reason="SUSTAINED_CURRENT_CRITICAL_MEMORY_PRESSURE"
    if time.monotonic()>until:reason="TIMEOUT"
    if sample["freeBytes"]<805306368:reason="MATERIAL_ENOSPC_RISK"
    if reason:
     with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGTERM)
     try:p.wait(timeout=12)
     except subprocess.TimeoutExpired:
      with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGKILL)
      p.wait()
     break
    time.sleep(3)
   rc=p.wait()
  except BaseException:
   if p.poll() is None:
    with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=12)
    except subprocess.TimeoutExpired:
     with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGKILL)
     p.wait()
   raise
 v={"startedAt":started,"endedAt":now(),"exitCode":rc,"stopReason":reason,"command":args,"logBytes":log.stat().st_size,"logSHA256":sha(log),"samples":samples}
 write(name+"-RESULT.json",v)
 return v,log.read_text(errors="replace")
def required(name,args,limit=60,monitor=False):
 v,raw=command(name,args,limit,monitor);assert v["exitCode"]==0 and v["stopReason"] is None,(name,v["exitCode"],raw[-2500:])
 return raw
result={"owner":"/root/native_quality","sourceSHA":manifest["sourceSHA"],"sourceManifestSHA256":sha(source_manifest),"startedAt":now(),"runnerPID":os.getpid(),"outcome":"NOT_RUN","selectedTests":selectors,"appearance":"light","deviceName":device_name,"runtime":runtime,"operationBoundSeconds":1500,"estimatedNewDiskBytes":2147483648,"estimatedAdditionalMemoryBytes":3221225472,"memoryEstimateIsHardCap":False,"scope":"Actual original app EN/HE sync settings, mixed-language edit/save/reopen, actual Shortcuts discovery/insertion on one isolated simulator; no Apple Notes shortcut execution, physical device or release acceptance"}
try:
 assert not (ev/"RESULT.json").exists()
 admission=json.loads((ev/"ADMISSION.json").read_text())
 assert admission["owner"]=="/root/native_quality" and admission["rootWarmResumeGranted"] is True
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="f0b1de974750e5430bdfc747a3568e60aaba4f57"
 assert sha(built/"PHYSICAL-CLOSURE.json")=="7044c75c687070b02f77551e7e3d7e95bd7d7ab633421b306947df1e4afeb83c"
 assert not source_verify() and not product_verify(),"Frozen source/product changed"
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 required_bytes=2147483648+1073741824+admission["peerAdditionalBudgetBytes"]
 result.update({"admission":admission,"freeBytesBefore":free(),"requiredAdmissionBytes":required_bytes,"memoryBefore":memory()})
 assert free()>required_bytes,"Insufficient current capacity"
 write("PREFLIGHT.json",result)
 devices=json.loads(required("device-inventory",["/usr/bin/xcrun","simctl","list","devices","--json"],30))
 prior_path=root/"evidence/app-iphone-ui-01/DEVICE-OWNERSHIP.json"
 prior=json.loads(prior_path.read_text());device=prior["udid"]
 assert device=="B6AEB010-575C-40AD-AB42-30DC6919A63B" and prior["owner"]=="/root/native_quality"
 found=[d for items in devices["devices"].values() for d in items if d["udid"]==device]
 assert len(found)==1 and found[0]["state"]=="Shutdown" and found[0]["name"]==device_name,found
 result["deviceUDID"]=device;result["newDeviceCreated"]=False
 write("DEVICE-OWNERSHIP.json",{"owner":"/root/native_quality","resumedAt":now(),"udid":device,"name":device_name,"deviceType":device_type,"runtime":runtime,"sourceSHA":manifest["sourceSHA"],"priorOwnershipSHA256":sha(prior_path),"newDeviceCreated":False,"dataErased":False,"testData":"Same retained synthetic-only device; existing four tests and signing unchanged; no Apple Notes or credential action"})
 required("boot",["/usr/bin/xcrun","simctl","boot",device],30)
 required("bootstatus",["/usr/bin/xcrun","simctl","bootstatus",device,"-b"],240,True)
 required("system-language",["/usr/bin/xcrun","simctl","spawn",device,"defaults","write","-g","AppleLanguages","-array","en"],30)
 required("system-locale",["/usr/bin/xcrun","simctl","spawn",device,"defaults","write","-g","AppleLocale","en_US"],30)
 required("appearance-set",["/usr/bin/xcrun","simctl","ui",device,"appearance","light"],30)
 appearance=required("appearance-read",["/usr/bin/xcrun","simctl","ui",device,"appearance"],30).strip()
 assert appearance=="light",appearance
 args=["/Users/m1/.local/bin/mac-storage","build","--workspace",str(src),"--project","Notebook","--profile","ios-simulator-sync-quality-d2f85ca0","--dependency-file",str(src/"Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"),"--need-gib","2","--margin-gib","1","--","-xctestrun",checks["xctestrun"]["path"],"-destination","platform=iOS Simulator,id="+device,"-parallel-testing-enabled","NO","-maximum-concurrent-test-simulator-destinations","1","-test-timeouts-enabled","YES","-default-test-execution-time-allowance","240","-maximum-test-execution-time-allowance","300","-resultBundlePath",str(ev/"result.xcresult"),*["-only-testing:"+s for s in selectors],"test-without-building"]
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
  p=subprocess.run(["/usr/bin/xcrun","simctl","shutdown",device],env=env,capture_output=True,text=True,timeout=45)
  write("DEVICE-SHUTDOWN.json",{"at":now(),"udid":device,"exitCode":p.returncode,"stdout":p.stdout,"stderr":p.stderr,"dataRetained":True})
 result["sourceMismatchesAfter"]=source_verify();result["productMismatchesAfter"]=product_verify()
 if result["sourceMismatchesAfter"] or result["productMismatchesAfter"]:result["outcome"]="FAILED"
 closure=[]
 for i in range(2):
  closure.append({"at":now(),"remainingCommandGroups":[x for x in procs() if x["pgid"] in groups]})
  if i==0:time.sleep(5)
 result["childClosureSamples"]=closure
 if any(x["remainingCommandGroups"] for x in closure):result["outcome"]="FAILED";result["closureError"]="Owned command group remains"
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result["endedAt"]=now();result["freeBytesAfter"]=free();write("RESULT.json",result)
 print(json.dumps({k:v for k,v in result.items() if k not in ["traceback","admission"]}))
