# Continue only the five private cache alternates after the recorded source03 full-fsck success.
from pathlib import Path
import os,sys,json,hashlib,stat,socket,subprocess,time,datetime,shutil,fcntl
from finite_observer import bounded_timeout,terminate_owned,memory_observation
plan_path,admission_path=map(Path,sys.argv[1:3])
plan=json.loads(plan_path.read_bytes());admission=json.loads(admission_path.read_bytes())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
assert os.getuid()==501 and socket.gethostname()==plan["hostname"]
assert sha(plan_path)==admission["planSHA256"] and sha(__file__)==plan["controllerSHA256"]
assert admission["rootAllocationConfirmed"] is True and admission["rootAdmissionReference"]
assert admission["existingSource03OwnershipConfirmed"] is True
assert admission["ownedFivePinCacheReadOnlyConfirmed"] is True
remaining=datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-time.time()
assert 20<remaining<=120
hard_end=time.monotonic()+remaining;active_end=hard_end-20
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
base=Path(plan["stageRoot"]);src=Path(plan["sourcePath"]);ev=base/plan["evidenceRelativePath"]
cache_donor=Path(plan["cacheDonorSourcePath"]);cache_target=Path(plan["targetCachePath"])
assert not os.path.lexists(ev)
for p in [base,src,src/".git",cache_donor,cache_target]:
 assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501
for p in [src/".git/index.lock",src/".git/config.lock",src/".git/objects/info/alternates"]:
 assert not os.path.lexists(p)
for key,hash_key in [("failedCompletionPath","failedCompletionSHA256"),("failedCompletionPhysicalPath","failedCompletionPhysicalSHA256"),("cacheIntentPath","cacheIntentSHA256"),("priorFailurePath","priorFailureSHA256")]:
 assert sha(plan[key])==plan[hash_key]
old_result=json.loads(Path(plan["failedCompletionPath"]).read_bytes())
assert old_result["outcome"]=="FAILED" and old_result["priorFailurePreserved"] is True
fsck=[row for row in old_result["commands"] if "fsck" in row["argv"]]
assert len(fsck)==1 and fsck[0]["exit"]==0
assert fsck[0]["argv"]==["/usr/bin/git","-C",str(src),"fsck","--connectivity-only","--no-reflogs"]
intent=json.loads(Path(plan["cacheIntentPath"]).read_bytes())
assert intent["source"]==str(cache_donor) and intent["target"]==str(cache_target)
cache_before=intent["originalFileMap"];actual_plan=plan["actualManagedPlan"]
assert actual_plan["workspace"]==str(src) and actual_plan["sources"]==str(cache_target)
assert actual_plan["package_key"]=="7395facf8adaf75d2e6598e8" and not os.path.lexists(actual_plan["derived"])
groups=[];steps=[];child=None
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
def run(argv,cap=15):
 global child
 allowance=bounded_timeout(active_end,cap)
 child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
 groups.append({"pid":child.pid,"pgid":child.pid,"argv":argv})
 try:a,b=child.communicate(timeout=bounded_timeout(active_end,allowance))
 except BaseException:terminate_owned(child,child.pid,hard_end);raise
 steps.append({"argv":argv,"exit":child.returncode,"stdout":a[-1500:],"stderr":b[-1000:]})
 assert child.returncode==0,steps[-1]
 return a.strip()
def cache_inventory(root):
 result={}
 for f in sorted(root.rglob("*")):
  bounded_timeout(active_end,1);rel=str(f.relative_to(root))
  if f.is_symlink():result[rel]={"symlink":os.readlink(f)}
  elif f.is_file():result[rel]={"sha256":sha(f),"bytes":f.stat().st_size,"mode":stat.S_IMODE(f.stat().st_mode)}
 return result
def source_metadata():
 result={}
 for relative in plan["expectedSourceMetadata"]:
  p=src/".git"/relative;assert p.is_file() and not p.is_symlink()
  result[relative]=sha(p)
 return result
assert source_metadata()==plan["expectedSourceMetadata"]
for row in plan["objectFiles"]:
 p=src/".git/objects/pack"/row["name"]
 assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501 and p.stat().st_size==row["bytes"] and sha(p)==row["sha256"]
assert run(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"])==plan["sourceSHA"]
assert not run(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])
manifest_path=base/"inputs/SOURCE-57f8ff69.json"
assert sha(manifest_path)==plan["sourceManifestSHA256"]
manifest=json.loads(manifest_path.read_bytes());assert len(manifest["files"])==710
for row in manifest["files"]:
 bounded_timeout(active_end,1);p=src/row["path"]
 assert p.is_file() and not p.is_symlink() and p.stat().st_size==row["bytes"]
 assert sha(p)==row["sha256"] and stat.S_IMODE(p.stat().st_mode)==(int(row["mode"],8)&0o777)
assert sha(src/"Config/Shared.xcconfig")==plan["sharedConfigSHA256"]
assert sha(src/plan["dependencyLockRelativePath"])==plan["dependencyLockSHA256"]
assert cache_inventory(cache_donor)==cache_before and cache_inventory(cache_target)==cache_before
alternates=sorted(k for k in cache_before if k.endswith(".git/objects/info/alternates"))
assert len(alternates)==5
identities={}
for relative in alternates:
 p=cache_target/relative;s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_nlink==1
 assert stat.S_IMODE(s.st_mode)==0o444
 q=p.parent
 while True:
  t=q.lstat();assert stat.S_ISDIR(t.st_mode) and not q.is_symlink() and t.st_uid==501
  if q==cache_target:break
  assert cache_target in q.parents;q=q.parent
 expected=plan["expectedFivePrivateIdentities"][relative]
 assert s.st_dev==expected["device"] and s.st_ino==expected["inode"] and s.st_uid==expected["uid"] and s.st_nlink==expected["nlink"]
 for parent in expected["parents"]:
  q=Path(parent["path"]);t=q.lstat()
  assert t.st_dev==parent["device"] and t.st_ino==parent["inode"] and t.st_uid==parent["uid"] and stat.S_IMODE(t.st_mode)==parent["mode"] and not q.is_symlink()
 identities[relative]={"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"mode":stat.S_IMODE(s.st_mode)}
for pin in plan["pins"]:
 assert run(["/usr/bin/git","-C",str(cache_donor/"checkouts"/pin["directory"]),"rev-parse","HEAD"])==pin["revision"]
 assert not run(["/usr/bin/git","-C",str(cache_donor/"checkouts"/pin["directory"]),"status","--porcelain","--untracked-files=all"])
leases=list(Path("/Users/m1/.local/state/mac-storage/leases").glob("*.json"));assert len(leases)<2048
for p in leases:
 assert p.stat().st_size<1048576
 j=json.loads(p.read_bytes())
 if j.get("workspace")==str(src) or j.get("sources") in [str(cache_donor),str(cache_target)]:
  assert j.get("state")=="finished" and j.get("finished"),"A matching source-cache writer has not returned"
for root in [cache_donor,cache_target]:
 for p in (root/"checkouts").glob("*/.git/index.lock"):assert not os.path.lexists(p)
for name in ["xcodebuild","swift-frontend","clang"]:
 allowance=bounded_timeout(active_end,3)
 p=subprocess.run(["/usr/bin/pgrep","-x",name],text=True,capture_output=True,timeout=allowance)
 assert p.returncode==1,"A new compiler requires fresh root reconciliation"
memory=memory_observation(min(active_end,time.monotonic()+6))
capacity=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3))
free=shutil.disk_usage(base).free
assert memory["available"] and memory["pressure"]<4
assert capacity*memory["freePercent"]/100>=plan["ownRAMForecastBytes"]+2147483648+admission["peerAdditionalRAMBytes"]
assert free>=plan["newDiskForecastBytes"]+4294967296+admission["peerAdditionalBudgetBytes"]
workspace_path=Path(plan["workspaceLockPath"])
assert workspace_path.parent.is_dir() and not workspace_path.parent.is_symlink() and workspace_path.parent.stat().st_uid==501
assert not workspace_path.is_symlink()
if workspace_path.exists():assert workspace_path.is_file() and workspace_path.stat().st_uid==501
workspace_lock=workspace_path.open("a+");fcntl.flock(workspace_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
ev.mkdir(parents=True);lock=(ev/"operation.lock").open("xb");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
result={"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"FAILED","sourceSHA":plan["sourceSHA"],"groups":groups,"commands":steps,"freeBytesBefore":free,"memoryAdmission":memory,"priorFullFsckResultSHA256":plan["failedCompletionSHA256"],"nativeBuildGETInvoked":False,"objectsRepublished":False,"cacheRecopied":False,"automaticRetry":False,"physicalClosureRequired":True}
(ev/"ENTRY.json").write_text(json.dumps({**result,"exactFiveIdentities":identities},indent=2)+"\n")
try:
 alternate_changes=[]
 for f in sorted(cache_target.rglob("alternates")):
  bounded_timeout(active_end,1)
  rel=str(f.relative_to(cache_target))
  assert rel.endswith(".git/objects/info/alternates") and f.is_file() and not f.is_symlink()
  old=f.read_text();new=old.replace(str(cache_donor)+"/",str(cache_target)+"/")
  assert old!=new and all(line.startswith(str(cache_target)+"/repositories/") for line in new.splitlines())
  old_mode=stat.S_IMODE(f.stat().st_mode)
  assert old_mode==0o444 and f.stat().st_uid==501 and f.stat().st_nlink==1
  original_identity=(f.stat().st_dev,f.stat().st_ino)
  os.chmod(f,old_mode|stat.S_IWUSR,follow_symlinks=False)
  try:f.write_text(new)
  finally:os.chmod(f,old_mode,follow_symlinks=False)
  assert (f.stat().st_dev,f.stat().st_ino)==original_identity and stat.S_IMODE(f.stat().st_mode)==old_mode
  alternate_changes.append(rel)
  (ev/"PRIVATE-REBIND-PROGRESS.json").write_text(json.dumps({"completed":alternate_changes,"current":rel,"modeRestored":True,"automaticRetry":False},indent=2)+"\n")
 assert len(alternate_changes)==5,alternate_changes
 after=cache_inventory(cache_target)
 assert {k:v for k,v in after.items() if k not in alternate_changes}=={k:v for k,v in cache_before.items() if k not in alternate_changes}
 assert cache_inventory(cache_donor)==cache_before
 for pin in plan["pins"]:
  assert run(["/usr/bin/git","-C",str(cache_target/"checkouts"/pin["directory"]),"rev-parse","HEAD"])==pin["revision"]
  assert not run(["/usr/bin/git","-C",str(cache_target/"checkouts"/pin["directory"]),"status","--porcelain","--untracked-files=all"]), "Pinned checkout is dirty"
 for rel in cache_before:
  a=cache_donor/rel;b=cache_target/rel
  if a.is_file() and not a.is_symlink():assert (a.stat().st_dev,a.stat().st_ino)!=(b.stat().st_dev,b.stat().st_ino)
 (ev/"CACHE-SOURCE-COPY.json").write_text(json.dumps({"source":str(cache_donor),"target":str(cache_target),"before":cache_before,"after":after,"internalAlternatesOnly":alternate_changes,"pins":plan["pins"],"sharedPackageWritten":False},indent=2)+"\n")
 (ev/"MANAGED-PLAN.json").write_text(json.dumps(actual_plan,indent=2)+"\n")
 assert source_metadata()==plan["expectedSourceMetadata"]
 assert sha(plan["failedCompletionPath"])==plan["failedCompletionSHA256"]
 assert sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
 for rel,identity in identities.items():
  p=cache_target/rel;s=p.stat()
  assert s.st_dev==identity["device"] and s.st_ino==identity["inode"] and s.st_uid==identity["uid"] and stat.S_IMODE(s.st_mode)==identity["mode"]
 evidence_bytes=int(run(["/usr/bin/du","-sk",str(ev)],5).split()[0])*1024
 assert evidence_bytes<=plan["newDiskForecastBytes"]
 result.update(outcome="PASS",genuineGitHEAD=plan["sourceSHA"],trackedClean=True,inputCount=710,sourceManifestSHA256=sha(manifest_path),metadataBeforeAfterExact=True,exactFiveModesRestored=True,cacheSourceCopyPath=str(ev/"CACHE-SOURCE-COPY.json"),cacheSourceCopySHA256=sha(ev/"CACHE-SOURCE-COPY.json"),managedPlanPath=str(ev/"MANAGED-PLAN.json"),managedPlanSHA256=sha(ev/"MANAGED-PLAN.json"),newEvidenceBytes=evidence_bytes,noDependencyDownload=True,priorFailuresPreserved=True)
except BaseException as exc:result["error"]=type(exc).__name__+": "+str(exc)
finally:
 result.update(endedAt=now(),commands=steps,groups=groups,freeBytesAfter=shutil.disk_usage(base).free)
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({"outcome":result["outcome"],"resultPath":str(ev/"RESULT.json"),"resultSHA256":sha(ev/"RESULT.json"),"physicalClosureRequired":True}),flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
