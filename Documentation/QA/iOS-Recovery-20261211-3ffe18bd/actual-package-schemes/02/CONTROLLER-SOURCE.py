from pathlib import Path
import os,sys,json,hashlib,stat,subprocess,time,datetime,fcntl,socket,traceback
start=time.monotonic();deadline=start+60
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
src=root/"source";ev=root/"recovery-3ffe18bd/ios-package-schemes-02"
helper=root/"recovery-3ffe18bd/ios-qa-source-v2/finite_observer.py"
assert hashlib.sha256(helper.read_bytes()).hexdigest()=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
sys.path.insert(0,str(helper.parent))
from finite_observer import observe_groups,memory_observation,bounded_timeout,terminate_owned
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def free():
 s=os.statvfs("/System/Volumes/Data");return s.f_bavail*s.f_frsize
def write(n,v):(ev/n).write_text(json.dumps(v,indent=2)+"\n")
ev.mkdir(parents=True,exist_ok=False)
manifest_path=root/"inputs/SOURCE-f0b1de97.json";manifest=json.loads(manifest_path.read_text())
lockfile=src/"Packages/NotebookKit/Package.resolved"
app_lock=src/"Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
source_locks=[root/"notebookkit.operation.lock",Path("/Users/m1/.local/state/mac-storage/locks/0a88dbf37cccf3e4ac500c5a.workspace.lock")]
locks=[];p=None;groups=[]
argv=["/usr/bin/xcrun","xcodebuild","-list","-json","-clonedSourcePackagesDir","/Users/m1/caches/managed/sources/8e53126f8ff60a0ba4da64cf","-disableAutomaticPackageResolution","-onlyUsePackageVersionsFromResolvedFile"]
env=dict(os.environ,DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
result={"schema":"NotebookPackageSchemeObservation.v1","owner":"/root/asana_quality_storage","phase":"package-scheme-discovery","startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"hostname":socket.gethostname(),"uid":os.getuid(),"outcome":"NOT_RUN","command":argv,"cwd":str(src/"Packages/NotebookKit"),"wholePhaseSeconds":60,"commandLimitSeconds":30,"closureReserveSeconds":20,"ownNewDiskForecastBytes":67108864,"ownRAMForecastBytes":536870912,"rootObserverDiskBytes":67108864,"rootObserverRAMBytes":268435456,"peerDiskBytes":536870912,"peerRAMBytes":2147483648,"operatingDiskMarginBytes":1073741824,"operatingRAMMarginBytes":1073741824,"admission":"Root explicit corrective metadata02 admission: pressure warning2 allowed only for xcodebuild-list metadata, original RAM/disk margins unchanged; metadata01 closure06375/4fff handback; no product/native test gate changed","buildOrTestAction":False,"simulatorRequested":False,"automaticPackageResolutionDisabled":True,"budgetsReleased":False}
def source_verify():
 bad=[]
 for f in manifest["files"]:
  if time.monotonic()>=deadline:raise TimeoutError("Source verification reached phase deadline")
  q=src/f["path"]
  if not q.is_file() or q.stat().st_size!=f["bytes"] or sha(q)!=f["sha256"] or stat.S_IMODE(q.stat().st_mode)!=(int(f["mode"],8)&0o777):bad.append(f["path"])
 return bad
try:
 assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==501
 assert subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=bounded_timeout(start+10,3)).strip()=="Aqua"
 assert sha(manifest_path)=="b2e476b749f904d50e25bca91324a32c5acb82d58bff59fb4f4a8d2bd69c6b21" and len(manifest["files"])==710
 assert sha(lockfile)=="35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660"
 assert sha(app_lock)=="b72ff2f3099c6b4b8ace60565deaa68753fa6a30a8449c8c474a549f9ca56732"
 for q in source_locks:
  fd=q.open("r+");fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(fd)
 result["sourceMismatchesBefore"]=source_verify();assert not result["sourceMismatchesBefore"]
 mem=memory_observation(deadline=min(start+10,time.monotonic()+6));result["memoryBefore"]=mem;result["freeBytesBefore"]=free()
 required_disk=67108864+67108864+536870912+1073741824
 required_ram=536870912+268435456+2147483648+1073741824
 result["requiredDiskBytes"]=required_disk;result["requiredRAMBytes"]=required_ram
 assert mem["available"] and mem["pressure"]!=4,"Unavailable or current critical memory pressure"
 assert mem["freePercent"]/100*16*1073741824>=required_ram,"Current rounded RAM does not fit"
 assert result["freeBytesBefore"]>required_disk,"Current disk does not fit"
 assert time.monotonic()<start+10,"Preflight time exceeded; no dispatch"
 write("PRE-ENTRY.json",result)
 with (ev/"stdout.json").open("xb") as out,(ev/"stderr.log").open("xb") as err:
  until=min(start+40,time.monotonic()+30)
  p=subprocess.Popen(argv,cwd=result["cwd"],env=env,stdout=out,stderr=err,start_new_session=True)
  groups=[p.pid];result["commandPID"]=p.pid;result["commandPGID"]=p.pid;result["commandStartedAt"]=now()
  write("DISPATCH.json",{"at":now(),"owner":result["owner"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"pid":p.pid,"pgid":p.pid,"argv":argv,"cwd":result["cwd"],"noReplay":True})
  samples=[];reason=None
  while p.poll() is None:
   if time.monotonic()>=until:reason="COMMAND_DEADLINE";break
   sample=observe_groups(groups,deadline=min(until,time.monotonic()+1.5))
   samples.append(sample)
   if free()<1073741824:reason="MATERIAL_DISK_MARGIN_LOSS";break
   if p.poll() is not None:break
   time.sleep(min(.5,max(0,until-time.monotonic())))
  if reason and p.poll() is None:result["termination"]=terminate_owned(p,p.pid,min(deadline-8,time.monotonic()+12))
  result["exitCode"]=p.poll();result["stopReason"]=reason;result["commandEndedAt"]=now();result["processSamples"]=samples
 raw=(ev/"stdout.json").read_text(errors="replace");stderr=(ev/"stderr.log").read_text(errors="replace")
 result["stdoutBytes"]=(ev/"stdout.json").stat().st_size;result["stdoutSHA256"]=sha(ev/"stdout.json");result["stderrBytes"]=(ev/"stderr.log").stat().st_size;result["stderrSHA256"]=sha(ev/"stderr.log")
 assert p.poll()==0 and reason is None,"Metadata command did not complete successfully"
 observed=json.loads(raw);write("ACTUAL-SCHEMES.json",observed);result["actualMetadata"]=observed
 result["outcome"]="PASS"
except Exception as exc:result.update(outcome="FAILED",error=str(exc),traceback=traceback.format_exc())
finally:
 if p is not None and p.poll() is None:result["finalTermination"]=terminate_owned(p,p.pid,min(deadline-7,time.monotonic()+12))
 try:
  result["sourceMismatchesAfter"]=source_verify()
  result["packageLockSHA256After"]=sha(lockfile);result["appLockSHA256After"]=sha(app_lock)
  if result["sourceMismatchesAfter"] or result["packageLockSHA256After"]!="35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660" or result["appLockSHA256After"]!="b72ff2f3099c6b4b8ace60565deaa68753fa6a30a8449c8c474a549f9ca56732":result["outcome"]="FAILED_SOURCE_CHANGED"
 except Exception as exc:result["afterVerificationError"]=str(exc);result["outcome"]="HANDOFF_REQUIRED"
 closure=[]
 for i in range(2):
  closure.append(observe_groups(groups,deadline=min(deadline,time.monotonic()+1.5)))
  if i==0:time.sleep(min(5,max(0,deadline-time.monotonic()-1.5)))
 result["childClosureSamples"]=closure
 if any(not x["available"] or x["rows"] for x in closure):result["outcome"]="HANDOFF_REQUIRED"
 for fd in reversed(locks):fcntl.flock(fd,fcntl.LOCK_UN);fd.close()
 result["locksReleased"]=True;result["endedAt"]=now();result["elapsedSeconds"]=time.monotonic()-start;result["freeBytesAfter"]=free();result["externalControllerClosureRequired"]=True
 if time.monotonic()>deadline:result["outcome"]="FAILED_OPERATION_BOUND_EXCEEDED"
 write("RESULT.json",result);write("OWNERSHIP.json",{"owner":result["owner"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"commandPGIDs":groups,"state":"CONTROLLER_EXTERNAL_CLOSURE_PENDING","budgetsReleased":False})
 print(json.dumps({k:v for k,v in result.items() if k not in ("traceback","processSamples")}))
