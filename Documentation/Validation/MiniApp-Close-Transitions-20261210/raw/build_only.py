from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
os.environ["DEVELOPER_DIR"]="/Applications/Xcode.app/Contents/Developer"
root=Path("/Users/m1/builds/notebook-miniapp-close-010da439")
ev=root/"native11-02";source=root/"source"
manifest=json.loads((root/"inputs/SOURCE-b032809.json").read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"executedTests":0,"testOutcome":"NOT_RUN","derivedPath":plan["derived"],"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":11}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 log=ev/name;start=time.monotonic()
 with log.open("wb") as output:
  child=subprocess.Popen(cmd,cwd=source,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
  (ev/"BUILD-PROCESS.json").write_text(json.dumps({"pid":child.pid,"processGroup":child.pid,"phase":result["phase"],"command":cmd,"startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
  try:rc=child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
   raise RuntimeError("Owned phase timed out: "+name)
 result.setdefault("commands",[]).append({"command":cmd,"log":name,"exitCode":rc,"seconds":time.monotonic()-start,"sha256":digest(log)})
 return rc,log.read_text(errors="replace")
try:
 assert os.uname().nodename=="109bcd84-6a7a-475f-9c53-0cf427912d04","Wrong qualified Apple host"
 assert digest(root/"inputs/SOURCE-b032809.json")=="803f33adcb9a035672db7ac3e6f182a4c3c98dcb1e4e884415d1f4a74370aa50","Frozen input manifest changed"
 assert manifest["sourceSHA"]=="b032809446cb046d011f75062256b1eb9068168a"
 assert manifest["expectedTests"]==11 and len(manifest["files"])==433
 assert plan["package_key"]=="e4c21eb7ee12213e52f381db"
 assert plan["workspace"]==str(source)
 assert not verify(),"Frozen source mismatch"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True).strip()
 assert manager=="Aqua" and manageruid=="501" and os.getuid()==501,(manager,manageruid,os.getuid())
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid()}
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True)
 assert result["xcode"].strip()=="Xcode 27.0\nBuild version 27A266a","Unqualified Xcode"
 assert result["toolchain"].strip()=="Apple Swift version 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1)\nTarget: arm64-apple-macosx27.0.0","Unqualified Swift toolchain"
 allocation=json.loads((ev/"EXECUTION-ALLOCATION.json").read_text())
 age=time.time()-allocation["coordinatedAtEpoch"]
 assert 0<=age<180,("Stale capacity coordination",age)
 result["capacityBudget"]=allocation
 result["freeBytesBefore"]=free()
 assert result["freeBytesBefore"]>sum(allocation[k] for k in ["ownIncrementalBytes","ownTransientBytes","peerRemainingBytes","operatingSystemMarginBytes"]),"Actual capacity does not fit coordinated remaining growth"
 result["memoryPressure"]=subprocess.check_output(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level","vm.swapusage"],text=True)
 common=["--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 result["outcome"]="FAILED";result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--build-tests"],"build.log",900)
 if rc:raise RuntimeError("Original native test build failed")
 dependencies=[]
 for directory in sorted((Path(plan["derived"])/"checkouts").iterdir()):
  if not directory.is_dir():continue
  revision=subprocess.check_output(["/usr/bin/git","-C",str(directory),"rev-parse","HEAD"],text=True).strip()
  status=subprocess.check_output(["/usr/bin/git","-C",str(directory),"status","--porcelain"],text=True)
  dependencies.append({"name":directory.name,"revision":revision,"status":status})
 pins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 assert {item["revision"] for item in dependencies}=={pin["state"]["revision"] for pin in pins}
 assert all(not item["status"] for item in dependencies)
 (ev/"BUILD-DEPENDENCIES.json").write_text(json.dumps(dependencies,indent=2)+"\n")
 result["dependencies"]=dependencies
 result["builtTestExecutables"]=[]
 for bundle in Path(plan["derived"]).glob("**/*.xctest"):
  executable=bundle/"Contents/MacOS"/bundle.stem
  if executable.is_file():result["builtTestExecutables"].append({"path":str(executable),"sha256":digest(executable),"bytes":executable.stat().st_size})
 assert result["builtTestExecutables"],"No compiled original native test executable"
 assert not verify(),"Frozen source changed during build"
 result["outcome"]="BUILD_PASSED_TESTS_NOT_RUN";result["phase"]="build-complete"
except BaseException as error:
 result["error"]=str(error);(ev/"BUILD-EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result["sourceMismatches"]=verify()
 if result["sourceMismatches"]:result["outcome"]="FAILED"
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["freeBytesAfter"]=free()
 (ev/"BUILD-RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 lock.close()
sys.exit(0 if result["outcome"]=="BUILD_PASSED_TESTS_NOT_RUN" else 1)
