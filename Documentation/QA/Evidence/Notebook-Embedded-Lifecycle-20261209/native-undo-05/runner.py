from pathlib import Path
import os,sys,subprocess,json,hashlib,tarfile,datetime,time,signal,re,traceback
root=Path("/Users/m1/builds/notebook-recovery-editor-f19b6fc7")
ev=root/"evidence-05";source=root/"source"
m=json.loads((root/"inputs/SOURCE-05.json").read_text())
result={"sourceSHA":m["sourceSHA"],"outcome":"FAILED","phase":"preflight","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 return [f["path"] for f in m["files"] if not (source/f["path"]).is_file() or
         (source/f["path"]).stat().st_size!=f["bytes"] or digest(source/f["path"])!=f["sha256"] or
         ((source/f["path"]).stat().st_mode&0o777)!=(int(f["mode"],8)&0o777)]
def run(cmd,name,timeout):
 log=ev/name
 start=time.time()
 with log.open("wb") as out:
  p=subprocess.Popen(cmd,cwd=source,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  (ev/"PROCESS.json").write_text(json.dumps({"phase":result["phase"],"command":cmd,"pid":p.pid,"processGroup":p.pid,"startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
  try:rc=p.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGTERM)
   try:rc=p.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
   raise RuntimeError("Owned phase timed out: "+name)
 result.setdefault("commands",[]).append({"command":cmd,"log":name,"exitCode":rc,"seconds":time.time()-start,"sha256":digest(log)})
 return rc,log.read_text(errors="replace")
try:
 assert m["sourceSHA"]=="eb753bf2230500b0a0ccc12a8179f482f590b941"
 assert m["archiveSHA256"]=="7868d2fcd4e2e711ad6b3f79044430db8a800765e09b37affe71d354ac7705f4"
 manager=subprocess.check_output(["/bin/launchctl","managername"],text=True).strip()
 manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True).strip()
 assert manager=="Aqua" and manageruid=="501",{"manager":manager,"manageruid":manageruid}
 result["bootstrap"]={"manager":manager,"managerUID":manageruid,"uid":os.getuid(),"parent":os.getppid()}
 prior=json.loads((root/"inputs/SOURCE-04.json").read_text())
 for f in prior["files"]:
  p=source/f["path"];assert p.is_file() and digest(p)==f["sha256"],f["path"]
 packet=root/"inputs/source-05.tar.gz";assert digest(packet)==m["archiveSHA256"]
 changed=[]
 with tarfile.open(packet,"r:gz") as t:
  for member in t.getmembers():
   assert not member.name.startswith("/") and ".." not in Path(member.name).parts
   assert member.isfile() or member.isdir()
   if member.isfile():
    data=t.extractfile(member).read();p=source/member.name
    if not p.exists() or p.read_bytes()!=data:
     p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);p.chmod(member.mode);changed.append(member.name)
 assert not verify()
 (ev/"SOURCE.json").write_text(json.dumps(m,indent=2)+"\n")
 result["sourceFilesVerified"]=len(m["files"]);result["changedFiles"]=changed
 st=os.statvfs("/System/Volumes/Data");free=st.f_bavail*st.f_frsize
 assert free>5*1024**3,{"free":free,"incrementalBudget":3*1024**3,"OSMargin":2*1024**3}
 result["freeBytesBefore"]=free
 plan_cmd=["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(source),"--project","Notebook","--profile","macOS-EditorSDK-Inline-Lifecycle-Debug","--dependency-file",str(source/"Packages/NotebookKit/Package.resolved")]
 plan_raw=subprocess.check_output(plan_cmd,text=True);(ev/"storage-plan.json").write_text(plan_raw);plan=json.loads(plan_raw)
 common=["--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path","/Users/m1/caches/DerivedData/notebook-recovery-nextcloud-f19b6fc7","--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update"]
 result["toolchain"]=subprocess.check_output(["/usr/bin/swift","--version"],text=True)
 result["xcode"]=subprocess.check_output(["/usr/bin/xcodebuild","-version"],text=True)
 impact={'priorAcceptedGate': 'd91f55cab59ba972492dd8bd9f3e0a00154107c3 / evidence-04 /190PASS', 'newSource': 'eb753bf2230500b0a0ccc12a8179f482f590b941', 'impact': 'Native Undo admission and SDK post-replay authority changed; original native Undo/copy/version plus SDK/embedded/lifecycle suites. Reuse unchanged NoteDocument47/FileChange18/duplicate3/pure VersionChanges12 from prior190 gate.', 'classes': ['CopyFileTests', 'EditorSDKDraftLifecycleTests', 'EditorSDKTests', 'FileUndoTests', 'NotebookEmbeddedContentLifecycleTests', 'NotebookEmbeddedContentPendingInputTests', 'NotebookEmbeddedContentTests', 'VersionCopyTests', 'VersionHistoryTests'], 'expectedActualCases': 116, 'environment': 'Original unchanged submit_gui_job.py / ordinary m1 Aqua GUI501', 'notClaimed': ['Hanlin native renderer', 'full app UI', 'iOS Undo gestures', 'iOS background runtime', 'physical device', 'TestFlight']}
 (ev/"IMPACT.json").write_text(json.dumps(impact,indent=2)+"\n")
 result["phase"]="build"
 rc,_=run(["/usr/bin/swift","build",*common,"--build-tests"],"build.log",600)
 if rc:raise RuntimeError("Native test build failed")
 result["phase"]="discovery"
 rc,listed=run(["/usr/bin/swift","test",*common,"list","--skip-build"],"test-list.log",60)
 if rc:raise RuntimeError("Original test discovery failed")
 discovered=re.findall(r"^(NotebookKitTests\.(\w+)/(test[^\s]+))$",listed,re.M)
 selected=sorted({full for full,cls,method in discovered if cls in m["testClasses"]})
 seen={full.split("/")[0].split(".")[-1] for full in selected}
 assert seen==set(m["testClasses"]),(seen,m["testClasses"])
 assert len(selected)==m["expectedTests"],len(selected)
 result["selectedTests"]=selected;result["testCountExpected"]=len(selected)
 (ev/"SELECTED-TESTS.json").write_text(json.dumps(selected,indent=2)+"\n")
 result["phase"]="test"
 rc,text=run(["/usr/bin/swift","test",*common,"--skip-build","--filter","|".join(m["testClasses"])],"native.log",600)
 cases={}
 for cls,name,status in re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (passed|failed|skipped)",text):
  cases.setdefault(cls+"/"+name,[]).append(status)
 missing=[name for name in selected if cases.get(name)!=["passed"]]
 result["caseResults"]={name:cases.get(name,[]) for name in selected}
 result["testCountPassed"]=sum(cases.get(name)==["passed"] for name in selected)
 result["missingOrFailed"]=missing
 result["sourceMismatches"]=verify()
 result["nativeExitCode"]=rc
 result["failureLines"]=[l for l in text.splitlines() if ": error:" in l or ("Test Case" in l and " failed " in l)]
 result["summaries"]=[l for l in text.splitlines() if "Executed " in l]
 result["nativeLogSHA256"]=digest(ev/"native.log")
 if rc or missing or result["sourceMismatches"]:raise RuntimeError("Original native assertions/execution did not qualify")
 result["outcome"]="PASSED";result["phase"]="complete"
except BaseException as error:
 result["error"]=str(error)
 (ev/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
 st=os.statvfs("/System/Volumes/Data");result["freeBytesAfter"]=st.f_bavail*st.f_frsize
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["selectedTests","caseResults","commands","failureLines","toolchain","xcode"]}),flush=True)
sys.exit(0 if result["outcome"]=="PASSED" else 1)
