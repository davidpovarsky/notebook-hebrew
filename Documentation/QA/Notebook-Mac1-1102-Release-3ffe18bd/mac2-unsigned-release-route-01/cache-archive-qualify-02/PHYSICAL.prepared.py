# Independent post-terminal read of only the exact recorded producer identities and locks.
from pathlib import Path
import os,sys,json,time,datetime,hashlib,subprocess,fcntl,socket,stat,ctypes,errno
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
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
def recorded_kernel_presence(pids,groups,allowance,deadline):
 start=time.monotonic();limit=start+min(allowance,deadline-time.time())
 def check():
  assert time.time()<deadline and time.monotonic()<limit,"Recorded-scope kernel observation exceeded original allowance"
 check()
 assert ctypes.sizeof(ProcBSDInfo)==136 and ProcBSDInfo.pid.offset==12 and ProcBSDInfo.pgid.offset==100 and ProcBSDInfo.start_sec.offset==120
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
 proof={"method":"LIBPROC_EXACT_RECORDED_PID_OR_PGRP","pidFlavor":3,"pidArgument":1,"groupType":2,"includesZombies":True,"groupBufferBytes":1024,"pidQueries":[],"groupQueries":[]}
 def query(pid):
  check();old=process_identity(pid);info=ProcBSDInfo();ctypes.set_errno(0)
  n=lib.proc_pidinfo(pid,3,1,ctypes.byref(info),136);err=ctypes.get_errno();check()
  evidence={"id":pid,"returnBytes":n,"errno":err,"originalIdentityAbsent":old is None}
  if n==0 and err==errno.ESRCH and old is None:return None,evidence
  assert n==136 and err==0 and info.pid==pid,"Invalid or unavailable PID observation"
  current={"pid":int(info.pid),"ppid":int(info.ppid),"pgid":int(info.pgid),"birth":[int(info.start_sec),int(info.start_usec)]}
  assert old is None or current==old,"PID identity raced during observation"
  return current,evidence
 me,self_proof=query(os.getpid());assert me and not self_proof["originalIdentityAbsent"] and me["pid"]==os.getpid() and me["pgid"]==os.getpgrp()
 proof["observerIdentityVerified"]=True
 rows=[]
 for pid in sorted(pids):
  assert type(pid) is int and pid>1
  current,evidence=query(pid);proof["pidQueries"].append(evidence)
  if current is not None:rows.append({"pid":pid,"ppid":current["ppid"],"pgid":current["pgid"],"executable":None})
 for pgid in sorted(groups):
  assert type(pgid) is int and pgid>1
  check();buf=(ctypes.c_int*256)();ctypes.set_errno(0)
  n=lib.proc_listpids(2,pgid,ctypes.byref(buf),1024);err=ctypes.get_errno();check()
  assert err==0 and 0<=n<1024 and n%4==0,"Invalid, unavailable or saturated group observation"
  members=list(buf[:n//4]);assert all(x>0 for x in members) and len(set(members))==len(members)
  proof["groupQueries"].append({"id":pgid,"returnBytes":n,"errno":err,"memberCount":len(members)})
  for pid in members:rows.append({"pid":pid,"ppid":None,"pgid":pgid,"executable":None})
 check();proof.update(complete=True,elapsedSeconds=time.monotonic()-start)
 return rows,proof

P=Path(REQUEST["root"]);end=REQUEST["deadlineEpoch"]
assert os.getuid()==0 and socket.gethostname()==REQUEST["hostname"]
def remaining(cap=3):
 r=end-time.time();assert r>0,"Closure deadline exhausted";return min(r,cap)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ev=P/"ios-cache-archive-qualify-02";rp=ev/"RESULT.json"
result=json.loads(rp.read_bytes());assert sha(rp)==REQUEST["resultSHA256"]
pids={result["controllerPID"],REQUEST["launcherPID"],REQUEST["childPID"]}
groups={result["controllerPGID"],REQUEST["launcherPGID"],REQUEST["childPGID"]}
for g in result.get("groups",[]):pids.add(g["pid"]);groups.add(g["pgid"])
observations=[]
for iteration in range(2):
 item={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pids":[],"groups":[],"locks":[]}
 allowance=remaining()
 try:
  rows,kernel=recorded_kernel_presence(pids,groups,allowance,end);available=True
  item["kernelObservation"]=kernel
 except Exception as exc:
  available=False;rows=[];item["kernelObservation"]={"complete":False,"error":type(exc).__name__+": "+str(exc)[:1000]}
 for value in sorted(pids):item["pids"].append({"id":value,"available":available,"absent":available and not any(r["pid"]==value for r in rows)})
 for value in sorted(groups):item["groups"].append({"id":value,"available":available,"absent":available and not any(r["pgid"]==value for r in rows)})
 item["remainingRecordedOwnedRows"]=rows
 for name in result.get("lockPaths",[]):
  p=Path(name);assert p.is_file() and not p.is_symlink()
  assert p.stat().st_uid==501 and p.stat().st_gid==20
  with p.open("rb") as f:
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN);free=True
   except BlockingIOError:free=False
  item["locks"].append({"path":name,"free":free})
 observations.append(item)
 if iteration==0:
  assert remaining(3)>2;time.sleep(2)
full=all(x["available"] and x["absent"] for o in observations for k in ("pids","groups") for x in o[k]) and all(x["free"] for o in observations for x in o["locks"])
record={"outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"resultSHA256":REQUEST["resultSHA256"],"sourceSHA":result["sourceSHA"],"observations":observations,"noForeignSignals":True,"freeBytes":os.statvfs("/System/Volumes/Data").f_bavail*os.statvfs("/System/Volumes/Data").f_frsize,"retainedBytesNotFreed":True}
q=ev/"PHYSICAL-CLOSURE.json";assert not os.path.lexists(q)
b=(json.dumps(record,indent=2)+"\n").encode()
with q.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","outcome":record["outcome"],"path":str(q),"sha256":hashlib.sha256(b).hexdigest(),"record":record}),flush=True)
sys.exit(0 if full else 1)
