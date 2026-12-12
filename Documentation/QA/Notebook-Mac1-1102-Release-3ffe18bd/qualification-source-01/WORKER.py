from pathlib import Path
import os,sys,json,time,hashlib,subprocess,datetime,resource,re,stat,fcntl,signal
sys.dont_write_bytecode=True
cfg=json.loads(sys.argv[1]);ev=Path(sys.argv[2]);end=float(sys.argv[3]);groups=[];commands=[];locks=[]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def left(limit=3):
 r=end-time.time();assert r>0,"40-second active bound";return min(r,limit)
def save(name,obj):
 b=(json.dumps(obj,indent=2)+"\n").encode()
 with (ev/name).open("wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
def digest(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   left()
   b=f.read(1048576)
   if not b:break
   h.update(b)
 return h.hexdigest()
def run(argv,limit=3,allowed=(0,)):
 left();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_OPTIONAL_LOCKS":"0","GIT_TERMINAL_PROMPT":"0"})
 groups.append({"pid":p.pid,"pgid":p.pid,"argv":argv});save("CHILDREN.json",groups)
 try:a,b=p.communicate(timeout=left(limit))
 except BaseException:
  for sig in (signal.SIGTERM,signal.SIGKILL):
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=1)
   except subprocess.TimeoutExpired:pass
  raise
 assert len(a)+len(b)<1048576
 commands.append({"argv":argv,"pid":p.pid,"pgid":p.pid,"exit":p.returncode})
 assert p.returncode in allowed,(argv,p.returncode,b.decode(errors="replace")[-500:])
 return a.decode()
def lease_snapshot(path):
 left();p=Path(path);out={"path":str(p),"exists":os.path.lexists(p)}
 if not out["exists"]:return out
 for parent in p.parents:assert parent.is_dir() and not parent.is_symlink()
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode)
 assert (s.st_uid,s.st_gid,s.st_nlink)==(501,20,1) and s.st_size<131072
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);identity=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_uid,x.st_gid,x.st_nlink,x.st_size,x.st_mtime_ns)
  assert identity(a)==identity(s)
  with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read(131073)
  assert len(raw)==a.st_size and identity(os.fstat(fd))==identity(a) and identity(p.lstat())==identity(a)
 finally:os.close(fd)
 doc=json.loads(raw);assert isinstance(doc,dict)
 out.update(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),device=s.st_dev,inode=s.st_ino,mode=oct(stat.S_IMODE(s.st_mode)),uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink)
 out["fields"]={k:doc[k] for k in ("state","exit_code","workspace","sources","derived","packages","pid","child_pid","project","profile","job_key","workspace_lock_key","package_key") if k in doc}
 return out
def verify_source(top):
 src=Path(top["sourcePath"]);mp=src.parent/"inputs/SOURCE-57f8ff69.json"
 assert digest(mp)==top["sourceManifestSHA256"]
 manifest=json.loads(mp.read_bytes());assert manifest["sourceSHA"]==top["sourceSHA"] and len(manifest["files"])==710
 for item in manifest["files"]:
  left();p=src/item["path"];s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_size==item["bytes"]
  assert stat.S_IMODE(s.st_mode)==int(item["mode"][-3:],8) and digest(p)==item["sha256"]
 assert run(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]).strip()==top["sourceSHA"]
 assert not run(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"]).strip()
 return {"sourceSHA":top["sourceSHA"],"sourceManifestPath":str(mp),"manifestSHA256":top["sourceManifestSHA256"],"files":710,"trackedClean":True}
result={"outcome":"REFUSED","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"startedAt":now(),"sourceSHA":cfg["top"]["sourceSHA"],"readOnlyExceptOwnedEvidence":True,"buildCopySignUnlockCalls":0}
try:
 assert os.getuid()==501 and os.getgid()==20
 assert run(["/bin/launchctl","managername"]).strip()=="Aqua"
 mem=run(["/usr/bin/memory_pressure","-Q"])
 pressure=run(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level"])
 total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]).strip())
 percent=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",mem).group(1))
 level=int(pressure.strip().rsplit(":",1)[1]);free=os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize
 ad=cfg["admission"]
 assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync" and ad["rootAdmissionReference"] and ad["currentPeerEvidenceReference"]
 for key in ("operatingDiskMarginBytes","operatingRAMMarginBytes","peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=0
 assert ad["operatingDiskMarginBytes"]>=4294967296 and ad["operatingRAMMarginBytes"]>=2684354560
 assert ad["peerAdditionalBudgetBytes"]>=536870912 and ad["peerAdditionalRAMBytes"]>=536870912
 disk_need=ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]+16777216
 ram_need=ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]+268435456
 result["entryResources"]={"freeBytes":free,"diskNeedBytes":disk_need,"RAMCapacityBytes":total,"availableRAMRoundedPercent":percent,"RAMNeedBytes":ram_need,"pressure":level,"peerScope":ad["currentPeerEvidenceReference"]}
 assert level<4 and free>=disk_need and total*percent/100>=ram_need,result["entryResources"]
 live={}
 for name in ["xcodebuild","swift-frontend","clang","xctest"]:
  values=run(["/usr/bin/pgrep","-x",name],3,(0,1)).split()
  if values:live[name]=[int(x) for x in values]
 assert not live,("Unjoined producer",live)
 result["producerCensus"]=live
 lockp=Path(cfg["step"]["workspaceLockPath"])
 assert lockp.is_file() and not lockp.is_symlink() and lockp.stat().st_uid==501 and lockp.stat().st_gid==20
 f=lockp.open("rb");fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);locks.append(f);result["lockPaths"]=[str(lockp)]
 top=cfg["top"];src=Path(top["sourcePath"]);base=src.parent
 assert digest(top["sourceStageResultPath"])==top["sourceStageResultSHA256"]
 assert digest(Path(top["sourceStageResultPath"]).with_name("PHYSICAL-CLOSURE.json"))==top["sourceStageClosureSHA256"]
 sr=json.loads(Path(top["sourceStageResultPath"]).read_bytes())
 sf=json.loads(Path(top["sourceStageResultPath"]).with_name("PHYSICAL-CLOSURE.json").read_bytes())
 assert sr["outcome"]=="PASS" and sr["sourceSHA"]==top["sourceSHA"] and sf["outcome"]=="FULL_PHYSICAL_RETURN" and sf["resultSHA256"]==top["sourceStageResultSHA256"]
 source_before=verify_source(top);result["sourceBefore"]=source_before
 step=cfg["step"];tool=step["managedTool"]
 assert digest(tool["path"])==tool["sha256"] and digest(tool["implementation"])==tool["implementationSHA256"]
 donor_before=lease_snapshot(step["donorLeasePath"]);result["donorLeaseBefore"]=donor_before
 raw=run(step["command"],10);managed=json.loads(raw)
 assert set(managed)==set(step["expectedManagedKeys"])
 assert managed["workspace"]==str(src) and managed["profile"]==step["expectedProfile"] and managed["package_key"]==step["expectedPackageKey"] and managed["project"]=="Notebook"
 assert re.fullmatch("[0-9a-f]{24}",managed["job_key"])
 assert managed["sources"]=="/Users/m1/caches/managed/sources/"+managed["job_key"]
 assert managed["derived"]=="/Users/m1/caches/managed/derived/"+managed["job_key"]
 assert managed["workspace_lock_key"]==Path(step["workspaceLockPath"]).name
 assert managed["packages"]=="/Users/m1/caches/managed/packages/"+step["expectedPackageKey"]
 assert managed["job_key"]!="a91c58bffefd76a0164b27c3","Archive plan must not reuse MacQA donor key"
 save("MANAGED-PLAN.json",managed)
 result["managedPlanSHA256"]=digest(ev/"MANAGED-PLAN.json");result["managedPlanPath"]=str(ev/"MANAGED-PLAN.json");result["managedPlan"]=managed
 result["expectedLeasePath"]="/Users/m1/.local/state/mac-storage/leases/"+managed["job_key"]+".json"
 result["archiveLease"]=lease_snapshot(result["expectedLeasePath"])
 result["buildLeaseCreatedByThisPhase"]=False
 result["expectedEffectiveXcodeArgv"]=["/usr/bin/xcodebuild"]+step["archiveArgsAfterSeparator"]+["-derivedDataPath",managed["derived"],"-clonedSourcePackagesDirPath",managed["sources"],"-packageCachePath",managed["packages"]]
 result["effectiveArgvClassification"]="Derived from observed plan and hash-bound original run_build; no xcodebuild process was dispatched or observed"
 result["donorRepositoryNames"]=sorted(x.name for x in (Path(step["donorSourcePath"])/"repositories").iterdir())
 result["donorRepositoryNamesMatchHistoricalExpected"]=result["donorRepositoryNames"]==step["exactDonorRepositoryNames"]
 result["donorCheckoutNames"]=sorted(x.name for x in (Path(step["donorSourcePath"])/"checkouts").iterdir())
 result["sharedPackageRoot"]={"path":managed["packages"],"exists":os.path.lexists(managed["packages"]),"repositoriesExists":os.path.lexists(Path(managed["packages"])/"repositories"),"metadataOnlyNoByteCustodyClaim":True}
 result["newArchiveSourceCacheAbsent"]=not os.path.lexists(managed["sources"]);result["newArchiveDerivedAbsent"]=not os.path.lexists(managed["derived"])
 rows=[]
 for item in step["extraExactReadOnlyInputs"]:
  left();p=Path(item["source"]);row={"path":str(p),"destination":item["destination"],"exists":os.path.lexists(p)}
  if row["exists"]:
   s=p.lstat();row.update(regularFile=stat.S_ISREG(s.st_mode),symlink=stat.S_ISLNK(s.st_mode),uid=s.st_uid,gid=s.st_gid,mode=oct(stat.S_IMODE(s.st_mode)),bytes=s.st_size,device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink)
   if stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode):row["sha256"]=digest(p)
  rows.append(row)
 for row,item in zip(rows,step["extraExactReadOnlyInputs"]):
  expected=item["expectedMetadata"]
  assert all(row.get(k)==v for k,v in expected.items()),"Previously qualified signing input metadata changed: "+row["path"]
 result["signingInputMetadata"]=rows;result["existenceOnly"]=[{"path":x,"exists":os.path.lexists(x)} for x in step["additionalExistenceOnlyPaths"]]
 missing=[x["path"] for x in rows if not x["exists"] or not x.get("regularFile") or x.get("symlink")]
 result["missingOrUnusableExistingInputs"]=missing
 result["outcome"]="READ_ONLY_COMPLETE_WITH_MISSING_INPUTS" if missing else "READ_ONLY_METADATA_PASS"
 assert lease_snapshot(step["donorLeasePath"])==donor_before,"Donor lease changed during read"
 assert verify_source(top)==source_before,"Source changed during read"
 result["sourceUnchanged"]=True;result["donorLeaseUnchanged"]=True
 result["credentialsOrProfilePayloadPrinted"]=False
 result["ownPeakRSSBytes"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert result["ownPeakRSSBytes"]<=268435456
except BaseException as exc:result["error"]=type(exc).__name__+": "+str(exc)
finally:
 for f in locks:fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),groups=groups,commands=commands,physicalClosureRequired=True,resourceReturnRequiresExternalProof=True)
 save("RESULT.json",result)
 print(json.dumps({"resultSHA256":digest(ev/"RESULT.json"),"result":result}),flush=True)
sys.exit(0 if result["outcome"].startswith("READ_ONLY_") else 1)
