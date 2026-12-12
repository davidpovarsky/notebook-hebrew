from pathlib import Path
import os,sys,json,time,hashlib,subprocess,datetime,resource,re,stat,fcntl,signal
sys.dont_write_bytecode=True
cfg=json.loads(sys.argv[1]);ev=Path(sys.argv[2]);end=float(sys.argv[3]);groups=[];commands=[];locks=[]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def left(limit=3):
 r=end-time.time();assert r>0,"90-second active bound";return min(r,limit)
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
def ordinary(path,kind="file"):
 p=Path(path)
 for q in [p,*p.parents]:
  s=q.lstat();assert not stat.S_ISLNK(s.st_mode)
  if q!=p:assert stat.S_ISDIR(s.st_mode)
 s=p.lstat();assert (stat.S_ISREG(s.st_mode) if kind=="file" else stat.S_ISDIR(s.st_mode))
 assert (s.st_uid,s.st_gid)==(501,20)
 return s
def metadata(item):
 left();p=Path(item["source"]);s=ordinary(p)
 row={"path":str(p),"exists":True,"regularFile":True,"symlink":False,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"bytes":s.st_size,"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink,"sha256":digest(p)}
 assert all(row.get(k)==v for k,v in item["expectedMetadata"].items()),"Qualified signing input metadata changed"
 return row
def acquire(path,exclusive):
 p=Path(path);ordinary(p)
 f=p.open("rb");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB if exclusive else fcntl.LOCK_SH|fcntl.LOCK_NB)
 locks.append(f);result["lockPaths"].append(str(p))
def preflight_once(argv):
 left();save("PREFLIGHT-INTENT.json",{"atUTC":now(),"command":argv,"sourceSHA":cfg["top"]["sourceSHA"],"maximumInvocations":1,"canonicalOutput":cfg["step"]["resultPath"],"outputAbsentImmediatelyBeforeDispatch":not os.path.lexists(cfg["step"]["resultPath"])})
 assert not os.path.lexists(cfg["step"]["resultPath"])
 left()
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","GIT_OPTIONAL_LOCKS":"0","GIT_TERMINAL_PROMPT":"0","DEVELOPER_DIR":"/Applications/Xcode.app/Contents/Developer"})
 groups.append({"pid":p.pid,"pgid":p.pid,"argv":argv});save("CHILDREN.json",groups)
 result["preflightInvocations"]=1
 try:a,b=p.communicate(timeout=left(90))
 except BaseException:
  for sig in (signal.SIGTERM,signal.SIGKILL):
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=1)
   except subprocess.TimeoutExpired:pass
  raise
 commands.append({"argv":argv,"pid":p.pid,"pgid":p.pid,"exit":p.returncode})
 result["preflightTransport"]={"exitCode":p.returncode,"stdoutBytes":len(a),"stdoutSHA256":hashlib.sha256(a).hexdigest(),"stderrBytes":len(b),"stderrSHA256":hashlib.sha256(b).hexdigest(),"rawOutputPublished":False}
 assert p.returncode==0 and not b and len(a)<131072,"Original preflight failed; raw output withheld"
 doc=json.loads(a);assert type(doc) is dict
 assert set(doc)=={"sourceSHA","checkedAt","team","identityValidInInstalledKeychain","defaultKeychainSearchIdentityVisible","exportRequiresExistingGUIContext","profiles"}
 assert doc["sourceSHA"]==cfg["top"]["sourceSHA"] and doc["team"]=="NA6HPWARQ2" and doc["identityValidInInstalledKeychain"] is True
 assert type(doc["defaultKeychainSearchIdentityVisible"]) is bool and doc["exportRequiresExistingGUIContext"] is (not doc["defaultKeychainSearchIdentityVisible"])
 assert isinstance(doc["checkedAt"],str) and datetime.datetime.fromisoformat(doc["checkedAt"]).tzinfo is not None
 profiles=doc["profiles"];assert isinstance(profiles,list) and len(profiles)==5
 assert {x["bundleID"] for x in profiles}==set(cfg["step"]["bundleIDs"])
 for x in profiles:
  assert set(x)=={"bundleID","profileName","expires","validIdentityMatched","requiredEntitlementsAllowed"}
  assert x["validIdentityMatched"] is True and x["requiredEntitlementsAllowed"] is True
  assert isinstance(x["profileName"],str) and len(x["profileName"])<256 and isinstance(x["expires"],str)
  datetime.datetime.fromisoformat(x["expires"])
 pth=Path(cfg["step"]["resultPath"]);s=ordinary(pth);assert s.st_nlink==1 and s.st_size<131072
 raw=pth.read_bytes();assert len(raw)==s.st_size and json.loads(raw)==doc
 result["actualPreflightReceipt"]={"path":str(pth),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"sanitized":doc}
 return doc
result={"outcome":"REFUSED","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"startedAt":now(),"sourceSHA":cfg["top"]["sourceSHA"],"existingInputsReadOnly":True,"preflightInvocations":0,"lockPaths":[],"buildSignExportUploadInvocations":0,"globalKeychainChanges":False,"unlockExecuted":False}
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
 disk_need=ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]+67108864
 ram_need=ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]+268435456
 result["entryResources"]={"freeBytes":free,"diskNeedBytes":disk_need,"RAMCapacityBytes":total,"availableRAMRoundedPercent":percent,"RAMNeedBytes":ram_need,"pressure":level,"peerScope":ad["currentPeerEvidenceReference"]}
 assert level<4 and free>=disk_need and total*percent/100>=ram_need,result["entryResources"]
 live={}
 for name in ["xcodebuild","swift-frontend","clang","xctest"]:
  values=run(["/usr/bin/pgrep","-x",name],3,(0,1)).split()
  if values:live[name]=[int(x) for x in values]
 assert not live,("Unjoined producer",live)
 result["producerCensus"]=live
 step=cfg["step"];top=cfg["top"];src=Path(top["sourcePath"])
 assert step["originalStandaloneOuterBodyRecovered"] is False and step["maximumInvocations"]==1
 custody=step["existingLaneLockCustody"]
 assert isinstance(custody,dict) and custody["path"] and custody["authorityReference"],"Exact existing release-lane lock remains unbound"
 assert custody["path"]!=step["workspaceLockPath"],"Release-lane lock cannot be silently substituted"
 lock_before=ordinary(custody["path"]);assert custody["expectedMetadata"]=={"device":lock_before.st_dev,"inode":lock_before.st_ino,"mode":oct(stat.S_IMODE(lock_before.st_mode)),"uid":lock_before.st_uid,"gid":lock_before.st_gid,"nlink":lock_before.st_nlink,"bytes":lock_before.st_size,"sha256":digest(custody["path"])}
 acquire(custody["path"],True);acquire(step["workspaceLockPath"],False)
 assert digest(custody["path"])==custody["expectedMetadata"]["sha256"]
 for item in step["predecessors"]:
  ordinary(item["path"]);assert digest(item["path"])==item["sha256"]
 assert digest(top["sourceStageResultPath"])==top["sourceStageResultSHA256"]
 assert digest(Path(top["sourceStageResultPath"]).with_name("PHYSICAL-CLOSURE.json"))==top["sourceStageClosureSHA256"]
 source_before=verify_source(top);result["sourceBefore"]=source_before
 for item in step["originalScripts"]:
  ordinary(src/item["relativePath"]);assert digest(src/item["relativePath"])==item["sha256"]
 assert os.environ.get("HOME")=="/Users/m1"
 ordinary(step["environmentLoader"]);ordinary(step["installedKeychain"])
 output=Path(step["resultPath"]);assert not os.path.lexists(output)
 for p in [output.parent,*output.parent.parents]:
  if os.path.lexists(p):assert p.is_dir() and not p.is_symlink()
 for p in [Path(step["releaseRoot"]),Path(step["releaseRoot"])/"validation",output.parent]:
  if os.path.lexists(p):ordinary(p,"directory")
 expected_profiles={Path(x["source"]).name for x in step["signingInputs"] if x["source"].endswith(".mobileprovision")}
 actual_profiles={p.name for p in Path(step["releaseRoot"],"provisioning-appstore").glob("com.davidpovarsky.NotebookHebrew*.mobileprovision")}
 assert expected_profiles==actual_profiles and len(actual_profiles)==5
 inputs_before=[metadata(x) for x in step["signingInputs"]]
 result["signingInputMetadataBefore"]=inputs_before
 assert not os.path.lexists(output) and not os.path.lexists(ev/"PREFLIGHT-INTENT.json")
 preflight_once(step["workerCommand"])
 assert [metadata(x) for x in step["signingInputs"]]==inputs_before,"Signing inputs changed"
 assert verify_source(top)==source_before,"Source changed"
 assert digest(custody["path"])==custody["expectedMetadata"]["sha256"]
 result.update(outcome="PASS",sourceUnchanged=True,signingInputsUnchanged=True,releaseLaneLockBytesUnchanged=True,credentialsOrProfilePayloadPrinted=False,globalKeychainChanges=False,unlockExecuted=False,buildSignExportUploadInvocations=0)
 result["ownPeakRSSBytes"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 result["maxChildRSSBytes"]=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert result["ownPeakRSSBytes"]<=268435456 and result["maxChildRSSBytes"]<=268435456
except BaseException as exc:result["error"]=type(exc).__name__+": "+str(exc)
finally:
 for f in locks:fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now(),groups=groups,commands=commands,physicalClosureRequired=True,resourceReturnRequiresExternalProof=True)
 save("RESULT.json",result)
 print(json.dumps({"resultSHA256":digest(ev/"RESULT.json"),"result":result}),flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
