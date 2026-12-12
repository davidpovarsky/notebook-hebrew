from pathlib import Path
import os,json,hashlib,stat,subprocess,time,datetime,signal,fcntl,traceback,contextlib,plistlib,sys
sys.dont_write_bytecode=True
from finite_observer import memory_observation, bounded_timeout
from process_identity import process_identity
# NEW source binding of the original full Mac QA controller. No app runtime or successor.
root=Path("/Users/m1/builds/notebook-current-macqa-74b45510-3ffe18bd-mac2/candidate-source-01")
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
result={"host":os.uname().nodename,"hostRole":"Mac2","sourceSHA":manifest["sourceSHA"],"manifestSHA256":sha(manifest_path),"runnerPID":os.getpid(),"owner":"/root/apple_notes_sync","startedAt":now(),"outcome":"NOT_RUN","scope":"Actual original Notebook app and four extensions for macOS arm64, isolated QA bundle; not runtime UI or distribution signing","command":plan["command"]}
lock=None;package_lock=None;proc=None;phase_group=None;samples=[]
result.update(externalPhysicalClosureRequired=True,budgetsReleased=False,automaticSuccessor=False)
try:
 assert os.getuid()==501 and os.uname().nodename==plan["hostname"]
 assert plan["runtimeAdmission"] is True and plan["sourceTree"]=="fc6fadfb7ec156cda50e00e70d5be288d059cf86"
 assert plan["root"]==str(root) and plan["evidenceRoot"]==str(ev)
 assert sha(plan_path.parent/"process_identity.py")==plan["identitySHA256"]
 entry={"atUTC":now(),"identity":process_identity(os.getpid()),"sourceSHA":manifest["sourceSHA"],"planSHA256":sha(plan_path),"controllerSHA256":sha(Path(__file__))}
 assert entry["identity"] and entry["identity"]["pid"]==os.getpid()
 write("CONTROLLER-ENTRY.json",entry)
 admission=json.loads(admission_path.read_text())
 launcher_entry_path=ev/"LAUNCHER-ENTRY.json"
 entry_deadline=min(time.monotonic()+5,operation_deadline,time.monotonic()+datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-time.time()-60)
 while not launcher_entry_path.exists():
  if time.monotonic()>=entry_deadline:raise TimeoutError("Atomic launcher entry was not published within the original work window")
  time.sleep(min(0.01,max(0,entry_deadline-time.monotonic())))
 assert not launcher_entry_path.is_symlink()
 launcher_entry=json.loads(launcher_entry_path.read_text())
 assert launcher_entry["sourceSHA"]==manifest["sourceSHA"] and launcher_entry["planSHA256"]==sha(plan_path)
 assert launcher_entry["childPID"]==launcher_entry["childPGID"]==entry["identity"]["pgid"]
 assert not (ev/"RESULT.json").exists()
 admission=json.loads(admission_path.read_text())
 assert sha(plan_path)==admission["planSHA256"] and sha(Path(__file__))==plan["controllerSHA256"]
 assert sha(manifest_path)==plan["sourceManifestSHA256"] and len(manifest["files"])==710
 assert plan["state"]=="READY_ACTUAL_SOURCE_AND_MANAGED_PLAN_BOUND"
 assert plan["cachePlan"] and plan["sourceStageReceiptSHA256"] and plan["sourceStageClosureSHA256"]
 assert plan["cacheSourceCopySHA256"] and sha(Path(plan["cacheSourceCopyPath"]))==plan["cacheSourceCopySHA256"]
 assert plan["managedPlanReceiptSHA256"] and sha(Path(plan["managedPlanReceiptPath"]))==plan["managedPlanReceiptSHA256"]
 assert plan["managedPlanActualJSON"] is not None and json.loads(Path(plan["managedPlanReceiptPath"]).read_text())==plan["managedPlanActualJSON"]
 assert plan["managedLeaseExpected"] and plan["managedLeasePath"]
 assert plan["cachePlan"]=={k:plan["managedLeaseExpected"][k] for k in ("derived","sources","packages","workspace_lock_key")}
 assert plan["managedLeaseExpected"]["workspace"]==str(src) and plan["managedLeaseExpected"]["project"]=="Notebook" and plan["managedLeaseExpected"]["profile"]==plan["profile"]
 assert plan["packageWriterLock"]=="/Users/m1/.local/state/mac-storage/locks/"+plan["managedLeaseExpected"]["package_key"]+".package.lock"
 assert plan["managedLeasePath"]=="/Users/m1/.local/state/mac-storage/leases/"+plan["managedLeaseExpected"]["job_key"]+".json"
 assert plan["ASCObservationSHA256"] and sha(Path(plan["ASCObservationPath"]))==plan["ASCObservationSHA256"]
 asc=json.loads(Path(plan["ASCObservationPath"]).read_text())
 assert asc["sourceSHA"]==manifest["sourceSHA"] and asc["builds"]==[] and asc["uploads"]==[], "Build1102 is already present or upload state is not clear"
 assert admission["sourceSHA"]==manifest["sourceSHA"]=="74b455109a29949f260d3c1af485daa194cd7637"
 assert admission["owner"]==plan["owner"]=="/root/apple_notes_sync" and admission["rootAllocationConfirmed"] is True
 assert admission["runtimeAdmission"] is True and admission["rootAdmissionReference"]
 assert admission["sourceCompletionSHA256"]==plan["sourceStageReceiptSHA256"] and admission["sourceCompletionFULLSHA256"]==plan["sourceStageClosureSHA256"]
 assert admission["managedPlanReceiptSHA256"]==plan["managedPlanReceiptSHA256"]
 expected_command=["/Users/m1/.local/bin/mac-storage","build","--workspace",str(src),"--project","Notebook","--profile",plan["profile"],"--dependency-file",str(src/"Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"),"--need-gib","3.3125","--margin-gib","4","--","-project",str(src/"Notebook.xcodeproj"),"-scheme","Notebook","-configuration","Debug","-destination","platform=macOS","-onlyUsePackageVersionsFromResolvedFile","-skipPackageUpdates","-jobs","1","-resultBundlePath",str(ev/"result.xcresult"),"-showBuildTimingSummary","NOTEBOOK_BUNDLE_IDENTIFIER=com.davidpovarsky.NotebookHebrew.QA.d2f85ca0","build"]
 assert plan["command"]==expected_command
 assert (plan["commandLimitSeconds"],plan["closureReserveSeconds"],plan["wallSeconds"])==(1500,60,1560)
 assert (plan["newDiskEstimateBytes"],plan["operatingMarginBytes"],plan["additionalRAMPlanningBytes"],plan["monitoredOwnedRSSLimitBytes"])==(3556769792,4294967296,1610612736,1610612736)
 assert not verify(),"Chosen source mismatch"
 assert subprocess.check_output(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"],text=True,timeout=5).strip()==manifest["sourceSHA"]
 assert not subprocess.check_output(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"],text=True,timeout=5).strip()
 remaining=datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-time.time()
 assert 60<remaining<=1560
 assert datetime.datetime.fromisoformat(admission["at"]).timestamp()<=time.time()<=datetime.datetime.fromisoformat(admission["startByUTC"]).timestamp()
 assert datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-datetime.datetime.fromisoformat(admission["at"]).timestamp()==1560
 assert all(type(admission[k]) is int and admission[k]>=0 for k in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"))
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
 assert sha(Path(plan["sourceStageReceiptPath"]))==plan["sourceStageReceiptSHA256"]
 assert sha(Path(plan["sourceStageClosurePath"]))==plan["sourceStageClosureSHA256"]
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
  write("BUILD-RUN.json",{"startedAt":started,"pid":proc.pid,"pgid":proc.pid,"command":plan["command"],"identity":process_identity(proc.pid)})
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
 result["endedAt"]=now();result["freeBytesAfter"]=free()
 # Complete union of the recorded scope; never a claim about unrecorded or escaped work.
 try:
  launcher=json.loads((ev/"LAUNCHER-ENTRY.json").read_text());controller=json.loads((ev/"CONTROLLER-ENTRY.json").read_text())
  pids={launcher["identity"]["pid"],launcher["childPID"],controller["identity"]["pid"]};groups={launcher["identity"]["pgid"],launcher["childPGID"],controller["identity"]["pgid"]};shared=set();births={}
  assert launcher["identity"]["pid"]==launcher["identity"]["pgid"] and launcher["childPID"]==launcher["childPGID"]
  assert controller["identity"]["pgid"]==launcher["childPGID"]
  for identity in (launcher["identity"],controller["identity"]):births[str(identity["pid"])]=identity
  if (ev/"BUILD-RUN.json").exists():
   build_run=json.loads((ev/"BUILD-RUN.json").read_text());pids.add(build_run["pid"]);groups.add(build_run["pgid"])
   if build_run.get("identity"):births[str(build_run["pid"])]=build_run["identity"]
  for sample in samples:
   for key in ("processes","attributedProcesses"):
    for row in sample.get(key) or []:
     assert all(type(row[k]) is int and row[k]>0 for k in ("pid","pgid"))
     pids.add(row["pid"])
     if row["pgid"] not in groups:shared.add(row["pgid"])
  inventory={"schema":1,"sourceSHA":manifest["sourceSHA"],"recordedPIDs":sorted(pids),"privateGroups":sorted(groups),"sharedServiceGroupsNotClaimedOwned":sorted(shared-groups),"birthIdentities":births,"completeRecordedSources":["LAUNCHER-ENTRY.json","CONTROLLER-ENTRY.json","BUILD-RUN.json" if proc is not None else None,"BUILD-RESULT.json" if (ev/"BUILD-RESULT.json").exists() else None],"monitoringGapCount":len(monitoring_gaps),"unrecordedOrEscapedScope":"UNKNOWN_NOT_CLAIMED","buildDispatched":proc is not None,"complete":True}
  write("RECORDED-PROCESS-INVENTORY.json",inventory);result["processInventorySHA256"]=sha(ev/"RECORDED-PROCESS-INVENTORY.json")
 except Exception as inventory_error:
  result.update(outcome="FAILED",processInventoryError=str(inventory_error),processInventorySHA256=None)
 write("RESULT.json",result)
 print(json.dumps(result))

sys.exit(0 if result["outcome"]=="PASS" else 1)
