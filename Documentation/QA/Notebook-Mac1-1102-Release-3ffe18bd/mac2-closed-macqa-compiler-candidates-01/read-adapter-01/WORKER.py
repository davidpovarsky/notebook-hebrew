from pathlib import Path
import os,sys,time,json,hashlib,subprocess,datetime,stat,fcntl,resource,re,signal
sys.dont_write_bytecode=True
ev=Path(sys.argv[1]);end=float(sys.argv[2]);groups=[];locks=[];rows=[]
plan=json.loads((ev/"PLAN.prepared.json").read_bytes());ad=json.loads((ev/"ADMISSION.json").read_bytes())
derived=Path("/Users/m1/caches/managed/derived/1c27976098a9f84a2c9d9f4a")
names=("SDKExplicitPrecompiledModules","ModuleCache.noindex","CompilationCache.noindex","SDKStatCaches.noindex","Index.noindex")
targets=[derived/n for n in names]
assert plan["literalTargets"]==[str(p) for p in targets] and plan["derived"]==str(derived)
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03")
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def left(n=3):
 r=end-time.time();assert r>0,"Original40s active bound";return min(r,n)
def put(n,j):
 b=(json.dumps(j,indent=2)+"\n").encode();assert len(b)<14*1024**2
 p=ev/n;old=p.stat().st_size if p.exists() else 0
 used=sum(x.stat().st_size for x in ev.iterdir() if x.is_file())
 terminal=n=="RESULT.json"
 if terminal:assert len(b)<64*1024,"Bounded worker terminal"
 limit=14*1024**2 if terminal else 14*1024**2-64*1024
 assert used-old+len(b)<limit,"Aggregate worker evidence bound with terminal reserve across all five roots"
 with p.open("wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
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
result={"outcome":"REFUSED","startedAt":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"targets":[str(p) for p in targets],"readOnlyExceptNewOwnedEvidence":True,"deletionCalls":0,"sourceProductsLogsPinsUnmodified":True}
try:
 assert os.getuid()==501 and os.getgid()==20 and run(["/bin/launchctl","managername"]).strip()=="Aqua"
 mem=run(["/usr/bin/memory_pressure","-Q"]);pres=run(["/usr/sbin/sysctl","kern.memorystatus_vm_pressure_level"])
 pct=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",mem).group(1))
 total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]).strip());level=int(pres.strip().rsplit(":",1)[1])
 free=os.statvfs(ev).f_bavail*os.statvfs(ev).f_frsize
 assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync" and ad["rootAdmissionReference"] and ad["peerJoinReference"]
 for key in ("operatingDiskMarginBytes","operatingRAMMarginBytes","peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=0
 assert ad["operatingDiskMarginBytes"]>=6*1024**3 and ad["operatingRAMMarginBytes"]>=int(2.5*1024**3)
 assert ad["peerAdditionalBudgetBytes"]>=512*1024**2 and ad["peerAdditionalRAMBytes"]>=512*1024**2
 diskneed=ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]+16*1024**2
 ramneed=ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]+256*1024**2
 result["entryResources"]={"freeBytes":free,"diskNeedBytes":diskneed,"RAMCapacityBytes":total,"availableRAMPercent":pct,"RAMNeedBytes":ramneed,"pressure":level,"peer":ad["peerJoinReference"],"peerScopes":ad["peerScopes"]}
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
 assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["derived"]==str(derived)
 result["finishedLease"]={"path":str(lp),"sha256":"0a8d89c8462fe4ca847c3204d9c484046f18b6c352f29d2fe44afed69152485d","value":lease}
 # These protected manifests are custody inputs only; existing app/source bytes are not rewritten or newly requalified.
 read_receipt(e/"APP-FILES.json","1d1809624ce272482a2cdd21ee5a03627e17382fcd258a42d9a6efe9b512ab82")
 sm=read_receipt(base/"inputs/SOURCE-57f8ff69.json","731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007")
 assert sm["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91" and len(sm["files"])==710
 result["protectedManifestCustody"]={"originalAppMembers":134,"appManifestSHA256":"1d1809624ce272482a2cdd21ee5a03627e17382fcd258a42d9a6efe9b512ab82","sourceFiles":710,"sourceManifestSHA256":"731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007","currentAppOrSourceBytesRehashed":False}
 roots=[];seen={};aliases=[];links=[];hard=[];special=[];foreign=[];crossdev=[];allocated=0;logical=0;rootallocated=0
 counts={"directory":0,"file":0,"symlink":0,"special":0}
 for target in targets:
  left();assert target.parent==derived
  for p in target.parents:assert p.is_dir() and not p.is_symlink()
  if not os.path.lexists(target):
   roots.append({"path":str(target),"exists":False,"classification":"ABSENT_AT_READ","currentAllocatedBytes":None})
   assert not os.path.lexists(target)
   continue
  rootst=target.lstat();assert stat.S_ISDIR(rootst.st_mode) and rootst.st_uid==501 and rootst.st_gid==20
  assert not target.is_symlink() and target.resolve()==target
  identity={"device":rootst.st_dev,"inode":rootst.st_ino,"uid":rootst.st_uid,"gid":rootst.st_gid,"mode":oct(stat.S_IMODE(rootst.st_mode))}
  roots.append({"path":str(target),"exists":True,"rootIdentity":identity,"rootAllocatedBytes":rootst.st_blocks*512})
  rootallocated+=rootst.st_blocks*512
  stack=[target]
  while stack:
   left();directory=stack.pop();entries=[]
   with os.scandir(directory) as it:
    for ent in it:
     left();assert len(rows)+len(entries)<50000,"Aggregate inventory row bound"
     entries.append(ent)
   for ent in sorted(entries,key=lambda x:x.name):
    left();p=Path(ent.path);s=ent.stat(follow_symlinks=False);rel=str(p.relative_to(derived))
    k="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "symlink" if stat.S_ISLNK(s.st_mode) else "special"
    row={"path":rel,"root":target.name,"kind":k,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512}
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
    assert len(rows)<50000,"Aggregate inventory bound; no partial eligibility inferred"
  after=target.lstat();assert (rootst.st_dev,rootst.st_ino,rootst.st_mode,rootst.st_uid,rootst.st_gid)==(after.st_dev,after.st_ino,after.st_mode,after.st_uid,after.st_gid)
 inv={"derived":str(derived),"roots":roots,"entries":sorted(rows,key=lambda x:x["path"]),"regularLogicalBytes":logical,"uniqueAllocatedBytesIncludingChildrenMetadata":allocated,"rootAllocatedBytes":rootallocated,"counts":counts,"symlinkPaths":links,"regularNlinkNotOne":hard,"sameInodeAliases":aliases,"specialFiles":special,"foreignOwners":foreign,"crossDevicePaths":crossdev,"noFollowTraversal":True,"aggregateFiveRootLimits":True}
 result["inventorySHA256"]=put("INVENTORY.json",inv)
 result["roots"]=roots
 result["summary"]={k:inv[k] for k in ["regularLogicalBytes","uniqueAllocatedBytesIncludingChildrenMetadata","rootAllocatedBytes","counts"]}
 result["aliasAndTypeCounts"]={"symlinks":len(links),"regularNlinkNotOne":len(hard),"sameInodeAliases":len(aliases),"specialFiles":len(special),"foreignOwners":len(foreign),"crossDevicePaths":len(crossdev)}
 read_receipt(lp,"0a8d89c8462fe4ca847c3204d9c484046f18b6c352f29d2fe44afed69152485d")
 result["currentProductsBytesRehashed"]=False
 result["protectedPaths"]=[str(derived/"Build/Products"),str(derived/"Logs"),str(base/"source"),lease["sources"],lease["packages"],str(base/"evidence"),str(base/"ios-cache-source-stage-02"),"/Users/m1/caches/managed/sources/b6d05440205f2e8c330f237e","/Users/m1/caches/managed/derived/b6d05440205f2e8c330f237e"]
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=256*1024**2,"Original own RAM bound"
 result["outcome"]="READ_ONLY_INVENTORY_COMPLETE"
except BaseException as exc:result["error"]=type(exc).__name__+": "+str(exc)
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),groups=groups,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,physicalClosureRequired=True,rootHandleObservationStillRequired=True,noDeletionEligibilityClaim=True)
 digest=put("RESULT.json",result)
 print(json.dumps({"resultSHA256":digest,"result":result}),flush=True)
sys.exit(0 if result["outcome"]=="READ_ONLY_INVENTORY_COMPLETE" else 1)
