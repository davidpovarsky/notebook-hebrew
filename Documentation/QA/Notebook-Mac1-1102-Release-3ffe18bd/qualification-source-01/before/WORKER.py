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
result={"outcome":"REFUSED","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"startedAt":now(),"sourceSHA":cfg["top"]["sourceSHA"],"readOnlyExceptOwnedEvidence":True,"buildCopySignUnlockCalls":0}
try:
 assert os.getuid()==501 and os.getgid()==20
 assert run(["/bin/launchctl","managername"]).strip()=="Aqua"
 mem=run(["/usr/bin/memory_pressure","-Q"])
 pressure=run(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level"])
 total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]).strip())
 percent=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",mem).group(1))
 level=int(pressure.strip().rsplit(":",1)[1]);free=os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize
 disk_need=6442450944+536870912+16777216+16777216
 ram_need=2684354560+536870912+268435456+268435456
 result["entryResources"]={"freeBytes":free,"diskNeedBytes":disk_need,"RAMCapacityBytes":total,"availableRAMRoundedPercent":percent,"RAMNeedBytes":ram_need,"pressure":level,"peerScope":"Root grant: ordinary.5GiB/.5GiB plus conservatively retained Hanlin typedhelperC .25GiB RAM/16MiB NEW; no heavy release entry known"}
 assert level<4 and free>=disk_need and total*percent/100>=ram_need,result["entryResources"]
 live={}
 for name in ["xcodebuild","swift-frontend","clang","xctest"]:
  values=run(["/usr/bin/pgrep","-x",name],3,(0,1)).split()
  if values:live[name]=[int(x) for x in values]
 assert not live,("Unjoined producer",live)
 result["producerCensus"]=live
 lockp=Path("/Users/m1/.local/state/mac-storage/locks/89cc359ad5c3bda068dc0182.workspace.lock")
 assert lockp.is_file() and not lockp.is_symlink() and lockp.stat().st_uid==501 and lockp.stat().st_gid==20
 f=lockp.open("rb");fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);locks.append(f);result["lockPaths"]=[str(lockp)]
 top=cfg["top"];src=Path(top["sourcePath"]);base=src.parent
 assert digest(base/"inputs/SOURCE-57f8ff69.json")==top["sourceManifestSHA256"]
 assert digest(top["sourceStageResultPath"])==top["sourceStageResultSHA256"]
 assert digest(Path(top["sourceStageResultPath"]).with_name("PHYSICAL-CLOSURE.json"))==top["sourceStageClosureSHA256"]
 assert run(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]).strip()==top["sourceSHA"]
 assert not run(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"]).strip()
 step=cfg["step"];tool=step["managedTool"]
 assert digest(tool["path"])==tool["sha256"] and digest(tool["implementation"])==tool["implementationSHA256"]
 raw=run(step["command"],10);managed=json.loads(raw)
 assert set(managed)==set(step["expectedManagedKeys"])
 assert managed["workspace"]==str(src) and managed["profile"]==step["expectedProfile"] and managed["package_key"]==step["expectedPackageKey"] and managed["project"]=="Notebook"
 assert re.fullmatch("[0-9a-f]{24}",managed["job_key"])
 assert managed["sources"]=="/Users/m1/caches/managed/sources/"+managed["job_key"]
 assert managed["derived"]=="/Users/m1/caches/managed/derived/"+managed["job_key"]
 save("MANAGED-PLAN.json",managed)
 result["managedPlanSHA256"]=digest(ev/"MANAGED-PLAN.json");result["managedPlanPath"]=str(ev/"MANAGED-PLAN.json");result["managedPlan"]=managed
 result["expectedLeasePath"]="/Users/m1/.local/state/mac-storage/leases/"+managed["job_key"]+".json"
 result["buildLeaseCreatedByThisPhase"]=False
 result["newArchiveSourceCacheAbsent"]=not os.path.lexists(managed["sources"]);result["newArchiveDerivedAbsent"]=not os.path.lexists(managed["derived"])
 rows=[]
 for item in step["extraExactReadOnlyInputs"]:
  left();p=Path(item["source"]);row={"path":str(p),"destination":item["destination"],"exists":os.path.lexists(p)}
  if row["exists"]:
   s=p.lstat();row.update(regularFile=stat.S_ISREG(s.st_mode),symlink=stat.S_ISLNK(s.st_mode),uid=s.st_uid,gid=s.st_gid,mode=oct(stat.S_IMODE(s.st_mode)),bytes=s.st_size,device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink)
   if stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode):row["sha256"]=digest(p)
  rows.append(row)
 result["signingInputMetadata"]=rows;result["existenceOnly"]=[{"path":x,"exists":os.path.lexists(x)} for x in step["additionalExistenceOnlyPaths"]]
 missing=[x["path"] for x in rows if not x["exists"] or not x.get("regularFile") or x.get("symlink")]
 result["missingOrUnusableExistingInputs"]=missing
 result["outcome"]="READ_ONLY_COMPLETE_WITH_MISSING_INPUTS" if missing else "READ_ONLY_METADATA_PASS"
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
