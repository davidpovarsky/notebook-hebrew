from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,plistlib
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
src=root/"source";ev=root/"evidence/app-ios-bft-01"
plan=json.loads((root/"evidence/APP-NATIVE-PLAN-f0b1de97.json").read_text())
manifest_path=root/plan["sourceManifest"];manifest=json.loads(manifest_path.read_text())
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0")
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,data):(ev/name).write_text(json.dumps(data,indent=2)+"\n")
def verify():
 bad=[]
 for f in manifest["files"]:
  p=src/f["path"]
  if not p.is_file() or p.stat().st_size!=f["bytes"] or sha(p)!=f["sha256"] or stat.S_IMODE(p.stat().st_mode)!=(int(f["mode"],8)&0o777):bad.append(f["path"])
 return bad
def rows():
 q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,etime=,comm="],text=True,capture_output=True,timeout=10,check=True)
 found=[]
 for line in q.stdout.splitlines():
  a=line.split(None,5)
  if len(a)==6:found.append({"pid":int(a[0]),"ppid":int(a[1]),"pgid":int(a[2]),"rssBytes":int(a[3])*1024,"elapsed":a[4],"executable":a[5]})
 return found
def probe(name,args,timeout=40):
 p=subprocess.run(args,cwd=src,env=env,capture_output=True,timeout=timeout)
 log=ev/(name+".log");log.write_bytes(p.stdout+p.stderr)
 record={"command":args,"exitCode":p.returncode,"log":log.name,"bytes":log.stat().st_size,"sha256":sha(log)}
 return record
def file_manifest(base):
 files=[];links=[]
 for p in sorted(base.rglob("*")):
  if p.is_symlink():links.append({"path":str(p.relative_to(base)),"target":os.readlink(p)})
  elif p.is_file():files.append({"path":str(p.relative_to(base)),"bytes":p.stat().st_size,"sha256":sha(p)})
 return {"path":str(base),"files":files,"symlinks":links}
result={"sourceSHA":manifest["sourceSHA"],"manifestSHA256":sha(manifest_path),"runnerPID":os.getpid(),"owner":"/root/native_quality","startedAt":now(),"outcome":"NOT_RUN","scope":"Actual original Notebook app, four extensions and UI-test binary for arm64 iOS Simulator; not runtime UI or distribution signing","command":plan["command"]}
lock=None;proc=None;phase_group=None
try:
 assert not (ev/"RESULT.json").exists()
 admission=json.loads((ev/"ADMISSION.json").read_text())
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="f0b1de974750e5430bdfc747a3568e60aaba4f57"
 assert admission["owner"]=="/root/native_quality" and admission["rootAllocationConfirmed"] is True
 assert not verify(),"Frozen source mismatch"
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 gui=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip();assert gui=="Aqua",gui
 toolchain=subprocess.check_output(["/usr/bin/xcrun","xcodebuild","-version"],text=True,env=env).strip()
 assert toolchain=="Xcode 27.0\nBuild version 27A266a",toolchain
 requirement=plan["newDiskEstimateBytes"]+plan["operatingMarginBytes"]+admission["peerAdditionalBudgetBytes"]
 result.update({"bootstrap":gui,"toolchain":toolchain,"admission":admission,"freeBytesBefore":free(),"estimatedIncrementalBytes":plan["newDiskEstimateBytes"],"operatingMarginBytes":plan["operatingMarginBytes"],"requiredAdmissionBytes":requirement,"estimateIsEnforcedAllocation":False,"rssScope":"Observed owned process group, excludes unattached shared Xcode services","runtimeEmergencyDiskFloorBytes":805306368})
 assert result["freeBytesBefore"]>requirement,"Measured capacity does not fit current app estimate plus peer growth plus operating margin"
 assert not Path(plan["command"][plan["command"].index("-resultBundlePath")+1]).exists(),"Result bundle already exists"
 write("PREFLIGHT.json",result)
 samples=[];peak=0;stop_reason=None;started=now();log=ev/"build.log"
 with log.open("wb") as out:
  proc=subprocess.Popen(plan["command"],cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  phase_group=proc.pid
  write("BUILD-RUN.json",{"startedAt":started,"pid":proc.pid,"pgid":proc.pid,"command":plan["command"]})
  deadline=time.monotonic()+1500
  while proc.poll() is None:
   owned=[x for x in rows() if x["pgid"]==phase_group];rss=sum(x["rssBytes"] for x in owned);peak=max(peak,rss)
   samples.append({"at":now(),"rssBytes":rss,"processes":owned,"freeBytes":free()})
   if time.monotonic()>deadline:stop_reason="TIMEOUT"
   if samples[-1]["freeBytes"]<805306368:stop_reason="MATERIAL_ENOSPC_RISK"
   if stop_reason:
    with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGTERM)
    try:proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
     with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGKILL)
     proc.wait()
    break
   time.sleep(3)
  rc=proc.wait()
 phase={"startedAt":started,"endedAt":now(),"exitCode":rc,"stopReason":stop_reason,"peakObservedGroupRSSBytes":peak,"samples":samples,"logBytes":log.stat().st_size,"logSHA256":sha(log)}
 write("BUILD-RESULT.json",phase)
 result["build"]={k:v for k,v in phase.items() if k!="samples"}
 assert rc==0 and stop_reason is None,"Full app build command failed"
 assert not verify(),"Frozen source changed during build"
 products=Path(plan["cachePlan"]["derived"])/"Build/Products"
 app=products/"Debug-iphonesimulator/Notebook.app"
 assert app.is_dir(),"Actual app product missing"
 expected={"Notebook.app":"com.davidpovarsky.NotebookHebrew","NotebookWidgets.appex":"com.davidpovarsky.NotebookHebrew.Widgets","NotebookShare.appex":"com.davidpovarsky.NotebookHebrew.Share","NotebookQuickLook.appex":"com.davidpovarsky.NotebookHebrew.QuickLook","NotebookThumbnail.appex":"com.davidpovarsky.NotebookHebrew.Thumbnail"}
 artifact_paths=[app]+[app/"PlugIns"/name for name in list(expected)[1:]]
 artifact_info=[]
 for artifact in artifact_paths:
  assert artifact.is_dir(),str(artifact)+" missing"
  info=plistlib.loads((artifact/"Info.plist").read_bytes())
  assert info["CFBundleIdentifier"]==expected[artifact.name],(artifact.name,info)
  assert info["CFBundleShortVersionString"]=="1.5.2" and str(info["CFBundleVersion"])=="2026120702"
  assert "iPhoneSimulator" in info.get("CFBundleSupportedPlatforms",[]),(artifact.name,info)
  signing=probe("codesign-"+artifact.stem,["/usr/bin/codesign","--verify","--deep","--strict","--verbose=4",str(artifact)])
  assert signing["exitCode"]==0,(artifact.name,"codesign failed")
  entitlements=probe("entitlements-"+artifact.stem,["/usr/bin/codesign","--display","--entitlements","-",str(artifact)])
  artifact_info.append({"path":str(artifact),"info":{k:info.get(k) for k in ["CFBundleIdentifier","CFBundleVersion","CFBundleShortVersionString","CFBundleSupportedPlatforms","UIApplicationSceneManifest"]},"signing":signing,"entitlements":entitlements})
 framework=app/"Frameworks/NotebookKit.framework"
 assert framework.is_dir(),"Dynamic original NotebookKit framework missing"
 assert (framework/"PrivacyInfo.xcprivacy").is_file(),"NotebookKit privacy manifest missing"
 metadata=framework/"Metadata.appintents"
 for name in ["extract.actionsdata","extract.packagedata"]:
  assert (metadata/name).is_file() and (metadata/name).stat().st_size>0,"Generated App Intents metadata missing: "+name
 generated=products/"Debug-iphonesimulator/NotebookKit.appintents/Metadata.appintents"
 assert generated.is_dir(),"Generated metadata input not found for byte comparison"
 comparisons=[]
 for p in metadata.iterdir():
  if p.is_file():
   original=generated/p.name
   assert original.is_file() and sha(p)==sha(original),"Framework metadata differs from generated input: "+p.name
   comparisons.append({"name":p.name,"sha256":sha(p),"bytes":p.stat().st_size})
 bundles=[p.name for p in framework.glob("*.bundle")]
 assert bundles,"NotebookKit resource bundles missing"
 xctestrun=list(products.glob("*.xctestrun"));assert len(xctestrun)==1,("Unexpected xctestrun files",[str(p) for p in xctestrun])
 ui_runner=products/"Debug-iphonesimulator/NotebookUITests-Runner.app";assert ui_runner.is_dir(),"Actual UI test runner missing"
 ui_signing=probe("codesign-NotebookUITests-Runner",["/usr/bin/codesign","--verify","--deep","--strict","--verbose=4",str(ui_runner)])
 assert ui_signing["exitCode"]==0,"UI test runner signing failed"
 write("APP-FILES.json",file_manifest(app))
 write("UITEST-RUNNER-FILES.json",file_manifest(ui_runner))
 write("ARTIFACT-CHECKS.json",{"sourceSHA":manifest["sourceSHA"],"artifactInfo":artifact_info,"frameworkResourceBundles":bundles,"frameworkLocalizations":[str(p.relative_to(framework)) for p in framework.rglob("*.lproj")],"metadataVerbatimComparison":comparisons,"xctestrun":{"path":str(xctestrun[0]),"bytes":xctestrun[0].stat().st_size,"sha256":sha(xctestrun[0])},"uiRunnerSigning":ui_signing})
 result.update({"outcome":"PASS","appPath":str(app),"xctestrun":str(xctestrun[0]),"runtimeExecuted":False,"artifactChecksSHA256":sha(ev/"ARTIFACT-CHECKS.json"),"appFilesSHA256":sha(ev/"APP-FILES.json"),"uiRunnerFilesSHA256":sha(ev/"UITEST-RUNNER-FILES.json")})
except Exception as exc:
 result.update({"outcome":"FAILED","error":str(exc),"traceback":traceback.format_exc()})
 if proc is not None and proc.poll() is None:
  with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGTERM)
  try:proc.wait(timeout=15)
  except subprocess.TimeoutExpired:
   with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGKILL)
   proc.wait()
finally:
 result["sourceMismatchesAfter"]=verify()
 if result["sourceMismatchesAfter"]:result["outcome"]="FAILED"
 closure=[]
 for i in range(2):
  closure.append({"at":now(),"remainingOwnGroup":[x for x in rows() if phase_group is not None and x["pgid"]==phase_group]})
  if i==0:time.sleep(5)
 result["childClosureSamples"]=closure
 if any(x["remainingOwnGroup"] for x in closure):result["outcome"]="FAILED";result["closureError"]="Own group remains"
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result["endedAt"]=now();result["freeBytesAfter"]=free();write("RESULT.json",result)
 print(json.dumps(result))
