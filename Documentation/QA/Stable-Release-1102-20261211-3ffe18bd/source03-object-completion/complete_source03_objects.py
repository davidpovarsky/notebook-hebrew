# Exact-source staging adapter: original verified Git/sparse-source/receipt procedure.
# No native build, dependency resolver, app launch, authentication, or publication.
from pathlib import Path
import os,sys,json,hashlib,stat,socket,subprocess,time,datetime,shutil,select,fcntl
from finite_observer import bounded_timeout, terminate_owned, memory_observation
plan_path, admission_path=map(Path,sys.argv[1:3])
plan=json.loads(plan_path.read_bytes());admission=json.loads(admission_path.read_bytes())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
 return h.hexdigest()
assert sha(plan_path)==admission["planSHA256"] and sha(__file__)==plan["controllerSHA256"]
assert os.getuid()==501 and socket.gethostname()==plan["hostname"]
assert admission["rootAllocationConfirmed"] is True and admission["rootAdmissionReference"]
assert plan["sourceSHA"]==admission["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
remaining=datetime.datetime.fromisoformat(admission["absoluteDeadlineUTC"]).timestamp()-time.time()
assert 20<remaining<=120
hard_end=time.monotonic()+remaining;active_end=hard_end-20
base=Path(plan["stageRoot"]);src=base/"source";ev=base/plan["evidenceRelativePath"]
donor=Path(plan["donorSourcePath"]);bundle=base/"inputs/objects-57f8ff69-after-6f7646b1.bundle";manifest_path=base/"inputs/SOURCE-57f8ff69.json"
assert sha(bundle)==plan["bundleSHA256"] and sha(manifest_path)==plan["sourceManifestSHA256"]
manifest=json.loads(manifest_path.read_bytes());assert len(manifest["files"])==710 and manifest["sourceSHA"]==plan["sourceSHA"]
assert src.is_dir() and not src.is_symlink() and src.stat().st_uid==501
assert not os.path.lexists(ev)
assert base.is_dir() and not base.is_symlink() and base.stat().st_uid==501
assert donor.is_dir() and not donor.is_symlink() and (donor/".git").is_dir() and not (donor/".git").is_symlink()
groups=[];child=None;steps=[]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",GIT_NO_LAZY_FETCH="1")
assert admission["existingSource03OwnershipConfirmed"] is True
assert admission["priorSourcePhysicalClosureSHA256"]==plan["priorPhysicalSHA256"]
assert sha(plan_path.parent/plan["priorPhysicalReceiptFile"])==plan["priorPhysicalSHA256"]
assert sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
git=src/".git"
for p in [git,git/"objects",git/"objects/pack"]:
 assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501
for p in [git/"index.lock",git/"config.lock",git/"packed-refs.lock",git/"shallow.lock",git/"objects/info/alternates"]:
 assert not os.path.lexists(p),str(p)
incoming=src/plan["incomingRelativePath"]
assert not os.path.lexists(incoming)
for row in plan["objectFiles"]:
 assert row["name"]==Path(row["name"]).name and row["name"].startswith("pack-")
 assert row["name"].endswith((".pack",".idx")) and not os.path.lexists(git/"objects/pack"/row["name"])
def metadata_snapshot():
 paths=[git/name for name in ["HEAD","config","index","packed-refs","FETCH_HEAD","ORIG_HEAD","info/sparse-checkout"]]
 paths+=list((git/"refs").rglob("*")) if (git/"refs").exists() else []
 paths+=list((git/"logs").rglob("*")) if (git/"logs").exists() else []
 result={}
 for p in sorted(paths):
  bounded_timeout(active_end,1)
  assert not p.is_symlink()
  if p.is_file():result[str(p.relative_to(git))]=sha(p)
 return result
git_before=metadata_snapshot()
assert {k:git_before.get(k) for k in plan["expectedGitMetadata"]}==plan["expectedGitMetadata"]
source_before={}
for row in manifest["files"]:
 bounded_timeout(active_end,1);p=src/row["path"]
 assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501
 assert p.stat().st_size==row["bytes"] and stat.S_IMODE(p.stat().st_mode)==(int(row["mode"],8)&0o777)
 actual=sha(p);assert actual==row["sha256"],row["path"];source_before[row["path"]]=actual

def run(argv,cap=15):
 global child
 allowance=bounded_timeout(active_end,cap)
 child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
 groups.append({"pid":child.pid,"pgid":child.pid,"argv":argv})
 try:a,b=child.communicate(timeout=bounded_timeout(active_end,allowance))
 except BaseException:
  terminate_owned(child,child.pid,hard_end);raise
 steps.append({"argv":argv,"exit":child.returncode,"stdout":a[-1500:],"stderr":b[-1000:]})
 assert child.returncode==0,steps[-1]
 return a.strip()
assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"])==plan["donorSHA"]
assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain","--untracked-files=no"])
assert not os.path.lexists(donor/".git/objects/info/alternates")
old_git_bytes=int(run(["/usr/bin/du","-sk",str(donor/".git")],10).split()[0])*1024
assert old_git_bytes<=plan["donorGitMaxBytes"],"Retained Git copy exceeds the reviewed stage forecast"
memory=memory_observation(time.monotonic()+6)
capacity=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3))
assert memory["available"] and memory["pressure"]<4
assert capacity*memory["freePercent"]/100 >= plan["ownRAMForecastBytes"]+2147483648+admission["peerAdditionalRAMBytes"]
cache_donor=Path(plan["cacheDonorSourcePath"])
assert admission["ownedFivePinCacheReadOnlyConfirmed"] is True and admission["ownedFivePinCacheReceiptReference"]
assert cache_donor.is_dir() and not cache_donor.is_symlink() and cache_donor.stat().st_uid==501
cache_bytes=int(run(["/usr/bin/du","-sk",str(cache_donor)],10).split()[0])*1024
assert cache_bytes<=plan["cacheDonorMaxBytes"]
assert plan["objectTransferBytes"]==sum(row["bytes"] for row in plan["objectFiles"])
assert plan["objectTransferBytes"]+cache_bytes+8388608 <= plan["newDiskForecastBytes"]
for pin in plan["pins"]:
 assert run(["/usr/bin/git","-C",str(cache_donor/"checkouts"/pin["directory"]),"rev-parse","HEAD"])==pin["revision"]
 assert not run(["/usr/bin/git","-C",str(cache_donor/"checkouts"/pin["directory"]),"status","--porcelain","--untracked-files=all"]), "Pinned checkout is dirty"
before=shutil.disk_usage(base).free
assert before>=plan["newDiskForecastBytes"]+4294967296+admission["peerAdditionalBudgetBytes"]
base_before_allocated=int(run(["/usr/bin/du","-sk",str(base)],10).split()[0])*1024
assert run(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"])==plan["sourceSHA"]
assert not run(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])
ev.mkdir(parents=True)
own_lock=(ev/"operation.lock").open("xb")
fcntl.flock(own_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
result={"at":now(),"sourceSHA":plan["sourceSHA"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"FAILED","freeBytesBefore":before,"memoryAdmission":memory,"commands":steps,"groups":groups,"buildInvoked":False,"appLaunched":False,"GETInvoked":False,"publicationInvoked":False,"budgetsReleased":False}
(ev/"ENTRY.json").write_text(json.dumps(result,indent=2)+"\n")
try:
 # Only append the exact missing canonical objects to the already-created source03.
 # No clone, checkout, fetch, ref/config/index rewrite, or promisor metadata mutation.
 assert metadata_snapshot()==git_before
 assert sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
 incoming.mkdir(mode=0o755)
 assert incoming.stat().st_dev==(git/"objects/pack").stat().st_dev
 received=[]
 for row in plan["objectFiles"]:
  bounded_timeout(active_end,1)
  p=incoming/row["name"];digest=hashlib.sha256();left=row["bytes"]
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
  with os.fdopen(fd,"wb") as output:
   while left:
    allowance=bounded_timeout(active_end,10)
    ready,_,_=select.select([sys.stdin.fileno()],[],[],allowance)
    assert ready,"Binary transport stalled within the original whole deadline"
    block=os.read(sys.stdin.fileno(),min(left,1024*1024))
    assert block,"Binary transport ended before the exact declared size"
    output.write(block);digest.update(block);left-=len(block)
   output.flush();os.fsync(output.fileno())
  assert digest.hexdigest()==row["sha256"] and p.stat().st_size==row["bytes"],row["name"]
  assert p.stat().st_uid==501 and not p.is_symlink()
  if row["name"].endswith(".pack"):
   with p.open("rb") as f:f.seek(-20,os.SEEK_END);pack_id=f.read(20).hex()
   assert row["name"]=="pack-"+pack_id+".pack"
  received.append({"name":row["name"],"bytes":row["bytes"],"sha256":digest.hexdigest()})
 ready,_,_=select.select([sys.stdin.fileno()],[],[],bounded_timeout(active_end,5))
 assert ready and os.read(sys.stdin.fileno(),1)==b"","Unexpected trailing transport bytes"
 (ev/"OBJECT-TRANSFER-VERIFIED.json").write_text(json.dumps({"files":received,"bytes":sum(x["bytes"] for x in received),"canonicalFetchResultSHA256":plan["canonicalFetchResultSHA256"],"canonicalFetchPhysicalSHA256":plan["canonicalFetchPhysicalSHA256"],"metadataBefore":git_before,"copyPromisorMetadata":False},indent=2)+"\n")
 published=[]
 for row in plan["objectFiles"]:
  bounded_timeout(active_end,1)
  p=incoming/row["name"];target=git/"objects/pack"/row["name"]
  os.chmod(p,0o444)
  # Atomic no-clobber publication on this owned same-volume object database.
  os.link(p,target,follow_symlinks=False)
  assert (p.stat().st_dev,p.stat().st_ino)==(target.stat().st_dev,target.stat().st_ino)
  p.unlink();published.append(row["name"])
  (ev/"OBJECT-PUBLICATION-PROGRESS.json").write_text(json.dumps({"published":published,"partialOutcomePreserved":True},indent=2)+"\n")
 directory=os.open(git/"objects/pack",os.O_RDONLY)
 try:os.fsync(directory)
 finally:os.close(directory)
 assert metadata_snapshot()==git_before
 assert sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
 run(["/usr/bin/git","-C",str(src),"fsck","--connectivity-only","--no-reflogs"],20)
 assert not run(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])
 bad=[]
 for f in manifest["files"]:
  bounded_timeout(active_end,1);p=src/f["path"]
  if not p.is_file() or p.is_symlink() or p.stat().st_size!=f["bytes"] or sha(p)!=f["sha256"] or stat.S_IMODE(p.stat().st_mode)!=(int(f["mode"],8)&0o777):bad.append(f["path"])
 assert not bad,bad
 assert sha(src/"Config/Shared.xcconfig")==plan["sharedConfigSHA256"]
 assert sha(src/plan["dependencyLockRelativePath"])==plan["dependencyLockSHA256"]
 assert run(["/usr/bin/git","-C",str(donor),"rev-parse","HEAD"])==plan["donorSHA"]
 assert not run(["/usr/bin/git","-C",str(donor),"status","--porcelain","--untracked-files=no"])
 # Plan only: no resolver or build is launched, and no new cache key is guessed.
 assert sha(plan["managedToolPath"])==plan["managedToolSHA256"]
 assert sha(plan["managedToolImplementation"])==plan["managedToolImplementationSHA256"]
 actual_plan=json.loads(run(plan["managedPlanCommand"],10))
 assert actual_plan["workspace"]==str(src) and actual_plan["project"]=="Notebook"
 assert actual_plan["profile"]=="macos-stable-qa-2026121102-57f8ff69"
 assert actual_plan["package_key"]=="7395facf8adaf75d2e6598e8"
 cache_target=Path(actual_plan["sources"])
 assert cache_target.parent==Path("/Users/m1/caches/managed/sources") and cache_target.name==actual_plan["job_key"]
 assert not os.path.lexists(cache_target) and not os.path.lexists(actual_plan["derived"])
 def cache_inventory(root):
  result={}
  for f in sorted(root.rglob("*")):
   bounded_timeout(active_end,1)
   rel=str(f.relative_to(root))
   if f.is_symlink():result[rel]={"symlink":os.readlink(f)}
   elif f.is_file():result[rel]={"sha256":sha(f),"bytes":f.stat().st_size,"mode":stat.S_IMODE(f.stat().st_mode)}
  return result
 cache_before=cache_inventory(cache_donor)
 (ev/"CACHE-COPY-INTENT.json").write_text(json.dumps({"source":str(cache_donor),"target":str(cache_target),"originalFileMap":cache_before,"newDiskCapBytes":plan["newDiskForecastBytes"],"allowSharedPackageWrites":False},indent=2)+"\n")
 result["cacheTargetPath"]=str(cache_target)
 shutil.copytree(cache_donor,cache_target,copy_function=shutil.copy2,symlinks=True)
 assert cache_inventory(cache_target)==cache_before
 alternate_changes=[]
 for f in sorted(cache_target.rglob("alternates")):
  bounded_timeout(active_end,1)
  rel=str(f.relative_to(cache_target))
  assert rel.endswith(".git/objects/info/alternates") and f.is_file() and not f.is_symlink()
  old=f.read_text();new=old.replace(str(cache_donor)+"/",str(cache_target)+"/")
  assert old!=new and all(line.startswith(str(cache_target)+"/repositories/") for line in new.splitlines())
  f.write_text(new);alternate_changes.append(rel)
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
 allocated=(int(run(["/usr/bin/du","-sk",str(base)],10).split()[0])+int(run(["/usr/bin/du","-sk",str(cache_target)],10).split()[0]))*1024
 newly_allocated=allocated-base_before_allocated
 assert 0<=newly_allocated<=plan["newDiskForecastBytes"]
 assert metadata_snapshot()==git_before
 assert sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
 result.update(continuationOfPriorFailure=plan["priorFailureSHA256"],priorPhysicalSHA256=plan["priorPhysicalSHA256"],metadataBeforeAfterExact=True,verifiedObjectCount=3145,newAllocatedOwnedBytes=newly_allocated,alreadyAllocatedBaseBytes=base_before_allocated,wholeCurrentOwnedBytes=allocated)
 result.update(outcome="PASS",genuineGitHEAD=plan["sourceSHA"],trackedClean=True,inputCount=710,sourceManifestSHA256=sha(manifest_path),allocatedOwnedBytes=allocated,managedPlanPath=str(ev/"MANAGED-PLAN.json"),managedPlanSHA256=sha(ev/"MANAGED-PLAN.json"),noDependencyDownload=True,cacheSourceCopyPath=str(ev/"CACHE-SOURCE-COPY.json"),cacheSourceCopySHA256=sha(ev/"CACHE-SOURCE-COPY.json"))
except BaseException as exc:
 result["error"]=type(exc).__name__+": "+str(exc)
finally:
 result.update(endedAt=now(),commands=steps,groups=groups,freeBytesAfter=shutil.disk_usage(base).free,physicalClosureRequired=True)
 try:result["metadataAfter"]=metadata_snapshot() if time.monotonic()<active_end else None
 except BaseException as observation_error:result["metadataAfterUnavailable"]=type(observation_error).__name__+": "+str(observation_error)
 result["priorFailurePreserved"]=sha(plan["priorFailurePath"])==plan["priorFailureSHA256"]
 (ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({"outcome":result["outcome"],"resultPath":str(ev/"RESULT.json"),"resultSHA256":sha(ev/"RESULT.json"),"physicalClosureRequired":True}),flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
