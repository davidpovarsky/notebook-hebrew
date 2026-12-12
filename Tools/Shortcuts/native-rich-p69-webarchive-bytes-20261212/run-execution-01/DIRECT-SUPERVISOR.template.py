"""New direct binding around exact original carrier run20/60/30; no decode or automatic successor."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re
PLAN=ROOT_FILL_P69_CARRIER_PLAN
AD=ROOT_FILL_P69_CARRIER_ADMISSION
PAYLOAD=ROOT_BOUND_P69_CARRIER_PAYLOAD
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert PLAN["runtimeAdmission"] is True and ad["authorizedByRoot"] is True and PLAN["rootAuthority"]==ad["rootAuthority"]
assert ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync" and ad["phase"]==PLAN["phase"]
assert ad["directProvider"] is True and ad["GCPWrites"] is False and ad["exclusiveNativeRunCustody"] is True
assert ad["automaticRetry"] is False and ad["automaticSuccessor"] is False and ad["maximumDispatches"]==1
assert ad["notesOrNotebookWrites"]==0 and ad["peerJoinReference"] and ad["sourceReviewReference"]
assert ad["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
for k in ("peerFutureNewDiskBytes","peerFutureRAMBytes"):assert type(ad[k]) is int and ad[k]>=536870912
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
created=datetime.datetime.fromisoformat(ad["atUTC"]).timestamp()
active=end-PLAN["automaticPhysicalReserveSeconds"]
assert end-created==110 and 0<=time.time()-created<20 and active<end
assert PLAN["originalWholeSeconds"]==110 and PLAN["originalPreflightSeconds"]==20 and PLAN["originalNativeSeconds"]==60 and PLAN["originalPostflightAndClosureSeconds"]==30
assert PLAN["automaticPhysicalReserveSeconds"]==10 and PLAN["ownMaxNewDiskBytes"]==8388608 and PLAN["ownMaxRSSBytes"]==268435456
assert PLAN["osDiskReserveBytes"]==4294967296 and PLAN["osRAMReserveBytes"]==2684354560
Q=Path(PLAN["controlRoot"]);E=Path(PLAN["evidenceRoot"]);ev=E
assert Q.parent==E.parent==Path(PLAN["cohortRoot"]) and Q!=E
for parent in (Q.parent,*Q.parent.parents):assert parent.is_dir() and not parent.is_symlink()
assert (Q.parent.stat().st_uid,Q.parent.stat().st_gid)==(501,20) and os.stat("/dev/console").st_uid==501
assert not os.path.lexists(Q) and not os.path.lexists(E)
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_carrier_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"CARRIER_PROVIDER_ENTRY","atUTC":now(),"identity":provider,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"nativeUUID":PLAN["nativeUUID"]}),flush=True)
CAP=PLAN["metadataCapBytes"];RESERVE=65536
procs=[];probes=[];probe_rows=[];worker=None;stopped=False;mac={};samples=[];capacity=None;worker_out=b"";worker_err=b""
def used():
 return sum(p.lstat().st_size for root in (Q,E) if root.is_dir() for p in root.iterdir() if p.is_file())

def allocated(final=False):
 total=0
 for root in (Q,E):
  if os.path.lexists(root):
   s=root.lstat();assert stat.S_ISDIR(s.st_mode) and not root.is_symlink() and (s.st_uid,s.st_gid)==(501,20)
   total+=s.st_blocks*512
   for p in root.iterdir():
    x=p.lstat();assert stat.S_ISREG(x.st_mode) and not p.is_symlink() and x.st_nlink==1
    assert (x.st_uid,x.st_gid)==(501,20) if final else x.st_uid in (0,501)
    total+=x.st_blocks*512
 return total

def save(name,b,terminal=False,physical=False):
 assert Path(name).name==name and len(b)<=CAP
 limit=CAP if physical else (CAP-32768 if terminal else CAP-RESERVE)
 assert used()+len(b)<=limit and allocated()+len(b)+4096<=PLAN["ownMaxNewDiskBytes"]
 with (ev/name).open("xb") as out:out.write(b);out.flush();os.fsync(out.fileno())
 os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 assert allocated()<=PLAN["ownMaxNewDiskBytes"]
 return hashlib.sha256(b).hexdigest()

def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)

def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)

def ownedargv(code):
 return ["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3","-c",code]

def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass

def md(args,t=4,work=True):
 timeout=remaining(t,work);probe_end=time.monotonic()+timeout
 q=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 probes.append(q)
 row={"pid":q.pid,"pgid":q.pid,"at":now(),"command":args[0],"timeoutSeconds":timeout,"identity":None,"outputComplete":False}
 probe_rows.append(row)
 print(json.dumps({"phase":"OWNED_PROBE_ENTRY","providerPID":os.getpid(),"probe":row}),flush=True)
 try:
  row["identity"]=m.process_identity(q.pid)
  if row["identity"]:assert row["identity"]["pid"]==row["identity"]["pgid"]==q.pid
  allowance=probe_end-time.monotonic();assert allowance>0
  out,err=q.communicate(timeout=allowance)
  stdout=out.encode();stderr=err.encode()
  row.update(outputComplete=True,stdoutBytes=len(stdout),stderrBytes=len(stderr),stdoutSHA256=hashlib.sha256(stdout).hexdigest(),stderrSHA256=hashlib.sha256(stderr).hexdigest())
  limit=PLAN["metadataPSCapBytes"] if args[:2]==["/bin/ps","-axo"] else 262144
  assert q.returncode==0 and len(stdout)+len(stderr)<=limit,{"command":args[0],"returncode":q.returncode,"stdoutBytes":len(stdout),"stderrBytes":len(stderr),"limitBytes":limit}
  return out
 finally:
  if q.poll() is None:stop_local(q)
  row.update(finishedAt=now(),returncode=q.poll(),terminalObserved=q.poll() is not None)
  print(json.dumps({"phase":"OWNED_PROBE_TERMINAL","providerPID":os.getpid(),"probe":row}),flush=True)

def read_raw(path,limit):
    p=Path(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)

def live_guard(initial=False):
 pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
 total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
 q=md(["/usr/bin/memory_pressure","-Q"]);mt=re.search(r"free percentage:\s*(\d+)%",q);assert mt
 available=total*int(mt.group(1))//100;free=shutil.disk_usage("/System/Volumes/Data").free
 need_disk=PLAN["osDiskReserveBytes"]+ad["peerFutureNewDiskBytes"]+(PLAN["ownMaxNewDiskBytes"] if initial else 0)
 need_ram=PLAN["osRAMReserveBytes"]+ad["peerFutureRAMBytes"]+(PLAN["ownMaxRSSBytes"] if initial else 0)
 assert pressure<4 and free>=need_disk and available>=need_ram,{"pressure":pressure,"free":free,"requiredDisk":need_disk,"availableRAM":available,"requiredRAM":need_ram}
 assert allocated()<=PLAN["ownMaxNewDiskBytes"]
 return {"pressure":pressure,"freeBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram}
transport={"schema":"NotebookP69CarrierTransport.v1","atUTC":now(),"outcome":"FAILED_OR_UNKNOWN","automaticRetry":False,"automaticSuccessor":False}
try:
 capacity=live_guard(initial=True)
 assert set(PAYLOAD)==set(PLAN["stagedFiles"])
 decoded={}
 for name,row in PAYLOAD.items():
  assert Path(name).name==name
  raw=base64.b64decode(row["base64"],validate=True);want=PLAN["stagedFiles"][name]
  assert len(raw)==row["bytes"]==want["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]==want["sha256"]
  decoded[name]=raw
 assert end-time.time()>90,"Original20s preflight must include transport/staging"
 for stage_dir in (Q,E):stage_dir.mkdir(mode=0o700);os.chown(stage_dir,501,20)
 oldev=ev;ev=Q
 try:
  for name,raw in decoded.items():save(name,raw)
  persist("PLAN.actual.json",PLAN)
 finally:ev=oldev
 assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<PLAN["maximumBoundSourceBytes"]
 save("DIRECT-SUPERVISOR.executed.py",ACTUAL_SOURCE)
 actual_ad=dict(ad);actual_ad["providerPID"]=os.getpid();actual_ad["runnerSHA256"]=PLAN["stagedFiles"]["RUNNER.py"]["sha256"]
 persist("PHASE-ADMISSION.json",actual_ad)
 persist("DIRECT-ADMISSION.json",{"atUTC":now(),"provider":provider,"capacity":capacity,"sourceSHA256":hashlib.sha256(ACTUAL_SOURCE).hexdigest(),"boundPlanSHA256":ad["planSHA256"]})
 allowance=active-time.time();assert allowance>0 and end-time.time()>90
 worker=subprocess.Popen(["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3",str(Q/"RUNNER.py")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(worker)
 print(json.dumps({"phase":"CARRIER_WORKER_ENTRY","atUTC":now(),"pid":worker.pid,"pgid":worker.pid}),flush=True)
 pipes={worker.stdout:"stdout",worker.stderr:"stderr"};parts={"stdout":[],"stderr":[]};lengths={"stdout":0,"stderr":0}
 while pipes:
  allowance=active-time.time();assert allowance>0,"Original postflight/physical reserve reached"
  assert allocated()+sum(lengths.values())+65536<=PLAN["ownMaxNewDiskBytes"]
  ready,_,_=select.select(list(pipes),[],[],min(.25,allowance))
  for pipe in ready:
   chunk=os.read(pipe.fileno(),65536)
   if chunk:
    key=pipes[pipe];parts[key].append(chunk);lengths[key]+=len(chunk)
    assert lengths[key]<=(524288 if key=="stdout" else 65536)
   else:del pipes[pipe]
  if worker.poll() is not None and not pipes:break
 worker.wait(timeout=remaining(1,work=True))
 worker_out=b"".join(parts["stdout"]);worker_err=b"".join(parts["stderr"])
 transport.update(outcome="WORKER_TERMINAL_OBSERVED",workerPID=worker.pid,workerPGID=worker.pid,workerReturncode=worker.returncode,stdoutBytes=len(worker_out),stderrBytes=len(worker_err))
except BaseException as exc:
 transport["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if worker is not None and worker.poll() is None:
  stopped=True;stop_local(worker)
 if worker is not None:
  for own_log in ("RUN-STDOUT.txt","RUN-STDERR.txt"):
   try:
    leaf=E/own_log
    if os.path.lexists(leaf):
     st=leaf.lstat();assert stat.S_ISREG(st.st_mode) and not leaf.is_symlink() and st.st_nlink==1 and st.st_uid in (0,501)
     os.chown(leaf,501,20)
   except BaseException as exc:transport["logOwnershipError"]=type(exc).__name__+": "+str(exc)[:1000]
  if "parts" in globals():
   worker_out=b"".join(parts["stdout"]);worker_err=b"".join(parts["stderr"])
  transport.update(workerPID=worker.pid,workerPGID=worker.pid,workerReturncode=worker.poll(),workerWasStopped=stopped)
 try:
  if E.is_dir():
   save("WORKER-STDOUT.log",worker_out);save("WORKER-STDERR.log",worker_err)
   persist("WORKER-TRANSPORT.json",transport,terminal=True)
 except BaseException as exc:transport["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
if worker is not None:
 try:
  assert worker.poll() is not None and end-time.time()>2
  req={"workerPID":worker.pid,"workerPGID":worker.pid,"workerNaturalExit":worker.returncode if not stopped else None,"deadlineEpoch":end-2,"planSHA256":ad["planSHA256"]}
  cp=subprocess.Popen(["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3",str(Q/"PHYSICAL.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
  print(json.dumps({"phase":"CARRIER_PHYSICAL_ENTRY","atUTC":now(),"pid":cp.pid,"pgid":cp.pid}),flush=True)
  try:a,b=cp.communicate(timeout=remaining(8))
  except BaseException:stop_local(cp);raise
  assert len(a)<=65536 and len(b)<=16384
  mac_record=json.loads(a);mac_sha=save("PHYSICAL.mac-raw.json",a)
  save("PHYSICAL-STDERR.log",b)
  mac={"naturalExit":cp.returncode,"sha256":mac_sha,"record":mac_record,"pid":cp.pid,"pgid":cp.pid}
  assert cp.returncode==0 and mac_record["outcome"]=="FULL_RECORDED_CARRIER_RETURN"
 except BaseException as exc:mac["error"]=type(exc).__name__+": "+str(exc)[:2000]
# Original cc0d31 process_identity/group_exists queries are reused; signal0 delivers no signal.
try:
 for i in range(2):
  assert time.time()<end
  rows=[]
  for child in procs+probes:
   identity=m.process_identity(child.pid)
   group_live=m.group_exists(child.pid)
   if child.poll() is None or identity is not None or group_live:
    rows.append({"pid":child.pid,"pgid":child.pid,"identity":identity,"groupPresent":group_live,"returncode":child.poll()})
  samples.append({"atUTC":now(),"complete":True,"remainingRecordedOwnedRows":rows})
  if not i:assert end-time.time()>.5;time.sleep(.5)
except BaseException as exc:samples.append({"atUTC":now(),"complete":False,"error":type(exc).__name__+": "+str(exc)[:1000]})
outer_closed=len(samples)==2 and all(x["complete"] and not x["remainingRecordedOwnedRows"] for x in samples) and time.time()<end
normal=mac.get("naturalExit")==0 and mac.get("record",{}).get("outcome")=="FULL_RECORDED_CARRIER_RETURN" and "error" not in mac
full=outer_closed and (normal if worker is not None else all(p.poll() is not None for p in probes))
qualified=full and normal and not stopped and worker.returncode==0 and mac["record"].get("nativeRunQualified") is True and "error" not in transport and "persistenceError" not in transport and "logOwnershipError" not in transport
closure={"schema":"NotebookP69CarrierProviderClosure.v1","atUTC":now(),"outcome":"FULL_RECORDED_CARRIER_RETURN" if full and normal else ("PREWORKER_KNOWN_SCOPE_RETURN" if full and worker is None else "HANDOFF_REQUIRED"),"providerIdentity":provider,"workerDispatched":worker is not None,"workerNaturalExit":worker.returncode if worker is not None and not stopped else None,"workerWasStopped":stopped,"independentPhysicalNaturalExit":mac.get("naturalExit"),"macPhysicalSHA256":mac.get("sha256"),"observations":samples,"metadataProbes":probe_rows,"withinOriginal110":time.time()<end,"nativeRunQualified":qualified,"rawWebArchiveAcceptance":False,"richFidelityAccepted":False,"providerNaturalTerminalRequired":True}
closure_sha=None;persisted=False
try:
 if E.is_dir():
  assert allocated(final=True)<=PLAN["ownMaxNewDiskBytes"]
  closure_sha=persist("PHYSICAL-CLOSURE.json",closure,physical=True);persisted=True
  assert allocated(final=True)<=PLAN["ownMaxNewDiskBytes"]
except BaseException as exc:
 closure_sha=None;persisted=False
 closure["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
if not persisted:
 raw=(json.dumps(closure,sort_keys=True)+"\n").encode();assert len(raw)<=65536
 print(json.dumps({"phase":"CARRIER_CLOSURE_STDOUT_ONLY","rawBase64":base64.b64encode(raw).decode(),"sha256":hashlib.sha256(raw).hexdigest(),"payloadAcceptance":False}),flush=True)
qualified=qualified and persisted
summary={"phase":"CARRIER_PROVIDER_TERMINAL","atUTC":now(),"status":"PASS_NATIVE_CARRIER_CUSTODY" if qualified else ("RETURNED_WITHOUT_NATIVE_ACCEPTANCE" if full else "HANDOFF_REQUIRED"),"resourceScopeClosed":full,"physicalPersistedOnMac":persisted,"physicalSHA256":closure_sha,"macPhysicalSHA256":mac.get("sha256"),"workerResultSHA256":mac.get("record",{}).get("workerResultSHA256"),"workerWasStopped":stopped,"nativeUUID":PLAN["nativeUUID"],"evidenceRoot":str(E),"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"decoderNotRun":True,"rawWebArchiveAcceptance":False,"richFidelityAccepted":False,"NotebookAcceptance":False,"automaticRetry":False,"automaticSuccessor":False}
print(json.dumps(summary,ensure_ascii=False),flush=True)
sys.exit(0 if full else 1)
