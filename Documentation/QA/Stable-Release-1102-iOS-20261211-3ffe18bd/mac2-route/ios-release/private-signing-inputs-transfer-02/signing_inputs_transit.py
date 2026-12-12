"""New bounded private ten-file signing-input stream; no credentials, profile payload, or signing operation is logged."""
from pathlib import Path,PurePosixPath
import os,sys,json,hashlib,time,datetime,subprocess,signal,stat,fcntl,socket,resource,shutil,tarfile,io
from finite_observer import bounded_timeout,memory_observation,terminate_owned
plan_path,ad_path=map(Path,sys.argv[1:3]);plan=json.loads(plan_path.read_bytes());ad=json.loads(ad_path.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert plan["schema"]=="NotebookPrivateSigningInputsTransit.v1"
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==plan["owner"]=="/root/asana_quality_storage"
assert ad["sourceSHA"]==plan["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert ad["planSHA256"]==sha(plan_path.read_bytes()) and plan["controllerSHA256"]==sha(Path(__file__).read_bytes())
assert plan["observerSHA256"]==sha(Path(__file__).with_name("finite_observer.py").read_bytes())
role=ad["role"];assert role in ("export","import");cfg=plan["hosts"][role];root=Path(cfg["root"])
assert os.getuid()==501 and os.environ.get("HOME")=="/Users/m1" and socket.gethostname()==cfg["hostname"]
current=datetime.datetime.now(datetime.timezone.utc);end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"])
assert ad["rootAdmissionReference"] and current<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert 20<(end-current).total_seconds()<=60
hard=time.monotonic()+(end-current).total_seconds();active=hard-20;work=active-6
started=time.monotonic();ev=root/"evidence/signing-inputs-transfer-02";groups=[];lock=None;counter=0
result={"outcome":"FAILED","sourceSHA":plan["sourceSHA"],"role":role,"owner":plan["owner"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"groups":groups,"lockPaths":[],"startedAt":now(),"wireBytes":0,"profilePayloadLoggedOrPersistedOutsideExactTarget":False,"signingOrUnlockOrBuildInvoked":False,"automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False}
def ordinary(path,kind="directory",safe_write_parent=False):
 p=Path(path)
 if safe_write_parent:
  boundary=Path(plan["destinationRoot"]).parent
  assert p==boundary or p.is_relative_to(boundary)
 for q in [p,*p.parents]:
  s=q.lstat();assert not stat.S_ISLNK(s.st_mode)
  if q!=p:assert stat.S_ISDIR(s.st_mode)
  if safe_write_parent and (q==boundary or q.is_relative_to(boundary)):
   assert stat.S_ISDIR(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and not (stat.S_IMODE(s.st_mode)&0o022),"Unsafe owned destination parent"
 s=p.lstat();assert (s.st_uid,s.st_gid)==(501,20)
 assert stat.S_ISDIR(s.st_mode) if kind=="directory" else stat.S_ISREG(s.st_mode)
 return s
ordinary(root);assert not os.path.lexists(ev)
(ev.parent).mkdir(mode=0o700);ev.mkdir(mode=0o700)
def write(name,value):
 bounded_timeout(active,1);b=(json.dumps(value,indent=2)+"\n").encode()
 assert len(b)<1024**2
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return sha(b)
write("ADMISSION.json",ad)
def guard():
 bounded_timeout(work,1)
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=cfg["RAMForecastBytes"]
 assert shutil.disk_usage(root).free>max(cfg["operatingDiskMarginBytes"],ad["operatingDiskMarginBytes"])+ad["peerAdditionalBudgetBytes"]
def alarm(signum,frame):raise TimeoutError("Original 40-second active private transfer window expired")
signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,max(.01,work-time.monotonic()))
def probe(label,argv,cap=3):
 global counter
 guard();counter+=1;q=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 groups.append({"pid":q.pid,"pgid":q.pid})
 try:a,b=q.communicate(timeout=bounded_timeout(work,cap))
 except BaseException:terminate_owned(q,q.pid,min(active-1,work+4));raise
 assert q.returncode==0 and len(a)<1024**2 and len(b)<65536,(label,q.returncode)
 write("%02d-%s.json"%(counter,label),{"argv":argv,"pid":q.pid,"pgid":q.pid,"exitCode":q.returncode,"stdoutSHA256":sha(a),"stderrSHA256":sha(b)})
 return a
def receipt(binding):
 p=Path(binding["path"]);ordinary(p,"file");b=p.read_bytes();assert len(b)<2097152 and sha(b)==binding["sha256"]
 return json.loads(b)
def read_file(row,source=True):
 p=Path(row["path"] if source else row["destination"]);s=ordinary(p,"file")
 assert s.st_nlink==1 and s.st_size==row["bytes"] and stat.S_IMODE(s.st_mode)==int(row["mode"],8)
 if source:assert (s.st_dev,s.st_ino)==(row["device"],row["inode"])
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  identity=lambda x:(x.st_dev,x.st_ino,x.st_size,stat.S_IMODE(x.st_mode),x.st_uid,x.st_gid,x.st_nlink,x.st_mtime_ns)
  before=os.fstat(fd)
  assert stat.S_ISREG(before.st_mode) and identity(before)==identity(s),"Opened descriptor differs from qualified leaf"
  assert (before.st_size,stat.S_IMODE(before.st_mode),before.st_uid,before.st_gid,before.st_nlink)==(row["bytes"],int(row["mode"],8),row["uid"],row["gid"],row["nlink"])
  b=b""
  while True:
   guard();part=os.read(fd,min(16384,row["bytes"]+1-len(b)))
   if not part:break
   b+=part;assert len(b)<=row["bytes"]
  after=os.fstat(fd)
  current_leaf=ordinary(p,"file")
  assert stat.S_ISREG(after.st_mode) and identity(before)==identity(after)==identity(current_leaf),"Descriptor or current leaf changed during read"
 finally:os.close(fd)
 assert len(b)==row["bytes"] and sha(b)==row["sha256"]
 return b,{"path":str(p),"bytes":len(b),"sha256":sha(b),"mode":oct(stat.S_IMODE(s.st_mode)),"uid":s.st_uid,"gid":s.st_gid,"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink}
try:
 for k in ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes","operatingDiskMarginBytes","operatingRAMMarginBytes"]:assert type(ad[k]) is int and ad[k]>=0
 assert ad["operatingDiskMarginBytes"]>=cfg["operatingDiskMarginBytes"] and ad["operatingRAMMarginBytes"]>=cfg["operatingRAMMarginBytes"]
 assert ad["currentPeerEvidenceReference"] and isinstance(ad["joinedProducerPIDs"],list)
 assert probe("manager",["/bin/launchctl","managername"]).decode().strip()=="Aqua"
 mem=memory_observation(deadline=min(work,time.monotonic()+6));hw=int(probe("physical-memory",["/usr/sbin/sysctl","-n","hw.memsize"]))
 needdisk=cfg["newDiskForecastBytes"]+ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]
 needram=cfg["RAMForecastBytes"]+ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]
 assert mem["available"] and mem["pressure"]<4
 assert shutil.disk_usage(root).free>needdisk and hw*mem["freePercent"]/100>=needram
 census=probe("producer-census",["/bin/ps","-axo","pid=,comm="]).decode().splitlines();names={"xcodebuild","swift-frontend","swiftc","clang","xctest"}
 producers=[{"pid":int(x.split(None,1)[0]),"executable":x.split(None,1)[1]} for x in census if len(x.split(None,1))==2 and Path(x.split(None,1)[1]).name in names]
 assert all(x["pid"] in ad["joinedProducerPIDs"] for x in producers),("Unjoined producer",producers)
 write("FRESH-ADMISSION.json",{"at":now(),"memory":mem,"requiredDiskBytes":needdisk,"requiredRAMBytes":needram,"freeBytes":shutil.disk_usage(root).free,"producers":producers,"peerReference":ad["currentPeerEvidenceReference"]})
 lp=root/"operation.lock";assert not os.path.lexists(lp)
 lock=lp.open("xb+");os.chmod(lp,0o600);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result["lockPaths"]=[str(lp)]
 rows=plan["files"];assert len(rows)==10 and sum(x["bytes"] for x in rows)==66337
 rels=[x["relativePath"] for x in rows];assert len(set(rels))==10
 for row in rows:
  p=PurePosixPath(row["relativePath"]);assert not p.is_absolute() and len(p.parts)==2 and ".." not in p.parts and p.parts[0] in ("provisioning-appstore","required-entitlements")
  assert row["destination"]==str(Path(plan["destinationRoot"])/p)
 if role=="export":
  prior=receipt(plan["sourceMetadataResult"]);full=receipt(plan["sourceMetadataFull"])
  assert prior["outcome"]=="READ_ONLY_METADATA_PASS" and full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]==plan["sourceMetadataResult"]["sha256"]
  data={};before=[]
  for row in rows:b,m=read_file(row);data[row["relativePath"]]=b;before.append(m)
  write("SOURCE-BEFORE.json",before)
  buffer=io.BytesIO()
  with tarfile.open(fileobj=buffer,mode="w",format=tarfile.USTAR_FORMAT) as archive:
   for row in rows:
    guard();t=tarfile.TarInfo(row["relativePath"]);t.type=tarfile.REGTYPE;t.size=row["bytes"];t.mode=int(row["mode"],8);t.uid=501;t.gid=20;t.mtime=0
    archive.addfile(t,io.BytesIO(data[row["relativePath"]]))
  wire=buffer.getvalue();assert len(wire)<=plan["wireCapBytes"]
  guard();sys.stdout.buffer.write(wire);sys.stdout.buffer.flush()
  after=[read_file(row)[1] for row in rows];assert after==before
  result.update(outcome="PASS",wireBytes=len(wire),wireSHA256=sha(wire),sourceUnchanged=True,fileCount=10,logicalBytes=66337,sourceInventorySHA256=write("SOURCE-AFTER.json",after))
 else:
  sr=receipt(plan["destinationSourceResult"]);sf=receipt(plan["destinationSourceFull"])
  assert sr["outcome"]=="PASS" and sr["sourceSHA"]==plan["sourceSHA"] and sf["outcome"]=="FULL_PHYSICAL_RETURN" and sf["resultSHA256"]==plan["destinationSourceResult"]["sha256"]
  target=Path(plan["destinationRoot"]);ordinary(target.parent,safe_write_parent=True)
  if os.path.lexists(target):ordinary(target,safe_write_parent=True)
  for row in rows:
   assert not os.path.lexists(row["destination"]),"Existing signing input is protected"
   parent=Path(row["destination"]).parent
   if os.path.lexists(parent):ordinary(parent,safe_write_parent=True)
  print(json.dumps({"phase":"FRESH_FIT_READY_FOR_SOURCE_STREAM","absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"wireCapBytes":plan["wireCapBytes"]}),flush=True)
  wire=b""
  while True:
   guard();b=sys.stdin.buffer.read(65536)
   if not b:break
   wire+=b;assert len(wire)<=plan["wireCapBytes"]
  assert wire
  contents={}
  with tarfile.open(fileobj=io.BytesIO(wire),mode="r:") as archive:
   members=archive.getmembers();assert len(members)==10
   assert [x.name for x in members]==rels
   for t,row in zip(members,rows):
    guard();assert t.isfile() and not t.issym() and not t.islnk() and t.size==row["bytes"] and t.mode==int(row["mode"],8) and t.uid==501 and t.gid==20
    stream=archive.extractfile(t);assert stream is not None
    b=stream.read(row["bytes"]+1);assert len(b)==row["bytes"] and sha(b)==row["sha256"]
    contents[t.name]=b
  guard();ordinary(target.parent,safe_write_parent=True)
  if not os.path.lexists(target):target.mkdir(mode=0o700)
  ordinary(target,safe_write_parent=True)
  for name in ["provisioning-appstore","required-entitlements"]:
   p=target/name
   if not os.path.lexists(p):p.mkdir(mode=0o700)
   ordinary(p,safe_write_parent=True)
  created=[]
  for row in rows:
   guard();p=Path(row["destination"]);assert not os.path.lexists(p);ordinary(p.parent,safe_write_parent=True)
   fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
   try:
    view=memoryview(contents[row["relativePath"]])
    while view:guard();n=os.write(fd,view);assert n>0;view=view[n:]
    os.fchmod(fd,int(row["mode"],8));os.fsync(fd)
   finally:os.close(fd)
   b,m=read_file(row,False);created.append(m)
  result.update(outcome="PASS",wireBytes=len(wire),wireSHA256=sha(wire),fileCount=10,logicalBytes=66337,freshExclusiveFileCreation=True,noSymlinksOrHardlinks=True,destinationInventorySHA256=write("DESTINATION-FILES.json",created),destinationRoot=str(target),current1102SigningPreflight="NOT_RUN")
 owned_alloc=sum(p.lstat().st_blocks*512 for p in [root,*root.rglob("*")])
 if role=="import":owned_alloc+=sum(Path(x["destination"]).lstat().st_blocks*512 for x in rows)+3*4096
 assert owned_alloc<=cfg["newDiskForecastBytes"]
 result["observedOwnedAllocatedBytes"]=owned_alloc
 guard()
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc),partialTargetPreserved=True)
finally:
 signal.setitimer(signal.ITIMER_REAL,0)
 if lock is not None:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 result.update(endedAt=now(),elapsedSeconds=time.monotonic()-started,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 h=write("RESULT.json",result)
 print(json.dumps({"phase":"TRANSIT_TERMINAL","outcome":result["outcome"],"path":str(ev/"RESULT.json"),"sha256":h,"wireBytes":result.get("wireBytes",0),"wireSHA256":result.get("wireSHA256")}),file=sys.stderr,flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
