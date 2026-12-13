"""Existing materialization closure, bound to one manifest restoration; no product-source acceptance."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,time,datetime as dt,hashlib,stat,ctypes,errno,fcntl,socket,resource,base64
PLAN=ROOT_FILL_MATERIALIZATION_PLAN
REQUEST=ROOT_FILL_MATERIALIZATION_PHYSICAL
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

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


end=REQUEST["deadlineEpoch"]
def left():
 assert time.time()<end,"Original whole deadline exhausted"
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=PLAN["bounds"]["ownRAMBytes"]
def read(path,limit):
 left();p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_gid==20 and s.st_size<=limit
 fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
  out=bytearray()
  while True:
   left();b=os.read(fd,min(65536,limit+1-len(out)))
   if not b:break
   out.extend(b);assert len(out)<=limit
  after=os.fstat(fd);path_after=p.lstat()
  assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)==(path_after.st_dev,path_after.st_ino,path_after.st_size,path_after.st_mtime_ns,path_after.st_ctime_ns)
  return bytes(out)
 finally:os.close(fd)
def lease():
 p=Path(PLAN["leasePath"])
 try:b=read(p,262144)
 except FileNotFoundError:return {"exists":False}
 j=json.loads(b);assert all(j.get(k)==v for k,v in PLAN["cachePlan"].items())
 assert j.get("state")=="finished"
 rows=[]
 for k in ("pid","child_pid"):
  pid=j.get(k);assert type(pid) is int and pid>1
  rows.append({"field":k,"pid":pid,"identity":process_identity(pid)})
 assert all(x["identity"] is None for x in rows)
 return {"exists":True,"sha256":hashlib.sha256(b).hexdigest(),"state":j["state"],"recordedProcesses":rows}
def sample(pids,groups):
 left();q={"atUTC":now(),"pids":[],"groups":[],"locks":[],"complete":False}
 for pid in sorted(pids):
  left();info=ProcBSDInfo();ctypes.set_errno(0);n=lib.proc_pidinfo(pid,3,1,ctypes.byref(info),ctypes.sizeof(info));err=ctypes.get_errno()
  assert (n==0 and err==errno.ESRCH) or (n==136 and err==0 and info.pid==pid),"Unknown PID query"
  q["pids"].append({"pid":pid,"returnBytes":n,"errno":err,"absent":n==0,"includesZombies":True})
 for pgid in sorted(groups):
  left();buf=(ctypes.c_int*256)();ctypes.set_errno(0);n=lib.proc_listpids(2,pgid,ctypes.byref(buf),ctypes.sizeof(buf));err=ctypes.get_errno()
  assert err==0 and 0<=n<ctypes.sizeof(buf) and n%4==0,"Unknown/saturated group query"
  members=list(buf[:n//4]);assert all(x>0 for x in members) and len(set(members))==len(members)
  q["groups"].append({"pgid":pgid,"returnBytes":n,"errno":err,"empty":n==0,"members":members,"includesZombies":True})
 for path in PLAN["locks"]:
  p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_gid==20
  fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
  try:
   assert os.fstat(fd).st_ino==s.st_ino and os.fstat(fd).st_dev==s.st_dev
   free=False
   try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);free=True;fcntl.flock(fd,fcntl.LOCK_UN)
   except BlockingIOError:pass
   assert p.lstat().st_ino==s.st_ino and p.lstat().st_dev==s.st_dev
   q["locks"].append({"path":path,"free":free,"device":s.st_dev,"inode":s.st_ino})
  finally:os.close(fd)
 q["lease"]=lease();q["complete"]=True;q["finishedAtUTC"]=now()
 q["emptyAndFree"]=all(x["absent"] for x in q["pids"]) and all(x["empty"] for x in q["groups"]) and all(x["free"] for x in q["locks"])
 return q
def combined_allocation(ev,upload_path):
 total=0;count=0;todo=[ev]
 while todo:
  p=todo.pop();s=p.lstat();count+=1
  assert count<=4096 and not stat.S_ISLNK(s.st_mode)
  assert s.st_uid==501 and s.st_gid==20 and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode))
  if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
  total+=s.st_blocks*512
  if stat.S_ISDIR(s.st_mode):todo.extend(p.iterdir())
 for path in (upload_path,PLAN["manifest"]["path"]):
  try:s=Path(path).lstat()
  except FileNotFoundError:
   assert path==PLAN["manifest"]["path"];continue
  assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_nlink==1
  total+=s.st_blocks*512
 return total
record={"schema":"NotebookFrozen57ManifestRestoreIndependentReturn.v1","outcome":"HANDOFF_REQUIRED","sourceSHA":PLAN["sourceSHA"],"observations":[],"sourceQualified":False,"manifestRestored":False,"sourceWritesByObserver":0,"originalArchiveFullQualified":False,"globalClosureClaim":False,"budgetsReleased":False,"providerNaturalTerminalRequired":True,"newChildren":0}
try:
 assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
 assert REQUEST["workerTerminalObserved"] is True and type(REQUEST["workerReturncode"]) is int
 assert REQUEST["mode"]=="restore-manifest"
 ev=Path(PLAN["evidencePaths"][REQUEST["mode"]]);raw=read(ev/"RESULT.json",PLAN["bounds"]["reportBytes"])
 assert hashlib.sha256(raw).hexdigest()==REQUEST["resultSHA256"];r=json.loads(raw)
 assert r["schema"]=="NotebookFrozen57ManifestRestoreResult.v1" and r["sourceSHA"]==PLAN["sourceSHA"] and r["sourceManifestSHA256"]==PLAN["manifest"]["sha256"] and r["mode"]==REQUEST["mode"]
 assert r["controllerPID"]==REQUEST["controllerPID"] and r["controllerPGID"]==REQUEST["controllerPGID"]
 pids={r["controllerPID"],REQUEST["launcherPID"]};groups={r["controllerPGID"],REQUEST["launcherPGID"]}
 for child in r["children"]:
  assert type(child["pid"]) is int and child["pgid"]==child["pid"] and type(child["exitCode"]) is int
  pids.add(child["pid"]);groups.add(child["pgid"])
 assert all(type(x) is int and x>1 for x in pids|groups)
 assert r["buildInvoked"] is False and r["ArchiveInvoked"] is False and r["GitIndexConfigSparseRefWrites"] is False and r["sourceDeletion"] is False
 assert r["sourceWrites"]==0 and r["controlManifestWrites"] in (0,1) and r["all710VerifiedAfterRepair"] is False
 payload_qualified=False
 if r["manifestRestored"]:
  assert r["outcome"]=="EXACT_CONTROL_MANIFEST_RESTORED" and r["controlManifestWrites"]==1 and r["createdPaths"]==[PLAN["manifest"]["path"]]
  assert r["existingGitControlsUnchanged"] and r["sourceRootUnchanged"] and r["originalFailureUnchanged"] and r["uploadUnchanged"] and r["parentFsyncCompleted"]
  target=Path(PLAN["manifest"]["path"]);b=read(target,235475);s=target.lstat()
  assert len(b)==235475 and hashlib.sha256(b).hexdigest()==PLAN["manifest"]["sha256"] and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
  observed={"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
  assert observed==r["restored"]["identity"] and r["restored"]["path"]==str(target) and r["restored"]["sha256"]==PLAN["manifest"]["sha256"]
  payload_qualified=True
 assert ctypes.sizeof(ProcBSDInfo)==136
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
 me=process_identity(os.getpid());assert me
 for i in range(2):
  record["observations"].append(sample(pids,groups))
  if i==0:
   assert end-time.time()>2;time.sleep(2)
 left()
 complete=all(x["complete"] and x["emptyAndFree"] for x in record["observations"])
 assert record["observations"][0]["lease"]==record["observations"][1]["lease"],"Lease changed during independent observations"
 record.update(outcome="FULL_KNOWN_OPERATION_RETURN" if complete else "HANDOFF_REQUIRED",resultSHA256=REQUEST["resultSHA256"],workerReturncode=REQUEST["workerReturncode"],completeRecordedInventory=True,recordedPIDs=sorted(pids),recordedPGIDs=sorted(groups),workerOutcome=r["outcome"],manifestRestored=bool(complete and REQUEST["workerReturncode"]==0 and payload_qualified),sourceQualified=False,sourceWrites=0,controlManifestWrites=r["controlManifestWrites"],observerIdentity=me)
except BaseException as exc:record["error"]={"type":type(exc).__name__,"detail":str(exc)[:1000]}
record["atUTC"]=now()
raw=(json.dumps(record,indent=2,sort_keys=True)+"\n").encode();assert len(raw)<=131072
path=None
try:
 left();ev=Path(PLAN["evidencePaths"][REQUEST["mode"]]);p=ev/"PHYSICAL-CLOSURE.json"
 assert ev.is_dir() and not ev.is_symlink() and ev.stat().st_uid==501 and ev.stat().st_gid==20
 current=sum(x.stat().st_size for x in ev.iterdir() if x.is_file());assert current+len(raw)<=PLAN["bounds"]["metadataBytes"]
 used=combined_allocation(ev,REQUEST["uploadPath"]);units=os.statvfs(ev).f_frsize;assert 0<units<=65536
 assert used+((len(raw)+units-1)//units+1)*units<=PLAN["bounds"]["restoreNEWBytes"]
 fd=os.open(str(p),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as f:os.fchown(f.fileno(),501,20);f.write(raw);f.flush();os.fsync(f.fileno())
 assert combined_allocation(ev,REQUEST["uploadPath"])<=PLAN["bounds"]["restoreNEWBytes"]
 path=str(p)
except BaseException as exc:
 record.update(outcome="HANDOFF_REQUIRED",persistenceError=type(exc).__name__+": "+str(exc)[:500],sourceQualified=False,manifestRestored=False)
 raw=(json.dumps(record,indent=2,sort_keys=True)+"\n").encode()
print(json.dumps({"phase":"MATERIALIZATION_PHYSICAL_TERMINAL","outcome":record["outcome"],"path":path,"sha256":hashlib.sha256(raw).hexdigest() if path else None,"rawPhysicalBase64":base64.b64encode(raw).decode(),"budgetsReleased":False,"providerNaturalTerminalRequired":True}),flush=True)
sys.exit(0 if record["outcome"]=="FULL_KNOWN_OPERATION_RETURN" and path else 1)
