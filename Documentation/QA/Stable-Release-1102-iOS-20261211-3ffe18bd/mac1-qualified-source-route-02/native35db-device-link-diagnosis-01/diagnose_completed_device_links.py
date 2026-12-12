"""Bounded exact35DB metadata-only diagnosis; no symlink target contents or delete action."""
import os,sys,pathlib,json,subprocess,datetime,time,hashlib,fcntl,signal,re,stat,resource,collections
sys.dont_write_bytecode=True
IP,PP,AP=map(pathlib.Path,sys.argv[1:4])
P=json.loads(PP.read_bytes());A=json.loads(AP.read_bytes());I=json.loads(IP.read_bytes())
E=pathlib.Path(P["evidenceRoot"]);old=pathlib.Path(P["originalEvidence"]);UDID=P["udid"];cfg=P
SOURCE="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
whole=time.monotonic()+max(0,(datetime.datetime.fromisoformat(A["absoluteDeadlineUTC"])-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
deadline=whole-P["closureReserveSeconds"];started=time.monotonic();commands=[];locks=[]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()

def successful(label,argv,seconds=8):
 r=run(label,argv,seconds)
 if r["exitCode"]!=0:raise RuntimeError(label+" exited "+str(r["exitCode"]))
 return r["stdout"]

def inventory(label):
 d=json.loads(successful(label,["/usr/bin/xcrun","simctl","list","devices","--json"],12));found=[]
 for runtime,devices in d["devices"].items():
  for v in devices:
   if v["udid"]==UDID:found.append({**v,"runtime":runtime})
 return found

def resources(label):
 mem=successful(label+"-memory",["/usr/bin/memory_pressure","-Q"],5)
 sysc=successful(label+"-sysctl",["/usr/sbin/sysctl","-n","hw.memsize","kern.memorystatus_vm_pressure_level"],5).splitlines()
 pct=int(re.search(r"free percentage:\s*(\d+)%",mem).group(1));total=int(sysc[0]);pressure=int(sysc[1]);s=os.statvfs("/System/Volumes/Data")
 return {"at":now(),"availableDiskBytes":s.f_bavail*s.f_frsize,"memoryTotalBytes":total,"freePercent":pct,"estimatedAvailableRAMBytes":total*pct//100,"pressure":pressure,"RAMPercentageRounded":True}

def require_time(reserve=0):
 assert deadline-time.monotonic()>reserve,"Original active bound exhausted"
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=P["ownRAMForecastBytes"]
def storage(extra=0,terminal=False):
 total=0
 if E.exists():
  for root,dirs,files in os.walk(E,followlinks=False):
   for n in dirs+files:total+=os.lstat(pathlib.Path(root)/n).st_blocks*512
 assert total+((extra+4095)//4096)*4096<=P["newDiskForecastBytes"]-(0 if terminal else 1048576)
 return total
def write(name,d,terminal=False):
 b=(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode();storage(len(b),terminal)
 with (E/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def run(label,argv,seconds=8):
 remaining=deadline-time.monotonic()-15
 if remaining<=0:raise RuntimeError("No original operation time remains")
 storage(4*1024**2)
 remaining=deadline-time.monotonic()-15
 if remaining<=0:raise RuntimeError("No original operation time remains")
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 row={"label":label,"argv":argv,"pid":p.pid,"pgid":p.pid,"at":now()};commands.append(row)
 try:
  write(label+"-START.json",row)
  out,err=p.communicate(timeout=min(seconds,remaining));row.update(exitCode=p.returncode)
 except BaseException as exc:
  row["probeError"]=type(exc).__name__+": "+str(exc)
  for sig in (signal.SIGTERM,signal.SIGKILL):
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=min(2,max(.1,whole-time.monotonic())))
   except subprocess.TimeoutExpired:pass
  row.update(exitCode=p.poll(),endedAt=now())
  raise
 assert len(out)+len(err)<=4*1024**2
 row.update(endedAt=now(),stdout=out.decode(errors="replace"),stderr=err.decode(errors="replace"));write(label+"-RESULT.json",row)
 return row
def meta(p):
 s=os.lstat(p)
 return {"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":stat.S_IMODE(s.st_mode),"type":"directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "symlink" if stat.S_ISLNK(s.st_mode) else "special","bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":s.st_mtime_ns,"nlink":s.st_nlink}
def ordinary(p):
 p=pathlib.Path(p);assert p.is_absolute() and ".." not in p.parts
 for q in reversed((p,)+tuple(p.parents)):assert not stat.S_ISLNK(q.lstat().st_mode),str(q)
 m=meta(p);assert m["type"]=="directory" and (m["uid"],m["gid"])==(501,20),str(p)
 assert m["mode"]&0o022==0
 return m
def file(p):
 require_time();p=pathlib.Path(p);a=meta(p)
 assert a["type"]=="file" and (a["uid"],a["gid"])==(501,20),str(p)
 for q in p.parents:assert not q.is_symlink(),str(q)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256()
 try:
  s=os.fstat(fd)
  assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_size,s.st_mtime_ns,s.st_nlink)==tuple(a[k] for k in ("device","inode","uid","gid","mode","bytes","mtimeNS","nlink"))
  while True:
   require_time();b=os.read(fd,1024*1024)
   if not b:break
   h.update(b)
  z=os.fstat(fd);assert (z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_nlink)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)
 finally:os.close(fd)
 assert meta(p)==a,str(p)
 return dict(a,sha256=h.hexdigest())
def snapshot(root,hash_files=True,device=False):
 root=pathlib.Path(root);base=ordinary(root);rows=[];stack=[root];links=collections.Counter();unique={}
 while stack:
  require_time();p=stack.pop();m=meta(p);rel=str(p.relative_to(root))
  assert m["device"]==base["device"] and (m["uid"],m["gid"])==(501,20),str(p)
  if m["type"]=="directory":
   stack.extend(pathlib.Path(x.path) for x in sorted(os.scandir(p),key=lambda x:x.name,reverse=True))
  elif m["type"]=="file":
   links[(m["device"],m["inode"])]+=1;unique[(m["device"],m["inode"])]=m
   if hash_files:m=file(p)
  elif m["type"]=="symlink":
   target=os.readlink(p);resolved=pathlib.Path(os.path.normpath(str(p.parent/target)))
   assert not os.path.isabs(target) and resolved.is_relative_to(root),"External link/unknown alias"
   m=dict(m,target=target)
  else:raise RuntimeError("Special file: "+str(p))
  rows.append(dict(m,path=rel));assert len(rows)<=100000
 if device:assert all(links[k]==m["nlink"] for k,m in unique.items()),"External hardlink/unknown alias"
 assert meta(root)==base,"Root changed during snapshot"
 return rows
def semantic(rows):
 return [{k:v for k,v in r.items() if k not in ("device","inode","allocatedBytes","nlink")} for r in rows]
def pin_check():
 rows=[];base=pathlib.Path(P["currentPins"]["root"])
 for i,pin in enumerate(P["currentPins"]["pins"]):
  path=base/pin["path"];ordinary(path)
  label=str(len(commands))+"-"+str(i)
  head=successful("pin-head-"+label,["/usr/bin/git","-C",str(path),"rev-parse","HEAD"],3).strip()
  clean=successful("pin-clean-"+label,["/usr/bin/git","-C",str(path),"status","--porcelain","--untracked-files=all"],3)
  assert head==pin["HEAD"] and clean==""
  alt=path/".git/objects/info/alternates";a=file(alt)
  target=base/"repositories"/P["currentPins"]["alternateMap"][path.name]/"objects"
  assert alt.read_text()==str(target)+"\n" and not os.path.lexists(target/"info/alternates")
  rows.append({"path":str(path),"HEAD":head,"clean":True,"alternates":a})
 assert len(rows)==4
 return rows
def acquire_locks():
 for expected in P["locks"]:
  p=pathlib.Path(expected["path"]);m=meta(p)
  assert m["type"]=="file" and all(m[k]==expected[k] for k in ("device","inode","uid","gid","mode"))
  assert m["nlink"]==1 and not p.is_symlink()
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(fd)
  assert (s.st_dev,s.st_ino)==(m["device"],m["inode"])
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BaseException:os.close(fd);raise
  locks.append(fd)
def no_handles_path(path,label):
 r=run(label,["/usr/sbin/lsof","-n","-P","-F","pn","+D",str(path)],15)
 assert r["exitCode"]==1 and not r["stdout"].strip() and not r["stderr"].strip(),"Exact path handles or unavailable observation"
 return {"path":str(path),"exitCode":1,"noHolders":True}
def no_current_use(devicePath,label):
 text=successful(label+"-process-census",["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm=,args="],5)
 own={os.getpgrp(),I["entryOuterPGID"]};matches=[];heavy=[]
 for line in text.splitlines():
  v=line.strip().split(None,5)
  if len(v)!=6:continue
  pid,ppid,pgid,rss,comm,args=v
  if int(pid)==os.getpid() or int(pgid) in own:continue
  name=pathlib.Path(comm).name
  if UDID in args:matches.append({"pid":int(pid),"pgid":int(pgid),"name":name})
  if name in ("xcodebuild","xctest","swift-frontend","swift-build","swift-package","clang","clang++","ld","XCBBuildService","Simulator"):heavy.append({"pid":int(pid),"pgid":int(pgid),"name":name})
 assert not matches,"Exact device consumer is active"
 assert all(x["pid"] in A["joinedProducerPIDs"] for x in heavy),"Unjoined current producer"
 no_handles_path(devicePath,label+"-device-handles")
 return {"deviceConsumers":[],"exactDeviceHandles":[],"joinedProducers":heavy}
def identity(observed,physical):
 assert len(observed)==1
 d=observed[0]
 for k in ("udid","name","runtime","deviceTypeIdentifier","lastUsedAt"):assert d.get(k)==physical["ownedDevice"].get(k),"Device identity/usage changed: "+k
 assert d["state"]=="Shutdown" and d["isAvailable"] is True
 assert d["dataPath"]==P["devicePath"]+"/data" and d["logPath"]==P["deviceLogPath"]
 return d

def retained():
 for b in P["nativeReceipts"]:
  r=file(old/b["name"]);assert r["sha256"]==b["sha256"] and r["bytes"]==b["bytes"],b["name"]
 assert file(pathlib.Path(P["finishedLease"]["path"]))["sha256"]==P["finishedLease"]["sha256"]
 lease=json.loads(pathlib.Path(P["finishedLease"]["path"]).read_bytes());assert lease["state"]=="finished" and lease["exit_code"]==0
 src=pathlib.Path(P["sourcePath"]);manifest_path=pathlib.Path(P["sourceManifestPath"])
 assert file(manifest_path)["sha256"]==P["sourceManifestSHA256"]
 manifest=json.loads(manifest_path.read_bytes());assert manifest["sourceSHA"]==SOURCE and len(manifest["files"])==710
 source=[]
 for e in manifest["files"]:
  p=src/e["path"];assert p.is_relative_to(src);a=file(p)
  assert a["bytes"]==e["bytes"] and a["sha256"]==e["sha256"] and a["mode"]==(int(e["mode"],8)&0o7777),str(p)
  source.append(dict(a,path=e["path"]))
 assert successful("source-head-"+str(len(commands)),["/usr/bin/git","-C",str(src),"rev-parse","HEAD"],3).strip()==SOURCE
 assert successful("source-clean-"+str(len(commands)),["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"],3)==""
 mp=pathlib.Path(P["productManifest"]["path"]);assert file(mp)["sha256"]==P["productManifest"]["sha256"]
 pm=json.loads(mp.read_bytes());assert len(pm["entries"])==260
 products=[]
 for base in P["productRoots"]:
  current=snapshot(pathlib.Path(base));by={x["path"]:x for x in current}
  assert set(by)=={x["path"] for x in pm["entries"]}
  for e in pm["entries"]:
   a=by[e["path"]];assert a["type"]==e["type"] and a["mode"]==e["mode"]
   if e["type"]=="file":assert a["bytes"]==e["bytes"] and a["sha256"]==e["sha256"]
   else:assert e["type"]=="directory"
  products.append({"root":base,"entries":current})
 exact=[]
 for b in P["protectedExactFiles"]+[P["descriptor"],P["toolSource"]]:
  a=file(pathlib.Path(b["path"]));assert a["sha256"]==b["sha256"];exact.append(dict(a,path=b["path"]))
 roots=[]
 for b in P["protectedTopRoots"]:
  q=pathlib.Path(b);roots.append({"path":b,"entries":snapshot(q) if os.path.lexists(q) else None})
 assert (old/"result.xcresult").is_dir() and not (old/"result.xcresult").is_symlink()
 return {"source":source,"products":products,"nativeEvidence":snapshot(old),"pins":pin_check(),"exact":exact,"topRoots":roots,"leaseSHA256":P["finishedLease"]["sha256"]}
def diagnose_device_links(root):
 root=pathlib.Path(root);base=ordinary(root)
 diagnostic={"schema":"NotebookExactDeviceLinkMetadata.v1","udid":UDID,"root":str(root),"rootBefore":base,
  "completeTraversal":False,"targetContentsRead":False,"symlinkTargetsFollowed":False,
  "eligibilityClaimed":False,"retirementAuthorized":False,"symlinks":[],"hardlinkAmbiguities":[],
  "counts":{"entries":0,"directories":0,"regularFiles":0,"symlinks":0,"specialFiles":0},
  "entryLimit":P["diagnosisLimits"]["entries"],"recordLimit":P["diagnosisLimits"]["linkRecords"]}
 inodes={};regular={};counts=diagnostic["counts"]
 def fields(s,rel):
  return {"path":str(root/rel),"relativePath":str(rel),"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,
   "mode":stat.S_IMODE(s.st_mode),"type":"directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "symlink" if stat.S_ISLNK(s.st_mode) else "special",
   "bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":s.st_mtime_ns,"nlink":s.st_nlink}
 def stable(a,b):
  return (a.st_dev,a.st_ino,a.st_mode,a.st_uid,a.st_gid,a.st_size,a.st_mtime_ns,a.st_nlink)==(b.st_dev,b.st_ino,b.st_mode,b.st_uid,b.st_gid,b.st_size,b.st_mtime_ns,b.st_nlink)
 def visit(fd,rel,depth):
  require_time();assert depth<=64,"Bounded directory depth: "+str(rel)
  before=os.fstat(fd)
  assert stat.S_ISDIR(before.st_mode) and before.st_dev==base["device"] and (before.st_uid,before.st_gid)==(501,20),str(rel)
  names=sorted(x.name for x in os.scandir(fd));assert len(names)<=P["diagnosisLimits"]["entries"],"Bounded directory members"
  for name in names:
   require_time();sub=rel/name
   counts["entries"]+=1;assert counts["entries"]<=P["diagnosisLimits"]["entries"],"Bounded complete device metadata"
   s=os.stat(name,dir_fd=fd,follow_symlinks=False);row=fields(s,sub);key=(s.st_dev,s.st_ino)
   assert s.st_dev==base["device"] and (s.st_uid,s.st_gid)==(501,20),"Unexpected no-follow child owner/device: "+str(sub)
   inodes[key]=row["allocatedBytes"]
   if stat.S_ISDIR(s.st_mode):
    counts["directories"]+=1
    child=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
    try:
     assert stable(s,os.fstat(child)),"Directory identity changed: "+str(sub)
     visit(child,sub,depth+1)
    finally:os.close(child)
   elif stat.S_ISLNK(s.st_mode):
    counts["symlinks"]+=1;assert len(diagnostic["symlinks"])<P["diagnosisLimits"]["linkRecords"],"Bounded symlink records"
    target=os.readlink(name,dir_fd=fd);assert len(os.fsencode(target))<=4096,"Bounded readlink target"
    lexical=pathlib.Path(os.path.normpath(str((root/sub).parent/target)))
    absolute=os.path.isabs(target);inside=lexical.is_relative_to(root)
    diagnostic["symlinks"].append(dict(row,rawReadlinkTarget=target,lexicalResolvedTarget=str(lexical),
      targetIsAbsolute=absolute,lexicalTargetInsideDevice=inside,rejectedByRetirementPredicate=absolute or not inside,
      targetFollowed=False,targetContentsRead=False))
   elif stat.S_ISREG(s.st_mode):
    counts["regularFiles"]+=1
    item=regular.setdefault(key,{"device":s.st_dev,"inode":s.st_ino,"observedCount":0,"reportedNlink":s.st_nlink,"metadata":row,"representativePaths":[]})
    assert item["reportedNlink"]==s.st_nlink,"Hardlink metadata changed: "+str(sub)
    item["observedCount"]+=1
    if len(item["representativePaths"])<4:item["representativePaths"].append(str(sub))
   else:
    counts["specialFiles"]+=1
    raise RuntimeError("Unsupported no-follow special metadata at "+str(sub)+" mode="+oct(s.st_mode))
   assert stable(s,os.stat(name,dir_fd=fd,follow_symlinks=False)),"No-follow metadata changed: "+str(sub)
  assert stable(before,os.fstat(fd)),"Directory changed during metadata traversal: "+str(rel)
 fd=None
 try:
  fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  rs=os.fstat(fd);assert (rs.st_dev,rs.st_ino)==(base["device"],base["inode"])
  counts["entries"]=1;counts["directories"]=1;inodes[(rs.st_dev,rs.st_ino)]=rs.st_blocks*512
  visit(fd,pathlib.Path("."),0)
  for item in regular.values():
   if item["observedCount"]!=item["reportedNlink"]:
    assert len(diagnostic["hardlinkAmbiguities"])<P["diagnosisLimits"]["linkRecords"],"Bounded hardlink ambiguity records"
    diagnostic["hardlinkAmbiguities"].append(item)
  after=ordinary(root);assert after==base,"Device root metadata changed"
  diagnostic.update(completeTraversal=True,rootAfter=after,hardlinkAccountingComplete=True,
    allocatedUniqueInodeBytes=sum(inodes.values()),notExclusiveReclaimPrediction=True)
 except BaseException as exc:
  diagnostic.update(diagnosticError=type(exc).__name__+": "+str(exc),hardlinkAccountingComplete=False)
 finally:
  if fd is not None:os.close(fd)
 diagnostic["rejectedSymlinkCount"]=sum(x["rejectedByRetirementPredicate"] for x in diagnostic["symlinks"])
 assert len((json.dumps(diagnostic,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode())<=P["diagnosisLimits"]["outputBytes"],"Bounded diagnostic metadata output"
 return diagnostic
result={"schema":"NotebookCompletedDeviceLinkDiagnosis.v1","outcome":"REFUSED","diagnosisCompleted":False,"retirementCompleted":False,
 "deleteDispatched":False,"deletedDeviceCount":0,"otherDeviceWrites":0,"protectedWrites":0,"futureOperationFitClaimed":False,
 "owner":"/root/asana_quality_storage","udid":UDID,"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),
 "nativeResultSHA256":P["passSHA256"],"nativePhysicalSHA256":P["closureSHA256"],"protectedRetentionVerified":False}
devicePath=pathlib.Path(P["devicePath"])
try:
 assert os.geteuid()==501 and os.getegid()==20 and UDID=="35DB48BE-186C-4889-A87E-44A3B8519E8B"
 assert hashlib.sha256(AP.read_bytes()).hexdigest()==sys.argv[4]
 assert hashlib.sha256(PP.read_bytes()).hexdigest()==A["planSHA256"]
 assert A["authorizedByRoot"] is True and A["authorizeRetirement"] is False and A["authorizeExactCompletedDeviceDiagnosis"] is True
 assert A["rootConfirmsNoCurrent0721Writer"] is True and A["currentPeerEvidence"]
 assert str(devicePath)=="/Users/m1/Library/Developer/CoreSimulator/Devices/"+UDID
 assert not os.path.lexists(E);ordinary(E.parent);E.mkdir(mode=0o700)
 write("WORKER-ENTRY.json",{"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"udid":UDID,"noCommandsDispatchedYet":True,"readOnly":True})
 assert successful("bootstrap",["/bin/launchctl","managername"],5).strip()=="Aqua"
 acquire_locks()
 prior=P["priorRetirement"]
 assert file(pathlib.Path(prior["resultPath"]))["sha256"]==prior["resultSHA256"]
 previous=json.loads(pathlib.Path(prior["resultPath"]).read_bytes())
 assert previous["outcome"]=="REFUSED" and previous["deleteDispatched"] is False and previous["deletedDeviceCount"]==0
 assert previous["error"]=="AssertionError: External link/unknown alias"
 assert file(pathlib.Path(prior["physicalPath"]))["sha256"]==prior["physicalSHA256"]
 priorfull=json.loads(pathlib.Path(prior["physicalPath"]).read_bytes())
 assert priorfull["physicalClosureConfirmed"] is True and priorfull["unknownWorkerCommandInventory"] is False
 assert priorfull["finishedLeaseSHA256"]==P["finishedLease"]["sha256"]
 physical=json.loads((old/"PHYSICAL-CLOSURE.json").read_bytes())
 assert file(old/"RESULT.json")["sha256"]==P["passSHA256"] and json.loads((old/"RESULT.json").read_bytes())["outcome"]=="PASS"
 assert file(old/"PHYSICAL-CLOSURE.json")["sha256"]==P["closureSHA256"] and physical["physicalClosureConfirmed"] is True
 owner=json.loads((old/"DEVICE-OWNERSHIP.json").read_bytes());assert owner["owner"]==P["owner"] and owner["udid"]==UDID
 assert file(pathlib.Path(P["finishedLease"]["path"]))["sha256"]==P["finishedLease"]["sha256"]
 lease=json.loads(pathlib.Path(P["finishedLease"]["path"]).read_bytes());assert lease["state"]=="finished" and lease["exit_code"]==0
 I=dict(I,entryOuterPGID=json.loads((PP.parent/"ENTRY.json").read_bytes())["outerPGID"])
 before=resources("entry")
 needDisk=P["newDiskForecastBytes"]+A["peerAdditionalBudgetBytes"]+P["operatingMarginBytes"]
 needRAM=P["ownRAMForecastBytes"]+A["peerAdditionalRAMBytes"]+P["operatingRAMBytes"]
 assert before["pressure"] in (1,2) and before["availableDiskBytes"]>=needDisk and before["estimatedAvailableRAMBytes"]>=needRAM
 first=identity(inventory("before-devices"),physical);ordinary(devicePath);use=no_current_use(devicePath,"before")
 metadata=diagnose_device_links(devicePath);metadata_sha=write("DEVICE-LINK-METADATA.json",metadata)
 result.update(metadataSHA256=metadata_sha,metadataPath=str(E/"DEVICE-LINK-METADATA.json"),metadataRecorded=True,
   completeTraversal=metadata["completeTraversal"],rejectedSymlinkCount=metadata["rejectedSymlinkCount"],
   hardlinkAmbiguityCount=len(metadata["hardlinkAmbiguities"]))
 assert metadata["completeTraversal"] is True,"Metadata walk incomplete; exact bounded diagnostic retained"
 last=identity(inventory("after-devices"),physical);no_current_use(devicePath,"after")
 assert first==last,"Exact device metadata changed during read"
 for label,item in P["immutableReceipts"].items():assert file(pathlib.Path(item["path"]))["sha256"]==item["sha256"],label
 after=resources("after")
 result.update(outcome="DIAGNOSED",diagnosisCompleted=True,before=before,after=after,deviceUnchanged=True,
  targetContentsRead=False,symlinkTargetsFollowed=False,eligibilityClaimed=False,priorRefusalPreserved=True,
  originalNativeReceiptHashesPreserved=True,finishedLeaseSHA256=P["finishedLease"]["sha256"],fullSourceProductsRehashClaimed=False)
except BaseException as exc:
 result.update(outcome="REFUSED",error=type(exc).__name__+": "+str(exc))
finally:
 for fd in locks:
  try:fcntl.flock(fd,fcntl.LOCK_UN)
  finally:os.close(fd)
 result.update(at=now(),elapsedSeconds=time.monotonic()-started,children=[{k:v for k,v in x.items() if k not in ("stdout","stderr")} for x in commands],wholeDeadlineUTC=A["absoluteDeadlineUTC"],requiresExternalPhysicalClosure=True)
 if E.is_dir():write("RESULT.json",result,terminal=True)
 print(json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if result["diagnosisCompleted"] else 1)
