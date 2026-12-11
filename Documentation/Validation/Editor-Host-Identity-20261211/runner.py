from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
root=Path("/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6")
ev=root/"host10-01";source=root/"source"
manifest=json.loads((ev/"SOURCE.json").read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":10}
assert not (ev/"RESULT.json").exists(), "Closed result exists; use a new attempt directory"
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
workspace_lock=(root/".workspace.lock").open("a")
fcntl.flock(workspace_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def run(cmd,name,timeout):
 log=ev/name;start=time.monotonic()
 with log.open("wb") as output:
  child=subprocess.Popen(cmd,cwd=source,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
  (ev/"PROCESS.json").write_text(json.dumps({"pid":child.pid,"processGroup":child.pid,"phase":result["phase"],"command":cmd,"startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
  try:rc=child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
   raise RuntimeError("Owned phase timed out: "+name)
 result.setdefault("commands",[]).append({"command":cmd,"log":name,"exitCode":rc,"pid":child.pid,"processGroup":child.pid,"seconds":time.monotonic()-start,"sha256":digest(log)})
 return rc,log.read_text(errors="replace")
try:
 assert manifest["sourceSHA"]=="e268a938424ad64960ef159407f1ddba854a2a58"
 assert manifest["expectedTests"]==10 and len(manifest["files"])==436
 assert plan["package_key"]=="6ecdd3232e7b0b8a1185380d"
 assert plan["workspace"]==str(source)
 assert not verify(),"Frozen source mismatch"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True).strip()
 assert manager=="Aqua" and manageruid=="501" and os.getuid()==501,(manager,manageruid,os.getuid())
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid()}
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True)
 allocation=json.loads((ev/"EXECUTION-ALLOCATION.json").read_text())
 age=time.time()-allocation["coordinatedAtEpoch"]
 assert 0<=age<180,("Stale capacity coordination",age)
 result["capacityBudget"]=allocation
 result["freeBytesBefore"]=free()
 assert result["freeBytesBefore"]>sum(allocation[k] for k in ["ownIncrementalBytes","ownTransientBytes","peerRemainingBytes","operatingSystemMarginBytes"]),"Actual capacity does not fit coordinated remaining growth"
 result["residentProcessIdentities"]=subprocess.check_output(["/bin/ps","-axo","pid,ppid,pgid,comm"],text=True)
 result["memoryPressure"]=subprocess.check_output(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level","vm.swapusage"],text=True)
 common=["--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 result["outcome"]="FAILED";result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--build-tests"],"build.log",900)
 if rc:raise RuntimeError("Original native test build failed")
 result["phase"]="discovery"
 rc,listed=run(["/usr/bin/swift","test",*common,"list","--skip-build"],"test-list.log",60)
 if rc:raise RuntimeError("Original test discovery failed")
 discovered=re.findall(r"^(NotebookKitTests\.(\w+)/(test[^\s]+))$",listed,re.M)
 selected=sorted({full for full,cls,method in discovered if cls == manifest["newTestClass"] or full in manifest["testNames"]})
 assert len(selected)==10,(len(selected),selected)
 assert len([name for name in selected if ".EditorSDKHostIdentityTests/" in name])==6
 assert set(manifest["testNames"]).issubset(selected)
 result["selectedTests"]=selected
 (ev/"SELECTED-TESTS.json").write_text(json.dumps(selected,indent=2)+"\n")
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
  revision=subprocess.check_output(["/usr/bin/git","-C",str(directory),"rev-parse","HEAD"],text=True).strip()
  status=subprocess.check_output(["/usr/bin/git","-C",str(directory),"status","--porcelain"],text=True)
  dependencies.append({"name":directory.name,"revision":revision,"status":status})
 pins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 assert {item["revision"] for item in dependencies}=={pin["state"]["revision"] for pin in pins}
 assert all(not item["status"] for item in dependencies)
 (ev/"DEPENDENCIES.json").write_text(json.dumps(dependencies,indent=2)+"\n")
 if rc or result["missingOrFailed"] or result["unexpectedCases"] or verify():raise RuntimeError("Original native checkpoint gate did not qualify")
 result["outcome"]="PASSED";result["phase"]="complete"
except BaseException as error:
 result["error"]=str(error);(ev/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result["sourceMismatches"]=verify()
 if result["sourceMismatches"]:result["outcome"]="FAILED"
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["freeBytesAfter"]=free()
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 workspace_lock.close();lock.close()
sys.exit(0 if result["outcome"]=="PASSED" else 1)
