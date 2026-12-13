from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
from ci_support import worker_entry, verify_ci, capacity, run_owned, verify_dependencies, growth, DEVELOPER, original_pin_resolution_command
os.environ["DEVELOPER_DIR"]=DEVELOPER
root=Path(sys.argv[1]).resolve(strict=True)
ci=worker_entry(root,"build")
assert "NOTEBOOK_HANLIN_SDK_ROOT" not in os.environ
assert os.environ.get("NOTEBOOK_HANLIN_BRIDGE_PACKAGE")==ci["producerSource"]+"/Packages/HanlinMiniAppsBridge"
assert os.environ.get("NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")==ci["producerSource"]+"/Packages/HanlinPresentationSDK"
ev=root;source=Path(ci["source"])
manifestPath=source/"Tools/Validation/inline-adapter14/manifest.json"
manifest=json.loads(manifestPath.read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"executedTests":0,"testOutcome":"NOT_RUN","derivedPath":plan["derived"],"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":14}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 return run_owned(ev,source,cmd,name,timeout,result,"BUILD-PROCESS.json")

try:
 assert os.uname().nodename==ci["host"],"CI host changed"
 assert digest(manifestPath)=="1c6f25bbee5f08312ac10d449b0b430914aac91abae8499edeab3a5b9f20b643","Frozen input manifest changed"
 assert manifest["sourceSHA"]=="60cb8f5f1a24920123fe1bc163593ad2caaf13db"
 assert manifest["expectedTests"]==14 and len(manifest["files"])==2122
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
 common=["--jobs","1","--package-path",str(source/"Packages/NotebookHanlinMiniApps"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 assert list((ev/"derived").iterdir())==[] and list((ev/"packages").iterdir())==[],"Fresh CI caches were not empty"
 result["dependenciesBefore"]={"state":"ABSENT_FRESH_OWNED_CACHE","pins":json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]}
 result["outcome"]="FAILED";result["phase"]="resolve"
 resolveCommon=["--package-path",str(source/"Packages/NotebookHanlinMiniApps"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"]]
 naturalLock=source/"Packages/NotebookHanlinMiniApps/Package.resolved"
 assert not naturalLock.exists(),"A fresh combined lock must be produced by the original resolver"
 resolveStarted=time.monotonic()
 rc,_=run(["/usr/bin/swift","package",*resolveCommon,"resolve"],"resolve.log",240)
 if rc:raise RuntimeError("Original natural combined package resolution failed")
 # Preserve the actual natural lock before any pin validation, including a failure.
 (ev/"NATURAL-ROOT-BEFORE-PIN.json").write_bytes(naturalLock.read_bytes())
 (ev/"WORKSPACE-BEFORE-PIN.json").write_bytes((Path(plan["derived"])/"workspace-state.json").read_bytes())
 originalPins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 actualPins={p["identity"]:p for p in json.loads(naturalLock.read_text())["pins"]}
 result["originalPinsBeforeCorrection"]=[
  {"identity":p["identity"],"expected":p,"actual":actualPins.get(p["identity"])}
  for p in originalPins]
 assert all(p["identity"] in actualPins for p in originalPins),"Original dependency missing from natural graph"
 result["phase"]="resolve-original-swiftmath-pin"
 remainingResolveSeconds=240-(time.monotonic()-resolveStarted)
 assert remainingResolveSeconds>0,"Original combined resolve240 deadline exhausted"
 rc,_=run(original_pin_resolution_command(source,plan),"resolve-original-pin.log",remainingResolveSeconds)
 if rc:raise RuntimeError("Original SwiftMath1.7.3 resolution failed; inspect real dependency conflict")
 lockBytes=naturalLock.read_bytes()
 (ev/"Package.resolved").write_bytes(lockBytes)
 result["combinedResolveSeconds"]=time.monotonic()-resolveStarted
 assert result["combinedResolveSeconds"]<=240,"Original combined resolve240 deadline exceeded"
 result["phase"]="verify-original-four-pins"
 resolved=verify_dependencies(ev,source,plan)
 resolution={"sourceSHA":manifest["sourceSHA"],"producerSHA":ci["producerSHA"],"lockSHA256":digest(naturalLock),
             "pins":json.loads(lockBytes)["pins"],"dependencies":resolved,
             "workspaceStateSHA256":digest(Path(plan["derived"])/"workspace-state.json"),
             "command":result["commands"][-1],"originalResolution":True}
 (ev/"Package.resolved").write_bytes(lockBytes)
 (ev/"RESOLVE-RESULT.json").write_text(json.dumps(resolution,indent=2)+"\n")
 result["naturalResolution"]=resolution
 verify_ci(ev)
 result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--build-tests"],"build.log",900)
 if rc:raise RuntimeError("Original native test build failed")
 dependencies=verify_dependencies(ev,source,plan)
 assert dependencies==resolved and naturalLock.read_bytes()==lockBytes,"Resolved dependency identity changed during build"
 (ev/"BUILD-DEPENDENCIES.json").write_text(json.dumps(dependencies,indent=2)+"\n")
 result["dependencies"]=dependencies
 result["builtTestExecutables"]=[]
 for bundle in Path(plan["derived"]).glob("**/*.xctest"):
  executable=bundle/"Contents/MacOS"/bundle.stem
  if executable.is_file():result["builtTestExecutables"].append({"path":str(executable),"sha256":digest(executable),"bytes":executable.stat().st_size})
 assert result["builtTestExecutables"],"No compiled original native test executable"
 assert not verify(),"Frozen source changed during build"
 verify_ci(ev)
 result["observedGrowth"]=growth(ev,int(9*1024**3))
 result["outcome"]="BUILD_PASSED_TESTS_NOT_RUN";result["phase"]="build-complete"
except BaseException as error:
 result["error"]=str(error);(ev/"BUILD-EXCEPTION.txt").write_text(traceback.format_exc())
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
 (ev/"BUILD-RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 lock.close()
sys.exit(0 if result["outcome"]=="BUILD_PASSED_TESTS_NOT_RUN" else 1)
