"""Attempt04 transport; only the two failed closeout presence reads use recorded-scope kernel queries."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil
import socket,stat,re,ctypes,errno
sys.dont_write_bytecode=True
MODE="archive"
AD=ROOT_DIRECT_FILL_ADMISSION
CFG_BYTES=ROOT_DIRECT_FILL_BINDING_BYTES
TEMPLATES=ROOT_DIRECT_FILL_ORIGINAL_CONTROLS
PLAN=ROOT_DIRECT_FILL_PLAN
cfg=json.loads(CFG_BYTES);ad=AD
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
active=end
# The unchanged c263 controller owns work_deadline=end-180 and its3000-second command cap.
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
 if not os.path.lexists(ev):return total
 pending=[ev]+([Path(cfg["controlRoot"])] if os.path.lexists(cfg["controlRoot"]) else [])
 while pending:
  p=pending.pop();s=p.lstat();count+=1
  assert count<=1000 and not stat.S_ISLNK(s.st_mode)
  assert stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)
  if final:assert s.st_uid==501 and s.st_gid==20
  if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
  total+=s.st_blocks*512
  if stat.S_ISDIR(s.st_mode):pending.extend(p.iterdir())
 return total
def combined_footprint():
 # Same c263 du allocation observation, plus this sole new Mac metadata namespace.
 ap=cfg["archivePlan"]
 paths=[Path(ap["cachePlan"]["sources"]),Path(ap["cachePlan"]["derived"]),Path(ap["archivePath"]),Path(ap["evidencePath"]),ev,Path(cfg["controlRoot"])]
 present=[str(p) for p in paths if p.exists()]
 raw=metadata(["/usr/bin/du","-sk"]+present,cap=5)
 values=[]
 for line in raw.splitlines():
  parts=line.split(None,1);assert len(parts)==2 and parts[0].isdigit() and parts[1] in present
  values.append((parts[1],int(parts[0])*1024))
 assert len(values)==len(present) and {x[0] for x in values}==set(present),"Incomplete original allocation observation"
 return sum(x[1] for x in values)
def history_snapshot():
 spec=cfg["attempt04"];rows=[];total=0;count=0
 for root_name in spec["historyRoots"]:
  root=Path(root_name);rs=root.lstat()
  assert stat.S_ISDIR(rs.st_mode) and not root.is_symlink() and rs.st_uid==501 and rs.st_gid==20
  for parent in root.parents:assert parent.is_dir() and not parent.is_symlink()
  members=sorted(q.name for q in root.iterdir());required=sorted(spec["historyMembers"][root_name])
  assert (set(required)<=set(members) if root_name in spec["historyRuntimeEnumeratedRoots"] else members==required)
  for q in sorted(root.iterdir()):
   assert time.time()<end
   before=q.lstat();count+=1
   assert count<=spec["historyMaximumFiles"] and stat.S_ISREG(before.st_mode) and not q.is_symlink() and before.st_nlink==1
   assert before.st_uid==501 and before.st_gid==20
   total+=before.st_size;assert total<=spec["historyMaximumBytes"]
   fd=os.open(q,os.O_RDONLY|os.O_NOFOLLOW)
   try:
    fs=os.fstat(fd);assert (fs.st_dev,fs.st_ino,fs.st_size,fs.st_mtime_ns)==(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)
    h=hashlib.sha256();n=0
    while True:
     assert time.time()<end
     b=os.read(fd,65536)
     if not b:break
     n+=len(b);assert n<=before.st_size;h.update(b)
    after=os.fstat(fd);assert n==before.st_size
   finally:os.close(fd)
   path_after=q.lstat()
   ident=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns,v.st_mode,v.st_uid,v.st_gid,v.st_nlink)
   assert ident(before)==ident(after)==ident(path_after)
   digest=h.hexdigest();expected=spec["historyRequiredSHA256"].get(str(q))
   assert expected is None or digest==expected
   rows.append({"path":str(q),"identity":list(ident(before)),"sha256":digest})
  re=root.lstat();assert (rs.st_dev,rs.st_ino,rs.st_mode,rs.st_uid,rs.st_gid,rs.st_mtime_ns)==(re.st_dev,re.st_ino,re.st_mode,re.st_uid,re.st_gid,re.st_mtime_ns)
 return {"roots":spec["historyRoots"],"files":rows,"bytes":total,"count":count}
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==cfg["hostname"]==PLAN["hostname"]
assert ad["rootAllocationConfirmed"] is True and ad["executionBindingSHA256"]==hashlib.sha256(CFG_BYTES).hexdigest()==PLAN["executionBindingSHA256"]
assert ad["owner"]==cfg["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["sourceSHA"]==cfg["sourceSHA"]==PLAN["sourceSHA"]
assert ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["MainWindowReference"]
assert ad["rootDispatcher"]=="agent-e6f2288e8ca740e481a2369c4de28709"
assert ad["peerJoinReference"] and isinstance(ad["peerScopes"],list)
assert ad["directProvider"] is True and ad["GCPWrites"] is False
assert ad["directPhaseIdentity"]==PLAN["phaseIdentity"]==cfg["attempt04"]["phaseIdentity"]=="unsigned-archive-direct-04"
assert ad["priorKnownScopeAcceptanceReference"] and ad["priorAttemptResultSHA256"]==cfg["attempt04"]["historyRequiredSHA256"][cfg["attempt04"]["priorAttemptEvidencePath"]+"/RESULT.json"]
assert ad["phase"]=="unsigned-archive" and MODE=="archive"
assert 180<end-time.time()<=3180 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert end-datetime.datetime.fromisoformat(ad["at"]).timestamp()==3180
assert ad["stageAcceptanceReference"] and re.fullmatch(r"[0-9a-f]{64}",ad["stageProviderReceiptSHA256"])
assert ad["stageResultPath"]==str(Path(cfg["stageEvidencePath"])/"RESULT.json") and ad["stagePhysicalPath"]==str(Path(cfg["stageEvidencePath"])/"PHYSICAL-CLOSURE.json")
for key in ("stageResultSHA256","stagePhysicalSHA256"):assert re.fullmatch(r"[0-9a-f]{64}",ad[key])
for name in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):
 assert type(ad[name]) is int and ad[name]>=536870912
assert cfg["archive"]==PLAN["archive"] and cfg["archive"]["wholeSeconds"]==3180 and cfg["archive"]["commandLimitSeconds"]==3000 and cfg["archive"]["closureReserveSeconds"]==180
assert cfg["archive"]["newDiskForecastBytes"]==5368709120 and cfg["archive"]["ownRAMForecastBytes"]==3221225472
assert cfg["archive"]["operatingDiskMarginBytes"]==4294967296 and cfg["archive"]["operatingRAMMarginBytes"]==2147483648
assert ad["planSHA256"]==cfg["attempt04"]["archivePlanSHA256"]==PLAN["attemptArchivePlanSHA256"]
assert cfg["archiveFiles"]["PLAN.archive.actual.json"]["sha256"]==PLAN["originalArchivePlanSHA256"]
assert hashlib.sha256((json.dumps(cfg["archivePlan"],indent=2,sort_keys=True)+"\n").encode()).hexdigest()==ad["planSHA256"]
assert PLAN["runtimeAdmission"] is None and PLAN["actualStageResultSHA256"] is None and PLAN["actualStagePhysicalSHA256"] is None
assert ev.parent==Path(cfg["archivePlan"]["evidencePath"]).parent/"evidence"
assert ev not in (Path(cfg["controlRoot"]),Path(cfg["stageEvidencePath"]),Path(cfg["archivePlan"]["evidencePath"]),Path(cfg["archivePlan"]["archivePath"]),Path(cfg["archivePlan"]["cachePlan"]["derived"]))
assert not os.path.lexists(ev) and ev.parent.is_dir() and ev.parent.stat().st_uid==501 and ev.parent.stat().st_gid==20
for p in [ev.parent,*ev.parent.parents]:assert p.is_dir() and not p.is_symlink()
assert Path(cfg["stageEvidencePath"]).is_dir() and Path(cfg["attempt04"]["originalControlRoot"]).is_dir()
assert not os.path.lexists(cfg["controlRoot"]) and Path(cfg["controlRoot"]).parent==Path(cfg["attempt04"]["originalControlRoot"]).parent
assert len(cfg["archiveFiles"])==6 and sum(x["bytes"] for x in cfg["archiveFiles"].values())==51701
# The namespace-derived entry rehashes all six original Mac-local payloads and actual stage proofs.
# Only three already-qualified code files are copied locally; plan/recipe derive solely the new output namespace.
for name in (cfg["archivePlan"]["evidencePath"],cfg["archivePlan"]["archivePath"],cfg["archivePlan"]["cachePlan"]["derived"]):assert not os.path.lexists(name)
template={}
for name,row in TEMPLATES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["executionControls"][name]
 template[name]=b.decode()
assert set(template)=={"ARCHIVE-ENTRY.template.py","PHYSICAL-ARCHIVE.template.py"}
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
need_disk=cfg["archive"]["newDiskForecastBytes"]+cfg["archive"]["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]
need_ram=cfg["archive"]["ownRAMForecastBytes"]+cfg["archive"]["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]
assert free>need_disk and available>=need_ram and pressure!=4,("Original Archive capacity refusal",free,need_disk,available,need_ram,pressure)
rows=metadata(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="]).splitlines()
heavy=[x for x in rows if Path(x.split(None,3)[-1]).name in ("xcodebuild","swift-frontend","clang","xctest")]
assert not heavy,("Original named producer veto",heavy)
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
cfg["_sha256"]=hashlib.sha256(CFG_BYTES).hexdigest()
remote=template["ARCHIVE-ENTRY.template.py"]
remote=remote.replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(ad)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
assert "ROOT_FILL_" not in remote and len(remote.encode())<120000
history_before=history_snapshot()
ev.mkdir(mode=0o700);os.chown(ev,501,20)
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];entry={};terminal={};mac_closure={};local=[]
start=time.monotonic()
def used():return sum(p.stat().st_size for root in (ev,Path(cfg["controlRoot"])) if root.is_dir() for p in root.iterdir() if p.is_file())
def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original metadata cap, now retained on Mac"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 return hashlib.sha256(b).hexdigest()
def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)
def phaseargv(code):
 return ["/usr/bin/python3","-c",code]
def jsonlines(path):
 found=[]
 for b in path.read_bytes().splitlines():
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
save("EXECUTION-BINDING.direct.json",CFG_BYTES)
save("PLAN.direct.json",(json.dumps(PLAN,indent=2,sort_keys=True)+"\n").encode())
assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<196608
save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
persist("PROVIDER-ENTRY.json",{"at":now(),"identity":provider_identity,"freeBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram,"pressure":pressure,"noGCPWrites":True})
save("REMOTE.actual.py",remote.encode())
persist("PRIOR-HISTORY-BEFORE.json",history_before)
result={"outcome":"FAILED","mode":MODE,"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"automaticSuccessor":False,"noResidentArchive":True,"physicalClosureRequired":True}
p=None
try:
 out=(ev/"STDOUT.log").open("xb",buffering=0);err=(ev/"STDERR.log").open("xb",buffering=0);handles.extend((out,err))
 for name in ("STDOUT.log","STDERR.log"):os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 remaining(work=True)
 p=subprocess.Popen(phaseargv(remote),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(p)
 child_identity=process_identity(p.pid);assert child_identity and child_identity["pid"]==child_identity["pgid"]==p.pid and child_identity["ppid"]==os.getpid()
 persist("ARCHIVE-LAUNCHER-PROCESS.json",{"at":now(),"identity":child_identity,"mode":MODE})
 print(json.dumps({"phase":"DIRECT_ARCHIVE_CHILD_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():out,p.stderr.fileno():err}
 last_allocation=0
 while streams or p.poll() is None:
  allowance=remaining(work=True)
  footprint()  # Original no-follow/type/nlink metadata checks; logical16MiB cap stays in save/stream.
  if time.monotonic()-last_allocation>=20:
   assert combined_footprint()<=cfg["archive"]["newDiskForecastBytes"],"Original Archive plus direct metadata NEW cap"
   last_allocation=time.monotonic()
  v=os.statvfs(ev.parent);assert v.f_bavail*v.f_frsize>=cfg["archive"]["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"],"Original Archive retained OS/peer floor"
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,65536)
   if b:
    assert used()+len(b)<=CAP-RESERVE,"Original metadata cap, now retained on Mac"
    streams[fd].write(b)
   else:del streams[fd]
 rows=jsonlines(ev/"STDERR.log")+jsonlines(ev/"STDOUT.log")
 roots=[r for r in rows if r.get("phase")==("ROOT_STAGE_ENTRY" if MODE=="stage" else "ROOT_ARCHIVE_ENTRY")]
 assert len(roots)==1;entry=roots[0]
 assert entry["rootPID"]==p.pid and entry["rootPGID"]==p.pid
 if MODE=="stage":
  terms=[r for r in rows if r.get("phase")=="STAGE_TERMINAL"];assert len(terms)==1;terminal=terms[0]
  result["remoteResultOutcome"]=terminal["outcome"]
 else:
  launches=[r for r in rows if "launcherPID" in r and "childPID" in r and "childPGID" in r]
  terms=[r for r in rows if "childExitCode" in r and "outerDeadlineExceeded" in r]
  assert len(launches)==len(terms)==1
  assert launches[0]["launcherPID"]==entry["rootPID"]
  entry.update(launches[0]);terminal=terms[0]
 result.update(outcome="ORIGINAL_ROUTE_TERMINAL",rootEntry=entry,remoteTerminal=terminal,directChildExitCode=p.returncode)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc)[:2000],remoteOutcomeUncertain=p is not None)
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for f in handles:f.close()
 result.update(transportEndedAt=now(),elapsedSeconds=time.monotonic()-start,directChildExitCode=p.poll() if p is not None else None)
 try:persist("TRANSPORT-RESULT.json",result,terminal=True)
 except BaseException as exc:
  result["transportPersistenceError"]=type(exc).__name__+": "+str(exc)[:2000]
  print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","error":result["transportPersistenceError"]}),flush=True)
# A transport failure never skips this independent closure attempt.
try:
 assert p is not None and p.poll() is not None
 rows=jsonlines(ev/"STDERR.log")+jsonlines(ev/"STDOUT.log")
 roots=[r for r in rows if r.get("phase")==("ROOT_STAGE_ENTRY" if MODE=="stage" else "ROOT_ARCHIVE_ENTRY")]
 assert len(roots)==1;root=roots[0]
 request={"mode":MODE,"deadlineEpoch":end-2,"rootPID":root["rootPID"],"rootPGID":root["rootPGID"],"rootTerminalObserved":p.poll() is not None}
 if MODE=="stage":
  terms=[r for r in rows if r.get("phase")=="STAGE_TERMINAL"];assert len(terms)==1
  request["resultSHA256"]=terms[0]["sha256"]
 else:
  launches=[r for r in rows if "launcherPID" in r and "childPID" in r and "childPGID" in r]
  terms=[r for r in rows if "childExitCode" in r and "outerDeadlineExceeded" in r]
  assert len(launches)==len(terms)==1
  assert launches[0]["launcherPID"]==root["rootPID"]
  request.update({k:launches[0][k] for k in ("childPID","childPGID")})
  request["launcherTerminalObserved"]=True
 physical=template["PHYSICAL-ARCHIVE.template.py"].replace("REQUEST=ROOT_FILL_PHYSICAL_REQUEST","REQUEST="+repr(request)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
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
 rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True)
 assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"]
 save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr)
 mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
 assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:
 mac_closure.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
 for iteration in range(2):
  allowance=remaining(1)
  rows,kernel=recorded_kernel_presence(known,known,allowance,end)
  raw=json.dumps({"rows":rows,"kernel":kernel},sort_keys=True,separators=(",",":")).encode()
  assert len(raw)<=PLAN["psOutputCapBytes"],"Original complete observation output cap"
  local.append({"at":now(),"available":True,"remainingRecordedOwnedRows":[json.dumps(r,sort_keys=True) for r in rows],"kernelObservation":kernel})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
allocation={"limitBytes":cfg["archive"]["newDiskForecastBytes"],"withinLimit":False}
try:
 allocation["providerMetadataAllocatedBytes"]=footprint(final=True)
 allocation["observedAllocatedBytes"]=combined_footprint();allocation["withinLimit"]=allocation["observedAllocatedBytes"]<=allocation["limitBytes"]
except BaseException as exc:allocation["error"]=type(exc).__name__+": "+str(exc)[:1000]
history_after=None;history_error=None
try:
 history_after=history_snapshot()
 persist("PRIOR-HISTORY-AFTER.json",history_after)
 assert history_after==history_before,"Failed-attempt history changed"
except BaseException as exc:history_error=type(exc).__name__+": "+str(exc)[:1000]
full=history_error is None and history_after==history_before and allocation["withinLimit"] and mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":MODE,"phaseIdentity":PLAN["phaseIdentity"],"providerIdentity":provider_identity,"allocation":allocation,"remote":mac_closure,"DirectKnownChildObservations":local,"DirectProviderNaturalTerminalRequired":True,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True,"withinOriginalWholeDeadline":time.time()<=end,"priorHistoryUnchanged":history_error is None and history_after==history_before,"priorHistoryError":history_error}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
 physical_sha=None;full=False
 print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
raw_result=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
success=full and p is not None and p.returncode==0 and raw_result.get("outcome")==("PASS_ARCHIVE_CONTROL_STAGE" if MODE=="stage" else "PASS_UNSIGNED_ARCHIVE_CUSTODY") and "transportPersistenceError" not in result
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","mode":MODE,"physical":physical["outcome"],"physicalSHA256":physical_sha,"providerIdentity":provider_identity,"evidence":str(ev),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"independentPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"independentPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"providerNaturalTerminalRequired":True,"GCPWrites":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
