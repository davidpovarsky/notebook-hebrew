"""Finite direct p69 import transport; observe and reviewed Add share one original 60-second admission."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re
sys.dont_write_bytecode=True
PLAN=ROOT_FILL_P69_IMPORT_PLAN
AD=ROOT_FILL_P69_IMPORT_ADMISSION
PAYLOAD=ROOT_FILL_P69_IMPORT_PAYLOAD
MODE=ROOT_FILL_P69_IMPORT_MODE
REVIEW=ROOT_FILL_P69_IMPORT_REVIEW
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert PLAN["runtimeAdmission"] is False and PLAN["runtimeAuthority"] is None
assert MODE in ("observe","add") and ad["rootAllocationConfirmed"] is True
assert ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync" and ad["phase"]==PLAN["phase"]
assert ad["exclusiveNativeGUI"] is True and ad["directProvider"] is True and ad["GCPWrites"] is False
assert ad["automaticRetry"] is False and ad["automaticSuccessor"] is False and ad["maximumOpen"]==ad["maximumAddShortcut"]==1
assert ad["maximumWorkflowRun"]==ad["NotesCalls"]==ad["NotebookActions"]==ad["maximumCopy"]==ad["maximumView"]==0
assert ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"] and isinstance(ad["peerScopes"],list)
assert ad["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
assert ad["signedSHA256"]==PLAN["signedSHA256"] and ad["name"]==PLAN["name"] and ad["actionCount"]==41
assert ad["callerContract"]==PLAN["callerContract"]
for k in ("peerFutureNewDiskBytes","peerFutureRAMBytes"):assert type(ad[k]) is int and ad[k]>=536870912
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
active=datetime.datetime.fromisoformat(ad["operationDeadlineUTC"]).timestamp()
created=datetime.datetime.fromisoformat(ad["createdAtUTC"]).timestamp()
assert end-created==60 and active-created==40 and end-active==20 and time.time()>=created and time.time()<active
assert PLAN["wholeSeconds"]==60 and PLAN["operationSeconds"]==40 and PLAN["closureReserveSeconds"]==20
assert PLAN["ownMaxNewDiskBytes"]==33554432 and PLAN["ownMaxRSSBytes"]==268435456
assert PLAN["osDiskReserveBytes"]==4294967296 and PLAN["osRAMReserveBytes"]==2684354560
Q=Path(PLAN["controlRoot"]);E=Path(PLAN["evidenceRoot"]);ev=E;I=Path(PLAN["inputRoot"]);J=Path(PLAN["canonicalJournal"])
assert Q.parent==E.parent==I.parent==J.parent==Path(PLAN["cohortRoot"]) and len({Q,E,I,J})==4
for p in (Q.parent,*Q.parent.parents):assert p.is_dir() and not p.is_symlink()
assert (Q.parent.stat().st_uid,Q.parent.stat().st_gid)==(501,20) and os.stat("/dev/console").st_uid==501
if MODE=="observe":
 assert REVIEW is None and not os.path.lexists(Q) and not os.path.lexists(E)
 assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
else:
 assert REVIEW and Q.is_dir() and E.is_dir() and not Q.is_symlink() and not E.is_symlink()
 assert active-time.time()>=18
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_import_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","mode":MODE,"atUTC":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"operationDeadlineUTC":ad["operationDeadlineUTC"],"GCPWrites":False}),flush=True)
CAP=PLAN["metadataCapBytes"];RESERVE=65536;procs=[];probes=[];probe_rows=[];handles=[];samples=[];mac={};early_closure={};worker=None;stopped=False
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
 assert pressure==1 and free>=need_disk and available>=need_ram,{"pressure":pressure,"free":free,"requiredDisk":need_disk,"availableRAM":available,"requiredRAM":need_ram}
 assert allocated()<=PLAN["ownMaxNewDiskBytes"]
 return {"pressure":pressure,"freeBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram}

def census(work=True):
 rows=[]
 for line in md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="],t=3,work=work).splitlines():
  x=line.strip().split(None,4);assert len(x)==5 and all(v.isdigit() for v in x[:4])
  rows.append({"pid":int(x[0]),"ppid":int(x[1]),"pgid":int(x[2]),"rss":int(x[3])*1024,"comm":x[4]})
 return rows

def monitor():
 rows=census()
 owned={os.getpid(),*(p.pid for p in procs)}
 changed=True
 while changed:
  more={x["pid"] for x in rows if x["ppid"] in owned or x["pgid"] in owned}
  changed=not more.issubset(owned);owned.update(more)
 rss=sum(x["rss"] for x in rows if x["pid"] in owned)
 assert rss<=PLAN["ownMaxRSSBytes"],{"ownedRSSBytes":rss}
 # Only identities/counts are retained; unrelated argv are never published.
 veto=[{"pid":x["pid"],"pgid":x["pgid"],"comm":Path(x["comm"]).name} for x in rows if x["pid"] not in owned and any(k in x["comm"].lower() for k in PLAN["producerVeto"])]
 assert not veto,{"unexpectedProducerRows":veto}
 return rss

transport={"schema":"NotebookP69ImportTransport.v1","mode":MODE,"atUTC":now(),"outcome":"FAILED_OR_UNKNOWN","automaticRetry":False,"automaticSuccessor":False}
capacity=None;decoded={};command=None
try:
 assert PLAN["callerContract"]["prefix"]==["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
 assert md(PLAN["callerContract"]["prefix"]+["/bin/launchctl","managername"]).strip()=="Aqua"
 capacity=live_guard(initial=True);monitor()
 decoded={}
 if MODE=="observe":
  assert set(PAYLOAD)==set(PLAN["stagedFiles"])
  for name,row in PAYLOAD.items():
   assert Path(name).name==name
   b=base64.b64decode(row["base64"],validate=True);want=PLAN["stagedFiles"][name]
   assert len(b)==row["bytes"]==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
   decoded[name]=b
  assert decoded[PLAN["signedFilename"]][:4]==b"AEA1"
  assert active-time.time()>18
  for p in (Q,E):p.mkdir(mode=0o700);os.chown(p,501,20)
  oldev=ev;ev=Q
  try:
   for name,b in decoded.items():save(name,b)
   save("PLAN.import.json",(json.dumps(PLAN,ensure_ascii=False,indent=2)+"\n").encode())
   save("ADMISSION.actual.json",(json.dumps(ad,ensure_ascii=False,indent=2)+"\n").encode())
  finally:ev=oldev
 else:
  assert not PAYLOAD
  assert json.loads(read_raw(Q/"PLAN.import.json",65536))==PLAN and json.loads(read_raw(Q/"ADMISSION.actual.json",16384))==ad
  for name,want in PLAN["stagedFiles"].items():
   b=read_raw(Q/name,max(131072,want["bytes"]));assert len(b)==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
  assert not os.path.lexists(E/"ADD-PROVIDER-ENTRY.json") and not os.path.lexists(E/"ADD-INTENT.json")
  assert REVIEW["visualReviewCompleted"] is True and REVIEW["reviewedBy"]==PLAN["owner"] and REVIEW["securityDialogObserved"] is False
  review_at=datetime.datetime.fromisoformat(REVIEW["reviewedAtUTC"]).timestamp();assert created<=review_at<=time.time()<active and active-time.time()>=18
  obsraw=read_raw(E/"IMPORT-OBSERVATION.json",131072);obs=json.loads(obsraw)
  assert hashlib.sha256(obsraw).hexdigest()==REVIEW["observationSHA256"] and obs["screenshot"]["sha256"]==REVIEW["reviewedImageSHA256"]
  assert obs["window"]==REVIEW["window"] and obs["name"]==PLAN["name"] and obs["signedSHA256"]==PLAN["signedSHA256"]
  b=read_raw(obs["screenshot"]["path"],PLAN["ownMaxNewDiskBytes"]);assert hashlib.sha256(b).hexdigest()==REVIEW["reviewedImageSHA256"] and obs["screenshot"]["path"]==str(E/"BEFORE-ADD.png")
  priorraw=read_raw(E/"OBSERVE-PROVIDER-CLOSURE.json",65536);prior=json.loads(priorraw)
  assert hashlib.sha256(priorraw).hexdigest()==REVIEW["observeClosureSHA256"] and prior["outcome"]=="FULL_RECORDED_CHILD_RETURN" and prior["payloadOutcome"]=="PREVIEW_READY_FOR_REVIEW"
  assert prior["workerNaturalExit"]==prior["independentPhysicalNaturalExit"]==0 and prior["withinOriginalWholeDeadline"] is True
  assert len(prior["observations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in prior["observations"])
  providerraw=REVIEW["observeProviderRaw"].encode();assert len(providerraw)<=65536 and hashlib.sha256(providerraw).hexdigest()==REVIEW["observeProviderSHA256"]
  pv=json.loads(providerraw);job=pv["job"]
  assert pv["ok"] is True and job["id"]==REVIEW["observeProviderJobID"] and job["status"]=="succeeded" and job["exit_code"]==0 and job["error"] is None and job["output_truncated"] is False
  assert created<=datetime.datetime.fromisoformat(job["started_at"]).timestamp()<=datetime.datetime.fromisoformat(job["finished_at"]).timestamp()<=review_at
  terminal=json.loads(job["output"].splitlines()[-1])
  assert terminal["phase"]=="DIRECT_PROVIDER_TERMINAL" and terminal["mode"]=="observe" and terminal["status"]=="PASS"
  assert terminal["physicalSHA256"]==REVIEW["observeClosureSHA256"] and terminal["preview"]["screenshot"]["sha256"]==REVIEW["reviewedImageSHA256"]
  save("OBSERVE-PROVIDER.raw.json",providerraw)
  persist("VISUAL-REVIEW.json",{k:v for k,v in REVIEW.items() if k!="observeProviderRaw"})
 assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<PLAN["maximumBoundSourceBytes"]
 save(MODE.upper()+"-DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
 persist(MODE.upper()+"-PROVIDER-ENTRY.json",{"atUTC":now(),"mode":MODE,"identity":provider,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"operationDeadlineUTC":ad["operationDeadlineUTC"],"admissionSHA256":sha(Q/"ADMISSION.actual.json"),"capacity":capacity})
 command=["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3",str(Q/"IMPORT.template.py"),MODE]
 if MODE=="add":command.append(REVIEW["reviewedImageSHA256"])
 out=(E/(MODE.upper()+"-STDOUT.log")).open("xb",buffering=0);err=(E/(MODE.upper()+"-STDERR.log")).open("xb",buffering=0);handles.extend((out,err))
 for handle in handles:os.fchown(handle.fileno(),501,20);os.fchmod(handle.fileno(),0o600)
 assert remaining(40,work=True)>(18 if MODE=="add" else 1)
 worker=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(worker)
 identity=m.process_identity(worker.pid);assert identity and identity["pid"]==identity["pgid"]==worker.pid and identity["ppid"]==os.getpid()
 persist(MODE.upper()+"-WORKER-LAUNCH.json",{"atUTC":now(),"identity":identity,"argv":command})
 for pipe in (worker.stdout,worker.stderr):os.set_blocking(pipe.fileno(),False)
 streams={worker.stdout.fileno():out,worker.stderr.fileno():err};logged=0;next_guard=time.monotonic()
 while streams or worker.poll() is None:
  allowance=remaining(work=True)
  if time.monotonic()>=next_guard:
   live_guard();monitor();next_guard=time.monotonic()+1
  ready,_,_=select.select(list(streams),[],[],min(.1,allowance))
  for fileno in ready:
   b=os.read(fileno,65536)
   if b:
    logged+=len(b);assert logged<=PLAN["maximumWorkerLogBytes"] and used()+len(b)<=CAP-RESERVE
    streams[fileno].write(b)
   else:del streams[fileno]
 transport.update(outcome="WORKER_TERMINAL",workerNaturalExit=worker.returncode)
except BaseException as exc:transport["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if worker is not None and worker.poll() is None:stopped=True;stop_local(worker)
 for probe in probes:
  if probe.poll() is None:stop_local(probe)
 for handle in handles:handle.close()
 transport.update(atUTC=now(),workerNaturalExit=worker.poll() if worker else None,workerWasStopped=stopped,operatorDispatched=worker is not None,recordedProbeCount=len(probe_rows),recordedProbesTerminal=all(q.poll() is not None for q in probes))
 try:persist(MODE.upper()+"-TRANSPORT-RESULT.json",transport,terminal=True)
 except BaseException as exc:
  transport["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
  print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","mode":MODE,"error":transport["persistenceError"],"transport":transport,"providerIdentity":provider}),flush=True)
# This attempt follows terminal/stop regardless of payload success.
try:
 assert worker is not None and worker.poll() is not None
 req={"mode":MODE,"deadlineEpoch":end-2,"workerPID":worker.pid,"workerPGID":worker.pid,"workerNaturalExit":worker.returncode}
 allowance=end-time.time()-2;assert allowance>3
 cp=subprocess.Popen(["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3",str(Q/"PHYSICAL.template.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:
  persist(MODE.upper()+"-PHYSICAL-LAUNCH.json",{"atUTC":now(),"pid":cp.pid,"pgid":cp.pid})
  a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=131072 and len(b)<=32768
 save(MODE.upper()+"-PHYSICAL-STDERR.log",b)
 raw=json.loads(a);macsha=save(MODE.upper()+"-PHYSICAL.mac-raw.json",a)
 mac={"naturalExit":cp.returncode,"sha256":macsha,"record":raw,"pid":cp.pid,"pgid":cp.pid}
 assert cp.returncode==0 and raw["outcome"]=="FULL_IMPORT_HELPER_RETURN"
except BaseException as exc:mac.update(error=type(exc).__name__+": "+str(exc)[:2000])
# Only a pre-operator refusal has a complete probe-only ownership inventory.
# After import dispatch, original durable CHILD/result inventory remains mandatory.
if worker is None:
 try:
  assert all(q.poll() is not None for q in procs+probes)
  request={"pids":[q.pid for q in procs+probes],"pgids":[q.pid for q in procs+probes],"deadlineEpoch":end-2,"metadataPSCapBytes":PLAN["metadataPSCapBytes"],"sampleIntervalSeconds":.25}
  code="\"\"\"Independent known process/group return only; never ASC or import payload acceptance.\"\"\"\nimport os,sys,json,time,datetime,subprocess\nassert os.getuid()==0\nrequest=REQUEST\nknown=set(request[\"pids\"]);groups=set(request[\"pgids\"]);checks=[]\nfor i in range(2):\n left=request[\"deadlineEpoch\"]-time.time();assert left>0\n p=subprocess.run([\"/bin/ps\",\"-axo\",\"pid=,pgid=\"],capture_output=True,text=True,timeout=min(3,left))\n assert p.returncode==0 and len(p.stdout.encode())+len(p.stderr.encode())<=request[\"metadataPSCapBytes\"]\n rows=[]\n for line in p.stdout.splitlines():\n  fields=line.split();assert len(fields)==2 and all(x.isdigit() for x in fields)\n  pid,pg=map(int,fields)\n  if pid in known or pg in groups:rows.append({\"pid\":pid,\"pgid\":pg})\n checks.append({\"atUTC\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\"remainingRecordedOwnedRows\":rows})\n if not i:\n  assert request[\"deadlineEpoch\"]-time.time()>request[\"sampleIntervalSeconds\"]\n  time.sleep(request[\"sampleIntervalSeconds\"])\nfull=all(not x[\"remainingRecordedOwnedRows\"] for x in checks) and time.time()<request[\"deadlineEpoch\"]\nrecord={\"schema\":\"NotebookPreEntryKnownScopeReturn.v1\",\"outcome\":\"FULL_KNOWN_SCOPE_RETURN\" if full else \"HANDOFF_REQUIRED\",\"pids\":sorted(known),\"pgids\":sorted(groups),\"checks\":checks,\"payloadAcceptance\":False,\"unknownOwnershipExcludedFromClaim\":True,\"deadlineEpoch\":request[\"deadlineEpoch\"]}\nprint(json.dumps(record,sort_keys=True),flush=True)\nsys.exit(0 if full else 1)\n".replace("request=REQUEST","request="+repr(request))
  allowance=end-time.time()-2;assert allowance>3
  cp=subprocess.Popen(ownedargv(code),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_ENTRY","mode":MODE,"atUTC":now(),"pid":cp.pid,"pgid":cp.pid,"knownPIDs":request["pids"],"knownPGIDs":request["pgids"]}),flush=True)
  try:a,b=cp.communicate(timeout=allowance)
  except BaseException:stop_local(cp);raise
  assert len(a)<=32768 and len(b)<=32768 and not b
  rr=json.loads(a);assert rr["outcome"]=="FULL_KNOWN_SCOPE_RETURN" and rr["payloadAcceptance"] is False and cp.returncode==0
  early_closure={"naturalExit":cp.returncode,"observerPID":cp.pid,"observerPGID":cp.pid,"sha256":hashlib.sha256(a).hexdigest(),"rawBase64":base64.b64encode(a).decode(),"record":rr}
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_TERMINAL","mode":MODE,"closure":early_closure}),flush=True)
 except BaseException as exc:early_closure={"outcome":"HANDOFF_REQUIRED","errorType":type(exc).__name__}
known={p.pid for p in procs+probes}

try:
 for index in range(2):
  rows=census(work=False)
  remaining_rows=[{"pid":x["pid"],"pgid":x["pgid"]} for x in rows if x["pid"] in known or x["pgid"] in known]
  samples.append({"atUTC":now(),"available":True,"remainingRecordedOwnedRows":remaining_rows})
  if index==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:samples.append({"atUTC":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
normal_physical=mac.get("naturalExit")==0 and mac.get("record",{}).get("outcome")=="FULL_IMPORT_HELPER_RETURN" and "error" not in mac and len(samples)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in samples) and time.time()<end
full=(normal_physical or (worker is None and early_closure.get("naturalExit")==0)) and len(samples)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in samples) and all(q.poll() is not None for q in probes) and time.time()<end
operation={}
try:operation=json.loads(read_raw(E/(MODE.upper()+"-RESULT.json"),131072))
except BaseException as exc:transport["workerResultError"]=type(exc).__name__+": "+str(exc)[:1000]
closure={"schema":"NotebookP69ImportProviderClosure.v1","atUTC":now(),"mode":MODE,"outcome":("FULL_RECORDED_CHILD_RETURN" if normal_physical else "FULL_PREOPERATOR_KNOWN_SCOPE") if full else "HANDOFF_REQUIRED","preEntryKnownScope":early_closure,"recordedMetadataProbes":probe_rows,"operatorDispatched":worker is not None,"payloadPhysicalQualified":normal_physical,"workerNaturalExit":worker.returncode if worker else None,"workerWasStopped":stopped,"independentPhysicalNaturalExit":mac.get("naturalExit"),"macPhysicalSHA256":mac.get("sha256"),"payloadOutcome":operation.get("outcome"),"observations":samples,"withinOriginalWholeDeadline":time.time()<end,"providerIdentity":provider,"providerNaturalTerminalRequired":True}
closure_persisted=False
try:
 final_bytes=allocated(final=True);assert final_bytes<=PLAN["ownMaxNewDiskBytes"]
 closure["combinedAllocatedBytesBeforeFinalReceipt"]=final_bytes
 closure_sha=persist(MODE.upper()+"-PROVIDER-CLOSURE.json",closure,physical=True);closure_persisted=True
 assert allocated(final=True)<=PLAN["ownMaxNewDiskBytes"]
except BaseException as exc:
 closure_sha=None;closure_persisted=False
 raw=(json.dumps(closure,indent=2,sort_keys=True)+"\n").encode();assert len(raw)<=32768
 print(json.dumps({"phase":"PHYSICAL_PROVIDER_STDOUT_ONLY","mode":MODE,"errorType":type(exc).__name__,"sha256":hashlib.sha256(raw).hexdigest(),"rawPhysicalBase64":base64.b64encode(raw).decode(),"resourceScopeClosed":full,"payloadAcceptance":False}),flush=True)
qualified=full and normal_physical and closure_persisted and not stopped and worker is not None and worker.returncode==0 and operation.get("protectedPreservationVerified") is True and "error" not in transport and "persistenceError" not in transport and "workerResultError" not in transport and operation.get("outcome") in ("PREVIEW_READY_FOR_REVIEW","IMPORTED_EXACT_NAME_AND_ACTION_COUNT")
summary={"phase":"DIRECT_PROVIDER_TERMINAL","atUTC":now(),"mode":MODE,"status":"PASS" if qualified else ("FULL_WITHOUT_PAYLOAD_ACCEPTANCE" if full else "HANDOFF_REQUIRED"),"physicalSHA256":closure_sha,"physicalPersistedOnMac":closure_persisted,"resourceScopeClosed":full,"operatorDispatched":worker is not None,"macPhysicalSHA256":mac.get("sha256"),"workerResultSHA256":sha(E/(MODE.upper()+"-RESULT.json")) if (E/(MODE.upper()+"-RESULT.json")).is_file() else None,"payloadOutcome":operation.get("outcome"),"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"operationDeadlineUTC":ad["operationDeadlineUTC"],"evidenceRoot":str(E),"noWorkflowRun":True,"NotesCalls":0,"NotebookActions":0,"automaticRetry":False,"automaticSuccessor":False,"providerNaturalTerminalRequired":True}
if qualified and MODE=="observe":
 preview=operation["preview"];summary["preview"]={"window":preview["window"],"screenshot":preview["screenshot"],"name":preview["name"],"observationSHA256":sha(E/"IMPORT-OBSERVATION.json")}
if qualified and MODE=="add":summary["nativeShortcut"]=operation["nativeShortcut"]
print(json.dumps(summary,ensure_ascii=False),flush=True)
sys.exit(0 if full else 1)
