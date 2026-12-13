from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
from reuse_products import restore_products, verify_native_loading, verify_restored_products, donor_contract, seed_path
from ci_support import worker_entry, verify_ci, capacity, run_owned, verify_dependencies, growth, DEVELOPER, original_pin_resolution_command
os.environ["DEVELOPER_DIR"]=DEVELOPER
root=Path(sys.argv[1]).resolve(strict=True)
ci=worker_entry(root,"prepare")
assert "NOTEBOOK_HANLIN_SDK_ROOT" not in os.environ
assert os.environ.get("NOTEBOOK_HANLIN_BRIDGE_PACKAGE")==ci["producerSource"]+"/Packages/HanlinMiniAppsBridge"
assert os.environ.get("NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")==ci["producerSource"]+"/Packages/HanlinPresentationSDK"
ev=root;source=Path(ci["source"])
manifestPath=source/"Tools/Validation/remaining25/manifest.json"
manifest=json.loads(manifestPath.read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"executedTests":0,"testOutcome":"NOT_RUN","derivedPath":plan["derived"],"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":25}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 return run_owned(ev,source,cmd,name,timeout,result,"PREPARE-PROCESS.json")

try:
 assert os.uname().nodename==ci["host"],"CI host changed"
 assert digest(manifestPath)=="480d390f1ffa24223eb6079a4f9b04a2f1131bb3fc82f0159f922fc66972c930","Frozen input manifest changed"
 assert manifest["sourceSHA"]=="9a2a7bf01c66c597f3f6b7e3293199571227973b"
 assert manifest["expectedTests"]==25 and len(manifest["files"])==2145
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
 donorBuild=restore_products(ev,result)
 result["dependenciesBefore"]={"state":"ABSENT_FRESH_OWNED_CACHE","pins":json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]}
 result["outcome"]="FAILED";result["phase"]="resolve"
 resolveCommon=["--package-path",str(source/"Packages/NotebookHanlinMiniApps"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"]]
 naturalLock=source/"Packages/NotebookHanlinMiniApps/Package.resolved"
 assert not naturalLock.exists(),"Never overwrite a current root lock"
 # Reuse the genuine lock produced by the closed donor run, never a hand-built union.
 originalLock=seed_path(ev)/"receipts/Package.resolved"
 naturalLock.write_bytes(originalLock.read_bytes())
 assert digest(naturalLock)==donorBuild["naturalResolution"]["lockSHA256"]
 resolutionCommandStart=len(result.get("commands",[]))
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
 result["resolutionCommands"]=result["commands"][resolutionCommandStart:]
 assert len(result["resolutionCommands"])==2
 assert lockBytes==originalLock.read_bytes(),"Fresh resolve changed the donor lock; no repin or compile fallback"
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
 result["dependencies"]=resolved
 assert resolved==donorBuild["dependencies"],"Fresh dependency checkout identity differs from the actual donor build"
 result["restoredProducts"]=verify_restored_products(ev)
 result["loadQualification"]=verify_native_loading(ev,result)
 result["originalBuildReceiptSHA256"]=donor_contract()["criticalFiles"]["receipts/BUILD-RESULT.json"]
 result["builtTestExecutables"]=donorBuild["builtTestExecutables"]
 result["newBuildExecuted"]=False
 result["originalBuildReceiptUnmodified"]=True
 assert not verify(),"Frozen source changed during preparation"
 verify_ci(ev)
 result["observedGrowth"]=growth(ev,6*1024**3)
 result["outcome"]="SOURCE_AND_PRODUCTS_PREPARED_TESTS_NOT_RUN";result["phase"]="prepare-complete"

except BaseException as error:
 result["error"]=str(error);(ev/"PREPARE-EXCEPTION.txt").write_text(traceback.format_exc())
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
 (ev/"PREPARE-RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 lock.close()
sys.exit(0 if result["outcome"]=="SOURCE_AND_PRODUCTS_PREPARED_TESTS_NOT_RUN" else 1)
