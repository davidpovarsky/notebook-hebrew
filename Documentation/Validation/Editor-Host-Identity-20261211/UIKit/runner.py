from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,signal,traceback,fcntl,shutil,re
root=Path("/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6")
ev=root/"uikit-host01";source=root/"source"
manifest=json.loads((ev/"SOURCE.json").read_text())
plan=json.loads((ev/"storage-plan.json").read_text())
derived=Path(plan["derived"])
base=Path("/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33")
result={"schema":1,"kind":"UIKit compilation only","nativeTestsExecuted":0,"sourceSHA":manifest["sourceSHA"],"outcome":"BLOCKED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceFileCount":len(manifest["files"])}
assert not (ev/"RESULT.json").exists(), "Closed result exists; inspect it instead of relaunching"
runlock=(ev/".run.lock").open("a");fcntl.flock(runlock,fcntl.LOCK_EX|fcntl.LOCK_NB)
worklock=(root/".workspace.lock").open("a");fcntl.flock(worklock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():return shutil.disk_usage("/System/Volumes/Data").free
def verify():
 return [f["path"] for f in manifest["files"] if not (source/f["path"]).is_file() or digest(source/f["path"])!=f["sha256"] or ((source/f["path"]).stat().st_mode&0o777)!=int(f["mode"],8)]
def dependencies(cache):
 records=[]
 for p in sorted((cache/"checkouts").iterdir()):
  if not p.is_dir():continue
  sha=subprocess.check_output(["/usr/bin/git","-C",str(p),"rev-parse","HEAD"],text=True,timeout=30).strip()
  status=subprocess.check_output(["/usr/bin/git","-C",str(p),"status","--porcelain","--untracked-files=all"],text=True,timeout=60)
  records.append({"name":p.name,"revision":sha,"status":status})
 pins=json.loads((source/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
 assert len(records)==4 and {r["revision"] for r in records}=={p["state"]["revision"] for p in pins}
 assert all(not r["status"] for r in records)
 return records
def execute(cmd):
 log=ev/"build.log";start=time.monotonic()
 with log.open("xb") as output:
  child=subprocess.Popen(cmd,cwd=source,stdout=output,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})
  (ev/"PROCESS.json").write_text(json.dumps({"pid":child.pid,"processGroup":child.pid,"command":cmd,"startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
  try:rc=child.wait(timeout=900)
  except subprocess.TimeoutExpired:
   os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
   result["timeout"]=True;rc=child.returncode
 result["command"]={"args":cmd,"exitCode":rc,"seconds":time.monotonic()-start,"logSHA256":digest(log)}
 return rc,log.read_text(errors="replace")
try:
 assert manifest["sourceSHA"]=="e268a938424ad64960ef159407f1ddba854a2a58" and len(manifest["files"])==436
 assert plan["job_key"]=="e1228f50be6d954d5616df41" and plan["workspace"]==str(source)
 assert not verify(),"Frozen source mismatch"
 assert (root/"host10-01/CLOSURE.json").exists()
 closure=json.loads((root/"host10-01/CLOSURE.json").read_text())
 assert closure["outcome"]=="PASSED" and not closure["ownedActiveProcesses"] and closure["runLock"]=="FREE"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True).strip()
 assert manager=="Aqua" and manageruid=="501" and os.getuid()==501
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid()}
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True)
 assert result["xcode"].strip()=="Xcode 27.0\nBuild version 27A266a"
 sdk=subprocess.check_output(["/usr/bin/xcrun","--sdk","iphonesimulator","--show-sdk-path"],text=True).strip()
 assert sdk=="/Applications/Xcode.app/Contents/Developer/Platforms/iPhoneSimulator.platform/Developer/SDKs/iPhoneSimulator27.0.sdk"
 allocation=json.loads((ev/"EXECUTION-ALLOCATION.json").read_text())
 age=time.time()-allocation["coordinatedAtEpoch"];assert 0<=age<180,("Stale allocation",age)
 result["capacityBudget"]=allocation;result["freeBytesBefore"]=free()
 assert result["freeBytesBefore"]>sum(allocation[k] for k in ["ownIncrementalBytes","ownTransientBytes","peerRemainingBytes","operatingSystemMarginBytes"])
 result["memoryPressure"]=subprocess.check_output(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level","vm.swapusage"],text=True)
 assert "kern.memorystatus_vm_pressure_level: 1" in result["memoryPressure"]
 result["memoryAvailability"]=subprocess.check_output(["/usr/bin/memory_pressure","-Q"],text=True)
 physical=int(subprocess.check_output(["/usr/sbin/sysctl","-n","hw.memsize"],text=True).strip())
 percent=int(re.search(r"System-wide memory free percentage: (\d+)%",result["memoryAvailability"]).group(1))
 result["estimatedFreeRAMBytes"]=physical*percent//100
 assert result["estimatedFreeRAMBytes"]>=sum(allocation[k] for k in ["estimatedOwnRAMBytes","peerRemainingRAMBytes","operatingSystemMarginRAMBytes"]),"Fresh joined RAM forecast does not fit"
 assert not [k for k in os.environ if k.startswith(("NOTEBOOK_HANLIN_","NOTEBOOK_UNIFIED_","PINKHA_","OTZARIA_","TORAH_INSPECTOR_"))]
 # Reuse the exact closed, already-verified UIKit cache; no new seed or dependency resolution.
 assert derived.is_dir() and (derived/"out/Products/Debug-iphonesimulator/libNotebookKit.dylib").is_file()
 oldclosure=json.loads((root/"uikit01/CLOSURE.json").read_text())
 assert digest(root/"uikit01/CLOSURE.json")=="900c6c3f4ac49b9ee2d833eb945e96114ce5d6cb11f3a39ab3e87c95cf35f6fa"
 assert oldclosure["outcome"]=="PASSED" and oldclosure["guiState"]=="not running" and oldclosure["guiExitCode"]==0
 assert len(oldclosure["absenceSamples"])==2 and all(not sample["matchingProcesses"] for sample in oldclosure["absenceSamples"])
 assert all(item["state"]=="FREE" for item in oldclosure["locks"])
 before=dependencies(derived)
 result["warmCache"]={"derived":str(derived),"priorSourceSHA":"aaedca7efa0bf908dd0b9de62a10316e9d863ba5","priorArchiveSHA256":"a0baf460d19fa7be916748c4a9ae7ec87631daebbb20affdc6e0ec8c0f31338c","dependencies":before,"sourceSHA256":digest(source/"Packages/NotebookKit/Package.resolved"),"newSeedPerformed":False}
 Path(plan["packages"]).mkdir(parents=True,exist_ok=True)
 result["outcome"]="FAILED";result["phase"]="build"
 cmd=["/usr/bin/swift","build","--product","NotebookKit","--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",str(derived),"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update","--triple","arm64-apple-ios27.0-simulator","--sdk",sdk,"--verbose"]
 rc,output=execute(cmd)
 assert rc==0 and not result.get("timeout"),"Original UIKit product compilation failed"
 # Inspect the produced original dynamic library, not an old host-platform artifact.
 products=derived/"out/Products"
 candidates=[p for p in products.rglob("NotebookKit") if p.is_file() and p.parent.name=="NotebookKit.framework"]
 candidates.extend(p for p in products.rglob("libNotebookKit.dylib") if p.is_file())
 valid=[]
 for p in candidates:
  v=subprocess.run(["/usr/bin/xcrun","vtool","-show-build",str(p)],capture_output=True,text=True,timeout=20)
  if v.returncode==0 and re.search(r"platform\s+IOSSIMULATOR",v.stdout):
   arch=subprocess.check_output(["/usr/bin/lipo","-archs",str(p)],text=True,timeout=15).strip()
   assert arch=="arm64",arch
   valid.append({"path":str(p),"bytes":p.stat().st_size,"sha256":digest(p),"architectures":arch,"buildVersion":v.stdout})
 assert len(valid)==1,("Expected one actual UIKit product",valid)
 result["products"]=valid
 result["compiledChangedSources"]={n:n in output for n in ["NotebookEditorView.swift"]}
 assert all(result["compiledChangedSources"].values()),"Build log omitted a changed production source"
 after=dependencies(derived);assert after==before
 (ev/"DEPENDENCIES.json").write_text(json.dumps(after,indent=2)+"\n")
 assert not verify(),"Source changed during build"
 result["outcome"]="PASSED";result["phase"]="complete"
except BaseException as error:
 result["error"]=str(error);(ev/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result["sourceMismatches"]=verify()
 if result["sourceMismatches"]:result["outcome"]="FAILED"
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["freeBytesAfter"]=free()
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:result.get(k) for k in ["sourceSHA","outcome","phase","error","startedAt","endedAt","freeBytesBefore","freeBytesAfter","compiledChangedSources"]}),flush=True)
 worklock.close();runlock.close()
sys.exit(0 if result["outcome"]=="PASSED" else 1)
