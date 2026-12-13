"""Existing finite materialization caller bound only to one admitted control-manifest restore."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,time,datetime as dt,hashlib,base64,subprocess,select,signal,ctypes,errno,socket,stat,resource
PLAN=ROOT_FILL_MATERIALIZATION_PLAN
AD=ROOT_FILL_MATERIALIZATION_ADMISSION
FILES=ROOT_FILL_MATERIALIZATION_FILES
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


def compact(value):return json.dumps(value,sort_keys=True,separators=(",",":"))
def script(name):
 row=FILES[name];b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]==PLAN["controllerSHA256" if name=="MATERIALIZE.template.py" else "physicalSHA256"]
 return b.decode()
def slot(source,name,value):
 needle=name+"=ROOT_FILL_MATERIALIZATION_"+("PLAN" if name=="PLAN" else "ADMISSION" if name=="AD" else "PHYSICAL")
 assert source.splitlines().count(needle)==1
 return source.replace(needle,name+"=json.loads("+repr(compact(value))+")")
def bootstrap(source,label):
 b=source.encode();encoded=base64.b64encode(b).decode();h=hashlib.sha256(b).hexdigest()
 code="import sys;sys.dont_write_bytecode=True\nimport base64,hashlib\nb=base64.b64decode("+repr(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+repr(h)+"\nexec(compile(b,"+repr(label)+",'exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n"
 assert len(b)<131072 and len(code.encode())<131072
 return code,h
def stop(proc):
 actions=[]
 for sig,seconds in ((signal.SIGTERM,2),(signal.SIGKILL,2)):
  if proc.poll() is not None:break
  allowance=min(seconds,max(0,end-10-time.time()))
  if allowance<=0:break
  try:os.killpg(proc.pid,sig);actions.append(sig.name)
  except ProcessLookupError:pass
  try:proc.wait(timeout=allowance)
  except subprocess.TimeoutExpired:pass
 return {"signals":actions,"returncode":proc.poll()}
def collect(argv,deadline,limit,forward=False):
 proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(proc);entry={"pid":proc.pid,"pgid":proc.pid,"argvSHA256":hashlib.sha256(compact(argv).encode()).hexdigest(),"identity":None}
 print(compact({"phase":"DIRECT_CHILD_ENTRY","entry":entry,"atUTC":now()}),flush=True)
 out=bytearray();err=bytearray();forwarded=0
 try:
  entry["identity"]=process_identity(proc.pid)
  opened={proc.stdout:out,proc.stderr:err}
  while opened:
   assert time.time()<deadline,"Finite direct child deadline"
   ready,_,_=select.select(list(opened),[],[],min(.1,max(0,deadline-time.time())))
   for stream in ready:
    data=os.read(stream.fileno(),65536)
    if not data:del opened[stream];continue
    (out if stream is proc.stdout else err).extend(data)
    assert len(out)<=limit and len(err)<=32768,"Complete transport output cap"
    if forward and stream is proc.stdout:
     while True:
      stop_at=out.find(b"\n",forwarded)
      if stop_at<0:break
      line=bytes(out[forwarded:stop_at]);forwarded=stop_at+1
      assert len(line)<=8192
      print(line.decode("utf-8"),flush=True)
  proc.wait(timeout=max(.001,min(1,deadline-time.time())))
  return proc,entry,bytes(out),bytes(err)
 except BaseException as exc:
  info=stop(proc)
  failures.append({"phase":"DIRECT_CHILD_FAILURE","entry":entry,"error":type(exc).__name__+": "+str(exc),"ownedStop":info,"stdoutSHA256":hashlib.sha256(out).hexdigest(),"stderrSHA256":hashlib.sha256(err).hexdigest()})
  raise
 finally:
  proc.stdout.close();proc.stderr.close()
  print(compact({"phase":"DIRECT_CHILD_TERMINAL","entry":entry,"returncode":proc.poll(),"atUTC":now()}),flush=True)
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
def save(name,b):
 path=Path(PLAN["evidencePaths"][AD["mode"]]);assert path.is_dir() and not path.is_symlink() and path.stat().st_uid==501 and path.stat().st_gid==20
 assert "/" not in name and name not in (".","..")
 rows=list(path.iterdir());assert all(p.is_file() and not p.is_symlink() for p in rows)
 assert sum(p.stat().st_size for p in rows)+len(b)<=PLAN["bounds"]["metadataBytes"]
 used=combined_allocation(path,AD["upload"]["path"]);units=os.statvfs(path).f_frsize;assert 0<units<=65536
 assert used+((len(b)+units-1)//units+1)*units<=PLAN["bounds"]["restoreNEWBytes"]
 fd=os.open(str(path/name),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as f:os.fchown(f.fileno(),501,20);f.write(b);f.flush();os.fsync(f.fileno())
 assert combined_allocation(path,AD["upload"]["path"])<=PLAN["bounds"]["restoreNEWBytes"]
 return {"path":str(path/name),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def empty_group(pgid):
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True);lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
 b=(ctypes.c_int*256)();ctypes.set_errno(0);n=lib.proc_listpids(2,pgid,ctypes.byref(b),ctypes.sizeof(b));err=ctypes.get_errno()
 assert err==0 and 0<=n<1024 and n%4==0
 return {"pgid":pgid,"returnBytes":n,"errno":err,"empty":n==0,"atUTC":now()}
end=dt.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
procs=[];failures=[];physical=None;raw_physical=None;terminal=None;observations=[];error=None;worker_entry=None
aggregate={"schema":"NotebookFrozen57ManifestRestoreDirectClosure.v1","outcome":"HANDOFF_REQUIRED","budgetsReleased":False,"sourceQualified":False,"manifestRestored":False,"originalArchiveFullQualified":False,"automaticRetry":False,"automaticSuccessor":False,"providerNaturalTerminalRequired":True}
try:
 assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
 assert AD["authorized"] is True and AD["mode"]=="restore-manifest" and AD["rootAuthority"]==PLAN["requiredRootAuthority"]
 assert 0<end-time.time()<=120 and end-dt.datetime.fromisoformat(AD["createdAtUTC"]).timestamp()==120 and end<=dt.datetime.fromisoformat(AD["MainWindowDeadlineUTC"]).timestamp()
 if os.getpgrp()!=os.getpid():os.setsid()
 aggregate["providerIdentity"]=process_identity(os.getpid())
 print(compact({"phase":"DIRECT_MATERIALIZATION_PROVIDER_ENTRY","identity":aggregate["providerIdentity"],"atUTC":now(),"absoluteDeadlineUTC":AD["absoluteDeadlineUTC"]}),flush=True)
 worker=slot(slot(script("MATERIALIZE.template.py"),"PLAN",PLAN),"AD",AD)
 code,worker_sha=bootstrap(worker,"<Notebook frozen57 materialization>")
 argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/python3","-B","-c",code]
 assert all(len(a.encode())<131072 for a in argv)
 q,worker_entry,stdout,stderr=collect(argv,end-10,PLAN["bounds"]["stdoutBytes"],forward=True)
 records=[]
 for line in stdout.splitlines():
  try:records.append(json.loads(line))
  except (ValueError,UnicodeDecodeError):pass
 terms=[x for x in records if x.get("phase")=="MATERIALIZATION_TERMINAL"];assert len(terms)==1
 terminal=terms[0];aggregate.update(workerReturncode=q.returncode,workerTerminal=terminal,workerEntry=worker_entry,workerExecutedSHA256=worker_sha,workerStdoutSHA256=hashlib.sha256(stdout).hexdigest(),workerStderrSHA256=hashlib.sha256(stderr).hexdigest())
 try:
  save("WORKER-STDOUT.log",stdout);save("WORKER-STDERR.log",stderr);save("EXECUTED-DIRECT.py",ACTUAL_SOURCE);save("EXECUTED-WORKER.py",worker.encode())
 except BaseException as exc:failures.append({"persistenceBeforePhysical":str(exc)})
 assert terminal["result"] and terminal["result"]["path"]==PLAN["evidencePaths"][AD["mode"]]+"/RESULT.json"
 req={"mode":AD["mode"],"deadlineEpoch":min(end-1,time.time()+10),"workerTerminalObserved":q.returncode is not None,"workerReturncode":q.returncode,"controllerPID":terminal["controllerPID"],"controllerPGID":terminal["controllerPGID"],"launcherPID":q.pid,"launcherPGID":q.pid,"resultSHA256":terminal["result"]["sha256"],"uploadPath":AD["upload"]["path"]}
 phy=slot(slot(script("PHYSICAL.template.py"),"PLAN",PLAN),"REQUEST",req);pcode,psha=bootstrap(phy,"<Notebook frozen57 independent physical>")
 pq,pe,pout,perr=collect(["/usr/bin/python3","-B","-c",pcode],end-1,262144)
 records=[]
 for line in pout.splitlines():
  try:records.append(json.loads(line))
  except (ValueError,UnicodeDecodeError):pass
 pts=[x for x in records if x.get("phase")=="MATERIALIZATION_PHYSICAL_TERMINAL"];assert len(pts)==1
 pt=pts[0];raw_physical=base64.b64decode(pt["rawPhysicalBase64"],validate=True);physical=json.loads(raw_physical)
 assert hashlib.sha256(raw_physical).hexdigest()==pt["sha256"] and pt["path"]==PLAN["evidencePaths"][AD["mode"]]+"/PHYSICAL-CLOSURE.json"
 aggregate.update(physicalReturncode=pq.returncode,physicalEntry=pe,physicalExecutedSHA256=psha,physicalSHA256=pt["sha256"],physicalPath=pt["path"])
 try:save("PHYSICAL-STDOUT.log",pout);save("PHYSICAL-STDERR.log",perr)
 except BaseException as exc:failures.append({"persistenceAfterPhysical":str(exc)})
 for i in range(2):
  assert time.time()<end
  rows=[empty_group(x.pid) for x in procs];observations.append({"atUTC":now(),"groups":rows,"directChildrenReaped":all(x.poll() is not None for x in procs)})
  if i==0:time.sleep(min(.25,max(0,end-time.time())))
 full=pq.returncode==0 and physical["outcome"]=="FULL_KNOWN_OPERATION_RETURN" and len(observations)==2 and all(o["directChildrenReaped"] and all(r["empty"] for r in o["groups"]) for o in observations)
 aggregate.update(outcome="FULL" if full else "HANDOFF_REQUIRED",sourceQualified=False,manifestRestored=bool(full and physical["manifestRestored"]))
except BaseException as exc:error={"type":type(exc).__name__,"detail":str(exc)[:1000]}
finally:
 for proc in procs:
  if proc.poll() is None:
   try:failures.append({"finalOwnedStop":stop(proc),"pid":proc.pid})
   except BaseException as exc:failures.append({"finalOwnedStopError":str(exc)})
 if error is not None:aggregate.update(outcome="HANDOFF_REQUIRED",error=error,sourceQualified=False,manifestRestored=False)
 aggregate.update(atUTC=now(),observations=observations,failures=failures,wholeDeadlineUTC=AD["absoluteDeadlineUTC"],withinWholeDeadline=time.time()<end,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 if not aggregate["withinWholeDeadline"] or failures:aggregate.update(outcome="HANDOFF_REQUIRED",sourceQualified=False,manifestRestored=False)
 if terminal and physical:
  assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=PLAN["bounds"]["ownRAMBytes"]
 raw=(json.dumps(aggregate,indent=2,sort_keys=True)+"\n").encode();receipt=None
 try:receipt=save("DIRECT-CLOSURE.json",raw)
 except BaseException as exc:
  aggregate.update(outcome="HANDOFF_REQUIRED",sourceQualified=False,manifestRestored=False,persistenceError=str(exc)[:500]);raw=(json.dumps(aggregate,indent=2,sort_keys=True)+"\n").encode()
 print(compact({"phase":"DIRECT_MATERIALIZATION_TERMINAL","outcome":aggregate["outcome"],"receipt":receipt,"rawAggregateBase64":base64.b64encode(raw).decode(),"providerNaturalTerminalRequired":True,"budgetsReleased":False}),flush=True)
sys.exit(0 if aggregate["outcome"]=="FULL" else 1)
