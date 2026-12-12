"""Metadata-only inventory of the completed c846 generated output; no cleanup or test."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,stat,socket,subprocess,fcntl,traceback,importlib.util
sys.dont_write_bytecode=True
PLAN=Path(sys.argv[1]);AD=Path(sys.argv[2])
P=json.loads(PLAN.read_bytes());A=json.loads(AD.read_bytes());E=PLAN.parent
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
assert os.getuid()==501 and socket.gethostname()==P["hostname"]
assert A["rootAllocationConfirmed"] is True and A["planSHA256"]==sha(PLAN)
assert P["controllerSHA256"]==sha(__file__) and P["observerSHA256"]==sha(E/"finite_observer.py")
end=time.monotonic()+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
active=end-20
assert 0<active-time.monotonic()<=40
spec=importlib.util.spec_from_file_location("original_finite_observer",E/"finite_observer.py");obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
result={"at":now(),"owner":P["owner"],"phase":"read-only-completed-notebookkit-output-inventory","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceCandidateSHA":P["sourceSHA"],"outcome":"RUNNING","commands":[],"inventoryComplete":False,"deletionAuthorized":False,"sourceWrites":0,"resolverInvoked":False,"compilerInvoked":False,"appLaunched":False,"rootAdmissionReference":A["rootAdmissionReference"]}
locks=[]
def save():
 b=(json.dumps(result,separators=(",",":"))+"\n").encode();assert len(b)<8*1024**2
 (E/"RESULT.json").write_bytes(b)
def run(argv,cap=5,allowed=(0,)):
 timeout=obs.bounded_timeout(active,cap)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",PYTHONDONTWRITEBYTECODE="1",DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"))
 row={"argv":argv,"pid":p.pid,"pgid":p.pid,"at":now()};result["commands"].append(row);save()
 try:out,err=p.communicate(timeout=timeout)
 except BaseException:
  row["termination"]=obs.terminate_owned(p,p.pid,end);save();raise
 row.update(exitCode=p.returncode,endedAt=now(),stdoutBytes=len(out),stderrBytes=len(err))
 assert len(out)+len(err)<=4*1024**2,"Read output exceeds finite bound"
 if p.returncode not in allowed:
  row["stderr"]=err.decode(errors="replace")[-500:];save()
  raise AssertionError("Read command failed: "+argv[0])
 return out.decode(errors="replace")
def meta(p):
 p=Path(p)
 if not os.path.lexists(p):return {"path":str(p),"exists":False}
 s=p.lstat()
 return {"path":str(p),"exists":True,"isDirectory":stat.S_ISDIR(s.st_mode),"isRegular":stat.S_ISREG(s.st_mode),"isSymlink":stat.S_ISLNK(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"inode":s.st_ino,"device":s.st_dev,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512}
def safe_dir(p):
 p=Path(p);m=meta(p)
 if not m["exists"]:return False
 assert m["isDirectory"] and not m["isSymlink"] and m["uid"]==501,m
 for a in p.parents:assert not a.is_symlink(),str(a)
 return True
def lock_read(p):
 p=Path(p);m=meta(p);result.setdefault("lockChecks",[]).append(m)
 assert m["exists"],"Original recorded lock is absent"
 assert m["isRegular"] and not m["isSymlink"] and m["uid"] in (0,501),m
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  opened=os.fstat(fd)
  assert (opened.st_dev,opened.st_ino)==(m["device"],m["inode"]),"Lock identity changed"
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BaseException:os.close(fd);raise
 locks.append(fd);m["exclusiveNonblockingReadOpenLockAcquired"]=True
def matches(j,paths):
 if isinstance(j,str):return any(j==p or j.startswith(p+"/") for p in paths)
 if isinstance(j,list):return any(matches(v,paths) for v in j)
 if isinstance(j,dict):return any(matches(v,paths) for v in j.values())
 return False
def check_receipts():
 rows=[]
 for name,item in P["immutableReceipts"].items():
  path=Path(item["path"]);s=path.lstat()
  assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_size<=1024**2,name
  assert sha(path)==item["sha256"],name
  rows.append({"name":name,"path":str(path),"sha256":item["sha256"]})
 return rows
def row_meta(path,relative):
 s=path.lstat()
 assert s.st_uid==501 and s.st_dev==scratch_device,"Foreign owner/device in generated output"
 row={"path":relative,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512}
 row["kind"]="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "symlink" if stat.S_ISLNK(s.st_mode) else "other"
 if row["kind"]=="symlink":row["linkTarget"]=os.readlink(path)
 assert row["kind"]!="other","Unexpected special file in generated output"
 return row
def bounded_children(path):
 children=[]
 for child in path.iterdir():
  obs.bounded_timeout(active,1)
  assert len(children)<P["maxMetadataEntries"],"Finite directory-entry bound reached"
  children.append(child)
 return sorted(children,key=lambda x:x.name)
def inventory_generated():
 rows=[];buckets={};root_rows=[];directory_fences=[];encoded=0
 result["generatedMetadata"]=rows;result["candidateGroups"]=buckets;result["scratchChildren"]=root_rows
 stack=[]
 children=bounded_children(scratch);assert len(children)<=P["maxTopLevelChildren"]
 for child in children:
  obs.bounded_timeout(active,1)
  m=row_meta(child,child.name);root_rows.append(m)
  if child.name in P["protectedTopLevelNames"]:
   m["disposition"]="PROTECTED_NOT_ENUMERATED"
   continue
  if m["kind"]=="directory":
   stack.append((child,child.name,None))
  else:m["disposition"]="PROTECTED_TOP_LEVEL_METADATA_ONLY"
 while stack:
  obs.bounded_timeout(active,1)
  path,rel,scope=stack.pop()
  m=row_meta(path,rel)
  assert len(rows)<P["maxMetadataEntries"],"Finite metadata-entry bound reached"
  encoded+=len(json.dumps(m,separators=(",",":")).encode())
  assert encoded<=P["maxMetadataEncodedBytes"],"Finite metadata-byte bound reached"
  rows.append(m)
  parent_protected=scope=="PROTECTED"
  protected=(parent_protected or any(path.name.endswith(x) for x in P["protectedProductSuffixes"]) or (m["kind"]=="file" and (int(m["mode"],8)&0o111)!=0))
  if protected:
   scope="PROTECTED";m["disposition"]="PROTECTED_PRODUCT_OR_RESOURCE"
  elif m["kind"]=="directory" and path.name in P["candidateCacheDirectoryNames"] and scope is None:
   scope=rel
   buckets[scope]={"path":str(path),"kind":"REGENERABLE_CACHE_DIRECTORY_CANDIDATE","rootMetadataIndex":len(rows)-1,"entries":0,"allocatedBytes":0,"logicalFileBytes":0,"allLinksSingle":True,"deletionQualified":False}
  elif m["kind"]=="file" and path.suffix in P["candidateIntermediateSuffixes"] and scope is None:
   scope=rel
   buckets[scope]={"path":str(path),"kind":"REGENERABLE_INTERMEDIATE_FILE_CANDIDATE","rootMetadataIndex":len(rows)-1,"entries":0,"allocatedBytes":0,"logicalFileBytes":0,"allLinksSingle":True,"deletionQualified":False}
  if scope not in (None,"PROTECTED"):
   group=buckets[scope];group["entries"]+=1;group["allocatedBytes"]+=m["allocatedBytes"]
   if m["kind"]=="file":
    group["logicalFileBytes"]+=m["bytes"];group["allLinksSingle"]=group["allLinksSingle"] and m["nlink"]==1
   if m["kind"]=="symlink":group["containsSymlink"]=True
   m["candidateGroup"]=scope
  elif not protected:m["disposition"]="PRESERVE_UNCLASSIFIED_GENERATED_OUTPUT"
  if m["kind"]=="directory":
   directory_fences.append((path,(m["device"],m["inode"],m["mtimeNS"])))
   for child in reversed(bounded_children(path)):
    stack.append((child,rel+"/"+child.name,scope))
 for path,before in directory_fences:
  obs.bounded_timeout(active,1);s=path.lstat()
  assert (s.st_dev,s.st_ino,s.st_mtime_ns)==before,"Generated directory changed during inventory"
 result["metadataEntryCount"]=len(rows);result["metadataEncodedBytes"]=encoded
 result["candidateSummary"]={"count":len(buckets),"allocatedBytes":sum(v["allocatedBytes"] for v in buckets.values()),"deletionQualified":False,"reason":"Metadata classification only; no candidate content retirement or fresh handle qualification is authorized."}
try:
 save()
 result["toolchain"]=run(["/usr/bin/xcrun","xcodebuild","-version"],5).strip()
 assert result["toolchain"]=="Xcode 27.0\nBuild version 27A266a"
 result["bootstrap"]=run(["/bin/launchctl","managername"],3).strip();assert result["bootstrap"]=="Aqua"
 scratch=Path(P["scratch"]);packages=Path(P["packages"]);source=Path(P["sourcePath"])
 assert safe_dir(scratch) and safe_dir(packages) and safe_dir(source)
 scratch_device=scratch.lstat().st_dev
 result["receiptsBefore"]=check_receipts()
 native=json.loads(Path(P["immutableReceipts"]["nativeResult"]["path"]).read_bytes())
 assert native["outcome"]=="PASS" and native["sourceSHA"]==P["sourceSHA"] and len(native["passedCases"])==2 and not native["failedCases"] and not native["skippedCases"]
 for name in ("nativeFull","nativeMetadataFull"):
  proof=json.loads(Path(P["immutableReceipts"][name]["path"]).read_bytes())
  assert proof["status"]=="PHYSICALLY_CLOSED",name
 targets=[str(scratch),str(packages),str(source)]
 ps=run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm=,args="],3)
 references=[];heavy=[]
 for line in ps.splitlines():
  v=line.strip().split(None,5)
  if len(v)!=6:continue
  pid,ppid,pgid,rss,comm,args=v
  if int(pid)==os.getpid() or int(pgid)==os.getpgrp():continue
  name=Path(comm).name
  if name in ("xcodebuild","swift-frontend","swift-build","swift-package","clang","clang++","ld","XCBBuildService"):
   heavy.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"rssBytes":int(rss)*1024,"name":name})
  hits=[p for p in targets if p in args]
  if hits and name not in ("ps","sshd"):references.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"name":name,"paths":hits})
 result["currentHeavyRows"]=heavy;result["currentTargetReferences"]=references
 assert all(x["pid"] in A["joinedProducerPIDs"] for x in heavy),"New compiler producer requires authentic peer joining"
 assert not references,"Current exact-target process reference"
 lease_root=Path("/Users/m1/.local/state/mac-storage/leases");matched=[]
 lease_files=list(lease_root.glob("*.json"));assert len(lease_files)<=2048
 total=0
 for path in lease_files:
  obs.bounded_timeout(active,1)
  s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_size<=262144
  total+=s.st_size;assert total<=8*1024**2
  j=json.loads(path.read_bytes())
  if matches(j,targets):
   matched.append({"path":str(path),"sha256":sha(path),"state":j.get("state"),"finished":j.get("finished")})
   assert j.get("state")=="finished" and j.get("finished"),"Matching managed lease is not finished"
 result["matchingLeases"]=matched
 for path in P["lockPaths"]:
  assert os.path.lexists(path),"Original recorded lock is absent"
  lock_read(path)
 ws=scratch/"workspace-state.json";assert ws.is_file() and not ws.is_symlink() and ws.stat().st_size<=1024**2
 ws_hash=sha(ws)
 assert json.loads(ws.read_bytes())==json.loads(Path(P["immutableReceipts"]["workspaceStateReceipt"]["path"]).read_bytes())
 result["workspaceStateSHA256Before"]=ws_hash
 result["allocatedKiBByRoot"]=run(["/usr/bin/du","-sk",str(scratch),str(packages),str(source),P["nativeEvidenceRoot"]],6).strip()
 result["protectedPaths"]=[str(source),str(packages),str(scratch/"checkouts"),str(scratch/"repositories"),str(scratch/"artifacts"),str(ws),P["nativeEvidenceRoot"]]
 inventory_generated()
 assert sha(ws)==ws_hash
 result["receiptsAfter"]=check_receipts()
 result["workspaceStateSHA256After"]=sha(ws)
 result["inventoryComplete"]=True;result["outcome"]="METADATA_COMPLETE_NO_RETIREMENT_AUTHORIZED"
except Exception as e:
 result["outcome"]="REFUSED_OR_BOUNDED_INCOMPLETE";result["error"]=str(e);result["exception"]=type(e).__name__;result["traceback"]=traceback.format_exc()
finally:
 for fd in reversed(locks):
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
 result["locksReleased"]=True
 result["endedAt"]=now();result["secondsRemainingForExternalClosure"]=max(0,end-time.monotonic())
 result["sourceWrites"]=0;result["cacheWrites"]=0;result["filesDeleted"]=0
 save()
 print(json.dumps({"outcome":result["outcome"],"resultPath":str(E/"RESULT.json"),"resultSHA256":sha(E/"RESULT.json"),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"inventoryComplete":result["inventoryComplete"],"metadataEntryCount":result.get("metadataEntryCount"),"candidateSummary":result.get("candidateSummary"),"error":result.get("error"),"secondsRemainingForExternalClosure":result["secondsRemainingForExternalClosure"]}),flush=True)
sys.exit(0 if result["outcome"]=="METADATA_COMPLETE_NO_RETIREMENT_AUTHORIZED" else 1)
