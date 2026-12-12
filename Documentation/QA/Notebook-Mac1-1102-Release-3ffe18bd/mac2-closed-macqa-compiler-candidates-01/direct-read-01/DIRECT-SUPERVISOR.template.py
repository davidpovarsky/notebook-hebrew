"""Separate direct-Mac transport for exact original81dd five-cache read controls."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil
import socket,stat,re,ctypes,errno,io
sys.dont_write_bytecode=True
MODE="read"
AD=ROOT_DIRECT_FILL_ADMISSION
CFG_BYTES=ROOT_DIRECT_FILL_BINDING_BYTES
FILES=ROOT_DIRECT_FILL_READ_FILES
TEMPLATES=ROOT_DIRECT_FILL_ORIGINAL_CONTROLS
PLAN=ROOT_DIRECT_FILL_PLAN
cfg=json.loads(CFG_BYTES);ad=AD
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
# Original worker ends at end-20; original operator tail can use eight seconds, leaving twelve for independent closure.
active=end-12
ev=Path(PLAN["providerEvidencePath"])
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


def metadata(args,cap=4):
 allowance=min(cap,active-time.time());assert allowance>0
 q=subprocess.run(args,capture_output=True,text=True,timeout=allowance)
 a=q.stdout.encode();b=q.stderr.encode()
 limit=PLAN["psOutputCapBytes"] if args==["/bin/ps","-axo","pid=,ppid=,pgid=,comm="] else 262144
 summary={"command":args[0],"returncode":q.returncode,"stdoutBytes":len(a),"stderrBytes":len(b),"stdoutRowCount":len(q.stdout.splitlines()),"stdoutSHA256":hashlib.sha256(a).hexdigest(),"stderrSHA256":hashlib.sha256(b).hexdigest(),"limitBytes":limit}
 assert q.returncode==0 and len(a)+len(b)<=limit,summary
 return q.stdout
def footprint(final=False):
 total=0;count=0
 for root in (ev,Path(cfg["evidenceRoot"])):
  if not os.path.lexists(root):continue
  pending=[root]
  while pending:
   p=pending.pop();s=p.lstat();count+=1
   assert count<=1000 and not stat.S_ISLNK(s.st_mode)
   assert stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)
   if final:assert s.st_uid==501 and s.st_gid==20
   if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
   total+=s.st_blocks*512
   if stat.S_ISDIR(s.st_mode):pending.extend(p.iterdir())
 return total
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==cfg["hostname"]==PLAN["hostname"]
assert ad["rootAllocationConfirmed"] is True and ad["executionBindingSHA256"]==hashlib.sha256(CFG_BYTES).hexdigest()==PLAN["executionBindingSHA256"]
assert ad["owner"]==cfg["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["sourceSHA"]==cfg["sourceSHA"]==PLAN["sourceSHA"]
assert ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["MainCoordinatedReadWindowReference"]
assert ad["peerJoinReference"] and isinstance(ad["peerScopes"],list)
assert ad["directProvider"] is True and ad["GCPWrites"] is False
assert ad["directPhaseIdentity"]==PLAN["phaseIdentity"]=="macqa-typed-caches-direct-read-01"
assert ad["phase"]=="macqa-typed-cache-read" and MODE=="read"
assert 20<end-time.time()<=60 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
for name in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):
 assert type(ad[name]) is int and ad[name]>=536870912
assert cfg["wholeSeconds"]==PLAN["read"]["wholeSeconds"]==60 and cfg["activeSeconds"]==PLAN["read"]["activeSeconds"]==40 and cfg["closureSeconds"]==PLAN["read"]["closureReserveSeconds"]==20
assert PLAN["read"]["newDiskForecastBytes"]==PLAN["aggregateMacNewBytes"]==16777216 and PLAN["read"]["ownRAMForecastBytes"]==268435456
assert ad["operatingDiskMarginBytes"]==PLAN["read"]["operatingDiskMarginBytes"]==6442450944
assert ad["operatingRAMMarginBytes"]==PLAN["read"]["operatingRAMMarginBytes"]==2684354560
assert cfg["evidenceRoot"]==PLAN["originalEvidencePath"] and cfg["literalTargets"]==PLAN["literalTargets"]
assert cfg["lockPaths"]==PLAN["lockPaths"] and cfg["leasePath"]==PLAN["leasePath"] and cfg["leaseSHA256"]==PLAN["leaseSHA256"]
assert not os.path.lexists(ev) and ev.parent.is_dir() and ev.parent.stat().st_uid==501 and ev.parent.stat().st_gid==20
for p in [ev.parent,*ev.parent.parents]:assert p.is_dir() and not p.is_symlink()
assert not os.path.lexists(cfg["evidenceRoot"]) and ev.parent==Path(cfg["evidenceRoot"]).parent and ev!=Path(cfg["evidenceRoot"])
read_files={}
for name,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True);want=cfg["readFiles"][name]
 assert Path(name).name==name and len(b)==row["bytes"]==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
 read_files[name]=row
assert set(read_files)=={"WORKER.py","PLAN.prepared.json"} and sum(x["bytes"] for x in read_files.values())<32768
assert ad["planSHA256"]==cfg["readFiles"]["PLAN.prepared.json"]["sha256"]==PLAN["originalReadPlanSHA256"]
template={}
for name,row in TEMPLATES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["originalControls"][name]==cfg["controls"][name]
 template[name]=b.decode()
assert set(template)=={"OPERATOR.template.py","PHYSICAL.template.py"}
if os.getpgrp()!=os.getpid():os.setsid()
provider_identity=process_identity(os.getpid())
assert provider_identity and provider_identity["pid"]==provider_identity["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider_identity,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"phaseIdentity":PLAN["phaseIdentity"]}),flush=True)
capacity=int(metadata(["/usr/sbin/sysctl","-n","hw.memsize"]))
pressure=int(metadata(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
memory=metadata(["/usr/bin/memory_pressure","-Q"])
match=re.search(r"System-wide memory free percentage:\s*(\d+)%",memory);assert match
available=capacity*int(match.group(1))//100
v=os.statvfs(ev.parent);free=v.f_bavail*v.f_frsize
need_disk=PLAN["read"]["newDiskForecastBytes"]+ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]
need_ram=PLAN["read"]["ownRAMForecastBytes"]+ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]
assert free>=need_disk and available>=need_ram and pressure<4,("Current direct-read capacity refusal",free,need_disk,available,need_ram,pressure)
rows=metadata(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="]).splitlines()
heavy=[x for x in rows if Path(x.split(None,3)[-1]).name in ("xcodebuild","swift-frontend","clang","xctest")]
assert not heavy,("Original named producer veto",heavy)
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
cfg["_sha256"]=hashlib.sha256(CFG_BYTES).hexdigest()
remote=template["OPERATOR.template.py"]
remote=remote.replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(ad)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
remote=remote.replace("FILES=ROOT_FILL_SMALL_FILES","FILES="+repr(read_files))
assert "ROOT_FILL_" not in remote and len(remote.encode())<120000
# New transport records remain in bounded memory until both original children return.
# The original operator alone creates its unchanged native evidence tree.
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];entry={};terminal={};mac_closure={};local=[]
pending_records={};log_buffers={}
start=time.monotonic()
def used():return sum(len(b) for b in pending_records.values())+sum(f.getbuffer().nbytes for f in log_buffers.values())
def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert Path(name).name==name and name not in pending_records
 assert isinstance(b,bytes) and used()+len(b)<=limit,"Original bounded transport metadata, deferred in memory"
 pending_records[name]=b
 return hashlib.sha256(b).hexdigest()
def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)
def phaseargv(code):
 return ["/usr/bin/python3","-c",code]
def jsonlines(path):
 found=[]
 for b in (log_buffers[path.name].getvalue() if path.name in log_buffers else pending_records[path.name]).splitlines():
  try:found.append(json.loads(b))
  except (UnicodeDecodeError,json.JSONDecodeError):pass
 return found
def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass
save("ADMISSION.actual.json",(json.dumps(ad,indent=2,sort_keys=True)+"\n").encode())
save("EXECUTION-BINDING.json",CFG_BYTES)
save("PLAN.direct.json",(json.dumps(PLAN,indent=2,sort_keys=True)+"\n").encode())
assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<196608
save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
persist("PROVIDER-ENTRY.json",{"at":now(),"identity":provider_identity,"freeBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram,"pressure":pressure,"noGCPWrites":True})
save("REMOTE.actual.py",remote.encode())
result={"outcome":"FAILED","mode":MODE,"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"automaticSuccessor":False,"noResidentArchive":True,"physicalClosureRequired":True}
p=None
try:
 out=io.BytesIO();err=io.BytesIO();handles.extend((out,err))
 log_buffers.update({"STDOUT.log":out,"STDERR.log":err})
 remaining(work=True)
 p=subprocess.Popen(phaseargv(remote),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(p)
 child_identity=process_identity(p.pid);assert child_identity and child_identity["pid"]==child_identity["pgid"]==p.pid and child_identity["ppid"]==os.getpid()
 persist("OPERATOR-PROCESS.json",{"at":now(),"identity":child_identity,"mode":MODE})
 print(json.dumps({"phase":"DIRECT_READ_CHILD_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():out,p.stderr.fileno():err}
 while streams or p.poll() is None:
  allowance=remaining(work=True)
  assert footprint()<=PLAN["aggregateMacNewBytes"],"Original aggregate Mac NEW cap"
  v=os.statvfs(ev.parent);assert v.f_bavail*v.f_frsize>=ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"],"Original Mac retained OS/peer floor"
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,65536)
   if b:
    assert used()+len(b)<=CAP-RESERVE,"Original metadata cap, now retained on Mac"
    streams[fd].write(b)
   else:del streams[fd]
 rows=jsonlines(ev/"STDERR.log")+jsonlines(ev/"STDOUT.log")
 roots=[r for r in rows if r.get("phase")=="ROOT_READ_ENTRY"]
 assert len(roots)==1;entry=roots[0]
 assert entry["rootPID"]==p.pid and entry["rootPGID"]==p.pid
 terms=[r for r in rows if r.get("phase")=="READ_TERMINAL"];assert len(terms)==1;terminal=terms[0]
 result["remoteResultOutcome"]=terminal["outcome"]
 result.update(outcome="ORIGINAL_ROUTE_TERMINAL",rootEntry=entry,remoteTerminal=terminal,operatorExitCode=p.returncode)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc)[:2000],remoteOutcomeUncertain=p is not None)
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for name in list(log_buffers):
  f=log_buffers.pop(name);body=f.getvalue();f.close();save(name,body)
 result.update(transportEndedAt=now(),elapsedSeconds=time.monotonic()-start,operatorExitCode=p.poll() if p is not None else None)
 try:persist("TRANSPORT-RESULT.json",result,terminal=True)
 except BaseException as exc:
  result["transportPersistenceError"]=type(exc).__name__+": "+str(exc)[:2000]
  print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","error":result["transportPersistenceError"]}),flush=True)
# A transport failure never skips this independent closure attempt.
try:
 assert p is not None and p.poll() is not None
 rows=jsonlines(ev/"STDERR.log")+jsonlines(ev/"STDOUT.log")
 roots=[r for r in rows if r.get("phase")=="ROOT_READ_ENTRY"]
 assert len(roots)==1;root=roots[0]
 request={"mode":MODE,"deadlineEpoch":end-2,"phaseDeadlineEpoch":end,"rootPID":root["rootPID"],"rootPGID":root["rootPGID"],"rootTerminalObserved":p.poll() is not None,"remoteNaturalExit":p.returncode}
 terms=[r for r in rows if r.get("phase")=="READ_TERMINAL"];assert len(terms)==1
 request["resultSHA256"]=terms[0]["resultSHA256"];request["wrapperSHA256"]=terms[0]["wrapperSHA256"]
 assert request["resultSHA256"] and request["wrapperSHA256"],"Missing terminal inventory requires handoff"
 physical=template["PHYSICAL.template.py"].replace("REQUEST=ROOT_FILL_PHYSICAL_REQUEST","REQUEST="+repr(request)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
 assert "ROOT_FILL_" not in physical
 allowance=end-time.time()-2;assert allowance>6
 cp=subprocess.Popen(phaseargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:
  identity=process_identity(cp.pid);assert identity and identity["pid"]==identity["pgid"]==cp.pid and identity["ppid"]==os.getpid()
  persist("PHYSICAL-PROCESS.json",{"at":now(),"identity":identity})
  a,b=cp.communicate(timeout=allowance)
 except BaseException:
  stop_local(cp);raise
 assert len(a)<=8*1024**2 and len(b)<=128*1024,"Physical metadata exceeded bound"
 save("PHYSICAL-STDERR.log",b)
 save("PHYSICAL-STDOUT.log",a)
 j=json.loads(a)
 assert j["phase"]=="PHYSICAL_TERMINAL"
 rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True);raww=base64.b64decode(j.pop("rawWrapperBase64"),validate=True)
 assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"] and hashlib.sha256(raww).hexdigest()==j["wrapperSHA256"]
 save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr);save("WRAPPER-RESULT.mac-raw.json",raww)
 mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
 assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:
 mac_closure.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
 for iteration in range(2):
  allowance=remaining(1)
  q=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],text=True,capture_output=True,timeout=allowance)
  a=q.stdout.encode();b=q.stderr.encode();limit=PLAN["psOutputCapBytes"]
  summary={"command":"/bin/ps","returncode":q.returncode,"stdoutBytes":len(a),"stderrBytes":len(b),"stdoutRowCount":len(q.stdout.splitlines()),"stdoutSHA256":hashlib.sha256(a).hexdigest(),"stderrSHA256":hashlib.sha256(b).hexdigest(),"limitBytes":limit}
  assert q.returncode==0 and len(a)+len(b)<=limit,summary
  rows=[]
  if q.returncode==0:
   for line in q.stdout.splitlines():
    f=line.split(None,3)
    if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
  local.append({"at":now(),"available":q.returncode==0,"remainingRecordedOwnedRows":rows})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
allocation={"limitBytes":PLAN["aggregateMacNewBytes"],"withinLimit":False,"transportDeferredUntilOriginalClosure":True}
try:
 unit=os.statvfs(ev.parent).f_frsize;assert unit>0
 allocation["observedNativeAllocatedBytes"]=footprint(final=True)
 allocation["pendingTransportLogicalBytes"]=used()
 allocation["projectedTransportAllocatedBytes"]=sum(((len(b)+unit-1)//unit)*unit for b in pending_records.values())+unit
 allocation["finalReceiptReserveBytes"]=((32768+unit-1)//unit)*unit
 allocation["withinLimit"]=allocation["observedNativeAllocatedBytes"]+allocation["projectedTransportAllocatedBytes"]+allocation["finalReceiptReserveBytes"]<=allocation["limitBytes"]
except BaseException as exc:allocation["error"]=type(exc).__name__+": "+str(exc)[:1000]
full=allocation["withinLimit"] and mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":MODE,"phaseIdentity":PLAN["phaseIdentity"],"providerIdentity":provider_identity,"allocation":allocation,"remote":mac_closure,"DirectKnownChildObservations":local,"DirectProviderNaturalTerminalRequired":True,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True,"withinOriginalWholeDeadline":time.time()<=end}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
 physical_sha=None;full=False
 print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
# All original work and independent observations have ended. Only now may the
# new transport tree be created, subject to the same combined allocation cap.
final_allocated=None
try:
 assert all(x.poll() is not None for x in procs),"Unknown original child prevents deferred persistence"
 assert mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and "error" not in mac_closure,"Unknown original worker inventory prevents deferred persistence"
 assert len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local),"Incomplete outer closure prevents deferred persistence"
 assert time.time()<end and not os.path.lexists(ev)
 unit=os.statvfs(ev.parent).f_frsize;assert unit>0
 projected=sum(((len(b)+unit-1)//unit)*unit for b in pending_records.values())+unit
 assert footprint(final=True)+projected<=PLAN["aggregateMacNewBytes"],"Deferred transport would exceed original aggregate Mac NEW"
 ev.mkdir(mode=0o700);os.chown(ev,501,20)
 for name,body in pending_records.items():
  assert time.time()<end
  v=os.statvfs(ev.parent);rounded=((len(body)+v.f_frsize-1)//v.f_frsize)*v.f_frsize
  assert footprint()+rounded<=PLAN["aggregateMacNewBytes"],"Original aggregate Mac NEW before deferred write"
  assert v.f_bavail*v.f_frsize-rounded>=ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"],"Original retained OS/peer floor"
  with (ev/name).open("xb") as f:f.write(body);f.flush();os.fsync(f.fileno())
  os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 final_allocated=footprint(final=True)
 assert final_allocated<=PLAN["aggregateMacNewBytes"] and time.time()<=end
except BaseException as exc:
 full=False;physical_sha=None;physical["outcome"]="HANDOFF_REQUIRED"
 result["transportPersistenceError"]=type(exc).__name__+": "+str(exc)[:2000]
 print(json.dumps({"phase":"DEFERRED_TRANSPORT_PERSISTENCE_FAILED","error":result["transportPersistenceError"],"originalMacEvidence":cfg["evidenceRoot"]}),flush=True)
raw_result=json.loads(pending_records["RESULT.mac-raw.json"]) if "RESULT.mac-raw.json" in pending_records else {}
success=full and p is not None and p.returncode==0 and raw_result.get("outcome")=="READ_ONLY_INVENTORY_COMPLETE" and "transportPersistenceError" not in result
print(json.dumps({"outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","mode":MODE,"physical":physical["outcome"],"physicalSHA256":physical_sha,"evidence":str(ev),"noAutomaticSuccessor":True,"finalAllocatedBytes":final_allocated,"originalAggregateLimitBytes":PLAN["aggregateMacNewBytes"]}),flush=True)
sys.exit(0 if success else 1)
