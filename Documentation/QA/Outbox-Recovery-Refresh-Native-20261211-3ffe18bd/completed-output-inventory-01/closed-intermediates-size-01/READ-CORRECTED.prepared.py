import os,sys,time,datetime as dt,json,stat,socket,hashlib,subprocess,fcntl,shutil,types,signal
from pathlib import Path
sys.dont_write_bytecode=True
A=json.loads(sys.argv[1]); end=time.monotonic()+min(20,float(A["remaining"])); commands=[]; locks=[]
R={"startedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"readerPID":os.getpid(),"readerPGID":os.getpgrp(),"outcome":"REFUSED","rootGrant":"parent exact closed-intermediates size check 2026-12-12","noArchive":True,"noDeletion":True,"noSourceWrites":True,"commands":commands}
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def remain(cap):
 x=end-time.monotonic()
 if x<=0:raise TimeoutError("Read-only work deadline exhausted")
 return min(cap,x)
def run(args,cap=3,allowed=(0,)):
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True); row={"pid":p.pid,"pgid":p.pid,"argv":args};commands.append(row)
 try:o,e=p.communicate(timeout=remain(cap))
 except BaseException:
  if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=1)
  except subprocess.TimeoutExpired:
   if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
   p.wait(timeout=1)
  raise
 row.update(exitCode=p.returncode,stdoutBytes=len(o),stderrBytes=len(e))
 if args[0]=="/usr/sbin/lsof":assert not e,"lsof scope could not be fully observed"
 assert len(o)+len(e)<=4*1024**2
 assert p.returncode in allowed,(args[0],p.returncode,e[:200].decode(errors="replace"))
 return o.decode()
def meta(p):
 s=Path(p).lstat()
 return {"path":str(p),"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"kind":"dir" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "link" if stat.S_ISLNK(s.st_mode) else "special"}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
try:
 assert os.getuid()==501 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
 T=Path(A["target"]); root=Path(A["root"]); scratch=T.parent.parent
 for p in [T,*T.parents]:assert not p.is_symlink(),str(p)
 before=meta(T);R["targetBefore"]=before
 assert before["kind"]=="dir" and before["uid"]==501
 expected=A["targetRecorded"]
 assert before["device"]==expected["device"] and before["inode"]==expected["inode"]
 R["bootstrap"]=run(["/bin/launchctl","managername"]).strip();assert R["bootstrap"]=="Aqua"
 raw=Path(A["helper"]).read_bytes();assert hashlib.sha256(raw).hexdigest()=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
 H=types.ModuleType("original_observer");exec(compile(raw,A["helper"],"exec"),H.__dict__)
 M=H.memory_observation(time.monotonic()+remain(6));total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]))
 free=shutil.disk_usage(T).free
 R["admission"]={"freeBytes":free,"requiredDiskBytes":4294967296+536870912+335544320+1048576,"requiredRAMBytes":2684354560+536870912+536870912+268435456,"memory":M,"peerDisposition":"ordinary .5/.5 plus conservatively joined UIKit PUT/GET .3125GiB NEW/.5GiB RAM; no return inferred"}
 assert M["available"] and M["pressure"]<4 and total*M["freePercent"]/100>=R["admission"]["requiredRAMBytes"] and free>=R["admission"]["requiredDiskBytes"]
 ps=run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm=,args="])
 refs=[];heavy=[]
 for line in ps.splitlines():
  v=line.split(None,4)
  if len(v)!=5:continue
  pid,ppid,pg,comm,args=v;pid=int(pid);pg=int(pg)
  if pid in [os.getpid(),os.getppid(),A["outerPID"]] or pg==os.getpgrp():continue
  name=Path(comm).name
  if name in ("xcodebuild","swift-frontend","swift-build","swift-package","clang","clang++","ld","XCBBuildService"):heavy.append({"pid":pid,"pgid":pg,"name":name})
  if name not in ("ps","sshd") and any(x in args for x in [str(scratch),str(root)]):refs.append({"pid":pid,"pgid":pg,"name":name})
 R["heavyRows"]=heavy;R["currentTargetReferences"]=refs
 assert not heavy and not refs,"Unjoined producer or target reference"
 for name,h in A["receipts"].items():assert sha(name)==h,name
 for p in A["locks"]:
  m=meta(p);assert m["kind"]=="file" and m["uid"] in (0,501)
  f=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(f);assert (s.st_dev,s.st_ino)==(m["device"],m["inode"])
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
  R.setdefault("locks",[]).append(m)
 leaseRoot=Path("/Users/m1/.local/state/mac-storage/leases"); paths=list(leaseRoot.glob("*.json"));assert len(paths)<=2048
 def match(v):
  if isinstance(v,str):return any(v==x or v.startswith(x+"/") for x in [str(root),str(scratch),A["packages"]])
  if isinstance(v,list):return any(match(x) for x in v)
  if isinstance(v,dict):return any(match(x) for x in v.values())
  return False
 leases=[];size=0
 for p in paths:
  remain(1);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_size<=262144
  size+=s.st_size;assert size<=8*1024**2
  b=p.read_bytes();j=json.loads(b)
  if match(j):
   assert j.get("state")=="finished" and j.get("finished"),"Current target lease is active"
   leases.append({"path":str(p),"sha256":hashlib.sha256(b).hexdigest(),"state":j.get("state"),"finished":j.get("finished")})
 R["matchingFinishedLeases"]=leases
 protected=[scratch/"out/Products",scratch/"debug",scratch/"workspace-state.json",root/"source"]
 R["protectedBefore"]=[meta(p) for p in protected]
 R["duBefore"]=run(["/usr/bin/du","-sk",str(T)],5).strip()
 handles=run(["/usr/sbin/lsof","-nP","-Fpcfn","+D",str(T)],5,(0,1))
 R["openHandleOutput"]=handles
 assert not handles.strip(),"Observed active subtree handle"
 counts={"directories":0,"regularFiles":0,"symlinks":0,"special":0,"logicalRegularBytes":0,"allocatedEntryBytes":0,"allocatedUniqueBytes":0,"regularHardlinkEntries":0,"ownerMismatch":0,"deviceMismatch":0}
 seen=set();fences=[];stack=[T];links=[];h=hashlib.sha256()
 while stack:
  remain(1);p=stack.pop();s=p.lstat();rel="." if p==T else p.relative_to(T).as_posix()
  row=[rel,s.st_mode,s.st_uid,s.st_gid,s.st_dev,s.st_ino,s.st_nlink,s.st_size,s.st_blocks,s.st_mtime_ns]
  h.update((json.dumps(row,separators=(",",":"))+"\n").encode())
  counts["allocatedEntryBytes"]+=s.st_blocks*512
  if (s.st_dev,s.st_ino) not in seen:counts["allocatedUniqueBytes"]+=s.st_blocks*512;seen.add((s.st_dev,s.st_ino))
  if s.st_uid!=501:counts["ownerMismatch"]+=1
  if s.st_dev!=before["device"]:counts["deviceMismatch"]+=1
  if stat.S_ISDIR(s.st_mode):
   counts["directories"]+=1;fences.append((p,s.st_dev,s.st_ino,s.st_mtime_ns));stack.extend(sorted(p.iterdir(),key=lambda x:x.name,reverse=True))
  elif stat.S_ISREG(s.st_mode):
   counts["regularFiles"]+=1;counts["logicalRegularBytes"]+=s.st_size
   if s.st_nlink!=1:counts["regularHardlinkEntries"]+=1
  elif stat.S_ISLNK(s.st_mode):
   counts["symlinks"]+=1
   if len(links)<32:links.append({"path":rel,"target":os.readlink(p)})
  else:counts["special"]+=1
  assert sum(counts[k] for k in ("directories","regularFiles","symlinks","special"))<=30000
 for p,d,i,m in fences:
  remain(1);s=p.lstat();assert (s.st_dev,s.st_ino,s.st_mtime_ns)==(d,i,m),"Directory changed during size read"
 R["counts"]=counts;R["symlinkExamples"]=links;R["metadataSequenceSHA256"]=h.hexdigest();R["completeExactSubtreeCount"]=True
 R["duAfter"]=run(["/usr/bin/du","-sk",str(T)],5).strip();assert R["duAfter"]==R["duBefore"]
 R["protectedAfter"]=[meta(p) for p in protected];assert R["protectedAfter"]==R["protectedBefore"]
 R["targetAfter"]=meta(T);assert R["targetAfter"]==before
 for name,hsh in A["receipts"].items():assert sha(name)==hsh,name
 assert not counts["special"] and not counts["ownerMismatch"] and not counts["deviceMismatch"]
 R["outcome"]="READ_ONLY_SIZE_COMPLETE"
except BaseException as e:R["error"]=type(e).__name__+": "+str(e)[:800]
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);os.close(f)
 R["locksReleased"]=True;R["endedAt"]=now();R["remainingWorkSeconds"]=end-time.monotonic()
 print(json.dumps(R,separators=(",",":")),flush=True)
sys.exit(0 if R["outcome"]=="READ_ONLY_SIZE_COMPLETE" else 1)
