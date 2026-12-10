from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,re,signal,traceback,fcntl
root=Path("/Users/m1/builds/notebook-editor-authority-010da439")
ev=root/"native01";source=root/"source"
manifest=json.loads((root/"inputs/SOURCE.json").read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
result={"schema":1,"sourceSHA":manifest["sourceSHA"],"outcome":"FAILED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"]),"expectedTests":31}
lock=(ev/".run.lock").open("a")
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 st=os.statvfs("/System/Volumes/Data");return st.f_bavail*st.f_frsize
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
 result.setdefault("commands",[]).append({"command":cmd,"log":name,"exitCode":rc,"seconds":time.monotonic()-start,"sha256":digest(log)})
 return rc,log.read_text(errors="replace")
try:
 assert manifest["sourceSHA"]=="4c71add73b4da76477b59b8d1b276cce346b3e60"
 assert not verify(),"Frozen source mismatch"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True).strip()
 assert manager=="Aqua" and manageruid=="501" and os.getuid()==501,(manager,manageruid,os.getuid())
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid()}
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True)
 result["freeBytesBefore"]=free()
 result["capacityBudget"]={"ownIncremental":2*1024**3,"ownTransient":1024**3,"otherNotebookLanesRemaining":6*1024**3,"operatingSystemMargin":1024**3}
 assert result["freeBytesBefore"]>sum(result["capacityBudget"].values()),result["capacityBudget"]
 result["memoryPressure"]=subprocess.check_output(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level","vm.swapusage"],text=True)
 common=["--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",plan["derived"],"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--build-tests"],"build.log",900)
 if rc:raise RuntimeError("Original native test build failed")
 result["phase"]="discovery"
 rc,listed=run(["/usr/bin/swift","test",*common,"list","--skip-build"],"test-list.log",60)
 if rc:raise RuntimeError("Original test discovery failed")
 discovered=re.findall(r"^(NotebookKitTests\.(\w+)/(test[^\s]+))$",listed,re.M)
 selected=sorted({full for full,cls,method in discovered if cls in manifest["testClasses"]})
 assert len(selected)==31,(len(selected),selected)
 assert {name.split("/")[0].split(".")[-1] for name in selected}==set(manifest["testClasses"])
 result["selectedTests"]=selected
 (ev/"SELECTED-TESTS.json").write_text(json.dumps(selected,indent=2)+"\n")
 result["phase"]="test"
 rc,output=run(["/usr/bin/swift","test",*common,"--skip-build","--filter","|".join(manifest["testClasses"])],"native.log",300)
 cases={}
 for cls,name,status in re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (passed|failed|skipped)",output):
  cases.setdefault(cls+"/"+name,[]).append(status)
 result["caseResults"]={name:cases.get(name,[]) for name in selected}
 result["missingOrFailed"]=[name for name in selected if cases.get(name)!=["passed"]]
 result["nativeExitCode"]=rc
 result["testCountPassed"]=sum(cases.get(name)==["passed"] for name in selected)
 result["summaries"]=[line for line in output.splitlines() if "Executed " in line]
 result["sourceMismatches"]=verify()
 result["nativeLogSHA256"]=digest(ev/"native.log")
 if rc or result["missingOrFailed"] or result["sourceMismatches"]:raise RuntimeError("Original native gate did not qualify")
 result["outcome"]="PASSED";result["phase"]="complete"
except BaseException as error:
 result["error"]=str(error);(ev/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["freeBytesAfter"]=free()
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["commands","caseResults","selectedTests"]}),flush=True)
 lock.close()
sys.exit(0 if result["outcome"]=="PASSED" else 1)
