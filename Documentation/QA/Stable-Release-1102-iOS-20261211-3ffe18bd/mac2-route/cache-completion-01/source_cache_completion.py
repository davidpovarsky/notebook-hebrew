"""One source-only Mac1->Mac2 transit; derived from original verified stage and e076 importer."""
from pathlib import Path, PurePosixPath
import os,sys,json,hashlib,stat,socket,subprocess,time,datetime,shutil,fcntl,tarfile,select,io,resource
from finite_observer import bounded_timeout, terminate_owned, memory_observation
P,A=map(Path,sys.argv[1:3]);plan=json.loads(P.read_bytes());ad=json.loads(A.read_bytes())
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
role=ad["role"];cfg=plan["hosts"][role]
start=time.monotonic()
remaining=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()-time.time()
assert 20<remaining<=120
hard_end=start+remaining;active_end=hard_end-20
base=Path(cfg["root"]);ev=base/"evidence/cache-completion-01"
groups=[];commands=[];held=[];child=None;result=None;cache_end=None
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",GIT_NO_LAZY_FETCH="1")
def left(cap=5):
 end=min(active_end,cache_end) if cache_end else active_end
 return bounded_timeout(end,cap)
def digest(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   left();b=f.read(1048576)
   if not b:break
   h.update(b)
 return h.hexdigest()
def put(n,j):
 b=(json.dumps(j,indent=2,ensure_ascii=False)+"\n").encode()
 p=ev/n
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def command(argv,cap=5,allowed=(0,)):
 global child
 allowance=left(cap)
 child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
 groups.append({"pid":child.pid,"pgid":child.pid,"argv":argv})
 if ev.exists():
  with (ev/"COMMAND-IDENTITIES.jsonl").open("a") as log:log.write(json.dumps(groups[-1])+"\n");log.flush();os.fsync(log.fileno())
 try:a,b=child.communicate(timeout=left(allowance))
 except BaseException:
  terminate_owned(child,child.pid,hard_end);raise
 row={"argv":argv,"pid":child.pid,"pgid":child.pid,"exit":child.returncode,"stdout":a.decode(errors="replace")[-2000:],"stderr":b.decode(errors="replace")[-1000:]}
 commands.append(row)
 assert child.returncode in allowed,row
 return a
def ancestors(p):
 p=Path(p)
 for q in [p,*p.parents]:
  if os.path.lexists(q):assert not q.is_symlink(),("Symlink ancestor",str(q))
def owned(p,kind=None):
 ancestors(p);s=Path(p).lstat()
 assert s.st_uid==501 and s.st_gid==20,(str(p),s.st_uid,s.st_gid)
 if kind=="file":assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 if kind=="directory":assert stat.S_ISDIR(s.st_mode),str(p)
 return s
def lock(p,shared=False,create=False):
 ancestors(p)
 if create and not os.path.lexists(p):
  f=Path(p).open("xb");f.close()
 historical=role=="export" and str(p)=="/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/transport-private-cache-completion-01/operation.lock"
 if historical:
  s=Path(p).lstat()
  assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_dev,s.st_ino,s.st_size)==(0,20,0o644,1,16777232,149466680,0),"Historical transport lock identity changed"
 else:owned(p,"file")
 f=Path(p).open("rb")
 if historical:
  s=os.fstat(f.fileno())
  assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_dev,s.st_ino,s.st_size)==(0,20,0o644,1,16777232,149466680,0),"Opened historical transport lock identity changed"
 fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB if shared else fcntl.LOCK_EX|fcntl.LOCK_NB)
 held.append((str(p),f));return f
def current_fit():
 mem=memory_observation(min(active_end,time.monotonic()+6))
 total=int(command(["/usr/sbin/sysctl","-n","hw.memsize"],3))
 free=shutil.disk_usage(base).free
 needdisk=cfg["newDiskForecastBytes"]+plan["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]
 needram=cfg["RAMForecastBytes"]+plan["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]
 assert mem["available"] and mem["pressure"]<4,mem
 assert free>=needdisk and total*mem["freePercent"]/100>=needram,(free,needdisk,mem,needram)
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=cfg["RAMForecastBytes"]
 live={}
 for name in ["xcodebuild","swift-frontend","clang","xctest"]:
  raw=command(["/usr/bin/pgrep","-x",name],3,(0,1)).decode().split()
  if raw:live[name]=[int(x) for x in raw]
 assert all(pid in ad["joinedProducerPIDs"] for ids in live.values() for pid in ids),("Unjoined producer",live)
 return {"at":now(),"freeDiskBytes":free,"memory":mem,"physicalRAMBytes":total,"requiredDiskBytes":needdisk,"requiredRAMBytes":needram,"joinedProducerCensus":live}
def lease_paths(value):
 if value is None:return []
 if isinstance(value,str):return [value]
 assert isinstance(value,list) and all(isinstance(item,str) for item in value),"Unsupported lease path field schema"
 return value
def validate_leases(paths):
 wanted=set(map(str,paths));out=[]
 for p in Path("/Users/m1/.local/state/mac-storage/leases").glob("*.json"):
  left();assert p.stat().st_size<1048576
  j=json.loads(p.read_bytes())
  recorded=[item for k in ["workspace","sources","derived","packages"] for item in lease_paths(j.get(k))]
  if wanted.intersection(recorded):
   out.append({"path":str(p),"state":j.get("state"),"finished":j.get("finished"),"pid":j.get("pid")})
   assert j.get("state")=="finished" and j.get("finished"),("Current cache writer",out[-1])
 return out
def verify_source(src,manifest):
 assert manifest["sourceSHA"]==plan["sourceSHA"] and len(manifest["files"])==710
 for f in manifest["files"]:
  left();p=src/f["path"];s=owned(p,"file")
  assert s.st_size==f["bytes"] and stat.S_IMODE(s.st_mode)==(int(f["mode"],8)&0o777) and digest(p)==f["sha256"],f["path"]
 assert command(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]).decode().strip()==plan["sourceSHA"]
 assert not command(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"]).strip()
 for n in ["objects/info/alternates","index.lock","config.lock","packed-refs.lock","shallow.lock"]:
  assert not os.path.lexists(src/".git"/n),n
 assert digest(src/"Config/Shared.xcconfig")==plan["sharedConfigSHA256"]
 assert digest(src/plan["dependencyLockRelativePath"])==plan["dependencyLockSHA256"]
def row_for(p,rel):
 s=owned(p,"directory" if Path(p).is_dir() else "file")
 row={"path":rel,"kind":"directory" if stat.S_ISDIR(s.st_mode) else "file","mode":stat.S_IMODE(s.st_mode)}
 if row["kind"]=="file":row.update(bytes=s.st_size,sha256=digest(p))
 return row
def file_signature(p):
 s=Path(p).lstat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode))
class Wire:
 def __init__(self,fd,writing=False):
  self.fd=fd;self.writing=writing;self.total=0;self.h=hashlib.sha256();os.set_blocking(fd,False)
 def write(self,b):
  view=memoryview(b);n=0
  while n<len(view):
   remain=left(1);_,w,_=select.select([],[self.fd],[],remain)
   if not w:continue
   try:k=os.write(self.fd,view[n:n+1048576])
   except BlockingIOError:continue
   assert k>0;n+=k;self.total+=k;self.h.update(view[n-k:n])
   assert self.total<=plan["wireCapBytes"]
  return n
 def read(self,n=-1):
  if n<0:n=65536
  while True:
   remain=left(1);r,_,_=select.select([self.fd],[],[],remain)
   if not r:continue
   try:b=os.read(self.fd,min(n,1048576))
   except BlockingIOError:continue
   self.total+=len(b);self.h.update(b);assert self.total<=plan["wireCapBytes"]
   return b
 def flush(self):pass
class CheckedFile:
 def __init__(self,p,row):self.p=p;self.row=row;self.f=p.open("rb");self.h=hashlib.sha256();self.n=0;self.before=file_signature(p)
 def read(self,n=-1):
  left();b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
 def close(self):
  self.f.close()
  assert self.n==self.row["bytes"] and self.h.hexdigest()==self.row["sha256"] and file_signature(self.p)==self.before,self.row["path"]
def export():
 donor=Path(plan["donorSource"]);donorbase=donor.parent
 owned(donor,"directory");owned(donor/".git","directory")
 lock(Path(plan["donorWorkspaceLock"]),shared=True)
 result["leases"]=validate_leases([donor,Path(plan["donorCachePath"])])
 for p in [donorbase/"evidence/private-cache-completion-01/operation.lock",donorbase/"transport-private-cache-completion-01/operation.lock"]:
  lock(p,shared=True)
 proofs=plan["proofs"]
 for row in proofs:
  assert digest(Path(row["sourcePath"]))==row["sha256"],row["path"]
 accepted=json.loads(Path(proofs[1]["sourcePath"]).read_bytes())
 full=json.loads(Path(proofs[2]["sourcePath"]).read_bytes())
 assert accepted["outcome"]=="PASS" and accepted["sourceSHA"]==plan["sourceSHA"] and accepted["genuineGitHEAD"]==plan["sourceSHA"]
 assert full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]==proofs[1]["sha256"]
 manifest=json.loads(Path(proofs[0]["sourcePath"]).read_bytes());verify_source(donor,manifest)
 packet=Path(plan["packetSourcePath"]);owned(packet,"file")
 assert packet.stat().st_size==plan["packetBytes"] and digest(packet)==plan["packetSHA256"]
 entries=[];sources={}
 def add(p,rel):
  assert rel not in sources
  sources[rel]=p;entries.append(row_for(p,rel))
 add(donor/".git","source/.git")
 for p in sorted((donor/".git").rglob("*")):add(p,"source/.git/"+str(p.relative_to(donor/".git")))
 assert sum(x["kind"]=="file" for x in entries)==59 and sum(x["kind"]=="directory" for x in entries)==20
 parents={str(Path(f["path"]).parent) for f in manifest["files"]}
 parents={str(p) for f in manifest["files"] for p in Path(f["path"]).parents if str(p)!="."}
 assert len(parents)==116
 for rel in sorted(parents,key=lambda x:(len(Path(x).parts),x)):
  add(donor/rel,"source/"+rel)
 for f in manifest["files"]:add(donor/f["path"],"source/"+f["path"])
 for row in proofs:add(Path(row["sourcePath"]),row["path"])
 add(packet,"inputs/five-pins15.tar.gz")
 entries.sort(key=lambda x:(x["kind"]!="directory",len(PurePosixPath(x["path"]).parts),x["path"]))
 index={"schema":"NotebookExactSourceTransit.v1","sourceSHA":plan["sourceSHA"],"sourceManifestSHA256":plan["sourceManifestSHA256"],"entries":entries,"packetSHA256":plan["packetSHA256"],"noCredentialsRequested":True}
 raw=(json.dumps(index,sort_keys=True,separators=(",",":"))+"\n").encode()
 assert len(raw)<1048576
 put("TRANSIT-MANIFEST.json",index)
 wire=Wire(1,True)
 with tarfile.open(fileobj=wire,mode="w|",format=tarfile.PAX_FORMAT) as tar:
  info=tarfile.TarInfo("TRANSIT-MANIFEST.json");info.size=len(raw);info.mode=0o644
  tar.addfile(info,io.BytesIO(raw))
  for row in entries:
   left();info=tarfile.TarInfo(row["path"]);info.mode=row["mode"];info.uid=501;info.gid=20
   if row["kind"]=="directory":info.type=tarfile.DIRTYPE;tar.addfile(info)
   else:
    info.size=row["bytes"];reader=CheckedFile(sources[row["path"]],row)
    try:tar.addfile(info,reader)
    finally:reader.close()
 verify_source(donor,manifest)
 for row in entries:
  p=sources[row["path"]]
  assert row_for(p,row["path"])==row,"Donor changed during transfer"
 result.update(outcome="PASS",sourceManifestSHA256=plan["sourceManifestSHA256"],genuineGitHEAD=plan["sourceSHA"],inputCount=710,wireBytes=wire.total,wireSHA256=wire.h.hexdigest(),donorBytesAndModesUnchanged=True,noResidentSourceArchive=True)
def cache_restore(packet,managed):
 global cache_end
 assert active_end-time.monotonic()>0,"No active budget remains for the original cache operation"
 cache_end=min(active_end,time.monotonic()+54)
 B=Path("/Users/m1/caches/managed");S=Path(managed["sources"]);PK=Path(managed["packages"])
 assert S.parent==B/"sources" and S.name==managed["job_key"] and PK==B/"packages/7395facf8adaf75d2e6598e8"
 assert S.is_dir() and PK.is_dir() and not os.path.lexists(managed["derived"])
 ancestors(S);ancestors(PK)
 result["cacheLeases"]=validate_leases([S,PK,Path(managed["derived"]),Path(managed["workspace"])])
 oldsource="sources/8e53126f8ff60a0ba4da64cf"
 def target(name):
  if name.startswith(oldsource+"/"):p=S/name[len(oldsource)+1:]
  elif name.startswith("packages/7395facf8adaf75d2e6598e8/"):p=B/name
  else:raise AssertionError(name)
  ancestors(p);return p
 assert digest(packet)==plan["packetSHA256"] and packet.stat().st_size==plan["packetBytes"]
 restored=[];alternates=[]
 with tarfile.open(packet,"r:gz") as tar:
  members=tar.getmembers();by_name={m.name:m for m in members};assert len(by_name)==len(members)
  info=tar.extractfile(by_name["CACHE-TRANSFER-MANIFEST.json"]).read()
  assert hashlib.sha256(info).hexdigest()==plan["cacheManifestSHA256"]
  manifest=json.loads(info);expected={x["path"]:x for x in manifest["entries"]}
  assert len(expected)==1743 and len(manifest["selectedDirectories"])==15 and len(manifest["pins"])==5
  assert set(by_name)==set(expected)|{"CACHE-TRANSFER-MANIFEST.json"}
  for name,item in expected.items():
   pure=PurePosixPath(name);member=by_name[name]
   assert not pure.is_absolute() and ".." not in pure.parts and item["kind"] in ("directory","file")
   assert member.mode==int(item["mode"],8) and (member.isdir() if item["kind"]=="directory" else member.isfile())
   if item["kind"]=="file":assert member.size==item["bytes"]
   target(name)
  retained_ids=verify_partial_cache(expected,target,S,PK)
  put("CACHE-TRANSFER-MANIFEST.json",manifest)
  for name,item in expected.items():
   left();p=target(name)
   if os.path.lexists(p):continue
   if item["kind"]=="directory":p.mkdir(parents=True,exist_ok=True)
   else:
    p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();count=0
    with tar.extractfile(by_name[name]) as incoming,p.open("xb") as out:
     while True:
      left();b=incoming.read(1048576)
      if not b:break
      out.write(b);h.update(b);count+=len(b)
     out.flush();os.fsync(out.fileno())
    assert count==item["bytes"] and h.hexdigest()==item["sha256"],name
    p.chmod(int(item["mode"],8))
   restored.append({"originalPath":name,"path":str(p),"kind":item["kind"]})
  for name in plan["modeFinalizationPaths"]:
   left();p=target(name);item=expected[name];s=owned(p,item["kind"])
   assert (s.st_dev,s.st_ino)==retained_ids[name]
   p.chmod(int(item["mode"],8))
  for name,item in sorted(expected.items(),key=lambda x:len(x[0]),reverse=True):
   if item["kind"]=="directory" and stat.S_IMODE(target(name).stat().st_mode)!=int(item["mode"],8):target(name).chmod(int(item["mode"],8))
 # Preserve every imported byte first; only the five owned absolute alternate paths change.
 for pin in manifest["pins"]:
  p=S/"checkouts"/pin["checkout"]/".git/objects/info/alternates";s=owned(p,"file")
  old=p.read_bytes();want=(str(S/"repositories"/pin["repository"]/"objects")+"\n").encode()
  assert old==(pin["alternate"]+"\n").encode() and stat.S_IMODE(s.st_mode)==0o444
  p.chmod(0o644)
  try:
   with p.open("r+b") as f:f.write(want);f.truncate();f.flush();os.fsync(f.fileno())
  finally:p.chmod(0o444)
  assert p.read_bytes()==want and p.lstat().st_ino==s.st_ino
  alternates.append({"path":str(p),"originalSHA256":hashlib.sha256(old).hexdigest(),"sha256":digest(p),"mode":0o444})
 altered={x["path"]:x for x in alternates};inodes=set()
 for name,item in expected.items():
  left();p=target(name);s=owned(p,item["kind"])
  if name in retained_ids:assert (s.st_dev,s.st_ino)==retained_ids[name],"Retained inode changed"
  assert stat.S_IMODE(s.st_mode)==int(item["mode"],8),name
  if item["kind"]=="file":
   assert (s.st_dev,s.st_ino) not in inodes;inodes.add((s.st_dev,s.st_ino))
   assert digest(p)==(altered[str(p)]["sha256"] if str(p) in altered else item["sha256"]),name
 for pin in manifest["pins"]:
  checkout=S/"checkouts"/pin["checkout"]
  assert command(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).decode().strip()==pin["revision"]
  assert not command(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=all"]).strip()
  for root in [S,PK]:
   bare=root/"repositories"/pin["repository"]
   assert not os.path.lexists(bare/"objects/info/alternates")
   command(["/usr/bin/git","--git-dir",str(bare),"cat-file","-e",pin["revision"]+"^{commit}"])
   command(["/usr/bin/git","--git-dir",str(bare),"fsck","--no-reflogs","--connectivity-only"])
 assert sorted((p["checkout"],p["revision"]) for p in manifest["pins"])==sorted((p["directory"],p["revision"]) for p in plan["pins"])
 assert not os.path.lexists(S/"workspace-state.json")
 allocated=sum(target(n).lstat().st_blocks*512 for n in expected)
 assert allocated+packet.stat().st_size+8388608<134217728
 cache_end=None
 copy={"outcome":"PASS","sourcePacketSHA256":plan["packetSHA256"],"manifestSHA256":plan["cacheManifestSHA256"],"target":str(S),"packages":str(PK),"restoredEntryCount":1743,"selectedDirectoryCount":15,"internalAlternatesOnly":alternates,"pins":plan["pins"],"independentInodes":len(inodes),"allocatedCacheBytes":allocated,"compiledProductsCopied":False,"workspaceStateCopied":False,"noPeerObjectDependency":True,"allOtherBytesAndModesExact":True}
 copy.update(newlyRestoredEntryCount=len(restored),retainedEntryCount=len(retained_ids),priorPartialFingerprint=plan["partialFingerprintSHA256"],retainedContentAndInodesPreservedExceptOriginalFiveAlternates=True)
 result["cacheSourceCopySHA256"]=put("CACHE-SOURCE-COPY.json",copy);result["cacheSourceCopyPath"]=str(ev/"CACHE-SOURCE-COPY.json")
 return S,PK
def receive():
 root=base;src=root/"source";assert not os.path.lexists(src)
 package=Path("/Users/m1/caches/managed/packages/7395facf8adaf75d2e6598e8")
 lock(Path(plan["packageWriterLock"]),create=True)
 assert not os.path.lexists(package),"Package key is already present; no destructive overwrite or unqualified merge"
 result["cacheLeases"]=validate_leases([package])
 print(json.dumps({"phase":"FRESH_FIT_READY_FOR_SOURCE_STREAM","at":now(),"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"wireCapBytes":plan["wireCapBytes"]}),flush=True)
 wire=Wire(0);seen=set();filepaths=[];directory_modes={}
 with tarfile.open(fileobj=wire,mode="r|") as tar:
  members=iter(tar);first=next(members)
  assert first.name=="TRANSIT-MANIFEST.json" and first.isfile() and first.size<1048576
  raw=tar.extractfile(first).read();index=json.loads(raw)
  assert index["schema"]=="NotebookExactSourceTransit.v1" and index["sourceSHA"]==plan["sourceSHA"] and index["sourceManifestSHA256"]==plan["sourceManifestSHA256"]
  entries=index["entries"];expected={x["path"]:x for x in entries};assert len(expected)==len(entries) and len(entries)<1024
  special={r["path"]:r for r in plan["proofs"]}|{"inputs/five-pins15.tar.gz":{"sha256":plan["packetSHA256"],"bytes":plan["packetBytes"]}}
  for name,row in expected.items():
   pure=PurePosixPath(name)
   assert str(pure)==name and not pure.is_absolute() and ".." not in pure.parts and row["kind"] in ("file","directory")
   assert name.startswith("source/") or name in special
   assert row["mode"]&~0o777==0 and not(row["mode"]&0o022),"Unexpected group/world-writable source"
   if name in special:assert row["kind"]=="file" and row["sha256"]==special[name]["sha256"]
  assert sum(x["kind"]=="file" and x["path"].startswith("source/.git/") for x in entries)==59
  assert sum(x["kind"]=="file" and x["path"].startswith("source/") and not x["path"].startswith("source/.git/") for x in entries)==710
  roundbytes=sum(((x["bytes"]+4095)//4096)*4096 for x in entries if x["kind"]=="file")
  directory_allowance=(sum(x["kind"]=="directory" for x in entries)+320+21)*4096
  assert roundbytes+67784704+directory_allowance+16777216<=cfg["newDiskForecastBytes"]
  put("TRANSIT-MANIFEST.json",index)
  for member in members:
   left();name=member.name;assert name in expected and name not in seen;seen.add(name);row=expected[name]
   assert member.mode==row["mode"] and not member.issym() and not member.islnk()
   p=root/name;ancestors(p);assert not os.path.lexists(p),("No overwrite",name)
   if row["kind"]=="directory":
    assert member.isdir();p.mkdir(parents=True);directory_modes[p]=row["mode"]
   else:
    assert member.isfile() and member.size==row["bytes"]
    p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();count=0
    with tar.extractfile(member) as incoming,p.open("xb") as out:
     while True:
      left();b=incoming.read(1048576)
      if not b:break
      out.write(b);h.update(b);count+=len(b)
     out.flush();os.fsync(out.fileno())
    assert count==row["bytes"] and h.hexdigest()==row["sha256"],name
    p.chmod(row["mode"]);filepaths.append(p);owned(p,"file")
  assert seen==set(expected)
 while wire.read(65536):pass
 for p,mode in sorted(directory_modes.items(),key=lambda x:len(str(x[0])),reverse=True):p.chmod(mode)
 ids=[(p.stat().st_dev,p.stat().st_ino) for p in filepaths];assert len(set(ids))==len(ids)
 manifest_path=root/"inputs/SOURCE-57f8ff69.json"
 assert digest(manifest_path)==plan["sourceManifestSHA256"];manifest=json.loads(manifest_path.read_bytes())
 wanted={"source/"+r["path"] for r in manifest["files"]}
 assert {x["path"] for x in entries if x["kind"]=="file" and x["path"].startswith("source/") and not x["path"].startswith("source/.git/")}==wanted
 donor=json.loads((root/"inputs/DONOR-PASS.json").read_bytes());closure=json.loads((root/"inputs/DONOR-FULL.json").read_bytes())
 assert donor["outcome"]=="PASS" and donor["sourceSHA"]==plan["sourceSHA"]
 assert closure["outcome"]=="FULL_PHYSICAL_RETURN" and closure["resultSHA256"]==plan["donorResultSHA256"]
 verify_source(src,manifest)
 command(["/usr/bin/git","-C",str(src),"fsck","--connectivity-only","--no-reflogs"],20)
 assert digest(Path(plan["managedToolPath"]))==plan["managedToolSHA256"] and digest(Path(plan["managedToolImplementation"]))==plan["managedToolImplementationSHA256"]
 managed=json.loads(command([plan["managedToolPath"],"plan","--workspace",str(src),"--project","Notebook","--profile",plan["profile"],"--dependency-file",str(src/plan["dependencyLockRelativePath"])],10))
 assert managed["workspace"]==str(src) and managed["project"]=="Notebook" and managed["profile"]==plan["profile"] and managed["package_key"]=="7395facf8adaf75d2e6598e8"
 lock(Path("/Users/m1/.local/state/mac-storage/locks")/managed["workspace_lock_key"],create=True)
 result["managedPlanSHA256"]=put("MANAGED-PLAN.json",managed);result["managedPlanPath"]=str(ev/"MANAGED-PLAN.json")
 S,PK=cache_restore(root/"inputs/five-pins15.tar.gz",managed)
 verify_source(src,manifest)
 for row in entries:
  p=root/row["path"]
  assert row_for(p,row["path"])==row,("Transported byte/mode custody changed",row["path"])
 total=0
 for p in [root,*root.rglob("*"),S,*S.rglob("*"),PK,*PK.rglob("*")]:
  left();assert not p.is_symlink();total+=p.lstat().st_blocks*512
 assert total<=cfg["newDiskForecastBytes"],total
 result.update(outcome="PASS",genuineGitHEAD=plan["sourceSHA"],trackedClean=True,inputCount=710,sourceManifestSHA256=plan["sourceManifestSHA256"],wireBytes=wire.total,wireSHA256=wire.h.hexdigest(),allocatedOwnedBytes=total,noResidentSourceArchive=True,noDependencyDownload=True,originalConnectivityFsckPassed=True)
def verify_partial_cache(expected,target,S,PK):
 rows=[];retained={};present_paths=set();missing=[];mode_differences=[]
 for name,item in expected.items():
  left();p=target(name);present=os.path.lexists(p)
  row={"originalPath":name,"present":present,"expectedKind":item["kind"]}
  if present:
   s=owned(p,item["kind"]);retained[name]=(s.st_dev,s.st_ino);present_paths.add(p)
   row.update(uid=s.st_uid,gid=s.st_gid,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink)
   if item["kind"]=="file":
    row["sha256"]=digest(p)
    assert s.st_size==item["bytes"] and row["sha256"]==item["sha256"],"Existing cache bytes differ"
   if row["mode"]!=int(item["mode"],8):mode_differences.append(name)
  else:missing.append(name)
  rows.append(row)
 assert hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()==plan["partialFingerprintSHA256"],"Partial cache identity changed"
 assert missing==plan["missingCacheEntries"] and mode_differences==plan["modeFinalizationPaths"]
 allowed=set(present_paths)
 for p in list(present_paths):
  for q in p.parents:
   if q==S or q==PK:allowed.add(q);break
   allowed.add(q)
 actual=set()
 for root in [S,PK]:
  for p in [root,*root.rglob("*")]:
   left();assert not p.is_symlink();actual.add(p)
 assert actual==allowed,"Unexpected cache path; preserve and stop"
 put("BEFORE-CACHE-COMPLETION.json",{"partialFingerprintSHA256":plan["partialFingerprintSHA256"],"retainedEntries":len(retained),"missingEntries":missing,"modeFinalizationPaths":mode_differences,"allPresentFileBytesExact":True})
 return retained

def complete_received_source():
 assert role=="import"
 root=base;prior=root/"evidence/source-stage-01"
 old_result=prior/"RESULT.json";old_full=prior/"PHYSICAL-CLOSURE.json"
 assert digest(old_result)==plan["priorImportResultSHA256"] and digest(old_full)==plan["priorImportPhysicalSHA256"]
 old=json.loads(old_result.read_bytes());full=json.loads(old_full.read_bytes())
 assert old["outcome"]=="FAILED" and old["sourceSHA"]==plan["sourceSHA"] and old["error"]=="TimeoutError: No positive remaining operation budget"
 assert full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]==plan["priorImportResultSHA256"]
 src=root/"source";owned(src,"directory")
 mpath=prior/"MANAGED-PLAN.json";assert digest(mpath)==plan["retainedManagedPlanSHA256"]
 managed=json.loads(mpath.read_bytes())
 assert managed["workspace"]==str(src) and managed["job_key"]=="1c27976098a9f84a2c9d9f4a" and managed["package_key"]=="7395facf8adaf75d2e6598e8"
 lock(Path("/Users/m1/.local/state/mac-storage/locks")/managed["workspace_lock_key"])
 lock(Path(plan["packageWriterLock"]))
 result["cacheLeases"]=validate_leases([src,Path(managed["sources"]),Path(managed["packages"]),Path(managed["derived"])])
 tp=prior/"TRANSIT-MANIFEST.json";assert digest(tp)==plan["retainedTransitManifestSHA256"]
 index=json.loads(tp.read_bytes());assert index["sourceSHA"]==plan["sourceSHA"] and index["sourceManifestSHA256"]==plan["sourceManifestSHA256"]
 entries=index["entries"];assert len({r["path"] for r in entries})==len(entries)
 manifest_path=root/"inputs/SOURCE-57f8ff69.json";assert digest(manifest_path)==plan["sourceManifestSHA256"]
 manifest=json.loads(manifest_path.read_bytes());verify_source(src,manifest)
 for row in entries:
  left();assert row_for(root/row["path"],row["path"])==row,"Retained source/packet byte or mode changed"
 fsck=["/usr/bin/git","-C",str(src),"fsck","--connectivity-only","--no-reflogs"]
 assert any(c["argv"]==fsck and c["exit"]==0 for c in old["commands"]),"Original actual connectivity qualification missing"
 assert digest(Path(plan["managedToolPath"]))==plan["managedToolSHA256"] and digest(Path(plan["managedToolImplementation"]))==plan["managedToolImplementationSHA256"]
 observed=json.loads(command([plan["managedToolPath"],"plan","--workspace",str(src),"--project","Notebook","--profile",plan["profile"],"--dependency-file",str(src/plan["dependencyLockRelativePath"])],10))
 assert observed==managed,"Managed identity changed"
 result["managedPlanSHA256"]=plan["retainedManagedPlanSHA256"];result["managedPlanPath"]=str(mpath)
 print(json.dumps({"phase":"FRESH_FIT_READY_FOR_CACHE_COMPLETION","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"sourcePayloadBytes":0}),flush=True)
 S,PK=cache_restore(root/"inputs/five-pins15.tar.gz",managed)
 verify_source(src,manifest)
 for row in entries:
  left();assert row_for(root/row["path"],row["path"])==row,"Retained byte/mode custody changed"
 assert digest(old_result)==plan["priorImportResultSHA256"] and digest(old_full)==plan["priorImportPhysicalSHA256"]
 total=0
 for p in [root,*root.rglob("*"),S,*S.rglob("*"),PK,*PK.rglob("*")]:
  left();assert not p.is_symlink();total+=p.lstat().st_blocks*512
 assert total<=plan["retainedAllocationCapBytes"]
 result.update(outcome="PASS",genuineGitHEAD=plan["sourceSHA"],trackedClean=True,inputCount=710,sourceManifestSHA256=plan["sourceManifestSHA256"],wireBytes=0,wireSHA256=None,priorWireBytes=447201280,priorWireSHA256="c3348abbd6290e92e80292acfacadc0edd8252656f6833870c8cfeb744ab7a00",allocatedOwnedBytes=total,noResidentSourceArchive=True,noDependencyDownload=True,originalConnectivityFsckPassed=True,originalConnectivityQualificationReusedWithCurrentByteIdentity=True,priorFailedResultPreserved=plan["priorImportResultSHA256"])

try:
 assert role=="import" and os.getuid()==501 and os.getgid()==20 and socket.gethostname()==cfg["hostname"]
 assert ad["rootAllocationConfirmed"] is True and ad["sourceSHA"]==plan["sourceSHA"] and ad["owner"]=="/root/asana_quality_storage"
 assert digest(P)==ad["planSHA256"] and digest(Path(__file__))==plan["controllerSHA256"]
 assert digest(P.parent/"finite_observer.py")==plan["observerSHA256"]
 assert ad["rootAdmissionReference"] and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
 owned(base,"directory");assert not os.path.lexists(ev);ev.mkdir(parents=True)
 result={"outcome":"FAILED","role":role,"sourceSHA":plan["sourceSHA"],"startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"groups":groups,"commands":commands,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"noBuildOrAppOrResolve":True,"automaticRetry":False,"physicalClosureRequired":True,"budgetsReleased":False}
 lock(ev/"operation.lock",create=True)
 assert command(["/bin/launchctl","managername"]).decode().strip()=="Aqua"
 assert digest(Path("/Applications/Xcode.app/Contents/version.plist"))==plan["exactToolchainVersionPlistSHA256"]
 result["entryResources"]=current_fit();put("ENTRY.json",result)
 complete_received_source()
except BaseException as exc:
 if result is None:result={"outcome":"FAILED","role":role,"sourceSHA":plan["sourceSHA"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"physicalClosureRequired":True,"budgetsReleased":False}
 result["error"]=type(exc).__name__+": "+str(exc);result["partialMustBeReconciledBeforeAnyNewAttempt"]=True
 if child and child.poll() is None:terminate_owned(child,child.pid,hard_end)
finally:
 for name,f in reversed(held):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),elapsedSeconds=time.monotonic()-start,groups=groups,commands=commands,lockPaths=[n for n,f in held],selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,freeBytesAfter=shutil.disk_usage(base).free)
 if ev.exists():
  # Terminal receipt does not require remaining active budget.
  b=(json.dumps(result,indent=2,ensure_ascii=False)+"\n").encode();q=ev/"RESULT.json"
  with q.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  brief={"phase":"TRANSIT_TERMINAL","role":role,"outcome":result["outcome"],"path":str(q),"sha256":hashlib.sha256(b).hexdigest(),"physicalClosureRequired":True,"wireBytes":result.get("wireBytes"),"wireSHA256":result.get("wireSHA256")}
 else:brief={"phase":"TRANSIT_TERMINAL","role":role,**result}
 print(json.dumps(brief),file=sys.stderr,flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
