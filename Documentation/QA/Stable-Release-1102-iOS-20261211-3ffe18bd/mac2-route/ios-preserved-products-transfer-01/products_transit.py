"""NEW product-only tar adapter over the retained finite two-Mac relay; no build or app execution."""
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
base=Path(cfg["root"]);ev=base/"evidence/products-transfer-01"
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
 s=owned(p,"file")
 f=Path(p).open("rb");opened=os.fstat(f.fileno())
 assert (opened.st_dev,opened.st_ino,opened.st_uid,opened.st_gid,stat.S_IMODE(opened.st_mode),opened.st_nlink)==(s.st_dev,s.st_ino,501,20,stat.S_IMODE(s.st_mode),1)
 fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB if shared else fcntl.LOCK_EX|fcntl.LOCK_NB)
 held.append((str(p),f));return f
def current_fit():
 mem=memory_observation(min(active_end,time.monotonic()+6))
 total=int(command(["/usr/sbin/sysctl","-n","hw.memsize"],3))
 free=shutil.disk_usage(base).free
 needdisk=cfg["newDiskForecastBytes"]+max(cfg["operatingDiskMarginBytes"],ad["operatingDiskMarginBytes"])+ad["peerAdditionalBudgetBytes"]
 needram=cfg["RAMForecastBytes"]+max(cfg["operatingRAMMarginBytes"],ad["operatingRAMMarginBytes"])+ad["peerAdditionalRAMBytes"]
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
def load_proofs(root,source=False):
 docs={}
 for row in plan["proofs"]:
  p=Path(row["sourcePath"]) if source else root/row["path"]
  s=owned(p,"file")
  assert s.st_size==row["bytes"] and digest(p)==row["sha256"],row["path"]
  docs[row["name"]]=json.loads(p.read_bytes())
 q=docs["donor-qualification"];full=docs["donor-qualification-full"]
 assert q["outcome"]=="PASS" and q["sourceSHA"]==plan["sourceSHA"] and q["new1102Acceptance"] is False
 assert q["productFilesRead"]==180 and q["productLogicalBytes"]==148766108 and q["signaturesVerified"]==2
 assert full["outcome"]=="FULL_RECORDED_CHILD_RETURN" and full["childExit"]==0 and full["error"] is None
 assert full["resultSHA256"]==plan["donorQualificationSHA256"]
 assert all(x["absent"] for s in full["samples"] for k in ("pids","groups") for x in s[k])
 custody=docs["original-custody"]
 assert custody["sourceSHA"]==plan["sourceSHA"] and custody["xctestrunSHA256"]==plan["descriptor"]["sha256"]
 assert len(custody["verified"])==2
 for product in plan["products"]:
  listing=docs[product["manifest"]]
  assert listing["path"]==product["originalDerivedPath"] and len(listing["files"])==product["fileCount"]
  assert listing["symlinks"]==[] and sum(x["bytes"] for x in listing["files"])==product["logicalBytes"]
  assert listing["files"]==product["files"]
  assert any(v["source"]==listing["path"] and v["preserved"]==product["sourcePath"] for v in custody["verified"])
 return docs
def file_contract():
 files={}
 for product in plan["products"]:
  for row in product["files"]:
   name=product["targetPath"]+"/"+row["path"];assert name not in files
   files[name]={"bytes":row["bytes"],"sha256":row["sha256"]}
 descriptor=plan["descriptor"];files[descriptor["path"]]={"bytes":descriptor["bytes"],"sha256":descriptor["sha256"]}
 for row in plan["proofs"]:
  assert row["path"] not in files;files[row["path"]]={"bytes":row["bytes"],"sha256":row["sha256"]}
 return files
def allowed_directories(files):
 return {str(p) for name in files for p in PurePosixPath(name).parents if str(p)!="."}
def verify_products(root,source=False):
 for product in plan["products"]:
  p=Path(product["sourcePath"]) if source else root/product["targetPath"]
  s=owned(p,"directory")
  if source:
   assert (s.st_dev,s.st_ino)==(product["device"],product["inode"]),"Donor root identity changed"
  expected={v["path"]:v for v in product["files"]};seen=set()
  for child in p.rglob("*"):
   left();s=owned(child,"directory" if child.is_dir() else "file")
   if stat.S_ISREG(s.st_mode):
    rel=str(child.relative_to(p));assert rel in expected
    row=expected[rel];assert s.st_size==row["bytes"] and digest(child)==row["sha256"],rel;seen.add(rel)
  assert seen==set(expected),"Exact historical bundle membership changed"
  command(["/usr/bin/codesign","--verify","--deep","--strict",str(p)],20)
 descriptor=plan["descriptor"];p=Path(descriptor["sourcePath"]) if source else root/descriptor["path"]
 s=owned(p,"file");assert s.st_size==descriptor["bytes"] and digest(p)==descriptor["sha256"]
def source_rows():
 files=file_contract();allowed=allowed_directories(files);sources={}
 for product in plan["products"]:
  basep=Path(product["sourcePath"]);target=product["targetPath"]
  sources[target]=basep
  for p in sorted(basep.rglob("*")):
   left();rel=target+"/"+str(p.relative_to(basep))
   assert not p.is_symlink()
   if p.is_dir():allowed.add(rel)
   else:assert rel in files
   sources[rel]=p
 descriptor=plan["descriptor"];sources[descriptor["path"]]=Path(descriptor["sourcePath"])
 for row in plan["proofs"]:sources[row["path"]]=Path(row["sourcePath"])
 rows=[]
 for name in sorted(allowed,key=lambda n:(len(PurePosixPath(n).parts),n)):
  if name in sources:rows.append(row_for(sources[name],name))
  else:rows.append({"path":name,"kind":"directory","mode":0o755,"transportParent":True})
 for name in sorted(files):
  row=row_for(sources[name],name);assert row["kind"]=="file"
  assert {k:row[k] for k in ("bytes","sha256")}==files[name];rows.append(row)
 assert len(rows)==len(allowed)+len(files) and len(allowed)<=plan["maxPayloadDirectoryCount"]
 return rows,sources
def export():
 for p in plan["existingReadLocks"]:lock(Path(p),shared=True)
 result["leases"]=validate_leases(plan["historicalLeasePaths"])
 load_proofs(base,True);verify_products(base,True)
 rows,sources=source_rows()
 index={"schema":"NotebookHistoricalIOSProductsTransit.v1","sourceSHA":plan["sourceSHA"],"consumerSourceSHA":plan["consumerSourceSHA"],"entries":rows,"new1102Acceptance":False}
 raw=(json.dumps(index,sort_keys=True,separators=(",",":"))+"\n").encode();assert len(raw)<1048576
 result["transitManifestSHA256"]=put("TRANSIT-MANIFEST.json",index)
 wire=Wire(1,True)
 with tarfile.open(fileobj=wire,mode="w|",format=tarfile.PAX_FORMAT) as tar:
  info=tarfile.TarInfo("TRANSIT-MANIFEST.json");info.size=len(raw);info.mode=0o644
  tar.addfile(info,io.BytesIO(raw))
  for row in rows:
   left();info=tarfile.TarInfo(row["path"]);info.mode=row["mode"];info.uid=501;info.gid=20
   if row["kind"]=="directory":info.type=tarfile.DIRTYPE;tar.addfile(info)
   else:
    info.size=row["bytes"];reader=CheckedFile(sources[row["path"]],row)
    try:tar.addfile(info,reader)
    finally:reader.close()
 verify_products(base,True)
 after,_=source_rows();assert after==rows,"Donor bytes or modes changed"
 result.update(outcome="PASS",wireBytes=wire.total,wireSHA256=wire.h.hexdigest(),productFileCount=180,productLogicalBytes=148766108,descriptorSHA256=plan["descriptor"]["sha256"],donorBytesAndModesUnchanged=True,noResidentSourceArchive=True,new1102Acceptance=False)
def receive():
 files=file_contract();dirs=allowed_directories(files)
 assert not os.path.lexists(base/"products") and not os.path.lexists(base/"proofs") and not os.path.lexists(base/"accepted-products")
 print(json.dumps({"phase":"FRESH_FIT_READY_FOR_SOURCE_STREAM","at":now(),"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"wireCapBytes":plan["wireCapBytes"]}),flush=True)
 wire=Wire(0);seen=set();paths=[];directory_modes={}
 with tarfile.open(fileobj=wire,mode="r|") as tar:
  members=iter(tar);first=next(members)
  assert first.name=="TRANSIT-MANIFEST.json" and first.isfile() and first.size<1048576
  raw=tar.extractfile(first).read();index=json.loads(raw)
  assert index["schema"]=="NotebookHistoricalIOSProductsTransit.v1" and index["sourceSHA"]==plan["sourceSHA"] and index["consumerSourceSHA"]==plan["consumerSourceSHA"]
  assert index["new1102Acceptance"] is False
  rows=index["entries"];expected={r["path"]:r for r in rows}
  actualdirs={r["path"] for r in rows if r["kind"]=="directory"}
  assert dirs<=actualdirs and len(actualdirs)<=plan["maxPayloadDirectoryCount"]
  for name in actualdirs-dirs:
   assert any(name.startswith(p["targetPath"]+"/") for p in plan["products"]),"Unexpected transport directory"
  assert len(expected)==len(rows) and set(expected)==set(files)|actualdirs
  for name,row in expected.items():
   pure=PurePosixPath(name);assert str(pure)==name and not pure.is_absolute() and ".." not in pure.parts
   assert isinstance(row["mode"],int) and row["mode"]&~0o777==0 and not(row["mode"]&0o022)
   if name in files:
    assert row["kind"]=="file" and {k:row[k] for k in ("bytes","sha256")}==files[name]
   else:assert row["kind"]=="directory"
  bound=sum((v["bytes"]+4095)//4096*4096 for v in files.values())+(plan["maxPayloadDirectoryCount"]+plan["extraDirectoryAllowance"])*4096+plan["evidenceAllowanceBytes"]
  assert bound==plan["forecastAllocationBytes"] and bound<=cfg["newDiskForecastBytes"]
  result["transitManifestSHA256"]=put("TRANSIT-MANIFEST.json",index)
  for member in members:
   left();name=member.name;assert name in expected and name not in seen;seen.add(name);row=expected[name]
   assert member.mode==row["mode"] and member.uid==501 and member.gid==20 and not member.issym() and not member.islnk()
   p=base/name;ancestors(p);assert not os.path.lexists(p),("No overwrite",name)
   if row["kind"]=="directory":
    assert member.isdir();p.mkdir();directory_modes[p]=row["mode"]
   else:
    assert member.isfile() and member.size==row["bytes"] and p.parent.is_dir()
    h=hashlib.sha256();count=0
    with tar.extractfile(member) as incoming,p.open("xb") as out:
     while True:
      left();b=incoming.read(1048576)
      if not b:break
      out.write(b);h.update(b);count+=len(b)
     out.flush();os.fsync(out.fileno())
    assert count==row["bytes"] and h.hexdigest()==row["sha256"],name
    p.chmod(row["mode"]);paths.append(p);owned(p,"file")
  assert seen==set(expected),"Incomplete product stream"
 while wire.read(65536):pass
 for p,mode in sorted(directory_modes.items(),key=lambda x:len(str(x[0])),reverse=True):p.chmod(mode)
 ids=[(p.stat().st_dev,p.stat().st_ino) for p in paths];assert len(ids)==len(set(ids))
 docs=load_proofs(base);verify_products(base)
 for row in rows:
  observed=row_for(base/row["path"],row["path"])
  assert observed=={k:v for k,v in row.items() if k!="transportParent"},"Received byte or mode custody changed"
 accepted=base/"accepted-products";accepted.mkdir()
 rebound={}
 for product in plan["products"]:
  original=docs[product["manifest"]];listing=dict(original);listing["path"]=str(base/product["targetPath"])
  assert {k:v for k,v in original.items() if k!="path"}=={k:v for k,v in listing.items() if k!="path"}
  raw=(json.dumps(listing,indent=2)+"\n").encode();p=accepted/product["manifest"]
  with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
  rebound[product["manifest"]]={"path":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"product":listing["path"],"fileCount":len(listing["files"])}
 custody={"outcome":"PASS","historicalSourceSHA":plan["sourceSHA"],"consumerSourceSHA":plan["consumerSourceSHA"],"new1102Acceptance":False,"products":rebound,"descriptorPath":str(base/plan["descriptor"]["path"]),"descriptorSHA256":plan["descriptor"]["sha256"],"transferManifestSHA256":result["transitManifestSHA256"],"originalQualificationSHA256":plan["donorQualificationSHA256"],"productFileCount":180,"productLogicalBytes":148766108,"exactModesAndIndependentInodes":True,"strictSignaturesVerified":2,"originalDescriptorBytesUnchanged":True}
 custodysha=put("PRODUCT-CUSTODY.json",custody)
 allocated=0
 for p in [base,*base.rglob("*")]:
  left();assert not p.is_symlink();allocated+=p.lstat().st_blocks*512
 assert allocated+1048576<=cfg["newDiskForecastBytes"],allocated
 result.update(outcome="PASS",wireBytes=wire.total,wireSHA256=wire.h.hexdigest(),productFileCount=180,productLogicalBytes=148766108,productCustodySHA256=custodysha,productCustodyPath=str(ev/"PRODUCT-CUSTODY.json"),acceptedProducts=rebound,descriptorPath=custody["descriptorPath"],descriptorSHA256=custody["descriptorSHA256"],allocatedOwnedBytes=allocated,noResidentSourceArchive=True,new1102Acceptance=False)
try:
 assert role in ["export","import"] and os.getuid()==501 and os.getgid()==20 and socket.gethostname()==cfg["hostname"]
 assert ad["rootAllocationConfirmed"] is True and ad["sourceSHA"]==plan["sourceSHA"] and ad["owner"]=="/root/asana_quality_storage"
 assert digest(P)==ad["planSHA256"] and digest(Path(__file__))==plan["controllerSHA256"]
 assert digest(P.parent/"finite_observer.py")==plan["observerSHA256"]
 assert ad["rootAdmissionReference"] and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
 owned(base,"directory");assert not os.path.lexists(ev);ev.mkdir(parents=True)
 result={"outcome":"FAILED","role":role,"sourceSHA":plan["sourceSHA"],"startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"groups":groups,"commands":commands,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"noBuildOrAppOrResolve":True,"consumerSourceSHA":plan["consumerSourceSHA"],"new1102Acceptance":False,"automaticRetry":False,"physicalClosureRequired":True,"budgetsReleased":False}
 lock(ev/"operation.lock",create=True)
 assert command(["/bin/launchctl","managername"]).decode().strip()=="Aqua"
 assert digest(Path("/Applications/Xcode.app/Contents/version.plist"))==plan["exactToolchainVersionPlistSHA256"]
 for name in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes","operatingDiskMarginBytes","operatingRAMMarginBytes"):
  assert type(ad[name]) is int and ad[name]>=0
 assert all(type(x) is int and x>0 for x in ad["joinedProducerPIDs"])
 result["entryResources"]=current_fit();put("ENTRY.json",result)
 if role=="export":export()
 else:receive()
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
