from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,plistlib,socket
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
src=root/"source";ev=root/"recovery-3ffe18bd/ios-bft-01"
from finite_observer import observe_groups,memory_observation,require_admission,require_resource_fit,bounded_timeout,terminate_owned
PLAN_PATH=Path(__file__).parent/"PLAN.bft.prepared.json"
plan=json.loads(PLAN_PATH.read_text())
manifest_path=root/plan["sourceManifest"];manifest=json.loads(manifest_path.read_text())
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0",GIT_OPTIONAL_LOCKS="0")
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
def probe(name,args,timeout=40):
 p=subprocess.run(args,cwd=src,env=env,capture_output=True,timeout=bounded_timeout(hard_deadline,timeout,reserve=15))
 log=ev/(name+".log");log.write_bytes(p.stdout+p.stderr)
 record={"command":args,"exitCode":p.returncode,"log":log.name,"bytes":log.stat().st_size,"sha256":sha(log)}
 return record
def file_manifest(base):
 files=[];links=[]
 for p in sorted(base.rglob("*")):
  if p.is_symlink():links.append({"path":str(p.relative_to(base)),"target":os.readlink(p)})
  elif p.is_file():files.append({"path":str(p.relative_to(base)),"bytes":p.stat().st_size,"sha256":sha(p)})
 return {"path":str(base),"files":files,"symlinks":links}
result={"sourceSHA":manifest["sourceSHA"],"manifestSHA256":sha(manifest_path),"runnerPID":os.getpid(),"owner":"/root/asana_quality_storage","startedAt":now(),"outcome":"NOT_RUN","scope":"Actual original Notebook app, four extensions and UI-test binary for arm64 iOS Simulator; not runtime UI or distribution signing","command":plan["command"]}
lock=None;proc=None;phase_group=None;hard_deadline=None
assert not (ev/"PREFLIGHT.json").exists() and not (ev/"BUILD-RUN.json").exists(), "Prior dispatch must be reconciled, never replayed"
admission=json.loads((ev/"ADMISSION.json").read_text())
hard_deadline=require_admission(PLAN_PATH,admission,"bft")
try:
 assert not (ev/"RESULT.json").exists()
 admission=json.loads((ev/"ADMISSION.json").read_text())
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="f0b1de974750e5430bdfc747a3568e60aaba4f57"
 assert admission["owner"]=="/root/asana_quality_storage" and admission["rootAllocationConfirmed"] is True
 assert sha(manifest_path)==plan["sourceManifestSHA256"] and len(manifest["files"])==plan["sourceInputCount"],"Frozen source manifest changed"
 assert sha(Path(plan["dependencyReuse"]["cacheReadyReceipt"]))==plan["dependencyReuse"]["cacheReadySHA256"],"Qualified cache receipt changed"
 for item in plan["managedToolFiles"]:assert sha(Path(item["path"]))==item["sha256"],"Managed tool source changed"
 assert not verify(),"Frozen source mismatch"
 assert socket.gethostname()==plan["host"] and os.getuid()==501
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 gui=subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=bounded_timeout(hard_deadline,10,reserve=180)).strip();assert gui=="Aqua",gui
 toolchain=subprocess.check_output(["/usr/bin/xcrun","xcodebuild","-version"],text=True,env=env,timeout=bounded_timeout(hard_deadline,15,reserve=180)).strip()
 assert toolchain=="Xcode 27.0\nBuild version 27A266a",toolchain
 requirement=plan["newDiskEstimateBytes"]+plan["operatingMarginBytes"]+admission["peerAdditionalBudgetBytes"]
 result.update({"bootstrap":gui,"toolchain":toolchain,"admission":admission,"freeBytesBefore":free(),"estimatedIncrementalBytes":plan["newDiskEstimateBytes"],"operatingMarginBytes":plan["operatingMarginBytes"],"requiredAdmissionBytes":requirement,"estimateIsEnforcedAllocation":False,"rssScope":"Observed owned process group; observation gaps remain null; excludes unattached shared Xcode services","runtimeEmergencyDiskFloorBytes":805306368})
 fresh=memory_observation(deadline=min(hard_deadline-180,time.monotonic()+6))
 write("PRE-ENTRY-RESOURCES.json",{"at":now(),"memory":fresh,"freeBytes":result["freeBytesBefore"],"admission":admission})
 result["resourceFit"]=require_resource_fit(plan,admission,fresh,result["freeBytesBefore"])
 assert result["freeBytesBefore"]>requirement,"Measured capacity does not fit current app estimate plus peer growth plus operating margin"
 assert not Path(plan["command"][plan["command"].index("-resultBundlePath")+1]).exists(),"Result bundle already exists"
 write("PREFLIGHT.json",result)
 samples=[];peak=None;stop_reason=None;started=now();log=ev/"build.log";missing_since=None;critical_since=None
 with log.open("wb") as out:
  bounded_timeout(hard_deadline,1500,reserve=plan["closureReserveSeconds"])
  proc=subprocess.Popen(plan["command"],cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  phase_group=proc.pid
  write("BUILD-RUN.json",{"startedAt":started,"pid":proc.pid,"pgid":proc.pid,"command":plan["command"]})
  deadline=min(time.monotonic()+1500,hard_deadline-plan["closureReserveSeconds"])
  while proc.poll() is None:
   sample_deadline=min(deadline,time.monotonic()+6)
   observed=observe_groups([phase_group],deadline=sample_deadline);rss=observed["rssBytes"];mem=memory_observation(deadline=sample_deadline)
   if rss is not None:peak=rss if peak is None else max(peak,rss)
   samples.append({"at":now(),"rssBytes":rss,"processes":observed["rows"],"processObservation":observed,"memory":mem,"freeBytes":free()})
   missing_since=(missing_since or time.monotonic()) if not (observed["available"] and mem["available"]) else None
   critical_since=(critical_since or time.monotonic()) if mem.get("pressure")==4 else None
   if missing_since is not None and time.monotonic()-missing_since>=30:stop_reason="OBSERVATION_UNAVAILABLE_30S"
   if critical_since is not None and time.monotonic()-critical_since>=30:stop_reason="SUSTAINED_CURRENT_CRITICAL_MEMORY_PRESSURE"
   if time.monotonic()>deadline:stop_reason="TIMEOUT"
   if samples[-1]["freeBytes"]<805306368:stop_reason="MATERIAL_ENOSPC_RISK"
   if stop_reason:
    result["stopReceipt"]=terminate_owned(proc,phase_group,hard_deadline)
    if not result["stopReceipt"]["terminalObserved"]:result["closureError"]="Owned build command termination unobserved"
    break
   time.sleep(3)
  rc=proc.poll()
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
 pinned=[]
 checkout_root=Path(plan["cachePlan"]["sources"])/"checkouts"
 for pin in plan["pins"]:
  candidates=[p for p in checkout_root.iterdir() if p.name.lower()==pin["identity"].lower()]
  assert len(candidates)==1,("Missing exact pinned checkout",pin["identity"])
  checkout=candidates[0]
  actual=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"],text=True,env=env,timeout=bounded_timeout(hard_deadline,5,reserve=15)).strip()
  dirty=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"],text=True,timeout=bounded_timeout(hard_deadline,5,reserve=15))
  assert actual==pin["state"]["revision"] and not dirty,(pin["identity"],actual,dirty)
  pinned.append({"identity":pin["identity"],"revision":actual,"trackedDirty":dirty})
 write("PINNED-CHECKOUTS.json",pinned)
 preserved=ev/"preserved-products"
 assert not preserved.exists(),"Never replace an existing preserved product"
 clone=probe("preserve-products",["/bin/cp","-cRp",str(products),str(preserved)],timeout=60)
 assert clone["exitCode"]==0,"APFS product preservation failed; retain original products and inspect"
 preserved_comparisons=[]
 for original_copy in [app,ui_runner]:
  copy=preserved/"Debug-iphonesimulator"/original_copy.name
  a=file_manifest(original_copy);b=file_manifest(copy)
  assert a["files"]==b["files"] and a["symlinks"]==b["symlinks"],"Preserved product bytes or links differ"
  preserved_signing=probe("preserved-codesign-"+original_copy.stem,["/usr/bin/codesign","--verify","--deep","--strict",str(copy)])
  assert preserved_signing["exitCode"]==0,"Preserved product signature invalid"
  preserved_comparisons.append({"source":str(original_copy),"preserved":str(copy),"files":len(a["files"]),"symlinks":len(a["symlinks"]),"signature":preserved_signing})
 preserved_run=preserved/xctestrun[0].name
 assert sha(preserved_run)==sha(xctestrun[0])
 write("PRODUCT-CUSTODY.json",{"sourceSHA":manifest["sourceSHA"],"products":str(products),"preservedProducts":str(preserved),"verified":preserved_comparisons,"xctestrun":str(preserved_run),"xctestrunSHA256":sha(preserved_run),"archiveClaimed":False})
 result.update({"outcome":"PASS","appPath":str(app),"xctestrun":str(xctestrun[0]),"runtimeExecuted":False,"artifactChecksSHA256":sha(ev/"ARTIFACT-CHECKS.json"),"appFilesSHA256":sha(ev/"APP-FILES.json"),"uiRunnerFilesSHA256":sha(ev/"UITEST-RUNNER-FILES.json")})
except Exception as exc:
 result.update({"outcome":"FAILED","error":str(exc),"traceback":traceback.format_exc()})
 if proc is not None and proc.poll() is None:
  result["stopReceipt"]=terminate_owned(proc,phase_group,hard_deadline)
  if not result["stopReceipt"]["terminalObserved"]:result["closureError"]="Owned build command termination unobserved"
finally:
 result["sourceMismatchesAfter"]=verify()
 if result["sourceMismatchesAfter"]:result["outcome"]="FAILED"
 closure=[]
 for i in range(2):
  observed=observe_groups([phase_group] if phase_group is not None else [],deadline=min(hard_deadline,time.monotonic()+6))
  closure.append({"at":now(),"observationAvailable":observed["available"],"remainingOwnGroup":observed["rows"],"observation":observed})
  if i==0:time.sleep(min(5,max(0,hard_deadline-time.monotonic())))
 result["childClosureSamples"]=closure
 if any(not x["observationAvailable"] or x["remainingOwnGroup"] for x in closure):result["outcome"]="HANDOFF_REQUIRED";result["closureError"]="Owned group remains or absence unobserved"
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 if hard_deadline is not None and time.monotonic()>hard_deadline:result["outcome"]="FAILED_OPERATION_BOUND_EXCEEDED"
 result["endedAt"]=now();result["freeBytesAfter"]=free();result["controllerClosureRequiresExternalTwoChecks"]=True;result["budgetsReleased"]=False;write("RESULT.json",result)
 write("OWNERSHIP.json",{"at":now(),"state":"HANDOFF_REQUIRED" if result.get("closureError") else "CONTROLLER_EXTERNAL_CLOSURE_PENDING","owner":"/root/asana_quality_storage","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"phasePGID":phase_group,"budgetsReleased":False})
 print(json.dumps(result))
