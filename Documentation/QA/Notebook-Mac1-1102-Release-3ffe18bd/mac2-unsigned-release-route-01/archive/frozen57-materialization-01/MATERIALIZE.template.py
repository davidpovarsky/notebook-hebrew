"""NEW frozen57 materialization diagnostic and separately admitted missing-only restoration.
No checkout, reset, sparse/index/config/ref mutation, build, resolver, app, Notes or publication.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path, PurePosixPath
import os,json,time,datetime as dt,hashlib,stat,socket,subprocess,select,signal,resource,re,errno,fcntl,ctypes
PLAN=ROOT_FILL_MATERIALIZATION_PLAN
AD=ROOT_FILL_MATERIALIZATION_ADMISSION
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def write(path, obj):
    data = (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    return hashlib.sha256(data).hexdigest()

def bounded_timeout(deadline, cap, reserve=0):
    remaining = deadline - time.monotonic() - reserve
    if remaining <= 0:
        raise TimeoutError("No positive remaining operation budget")
    return min(cap, remaining)

def terminate_owned(proc, pgid, deadline):
    """Signal only this live Popen process group; waits share the hard deadline."""
    assert pgid == proc.pid and pgid > 1
    actions = []
    for sig, cap in [(signal.SIGTERM, 15), (signal.SIGKILL, 5)]:
        if proc.poll() is not None:
            break
        try:
            os.killpg(pgid, sig)
            actions.append({"signal": sig.name, "dispatched": True})
        except ProcessLookupError:
            actions.append({"signal": sig.name, "groupAbsentAtDispatch": True})
        try:
            proc.wait(timeout=bounded_timeout(deadline, cap))
        except (subprocess.TimeoutExpired, TimeoutError):
            actions.append({"waitCompleted": False, "remainingSeconds": max(0, deadline-time.monotonic())})
    return {"at": now(), "exitCode": proc.poll(), "terminalObserved": proc.poll() is not None, "actions": actions}

class ProcBSDInfo(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in (
        'flags', 'status', 'xstatus', 'pid', 'ppid', 'uid', 'gid', 'ruid', 'rgid', 'svuid', 'svgid', 'rfu')]
    _fields_ += [('comm', ctypes.c_char * 16), ('name', ctypes.c_char * 32)]
    _fields_ += [(name, ctypes.c_uint32) for name in ('nfiles', 'pgid', 'jobc', 'tdev', 'tpgid')]
    _fields_ += [('nice', ctypes.c_int32), ('start_sec', ctypes.c_uint64), ('start_usec', ctypes.c_uint64)]

def process_identity(pid):
    # Same public PROC_PIDTBSDINFO layout already checked against the installed Apple SDK.
    assert sys.platform == 'darwin' and ctypes.sizeof(ProcBSDInfo) == 136
    lib = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    if count == 0 and ctypes.get_errno() == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError('Unable to identify owned process: pid=%s bytes=%s errno=%s' % (pid, count, ctypes.get_errno()))
    return {'pid': int(value.pid), 'ppid': int(value.ppid), 'pgid': int(value.pgid),
            'birth': [int(value.start_sec), int(value.start_usec)]}


emit_bytes=0
def emit(value):
 global emit_bytes
 raw=(json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
 assert emit_bytes+len(raw)<=262144,"Terminal output bound"
 emit_bytes+=len(raw);sys.stdout.write(raw.decode());sys.stdout.flush()
def ident(s):
 return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
def same(a,b):
 return ident(a)==ident(b)
def raw_leaf(path,cap):
 p=Path(path);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=cap
 fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  assert same(s,os.fstat(fd));out=bytearray()
  while True:
   alive()
   chunk=os.read(fd,min(65536,cap+1-len(out)))
   if not chunk:break
   out.extend(chunk);assert len(out)<=cap
  assert same(s,os.fstat(fd)) and same(s,p.lstat()) and len(out)==s.st_size
  return bytes(out),ident(s)
 finally:os.close(fd)
def safe_absolute_directory(path):
 p=Path(path);assert p.is_absolute()
 for q in [*reversed(p.parents),p]:
  t=q.lstat();assert stat.S_ISDIR(t.st_mode) and not stat.S_ISLNK(t.st_mode),str(q)
 return p
def allocation():
 total=0;count=0
 if ev is not None and os.path.lexists(ev):
  todo=[ev]
  while todo:
   p=todo.pop();s=p.lstat();count+=1
   assert count<=4096 and not stat.S_ISLNK(s.st_mode)
   assert s.st_uid==501 and s.st_gid==20 and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode))
   if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
   total+=s.st_blocks*512
   if stat.S_ISDIR(s.st_mode):todo.extend(p.iterdir())
 for p in created:
  s=Path(p).lstat();assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode)
  total+=s.st_blocks*512
 return total
def alive():
 if hard_end is not None:
  assert time.monotonic()<work_end,"Original active deadline exhausted"
  assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss<=PLAN["bounds"]["ownRAMBytes"],"Sampled self plus maximum reaped-child RSS bound"
def save(name,obj):
 assert ev is not None and "/" not in name and name not in (".","..")
 raw=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
 assert len(raw)<=PLAN["bounds"]["reportBytes"] and metadata_bytes()+len(raw)<=PLAN["bounds"]["metadataBytes"]
 path=ev/name
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert allocation()<=new_cap
 return {"path":str(path),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
def metadata_bytes():
 return 0 if ev is None else sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def run(argv,cap=4,limit=65536):
 global child
 alive();allowance=bounded_timeout(work_end,cap)
 child=subprocess.Popen(argv,cwd=PLAN["sourcePath"],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 row={"atUTC":now(),"pid":child.pid,"pgid":child.pid,"argv":argv,"identity":None,"exitCode":None,"naturalTerminalObserved":False}
 children.append(row);emit({"phase":"CHILD_ENTRY","atUTC":row["atUTC"],"pid":row["pid"],"pgid":row["pgid"],"argvSHA256":hashlib.sha256(json.dumps(argv,separators=(",",":")).encode()).hexdigest()})
 try:
  row["identity"]=process_identity(child.pid)
  if ev is not None:save("CHILD-%03d-ENTRY.json"%len(children),row)
  deadline=min(work_end,time.monotonic()+allowance);buf={child.stdout:bytearray(),child.stderr:bytearray()};opened=set(buf)
  while opened:
   alive();assert time.monotonic()<deadline,"Owned child command deadline"
   ready,_,_=select.select(list(opened),[],[],min(.1,max(0,deadline-time.monotonic())))
   for stream in ready:
    chunk=os.read(stream.fileno(),65536)
    if not chunk:opened.remove(stream);continue
    buf[stream].extend(chunk)
    assert len(buf[child.stdout])<=limit and len(buf[child.stderr])<=32768,"Complete child output cap"
  child.wait(timeout=bounded_timeout(deadline,1))
  a,b=bytes(buf[child.stdout]),bytes(buf[child.stderr])
  row.update(exitCode=child.returncode,naturalTerminalObserved=True,stdoutBytes=len(a),stderrBytes=len(b),stdoutSHA256=hashlib.sha256(a).hexdigest(),stderrSHA256=hashlib.sha256(b).hexdigest(),stderrText=b.decode("utf-8","replace")[:1000],endedAtUTC=now())
  assert child.returncode==0,{"argv":argv,"exit":child.returncode,"stderr":row["stderrText"]}
  alive();return a
 except BaseException:
  if child.poll() is None:row["termination"]=terminate_owned(child,child.pid,min(hard_end-10,time.monotonic()+10))
  row.update(exitCode=child.poll(),endedAtUTC=now())
  raise
 finally:
  for stream in (child.stdout,child.stderr):stream.close()
  if ev is not None:save("CHILD-%03d-TERMINAL.json"%len(children),row)
  emit({"phase":"CHILD_TERMINAL","pid":row["pid"],"exitCode":row["exitCode"],"naturalTerminalObserved":row["naturalTerminalObserved"],"endedAtUTC":row["endedAtUTC"]})
def git(*args,limit=65536):
 return run(["/usr/bin/git","--no-optional-locks","-c","gc.auto=0","-C",PLAN["sourcePath"],*args],PLAN["bounds"]["catFileSeconds"] if args[0]=="cat-file" else 4,limit)
def parent_fd(relative):
 parts=PurePosixPath(relative).parts
 assert parts and all(x not in ("",".","..") for x in parts) and not relative.startswith("/") and parts[0]!=".git"
 fd=os.dup(root_fd)
 try:
  for part in parts[:-1]:
   new=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   os.close(fd);fd=new
  return fd,parts[-1]
 except BaseException:os.close(fd);raise
def scan():
 rows=[]
 for item in manifest["files"]:
  alive();row={"path":item["path"],"expected":{k:item[k] for k in ("bytes","sha256","gitBlob","mode")},"status":"UNKNOWN"}
  rows.append(row);pfd=None;fd=None
  try:
   try:pfd,leaf=parent_fd(item["path"])
   except FileNotFoundError:row.update(status="MISSING_PARENT",repairEligible=False);continue
   except OSError as exc:row.update(status="PARENT_CONFLICT",error=type(exc).__name__,errno=exc.errno,repairEligible=False);continue
   try:s=os.stat(leaf,dir_fd=pfd,follow_symlinks=False)
   except FileNotFoundError:row.update(status="MISSING",repairEligible=True);continue
   row["identity"]=ident(s)
   if stat.S_ISLNK(s.st_mode):row.update(status="SYMLINK_CONFLICT",repairEligible=False);continue
   if not stat.S_ISREG(s.st_mode):row.update(status="TYPE_CONFLICT",repairEligible=False);continue
   fd=os.open(leaf,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=pfd);assert same(s,os.fstat(fd)),"Leaf changed before read"
   h=hashlib.sha256();g=hashlib.sha1(("blob %d\0"%s.st_size).encode());n=0
   while True:
    alive();b=os.read(fd,1024*1024)
    if not b:break
    h.update(b);g.update(b);n+=len(b)
   assert same(s,os.fstat(fd)) and same(s,os.stat(leaf,dir_fd=pfd,follow_symlinks=False)) and n==s.st_size,"Leaf changed during read"
   row.update(actualSHA256=h.hexdigest(),actualGitBlob=g.hexdigest())
   checks={"bytes":n==item["bytes"],"mode":stat.S_IMODE(s.st_mode)==int(item["mode"][-3:],8),"sha256":h.hexdigest()==item["sha256"],"gitBlob":g.hexdigest()==item["gitBlob"]}
   row.update(status="MATCH" if all(checks.values()) else "EXISTING_MISMATCH",checks=checks,repairEligible=False)
  except (OSError,AssertionError) as exc:
   row.update(status="READ_OR_IDENTITY_CONFLICT",error=type(exc).__name__+": "+str(exc)[:300],repairEligible=False)
  finally:
   if fd is not None:os.close(fd)
   if pfd is not None:os.close(pfd)
 assert len(rows)==710
 return {"complete":True,"files":710,"rows":rows,"missingPaths":[x["path"] for x in rows if x["status"]=="MISSING"],"missingParentPaths":[x["path"] for x in rows if x["status"]=="MISSING_PARENT"],"conflicts":[x["path"] for x in rows if x["status"] not in ("MATCH","MISSING")],"allMatch":all(x["status"]=="MATCH" for x in rows)}
def git_controls():
 g=safe_absolute_directory(Path(PLAN["sourcePath"])/".git");rows={}
 for relative in PLAN["sourceGitControls"]:
  p=g/relative
  try:b,s=raw_leaf(p,4194304)
  except FileNotFoundError:rows[relative]={"exists":False};continue
  rows[relative]={"exists":True,"identity":s,"sha256":hashlib.sha256(b).hexdigest()}
 return rows
def lease_snapshot():
 p=Path(PLAN["leasePath"])
 try:b,s=raw_leaf(p,262144)
 except FileNotFoundError:return {"exists":False}
 j=json.loads(b);assert s["uid"]==501 and s["gid"]==20
 assert all(j.get(k)==v for k,v in PLAN["cachePlan"].items()),"Managed lease binding differs"
 assert j.get("state")=="finished","Managed build lease is not finished"
 ids=[]
 for k in ("pid","child_pid"):
  v=j.get(k)
  assert type(v) is int and v>1,"Missing finished lease process identity"
  current=process_identity(v);assert current is None,"Recorded managed process is still present"
  ids.append({"field":k,"pid":v,"identity":None})
 return {"exists":True,"identity":s,"sha256":hashlib.sha256(b).hexdigest(),"state":j["state"],"exit_code":j.get("exit_code"),"recordedProcesses":ids}
def lock_all():
 for path in PLAN["locks"]:
  p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_gid==20
  fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW);assert same(s,os.fstat(fd))
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BaseException:os.close(fd);raise
  locks.append((fd,p,ident(s)));emit({"phase":"LOCK_HELD","path":str(p),"identity":ident(s)})
def capacity():
 hw=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3).decode().strip())
 pressure=int(run(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"],3).decode().strip())
 mem=run(["/usr/bin/memory_pressure","-Q"],3).decode()
 match=re.search(r"free percentage:\s*(\d+)%",mem);assert match
 available=hw*int(match.group(1))//100
 v=os.statvfs(PLAN["stageRoot"]);free=v.f_bavail*v.f_frsize
 requiredDisk=PLAN["bounds"]["operatingDiskBytes"]+AD["peerAdditionalBudgetBytes"]+new_cap
 requiredRAM=PLAN["bounds"]["operatingRAMBytes"]+AD["peerAdditionalRAMBytes"]+PLAN["bounds"]["ownRAMBytes"]
 assert pressure!=4 and available>=requiredRAM and free>requiredDisk,"Fresh original operating floors plus actual peers do not fit"
 return {"atUTC":now(),"freeBytes":free,"requiredDiskBytes":requiredDisk,"availableRAMRoundedBytes":available,"requiredRAMBytes":requiredRAM,"pressure":pressure}
R={"schema":"NotebookFrozen57MaterializationResult.v1","outcome":"FAILED","sourceSHA":PLAN["sourceSHA"],"sourceManifestSHA256":PLAN["manifest"]["sha256"],"mode":AD.get("mode"),"startedAtUTC":now(),"controllerPID":os.getpid(),"controllerPPID":os.getppid(),"controllerPGID":os.getpgrp(),"diagnosticComplete":False,"materializationPass":False,"sourceWrites":0,"all710VerifiedAfterRepair":False,"buildInvoked":False,"ArchiveInvoked":False,"appInvoked":False,"GitIndexConfigSparseRefWrites":False,"sourceDeletion":False,"automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False,"physicalClosureRequired":True}
ev=None;hard_end=None;work_end=None;root_fd=None;child=None;locks=[];children=[];created=[];manifest=None;new_cap=0
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",GIT_NO_REPLACE_OBJECTS="1")
emit({"phase":"MATERIALIZATION_PROVIDER_ENTRY","atUTC":now(),"pid":os.getpid(),"ppid":os.getppid(),"pgid":os.getpgrp(),"childDispatched":False})
try:
 assert os.getuid()==os.geteuid()==501 and os.getgid()==20 and os.environ.get("HOME")=="/Users/m1"
 assert sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
 if os.getpgrp()!=os.getpid():os.setsid()
 R.update(controllerPGID=os.getpgrp(),controllerIdentity=process_identity(os.getpid()))
 emit({"phase":"MATERIALIZATION_ENTRY","atUTC":now(),"identity":R["controllerIdentity"],"mode":AD.get("mode")})
 assert AD["authorized"] is True and AD["rootAuthority"] and AD["sourceReviewReference"] and AD["MainWindowReference"]
 assert AD["owner"]==PLAN["owner"]=="/root/apple_notes_sync" and AD["sourceSHA"]==PLAN["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
 assert AD["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 assert AD["mode"] in ("diagnose","repair") and PLAN["runtimeAdmission"] is False
 assert AD["priorKnownScopeReturn"]["acceptedByRootReference"] and re.fullmatch("[0-9a-f]{64}",AD["priorKnownScopeReturn"]["resultSHA256"]) and re.fullmatch("[0-9a-f]{64}",AD["priorKnownScopeReturn"]["providerSHA256"])
 assert AD["priorKnownScopeReturn"]["recordedPIDs"]==[89931,89936,89975,90007,90018,90271] and AD["priorKnownScopeReturn"]["recordedPGIDs"]==[89936,89975,90007,90271]
 start=dt.datetime.fromisoformat(AD["createdAtUTC"]);end=dt.datetime.fromisoformat(AD["absoluteDeadlineUTC"]);current=dt.datetime.now(dt.timezone.utc)
 assert start.tzinfo and end.tzinfo and (end-start).total_seconds()==120 and 20<(end-current).total_seconds()<=120
 hard_end=time.monotonic()+(end-current).total_seconds();work_end=hard_end-20
 for k in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(AD[k]) is int and AD[k]>=536870912
 assert AD["peerJoinReference"] and isinstance(AD["peerScopes"],list)
 new_cap=PLAN["bounds"]["diagnosticNEWBytes"] if AD["mode"]=="diagnose" else PLAN["bounds"]["repairNEWBytes"]
 source=safe_absolute_directory(PLAN["sourcePath"]);base=safe_absolute_directory(PLAN["stageRoot"])
 root_fd=os.open(str(source),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);R["sourceRootIdentity"]=ident(os.fstat(root_fd))
 assert R["sourceRootIdentity"]["uid"]==501 and R["sourceRootIdentity"]["gid"]==20
 safe_absolute_directory(source/".git")
 b,_=raw_leaf(PLAN["manifest"]["path"],PLAN["manifest"]["bytes"]);assert len(b)==235475 and hashlib.sha256(b).hexdigest()==PLAN["manifest"]["sha256"]
 manifest=json.loads(b);assert manifest["sourceSHA"]==PLAN["sourceSHA"] and manifest["sourceTree"]==PLAN["sourceTree"] and len(manifest["files"])==710
 assert len({x["path"] for x in manifest["files"]})==710 and sum(x["bytes"] for x in manifest["files"])==21030363
 assert all(x["mode"] in ("100644","100755") and 0<=x["bytes"]<=1530797 and re.fullmatch("[0-9a-f]{64}",x["sha256"]) and re.fullmatch("[0-9a-f]{40}",x["gitBlob"]) for x in manifest["files"])
 failure,_=raw_leaf(PLAN["failure"]["resultPath"],262144);assert hashlib.sha256(failure).hexdigest()==PLAN["failure"]["resultSHA256"] and json.loads(failure)["archiveDispatched"] is False
 R["freshCapacity"]=capacity()
 target_ev=Path(PLAN["evidencePaths"][AD["mode"]]);safe_absolute_directory(target_ev.parent);assert not os.path.lexists(target_ev)
 target_ev.mkdir(mode=0o700);ev=target_ev;save("ADMISSION.json",AD);save("PLAN.json",PLAN)
 lock_all();R["leaseBefore"]=lease_snapshot();R["gitControlsBefore"]=git_controls()
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 before=scan();R["before"]=before;R["diagnosticComplete"]=True
 if AD["mode"]=="diagnose":
  assert AD["repairDiagnostic"] is None and AD["missingPaths"] is None
  R["outcome"]="DIAGNOSTIC_COMPLETED";R["materializationPass"]=before["allMatch"]
 else:
  assert AD["repairDiagnostic"] and isinstance(AD["missingPaths"],list) and AD["missingPaths"]
  d=AD["repairDiagnostic"];assert d["path"]==PLAN["evidencePaths"]["diagnose"]+"/RESULT.json"
  raw,_=raw_leaf(d["path"],PLAN["bounds"]["reportBytes"]);assert hashlib.sha256(raw).hexdigest()==d["sha256"]
  old=json.loads(raw);assert old["outcome"]=="DIAGNOSTIC_COMPLETED" and old["diagnosticComplete"] and old["mode"]=="diagnose" and old["sourceSHA"]==PLAN["sourceSHA"] and old["sourceManifestSHA256"]==PLAN["manifest"]["sha256"]
  assert old["before"]["complete"] and old["before"]["files"]==710 and not old["before"]["conflicts"]
  assert not before["conflicts"] and before["missingPaths"]==old["before"]["missingPaths"]==AD["missingPaths"],"Only the exact diagnosed and currently missing leaves are eligible"
  wanted={x["path"]:x for x in manifest["files"]};units=os.statvfs(source).f_frsize
  assert 0<units<=65536
  forecast=sum(((wanted[x]["bytes"]+units-1)//units+1)*units for x in AD["missingPaths"])+PLAN["bounds"]["metadataBytes"]
  assert forecast<=new_cap,"Actual missing-set allocation cannot fit"
  R["repairForecastBytes"]=forecast;save("REPAIR-INTENT.json",{"sourceSHA":PLAN["sourceSHA"],"diagnostic":d,"missingPaths":AD["missingPaths"],"forecastBytes":forecast,"overwrite":False})
  for path in AD["missingPaths"]:
   alive();item=wanted[path]
   payload=git("cat-file","blob",PLAN["sourceSHA"]+":"+path,limit=item["bytes"])
   assert len(payload)==item["bytes"] and hashlib.sha256(payload).hexdigest()==item["sha256"] and hashlib.sha1(("blob %d\0"%len(payload)).encode()+payload).hexdigest()==item["gitBlob"]
   pfd,leaf=parent_fd(path)
   try:
    try:os.stat(leaf,dir_fd=pfd,follow_symlinks=False)
    except FileNotFoundError:pass
    else:raise AssertionError("Target is no longer missing; no overwrite")
    fd2,leaf2=parent_fd(path)
    try:assert (os.fstat(fd2).st_dev,os.fstat(fd2).st_ino)==(os.fstat(pfd).st_dev,os.fstat(pfd).st_ino) and leaf2==leaf
    finally:os.close(fd2)
    save("RESTORE-%03d-INTENT.json"%(len(created)+1),{"atUTC":now(),"path":path,"gitBlob":item["gitBlob"],"sha256":item["sha256"],"bytes":item["bytes"],"mode":item["mode"],"exclusiveMissingLeaf":True})
    fd=os.open(leaf,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,int(item["mode"][-3:],8),dir_fd=pfd)
    created.append(str(source/path));R["sourceWrites"]=len(created)
    try:
     offset=0
     while offset<len(payload):
      alive();offset+=os.write(fd,payload[offset:offset+65536])
     os.fchmod(fd,int(item["mode"][-3:],8));os.fsync(fd)
     s=os.fstat(fd);assert s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size==item["bytes"]
    finally:os.close(fd)
    os.fsync(pfd)
   finally:os.close(pfd)
   assert allocation()<=new_cap
   v=os.statvfs(base);assert v.f_bavail*v.f_frsize>PLAN["bounds"]["operatingDiskBytes"]+AD["peerAdditionalBudgetBytes"]+max(0,new_cap-allocation())
  after=scan();R["after"]=after;assert after["allMatch"],"Full original710 source guard still fails"
  old_rows={x["path"]:x for x in before["rows"] if x["status"]=="MATCH"}
  assert all(row==old_rows[row["path"]] for row in after["rows"] if row["path"] in old_rows),"Existing exact files changed"
  R.update(outcome="MISSING_ONLY_RESTORED_AND_ALL710_VERIFIED",materializationPass=True,all710VerifiedAfterRepair=True)
 R["gitControlsAfter"]=git_controls();assert R["gitControlsAfter"]==R["gitControlsBefore"]
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 R["leaseAfter"]=lease_snapshot();assert R["leaseAfter"]==R["leaseBefore"]
 assert same(os.fstat(root_fd),Path(PLAN["sourcePath"]).lstat())
 assert hashlib.sha256(raw_leaf(PLAN["manifest"]["path"],235475)[0]).hexdigest()==PLAN["manifest"]["sha256"]
 assert hashlib.sha256(raw_leaf(PLAN["failure"]["resultPath"],262144)[0]).hexdigest()==PLAN["failure"]["resultSHA256"]
 R.update(existingGitControlsUnchanged=True,originalFailureUnchanged=True,manifestUnchanged=True,ownedAllocatedBytes=allocation())
except BaseException as exc:
 R.update(outcome="FAILED",materializationPass=False,error={"type":type(exc).__name__,"detail":str(exc)[:1500]},partialNewLeavesPreserved=created,automaticRepairRetry=False)
finally:
 if child is not None and child.poll() is None:
  try:R["finalOwnedStop"]=terminate_owned(child,child.pid,min(hard_end-10,time.monotonic()+10))
  except BaseException as exc:R["finalOwnedStopError"]=type(exc).__name__+": "+str(exc)
 release=[]
 for fd,p,original in reversed(locks):
  try:
   current=ident(os.fstat(fd));assert current==original and ident(p.lstat())==original
   fcntl.flock(fd,fcntl.LOCK_UN);release.append({"path":str(p),"identity":current,"released":True})
  except BaseException as exc:release.append({"path":str(p),"released":False,"error":str(exc)})
  finally:os.close(fd)
 if root_fd is not None:os.close(root_fd)
 R.update(endedAtUTC=now(),children=children,locksReleased=release,createdPaths=created,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,maximumReapedChildRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,maximumRSSIsSampledNotContinuous=True)
 if any(not x["released"] for x in release) or any(x["exitCode"] is None for x in children):R.update(outcome="HANDOFF_REQUIRED",materializationPass=False)
 if hard_end is not None and time.monotonic()>=hard_end:R.update(outcome="HANDOFF_REQUIRED",materializationPass=False,wholeDeadlineExceeded=True)
 receipt=None
 if ev is not None:
  try:receipt=save("RESULT.json",R)
  except BaseException as exc:R.update(outcome="HANDOFF_REQUIRED",materializationPass=False,persistenceError=str(exc)[:500])
 emit({"phase":"MATERIALIZATION_TERMINAL","outcome":R["outcome"],"mode":R["mode"],"identity":R.get("controllerIdentity"),"controllerPID":R["controllerPID"],"controllerPGID":R["controllerPGID"],"result":receipt,"sourceWrites":R["sourceWrites"],"materializationPass":R["materializationPass"],"physicalClosureRequired":True,"budgetsReleased":False,"error":R.get("error")})
sys.exit(0 if R["outcome"] in ("DIAGNOSTIC_COMPLETED","MISSING_ONLY_RESTORED_AND_ALL710_VERIFIED") else 1)
