from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
from ci_support import worker_entry, verify_ci, capacity, run_owned, verify_dependencies, growth, DEVELOPER
os.environ["DEVELOPER_DIR"]=DEVELOPER
root=Path(sys.argv[1]).resolve(strict=True)
ci=worker_entry(root,"test")
ev=root;source=Path(ci["source"])
manifestPath=source/"Tools/Validation/editor-sdk-release141/manifest.json"
manifest=json.loads(manifestPath.read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":141}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 return run_owned(ev,source,cmd,name,timeout,result,"PROCESS.json")

try:
 assert os.uname().nodename==ci["host"],"CI host changed"
 assert digest(manifestPath)=="504fab9126ab16abef2084ec3fa12a23a5b6a4d8ae441b76ff093e8b74dc842b","Frozen input manifest changed"
 assert manifest["sourceSHA"]=="3130f9acb75985f906a9e5a495938e96f7527c5c"
 assert manifest["expectedTests"]==141 and len(manifest["files"])==423
 assert plan["derived"]==str(ev/"derived") and plan["packages"]==str(ev/"packages")
 assert plan["owner"]==ci["runKey"]
 verify_ci(ev)
 assert plan["workspace"]==str(source)
 assert not verify(),"Frozen source mismatch"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=20).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True,timeout=20).strip()
 assert manager=="Aqua" and manageruid==str(ci["uid"]) and os.getuid()==ci["uid"],(manager,manageruid,os.getuid())
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid()}
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True,timeout=20)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True,timeout=20)
 assert result["xcode"].strip()=="Xcode 27.0\nBuild version 27A266a","Unqualified Xcode"
 assert result["toolchain"].strip()=="Apple Swift version 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1)\nTarget: arm64-apple-macosx27.0.0","Unqualified Swift toolchain"
 allocation=json.loads((ev/"EXECUTION-ALLOCATION.json").read_text())
 age=time.time()-allocation["coordinatedAtEpoch"]
 assert 0<=age<180,("Stale capacity coordination",age)
 result["capacityBudget"]=allocation
 result["actualCapacity"]=capacity(ev,allocation)
 result["freeBytesBefore"]=free()
 assert result["freeBytesBefore"]>sum(allocation[k] for k in ["ownIncrementalBytes","ownTransientBytes","freshDependencyFetchBytes","peerRemainingBytes","operatingSystemMarginBytes","ordinaryMarginBytes"]),"Actual capacity does not fit coordinated remaining growth"
 result["memoryPressure"]=subprocess.check_output(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level","vm.swapusage"],text=True,timeout=20)
 result["ciIdentity"]=ci
 common=["--jobs","1","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 result["outcome"]="FAILED";result["phase"]="reuse-verified-build"
 buildPath=ev/"BUILD-RESULT.json"
 build=json.loads(buildPath.read_text())
 assert build["outcome"]=="BUILD_PASSED_TESTS_NOT_RUN" and build["sourceSHA"]==manifest["sourceSHA"]
 assert build["derivedPath"]==plan["derived"] and build["sourceMismatches"]==[] and build["executedTests"]==0
 assert build["toolchain"]==result["toolchain"] and build["xcode"]==result["xcode"]
 assert len(build["commands"])==1 and build["commands"][0]["command"]==["/usr/bin/swift","build",*common,"--build-tests"]
 assert build["commands"][0]["exitCode"]==0 and digest(ev/"build.log")==build["commands"][0]["sha256"]
 for executable in build["builtTestExecutables"]:
  assert digest(Path(executable["path"]))==executable["sha256"]
 result["reusedBuild"]={"receipt":"BUILD-RESULT.json","sha256":digest(buildPath),"buildLogSHA256":build["commands"][0]["sha256"],"builtTestExecutables":build["builtTestExecutables"]}
 result["dependenciesBefore"]=verify_dependencies(ev,source,plan)
 assert result["dependenciesBefore"]==build["dependencies"]
 result["phase"]="discovery"
 rc,listed=run(["/usr/bin/swift","test",*common,"list","--skip-build"],"test-list.log",60)
 if rc:raise RuntimeError("Original test discovery failed")
 discovered=re.findall(r"^(NotebookKitTests\.(\w+)/(test[^\s]+))$",listed,re.M)
 selected=sorted({full for full,cls,method in discovered if cls in manifest["testClasses"] or full in manifest["testNames"]})
 assert len(selected)==141,(len(selected),selected)
 assert set(selected)==set(manifest["testNames"]),("Different native test identity",selected)
 assert set(manifest["testNames"]).issubset(selected)
 result["selectedTests"]=selected
 (ev/"SELECTED-TESTS.json").write_text(json.dumps(selected,indent=2)+"\n")
 for executable in build["builtTestExecutables"]:
  assert digest(Path(executable["path"]))==executable["sha256"]
 result["phase"]="test"
 rc,output=run(["/usr/bin/swift","test",*common,"--skip-build","--filter",manifest["testFilter"]],"native.log",300)
 cases={}
 for cls,name,status in re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (passed|failed|skipped)",output):
  cases.setdefault(cls+"/"+name,[]).append(status)
 result["caseResults"]={name:cases.get(name,[]) for name in selected}
 result["missingOrFailed"]=[name for name in selected if cases.get(name)!=["passed"]]
 result["unexpectedCases"]=sorted(set(cases)-set(selected))
 result["nativeExitCode"]=rc
 result["testCountPassed"]=sum(cases.get(name)==["passed"] for name in selected)
 result["summaries"]=[line for line in output.splitlines() if "Executed " in line]
 result["nativeLogSHA256"]=digest(ev/"native.log")
 dependencies=[]
 for directory in sorted((Path(plan["derived"])/"checkouts").iterdir()):
  if not directory.is_dir():continue
  revision=subprocess.check_output(["/usr/bin/git","-C",str(directory),"rev-parse","HEAD"],text=True,timeout=20).strip()
  status=subprocess.check_output(["/usr/bin/git","-C",str(directory),"status","--porcelain"],text=True,timeout=20)
  dependencies.append({"name":directory.name,"revision":revision,"status":status})
 pins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 assert {item["revision"] for item in dependencies}=={pin["state"]["revision"] for pin in pins}
 assert all(not item["status"] for item in dependencies)
 (ev/"DEPENDENCIES.json").write_text(json.dumps(dependencies,indent=2)+"\n")
 if rc or result["missingOrFailed"] or result["unexpectedCases"] or verify():raise RuntimeError("Original native instance-close gate did not qualify")
 verify_ci(ev)
 result["observedGrowth"]=growth(ev,int(2.75*1024**3))
 result["outcome"]="PASSED";result["phase"]="complete"
except BaseException as error:
 result["error"]=str(error);(ev/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 if "capacityBudget" in result:
  try:
   result["resourceReturnObservation"]=capacity(ev,result["capacityBudget"],enforce=False)
   assert result["resourceReturnObservation"]["pressure"]==1,"Non-normal memory pressure at phase return"
  except BaseException as error:
   result["resourceReturnObservationError"]=repr(error);result["outcome"]="FAILED"
 result["sourceMismatches"]=verify()
 if result["sourceMismatches"]:result["outcome"]="FAILED"
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["freeBytesAfter"]=free()
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 lock.close()
sys.exit(0 if result["outcome"]=="PASSED" else 1)
