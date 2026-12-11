from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,plistlib,sys
from finite_observer import memory_observation, bounded_timeout
root=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-02")
src=root/"source";ev=root/"evidence/app-macos-qa-build-01"
plan_path=Path(sys.argv[1]); admission_path=Path(sys.argv[2])
plan=json.loads(plan_path.read_text())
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
def verify_pins():
 checked=[]
 for pin in plan["pins"]:
  checkout=Path(plan["cachePlan"]["sources"])/"checkouts"/pin["directory"]
  head=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"],text=True,env=env,timeout=bounded_timeout(operation_deadline,5)).strip()
  clean=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=all"],text=True,env=env,timeout=bounded_timeout(operation_deadline,5)).strip()
  assert head==pin["revision"] and not clean, "Pinned package checkout is not exact and clean: "+pin["directory"]
  checked.append({"directory":pin["directory"],"revision":head,"trackedAndUntrackedClean":True})
 return checked
monitoring_gaps=[]
def rows(group):
 if group is None:return []
 for attempt in range(2):
  args=["/bin/ps","-g",str(group),"-o","pid=,ppid=,pgid=,rss=,etime=,comm="]
  try:
   q=subprocess.run(args,text=True,capture_output=True,timeout=3)
   if q.returncode not in [0,1]:raise RuntimeError("Scoped ps exit "+str(q.returncode)+": "+q.stderr[-300:])
   found=[]
   for line in q.stdout.splitlines():
    a=line.split(None,5)
    if len(a)==6:found.append({"pid":int(a[0]),"ppid":int(a[1]),"pgid":int(a[2]),"rssBytes":int(a[3])*1024,"elapsed":a[4],"executable":a[5]})
   return found
  except (subprocess.TimeoutExpired,RuntimeError) as exc:
   gap={"at":now(),"kind":"OWN_GROUP_PS_UNAVAILABLE","group":group,"attempt":attempt+1,"maxAttemptsPerObservation":2,"error":str(exc),"notAnEmptyOrZeroRSSObservation":True}
   monitoring_gaps.append(gap)
   with (ev/"MONITORING-GAPS.jsonl").open("a") as out:out.write(json.dumps(gap)+"\n")
   if attempt==0:time.sleep(0.3)
 return None
def attributed_rows(group):
 # Include unique-source compiler requests outside the xcodebuild process group.
 # Never treat a failed observation as zero RSS or as physical closure.
 for attempt in range(2):
  try:
   q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,etime=,args="],text=True,capture_output=True,timeout=3)
   if q.returncode!=0:raise RuntimeError("Attributed ps exit "+str(q.returncode))
   found=[];unique_paths=[str(src),plan["cachePlan"]["derived"],plan["cachePlan"]["sources"]]
   for line in q.stdout.splitlines():
    a=line.split(None,5)
    if len(a)!=6:continue
    pid,ppid,pgid,rss,elapsed,command=a
    belongs=int(pgid)==group or int(pid)==os.getpid() or any(p in command for p in unique_paths)
    if belongs:found.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"rssBytes":int(rss)*1024,"elapsed":elapsed,"executable":command.split(" ",1)[0],"attribution":"ownPG" if int(pgid)==group else "runner" if int(pid)==os.getpid() else "uniqueSourceOrCachePath"})
   return found
  except (subprocess.TimeoutExpired,RuntimeError) as exc:
   gap={"at":now(),"kind":"ATTRIBUTED_PS_UNAVAILABLE","group":group,"attempt":attempt+1,"error":str(exc),"notAnEmptyOrZeroRSSObservation":True}
   monitoring_gaps.append(gap)
   with (ev/"MONITORING-GAPS.jsonl").open("a") as out:out.write(json.dumps(gap)+"\n")
   if attempt==0:time.sleep(0.3)
 return None
def probe(name,args,timeout=40):
 remaining=operation_deadline-time.monotonic()
 assert remaining>0,"Operation wall deadline reached before artifact probe"
 p=subprocess.run(args,cwd=src,env=env,capture_output=True,timeout=min(timeout,remaining))
 log=ev/(name+".log");log.write_bytes(p.stdout+p.stderr)
 record={"command":args,"exitCode":p.returncode,"log":log.name,"bytes":log.stat().st_size,"sha256":sha(log)}
 return record
def file_manifest(base):
 files=[];links=[]
 for p in sorted(base.rglob("*")):
  if p.is_symlink():links.append({"path":str(p.relative_to(base)),"target":os.readlink(p)})
  elif p.is_file():files.append({"path":str(p.relative_to(base)),"bytes":p.stat().st_size,"sha256":sha(p)})
 return {"path":str(base),"files":files,"symlinks":links}
operation_deadline=time.monotonic()+1500
result={"host":os.uname().nodename,"hostRole":"Mac2","sourceSHA":manifest["sourceSHA"],"manifestSHA256":sha(manifest_path),"runnerPID":os.getpid(),"owner":"/root/native_quality","startedAt":now(),"outcome":"NOT_RUN","scope":"Actual original Notebook app and four extensions for macOS arm64, isolated QA bundle; not runtime UI or distribution signing","command":plan["command"]}
lock=None;package_lock=None;proc=None;phase_group=None
try:
 assert os.getuid()==501 and os.uname().nodename==plan["hostname"]
 assert not (ev/"RESULT.json").exists()
 admission=json.loads(admission_path.read_text())
 assert sha(plan_path)==admission["planSHA256"] and sha(Path(__file__))==plan["controllerSHA256"]
 assert sha(manifest_path)==plan["sourceManifestSHA256"] and len(manifest["files"])==710
 assert plan["state"]=="READY_ACTUAL_SOURCE_AND_MANAGED_PLAN_BOUND"
 assert plan["cachePlan"] and plan["sourceStageReceiptSHA256"] and plan["sourceStageClosureSHA256"]
 assert plan["cacheSourceCopySHA256"] and sha(Path(plan["cacheSourceCopyPath"]))==plan["cacheSourceCopySHA256"]
 assert plan["ASCObservationSHA256"] and sha(Path(plan["ASCObservationPath"]))==plan["ASCObservationSHA256"]
 asc=json.loads(Path(plan["ASCObservationPath"]).read_text())
 assert asc["sourceSHA"]==manifest["sourceSHA"] and asc["builds"]==[] and asc["uploads"]==[], "Build1102 is already present or upload state is not clear"
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
 assert admission["owner"]=="/root/native_quality" and admission["rootAllocationConfirmed"] is True
 assert not verify(),"Chosen source mismatch"
 assert subprocess.check_output(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"],text=True,timeout=5).strip()==manifest["sourceSHA"]
 assert not subprocess.check_output(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"],text=True,timeout=5).strip()
 remaining=datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-time.time()
 assert 60<remaining<=1560
 operation_deadline=min(operation_deadline,time.monotonic()+remaining-60)
 lock=(root/"notebookkit.operation.lock").open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 package_lock=Path(plan["packageWriterLock"]).open("a+");fcntl.flock(package_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 result["dependencyPinsBefore"]=verify_pins()
 gui=subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=5).strip();assert gui=="Aqua",gui
 toolchain_file=Path("/Applications/Xcode.app/Contents/version.plist")
 assert sha(toolchain_file)==plan["exactToolchainVersionPlistSHA256"],"Toolchain version file changed"
 tc=plistlib.loads(toolchain_file.read_bytes())
 toolchain="Xcode "+tc["CFBundleShortVersionString"]+"\nBuild version "+tc["ProductBuildVersion"]
 assert toolchain=="Xcode 27.0\nBuild version 27A266a",toolchain
 assert sha(root/"evidence/source-stage-01/RESULT.json")==plan["sourceStageReceiptSHA256"]
 assert sha(root/"evidence/source-stage-01/PHYSICAL-CLOSURE.json")==plan["sourceStageClosureSHA256"]
 requirement=plan["newDiskEstimateBytes"]+plan["operatingMarginBytes"]+admission["peerAdditionalBudgetBytes"]
 memory=memory_observation(time.monotonic()+6)
 assert memory["available"] and memory["pressure"]<4, "Fresh memory observation unavailable or critical"
 capacity=int(subprocess.check_output(["/usr/sbin/sysctl","-n","hw.memsize"],text=True,timeout=3))
 assert capacity*memory["freePercent"]/100 >= plan["additionalRAMPlanningBytes"]+2147483648+admission["peerAdditionalRAMBytes"], "Fresh RAM does not fit original forecast and actual peer budgets"
 result["memoryAdmission"]=memory
 result.update({"bootstrap":gui,"toolchain":toolchain,"admission":admission,"freeBytesBefore":free(),"estimatedIncrementalBytes":plan["newDiskEstimateBytes"],"operatingMarginBytes":plan["operatingMarginBytes"],"requiredAdmissionBytes":requirement,"estimateIsEnforcedAllocation":False,"rssScope":"Observed own PG plus runner and compiler requests carrying unique source or cache411 paths; deduplicated by PID; unidentifiable shared service memory is excluded", "monitoredOwnedRSSLimitBytes":plan["monitoredOwnedRSSLimitBytes"], "rssLimitIsOSAllocationGuarantee":False,"runtimeEmergencyDiskFloorBytes":805306368})
 assert result["freeBytesBefore"]>requirement,"Measured capacity does not fit current app estimate plus peer growth plus operating margin"
 assert not Path(plan["command"][plan["command"].index("-resultBundlePath")+1]).exists(),"Result bundle already exists"
 write("PREFLIGHT.json",result)
 samples=[];peak=0;attributed_peak=0;stop_reason=None;critical_since=None;started=now();log=ev/"build.log"
 with log.open("wb") as out:
  bounded_timeout(operation_deadline,1)
  proc=subprocess.Popen(plan["command"],cwd=src,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  phase_group=proc.pid
  write("BUILD-RUN.json",{"startedAt":started,"pid":proc.pid,"pgid":proc.pid,"command":plan["command"]})
  deadline=operation_deadline
  while proc.poll() is None:
   snapshot=rows(phase_group);owned=None if snapshot is None else [x for x in snapshot if x["pgid"]==phase_group]
   rss=None if owned is None else sum(x["rssBytes"] for x in owned)
   if rss is not None:peak=max(peak,rss)
   attributed=attributed_rows(phase_group);attributed_rss=None if attributed is None else sum(x["rssBytes"] for x in {x["pid"]:x for x in attributed}.values())
   if attributed_rss is not None:attributed_peak=max(attributed_peak,attributed_rss)
   pressure=subprocess.run(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"],capture_output=True,text=True,timeout=5).stdout.strip()
   swap=subprocess.run(["/usr/sbin/sysctl","vm.swapusage"],capture_output=True,text=True,timeout=5).stdout.strip()
   samples.append({"at":now(),"rssBytes":rss,"processes":owned,"freeBytes":free(),"kernelPressureLevel":pressure,"swap":swap,"processObservationAvailable":owned is not None,"attributedProcesses":attributed,"attributedRSSBytes":attributed_rss,"attributedObservationAvailable":attributed is not None})
   with (ev/"RESOURCE-SAMPLES.jsonl").open("a") as sample_out:sample_out.write(json.dumps(samples[-1])+"\n")
   if pressure=="4":
    if critical_since is None:critical_since=time.monotonic()
    elif time.monotonic()-critical_since>=30:stop_reason="SUSTAINED_CRITICAL_MEMORY_PRESSURE"
   else:critical_since=None
   if attributed_rss is not None and attributed_rss>plan["monitoredOwnedRSSLimitBytes"]:stop_reason="OWNED_RSS_LIMIT_EXCEEDED"
   if time.monotonic()>deadline:stop_reason="TIMEOUT"
   if samples[-1]["freeBytes"]<805306368:stop_reason="MATERIAL_ENOSPC_RISK"
   if stop_reason:
    with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGTERM)
    try:proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
     with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGKILL)
     proc.wait(timeout=bounded_timeout(operation_deadline+60,5))
    break
   time.sleep(3)
  rc=proc.wait(timeout=bounded_timeout(operation_deadline+60,5))
 phase={"startedAt":started,"endedAt":now(),"exitCode":rc,"stopReason":stop_reason,"peakObservedGroupRSSBytes":peak,"peakObservedAttributedRSSBytes":attributed_peak,"monitoredOwnedRSSLimitBytes":plan["monitoredOwnedRSSLimitBytes"],"samples":samples,"monitoringGaps":monitoring_gaps,"logBytes":log.stat().st_size,"logSHA256":sha(log)}
 write("BUILD-RESULT.json",phase)
 result["build"]={k:v for k,v in phase.items() if k!="samples"}
 assert rc==0 and stop_reason is None,"Full app build command failed"
 assert not verify(),"Frozen source changed during build"
 result["dependencyPinsAfter"]=verify_pins()
 products=Path(plan["cachePlan"]["derived"])/"Build/Products"
 app=products/"Debug/Notebook.app"
 assert app.is_dir(),"Actual macOS QA app product missing"
 qa="com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
 expected={"Notebook.app":qa,"NotebookWidgets.appex":qa+".Widgets","NotebookShare.appex":qa+".Share","NotebookQuickLook.appex":qa+".QuickLook","NotebookThumbnail.appex":qa+".Thumbnail"}
 artifact_paths=[app]+[app/"Contents/PlugIns"/name for name in list(expected)[1:]]
 artifact_info=[]
 for artifact in artifact_paths:
  assert artifact.is_dir(),str(artifact)+" missing"
  info=plistlib.loads((artifact/"Contents/Info.plist").read_bytes())
  assert info["CFBundleIdentifier"]==expected[artifact.name],(artifact.name,info)
  assert info["CFBundleShortVersionString"]=="1.5.2" and str(info["CFBundleVersion"])=="2026121102"
  signing=probe("codesign-"+artifact.stem,["/usr/bin/codesign","--verify","--deep","--strict","--verbose=4",str(artifact)])
  assert signing["exitCode"]==0,(artifact.name,"codesign failed")
  entitlements=probe("entitlements-"+artifact.stem,["/usr/bin/codesign","--display","--entitlements","-",str(artifact)])
  assert entitlements["exitCode"]==0,(artifact.name,"entitlements display failed")
  entitlement_text=(ev/entitlements["log"]).read_text(errors="replace")
  assert "group.com.davidpovarsky.NotebookHebrew" not in entitlement_text,"Unexpected shared product App Group"
  artifact_info.append({"path":str(artifact),"info":{k:info.get(k) for k in ["CFBundleIdentifier","CFBundleVersion","CFBundleShortVersionString","CFBundleSupportedPlatforms","NSPrincipalClass","NSHighResolutionCapable"]},"signing":signing,"entitlements":entitlements})
 framework=app/"Contents/Frameworks/NotebookKit.framework"
 assert framework.is_dir(),"Dynamic original NotebookKit framework missing"
 resources=framework/"Versions/A/Resources"
 assert resources.is_dir(),"macOS framework resource layout missing"
 assert (resources/"PrivacyInfo.xcprivacy").is_file(),"NotebookKit privacy manifest missing"
 metadata=resources/"Metadata.appintents"
 for name in ["extract.actionsdata","extract.packagedata"]:
  assert (metadata/name).is_file() and (metadata/name).stat().st_size>0,"Generated App Intents metadata missing: "+name
 generated=products/"Debug/NotebookKit.appintents/Metadata.appintents"
 assert generated.is_dir(),"Generated metadata input not found for byte comparison"
 comparisons=[]
 for p in metadata.iterdir():
  if p.is_file():
   original=generated/p.name
   assert original.is_file() and sha(p)==sha(original),"Framework metadata differs from generated input: "+p.name
   comparisons.append({"name":p.name,"sha256":sha(p),"bytes":p.stat().st_size})
 bundles=[p.name for p in resources.glob("*.bundle")]
 assert bundles,"NotebookKit resource bundles missing"
 binary=probe("macho-Notebook",["/usr/bin/file",str(app/"Contents/MacOS/Notebook")])
 assert binary["exitCode"]==0,"Actual app Mach-O unreadable"
 write("APP-FILES.json",file_manifest(app))
 write("ARTIFACT-CHECKS.json",{"sourceSHA":manifest["sourceSHA"],"qaBundleIdentifier":qa,"artifactInfo":artifact_info,"frameworkResourceBundles":bundles,"frameworkLocalizations":[str(p.relative_to(resources)) for p in resources.rglob("*.lproj")],"metadataVerbatimComparison":comparisons,"binary":binary,"runtimeExecuted":False,"qaIdentityNotDistributedIdentity":True})
 result.update({"outcome":"PASS","appPath":str(app),"runtimeExecuted":False,"artifactChecksSHA256":sha(ev/"ARTIFACT-CHECKS.json"),"appFilesSHA256":sha(ev/"APP-FILES.json")})
except Exception as exc:
 result.update({"outcome":"FAILED","error":str(exc),"traceback":traceback.format_exc()})
 if proc is not None and proc.poll() is None:
  with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGTERM)
  try:proc.wait(timeout=15)
  except subprocess.TimeoutExpired:
   with contextlib.suppress(ProcessLookupError):os.killpg(phase_group,signal.SIGKILL)
   proc.wait(timeout=bounded_timeout(operation_deadline+60,5))
finally:
 result["sourceMismatchesAfter"]=verify()
 if result["sourceMismatchesAfter"]:result["outcome"]="FAILED"
 closure=[]
 for i in range(2):
  snapshot=rows(phase_group)
  closure.append({"at":now(),"processObservationAvailable":snapshot is not None,"remainingOwnGroup":None if snapshot is None else [x for x in snapshot if x["pgid"]==phase_group]})
  if i==0:time.sleep(5)
 result["childClosureSamples"]=closure
 if any(not x["processObservationAvailable"] or x["remainingOwnGroup"] for x in closure):result["outcome"]="FAILED";result["closureError"]="Own group remains or closure observation unavailable"
 if package_lock:fcntl.flock(package_lock,fcntl.LOCK_UN);package_lock.close()
 if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result["endedAt"]=now();result["freeBytesAfter"]=free();write("RESULT.json",result)
 print(json.dumps(result))

sys.exit(0 if result["outcome"]=="PASS" else 1)
