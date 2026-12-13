from pathlib import Path
import os,sys,time,json,hashlib,subprocess,datetime,stat,fcntl,resource,re,signal
sys.dont_write_bytecode=True
ev=Path(sys.argv[1]);end=float(sys.argv[2]);groups=[];locks=[];rows=[]
target=Path("/Users/m1/caches/managed/derived/1c27976098a9f84a2c9d9f4a/Build/Intermediates.noindex")
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03")
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def left(n=3):
 r=end-time.time();assert r>0,"Original40s active bound";return min(r,n)
def put(n,j):
 b=(json.dumps(j,indent=2)+"\n").encode();assert len(b)<14*1024**2
 with (ev/n).open("wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def run(argv,timeout=3,allowed=(0,)):
 left();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 groups.append({"pid":p.pid,"pgid":p.pid,"argv":argv});put("CHILDREN.json",groups)
 try:a,b=p.communicate(timeout=left(timeout))
 except BaseException:
  for sig in [signal.SIGTERM,signal.SIGKILL]:
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=1)
   except subprocess.TimeoutExpired:pass
  raise
 assert len(a)+len(b)<1048576 and p.returncode in allowed,(argv,p.returncode,b[-300:])
 return a.decode()
def read_receipt(path,expected):
 left();p=Path(path);assert p.is_file() and not p.is_symlink()
 b=p.read_bytes();assert len(b)<1000000 and hashlib.sha256(b).hexdigest()==expected
 return json.loads(b)
result={"outcome":"REFUSED","startedAt":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"target":str(target),"readOnlyExceptNewOwnedEvidence":True,"deletionCalls":0,"sourceProductsLogsPinsUnmodified":True}
try:
 assert os.getuid()==501 and os.getgid()==20 and run(["/bin/launchctl","managername"]).strip()=="Aqua"
 mem=run(["/usr/bin/memory_pressure","-Q"]);pres=run(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level"])
 pct=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",mem).group(1))
 total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]).strip());level=int(pres.strip().rsplit(":",1)[1])
 free=os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize
 diskneed=6*1024**3+512*1024**2+16*1024**2
 ramneed=int(2.5*1024**3)+512*1024**2+256*1024**2
 result["entryResources"]={"freeBytes":free,"diskNeedBytes":diskneed,"RAMCapacityBytes":total,"availableRAMPercent":pct,"RAMNeedBytes":ramneed,"pressure":level,"peer":"Root reports prior Hanlin/typed/API scopes FULL; ordinary0.5GiB NEW/RAM retained. Fresh unjoined-producer veto."}
 assert level<4 and free>=diskneed and total*pct/100>=ramneed,result["entryResources"]
 live={}
 for name in ["xcodebuild","swift-frontend","clang","xctest"]:
  pids=run(["/usr/bin/pgrep","-x",name],3,(0,1)).split()
  if pids:live[name]=pids
 result["producerCensus"]=live;assert not live,("Unjoined producer",live)
 lockpaths=[base/"notebookkit.operation.lock",Path("/Users/m1/.local/state/mac-storage/locks/7395facf8adaf75d2e6598e8.package.lock"),Path("/Users/m1/.local/state/mac-storage/locks/89cc359ad5c3bda068dc0182.workspace.lock")]
 for p in lockpaths:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20
  f=p.open("rb");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 result["lockPaths"]=[str(p) for p in lockpaths]
 e=base/"evidence/app-macos-qa-build-01"
 r=read_receipt(e/"RESULT.json","c142a38ef4f3ce672a7da28336cea956cdd58d4ad8d47508ce0320e19ca5324e")
 full=read_receipt(e/"PHYSICAL-CLOSURE.json","cd33a7e09cda056fcb02419a3ab355f1745d2dec09c8b036eaa41b719169d7cd")
 assert r["outcome"]=="PASS" and full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]=="c142a38ef4f3ce672a7da28336cea956cdd58d4ad8d47508ce0320e19ca5324e"
 lp=Path("/Users/m1/.local/state/mac-storage/leases/1c27976098a9f84a2c9d9f4a.json")
 lease=read_receipt(lp,"0a8d89c8462fe4ca847c3204d9c484046f18b6c352f29d2fe44afed69152485d")
 assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["derived"]==str(target.parent.parent)
 result["finishedLease"]={"path":str(lp),"sha256":"0a8d89c8462fe4ca847c3204d9c484046f18b6c352f29d2fe44afed69152485d","value":lease}
 rootst=target.lstat();assert stat.S_ISDIR(rootst.st_mode) and rootst.st_uid==501 and rootst.st_gid==20
 for p in [target,*target.parents]:assert p.is_dir() and not p.is_symlink()
 assert target.resolve()==target
 result["targetIdentity"]={"device":rootst.st_dev,"inode":rootst.st_ino,"uid":rootst.st_uid,"gid":rootst.st_gid,"mode":oct(stat.S_IMODE(rootst.st_mode))}
 stack=[target];seen={};aliases=[];links=[];hard=[];special=[];foreign=[];crossdev=[];allocated=0;logical=0;counts={"directory":0,"file":0,"symlink":0,"special":0}
 while stack:
  left();directory=stack.pop()
  with os.scandir(directory) as it:entries=sorted(list(it),key=lambda x:x.name)
  for ent in entries:
   left();p=Path(ent.path);s=ent.stat(follow_symlinks=False);rel=str(p.relative_to(target))
   k="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "symlink" if stat.S_ISLNK(s.st_mode) else "special"
   row={"path":rel,"kind":k,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512}
   counts[k]+=1
   if k=="directory":stack.append(p)
   elif k=="symlink":row["target"]=os.readlink(p);links.append(rel)
   elif k=="file":
    logical+=s.st_size
    if s.st_nlink!=1:hard.append(rel)
    if (s.st_dev,s.st_ino) in seen:aliases.append({"path":rel,"sameInodeAs":seen[(s.st_dev,s.st_ino)]})
    else:seen[(s.st_dev,s.st_ino)]=rel;allocated+=s.st_blocks*512
   else:special.append(rel)
   if k!="file":allocated+=s.st_blocks*512
   if s.st_uid!=501 or s.st_gid!=20:foreign.append(rel)
   if s.st_dev!=rootst.st_dev:crossdev.append(rel)
   rows.append(row)
   assert len(rows)<50000,"Inventory bound; no partial eligibility inferred"
 inv={"target":str(target),"rootIdentity":result["targetIdentity"],"entries":sorted(rows,key=lambda x:x["path"]),"regularLogicalBytes":logical,"uniqueAllocatedBytesIncludingChildrenMetadata":allocated,"rootAllocatedBytes":rootst.st_blocks*512,"counts":counts,"symlinkPaths":links,"regularNlinkNotOne":hard,"sameInodeAliases":aliases,"specialFiles":special,"foreignOwners":foreign,"crossDevicePaths":crossdev,"noFollowTraversal":True}
 result["inventorySHA256"]=put("INVENTORY.json",inv)
 result["summary"]={k:inv[k] for k in ["regularLogicalBytes","uniqueAllocatedBytesIncludingChildrenMetadata","rootAllocatedBytes","counts"]}
 result["aliasAndTypeCounts"]={"symlinks":len(links),"regularNlinkNotOne":len(hard),"sameInodeAliases":len(aliases),"specialFiles":len(special),"foreignOwners":len(foreign),"crossDevicePaths":len(crossdev)}
 after=target.lstat();assert (rootst.st_dev,rootst.st_ino,rootst.st_mode,rootst.st_uid,rootst.st_gid)==(after.st_dev,after.st_ino,after.st_mode,after.st_uid,after.st_gid)
 read_receipt(lp,"0a8d89c8462fe4ca847c3204d9c484046f18b6c352f29d2fe44afed69152485d")
 result["currentProductsBytesRehashed"]=False
 result["protectedPaths"]=[str(target.parent/"Products"),str(target.parent.parent/"Logs"),str(base/"source"),lease["sources"],lease["packages"],str(e)]
 result["outcome"]="READ_ONLY_INVENTORY_COMPLETE"
except BaseException as exc:result["error"]=type(exc).__name__+": "+str(exc)
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),groups=groups,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,physicalClosureRequired=True,rootHandleObservationStillRequired=True,noDeletionEligibilityClaim=True)
 digest=put("RESULT.json",result)
 print(json.dumps({"resultSHA256":digest,"result":result}),flush=True)
sys.exit(0 if result["outcome"]=="READ_ONLY_INVENTORY_COMPLETE" else 1)
