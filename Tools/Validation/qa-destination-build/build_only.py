from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl,plistlib,stat
from ci_support import worker_entry, verify_ci, capacity, run_owned, verify_dependencies, growth, DEVELOPER
os.environ["DEVELOPER_DIR"]=DEVELOPER
root=Path(sys.argv[1]).resolve(strict=True)
ci=worker_entry(root,"build")
ev=root;source=Path(ci["source"])
manifestPath=source/"Tools/Validation/qa-destination-build/manifest.json"
manifest=json.loads(manifestPath.read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"executedTests":0,"testOutcome":"NOT_RUN","derivedPath":plan["derived"],"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":0,"buildConfiguration":"debug","buildProduct":"NotebookKit"}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 return run_owned(ev,source,cmd,name,timeout,result,"BUILD-PROCESS.json")
def confined(path,owner):
 assert path.is_absolute() and ".." not in path.parts,("Nonabsolute or traversing product path",str(path))
 current=owner
 for component in path.relative_to(owner).parts:
  current=current/component
  resolved=current.resolve(strict=True)
  assert resolved==owner or resolved.is_relative_to(owner),("Product alias escapes its owner",str(current))
 return path.resolve(strict=True)
def product_record(path,owner,kind):
 binary=confined(path,owner)
 before=binary.stat()
 assert stat.S_ISREG(before.st_mode) and before.st_size>0,("No regular compiled product",str(binary))
 value=digest(binary)
 after=binary.stat()
 assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns),"Compiled product changed while hashing"
 return {"kind":kind,"path":str(binary),"sha256":value,"bytes":before.st_size}

try:
 assert os.uname().nodename==ci["host"],"CI host changed"
 assert digest(manifestPath)=="2ff21139bf34c6d1885ce4754ce12c2cda40e36300aff0db7521449722e7e9ad","Frozen input manifest changed"
 assert manifest["sourceSHA"]=="abddfe0dd2c734a9b769dda48efe0137ec776f78"
 assert manifest["expectedTests"]==0 and len(manifest["files"])==395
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
 assert list((ev/"derived").iterdir())==[] and list((ev/"packages").iterdir())==[],"Fresh CI caches were not empty"
 result["dependenciesBefore"]={"state":"ABSENT_FRESH_OWNED_CACHE","pins":json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]}
 result["outcome"]="FAILED";result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--configuration","debug","--product","NotebookKit"],"build.log",900)
 if rc:raise RuntimeError("Original NotebookKit DEBUG build failed")
 dependencies=[]
 for directory in sorted((Path(plan["derived"])/"checkouts").iterdir()):
  if not directory.is_dir():continue
  revision=subprocess.check_output(["/usr/bin/git","-C",str(directory),"rev-parse","HEAD"],text=True,timeout=20).strip()
  status=subprocess.check_output(["/usr/bin/git","-C",str(directory),"status","--porcelain"],text=True,timeout=20)
  dependencies.append({"name":directory.name,"revision":revision,"status":status})
 pins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 assert {item["revision"] for item in dependencies}=={pin["state"]["revision"] for pin in pins}
 assert all(not item["status"] for item in dependencies)
 (ev/"BUILD-DEPENDENCIES.json").write_text(json.dumps(dependencies,indent=2)+"\n")
 result["dependencies"]=dependencies
 # Ask the same build system; its output layout and dynamic-product packaging vary.
 rc,_=run(["/usr/bin/swift","build",*common,"--configuration","debug","--product","NotebookKit","--show-bin-path"],"show-bin-path.log",20)
 if rc:raise RuntimeError("Original SwiftPM output-directory query failed")
 outputLines=(ev/"show-bin-path.log").read_text().splitlines()
 skipUpdateWarning="warning: '--skip-update' option is deprecated and will be removed in a future release"
 queryDiagnostics=[line for line in outputLines if line==skipUpdateWarning]
 assert len(queryDiagnostics)<=1,"Repeated SwiftPM skip-update diagnostic"
 result["buildOutputQueryDiagnostics"]=queryDiagnostics
 outputLines=[line for line in outputLines if line!=skipUpdateWarning]
 assert len(outputLines)==1 and outputLines[0]==outputLines[0].strip(),"Ambiguous SwiftPM output directory"
 derived=Path(plan["derived"]).resolve(strict=True)
 assert derived==Path(plan["derived"]),"Owned derived directory became an alias"
 output=confined(Path(outputLines[0]),derived)
 assert output.is_dir(),"SwiftPM output directory is not a directory"
 result["buildOutputDirectory"]={"reported":outputLines[0],"canonical":str(output),"queryLog":"show-bin-path.log"}
 result["builtProducts"]=[]
 dylib=output/"libNotebookKit.dylib"
 if os.path.lexists(dylib):
  result["builtProducts"].append(product_record(dylib,output,"dylib"))
 for bundle in (output/"NotebookKit.framework",output/"PackageFrameworks/NotebookKit.framework"):
  if not os.path.lexists(bundle):continue
  framework=confined(bundle,output)
  assert framework.is_dir() and not bundle.is_symlink(),"Framework root is not a real directory"
  infoPaths={confined(candidate,framework) for candidate in (framework/"Resources/Info.plist",framework/"Info.plist") if os.path.lexists(candidate)}
  assert len(infoPaths)==1,"No unique framework Info.plist"
  infoPath=next(iter(infoPaths))
  assert stat.S_ISREG(infoPath.stat().st_mode),"Framework Info.plist is not a regular file"
  info=plistlib.loads(infoPath.read_bytes())
  executable=info.get("CFBundleExecutable") if isinstance(info,dict) else None
  assert isinstance(executable,str) and executable and executable not in (".","..") and Path(executable).name==executable and "\x00" not in executable,"Invalid framework CFBundleExecutable"
  record=product_record(framework/executable,framework,"framework")
  record.update(frameworkPath=str(framework),infoPlistPath=str(infoPath),infoPlistSHA256=digest(infoPath),bundleExecutable=executable)
  result["builtProducts"].append(record)
 assert len(result["builtProducts"])==1,"No unique compiled NotebookKit DEBUG library"
 assert not verify(),"Frozen source changed during build"
 verify_ci(ev)
 result["observedGrowth"]=growth(ev,int(2.5*1024**3))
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
