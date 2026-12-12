"""New single-endpoint ASC binding of the existing direct finite Mac1 caller."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re,resource
sys.dont_write_bytecode=True
PLAN=ROOT_FILL_ASC_PLAN
AD=ROOT_FILL_ASC_ADMISSION
OPAQUE=ROOT_FILL_ASC_CONTROLS
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]==PLAN["phase"]=="asc-xcode-cloud-ciproduct-read-01"
assert ad["transportAttempt"]==PLAN["transportAttempt"]=="preentry-closure-02"
assert ad["getAttemptsMax"]==1 and ad["writesMax"]==0 and ad["automaticRetry"] is False and ad["automaticSuccessor"] is False
assert ad["directProvider"] is True and ad["GCPWrites"] is False and ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"]
assert isinstance(ad["peerScopes"],list) and ad["callerContract"]==PLAN["callerContract"]
assert ad["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
assert 32<end-time.time()<=60 and end-datetime.datetime.fromisoformat(ad["createdAtUTC"]).timestamp()==60
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert PLAN["wholeSeconds"]==60 and PLAN["activeSeconds"]==40 and PLAN["closureReserveSeconds"]==20
assert PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==16777216 and PLAN["osDiskBytes"]==4294967296 and PLAN["osRAMBytes"]==2684354560
for key in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=536870912
R=Path(PLAN["runRoot"]);Q=R/"control";ev=Q;N=R/"response"
assert not os.path.lexists(R)
for p in (R.parent,*R.parent.parents):assert p.is_dir() and not p.is_symlink()
assert R.parent.stat().st_uid==501 and R.parent.stat().st_gid==20 and os.stat("/dev/console").st_uid==501
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_asc_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"ASCGETOnly":True,"GCPWrites":False}),flush=True)
CAP=PLAN["metadataCapBytes"];RESERVE=64*1024
procs=[];probes=[];probe_rows=[];handles=[];local=[];mac_closure={};early_closure={}
def used():return sum(p.stat().st_size for root in (ev,N) if root.is_dir() for p in root.iterdir() if p.is_file())

def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original metadata cap, now inside the unchanged Mac forecast"
 assert allocated()+len(b)+4096<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 assert allocated()<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 return hashlib.sha256(b).hexdigest()

def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)

def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)

def ownedargv(code):
 return ["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3","-c",code]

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

def allocated():
 total=R.lstat().st_blocks*512 if os.path.lexists(R) else 0
 for root in (ev,N):
  if os.path.lexists(root):
   assert root.is_dir() and not root.is_symlink()
   total+=root.lstat().st_blocks*512
   for p in root.rglob("*"):
    assert not p.is_symlink()
    total+=p.lstat().st_blocks*512
 return total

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

def metadata(path):
 p=Path(path)
 for q in (p,*p.parents):assert not stat.S_ISLNK(q.lstat().st_mode)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and s.st_nlink==1
 return {"device":s.st_dev,"inode":s.st_ino,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"mtimeNS":s.st_mtime_ns,"ctimeNS":s.st_ctime_ns}
result={"outcome":"FAILED_OR_UNKNOWN","at":now(),"automaticRetry":False,"automaticSuccessor":False,"ASCGETOnly":True,"physicalClosureRequired":True}
p=None;stopped=False;start=time.monotonic();buffers=[bytearray(),bytearray()];decoded={};adsha=None;phase_stage="pre-entry qualification"
try:
 sourceBefore=read_raw(PLAN["originalObserverPath"],65536)
 assert hashlib.sha256(sourceBefore).hexdigest()==PLAN["originalObserverSHA256"]
 loaderBefore=metadata(PLAN["environmentLoader"])
 pre=PLAN["callerContract"]["prefix"]
 assert pre==["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1"]
 assert md(pre+["/bin/launchctl","managername"]).strip()=="Aqua"
 assert md(pre+["/usr/bin/id","-u"]).strip()=="501" and md(pre+["/usr/bin/id","-g"]).strip()=="20"
 pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
 total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
 report=md(["/usr/bin/memory_pressure","-Q"]);match=re.search(r"free percentage:\s*(\d+)%",report);assert match
 available=total*int(match.group(1))//100;free=shutil.disk_usage("/System/Volumes/Data").free
 needDisk=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]+PLAN["ownNEWBytes"];needRAM=PLAN["osRAMBytes"]+ad["peerAdditionalRAMBytes"]+PLAN["ownRAMBytes"]
 assert pressure==1 and free>=needDisk and available>=needRAM,{"free":free,"needDisk":needDisk,"freeRAM":available,"needRAM":needRAM,"pressure":pressure}
 rows=[]
 for line in md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
  x=line.strip().split(None,4)
  if len(x)==5 and any(k in x[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(x)
 assert not rows,{"unexpectedProducerRows":rows}
 decoded={}
 assert set(OPAQUE)==set(PLAN["controls"])
 for name,row in OPAQUE.items():
  assert Path(name).name==name
  b=base64.b64decode(row["base64"],validate=True)
  assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["controls"][name]
  decoded[name]=b
 assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"]) and active-time.time()>32
 for stage_dir in (R,Q,N):stage_dir.mkdir(mode=0o700);os.chown(stage_dir,501,20)
 for name,b in decoded.items():save(name,b);os.chmod(Q/name,0o644)
 adsha=save("ADMISSION.actual.json",(json.dumps(ad,ensure_ascii=False,indent=2)+"\n").encode())
 save("PLAN.actual.json",(json.dumps(PLAN,ensure_ascii=False,indent=2)+"\n").encode())
 assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
 save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
 command=pre+["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/bin/zsh","-c","source /Users/m1/.config/apple-signing/env.sh && exec /usr/bin/python3 -B "+str(Q/"asc_ci_product_read.py")+" "+str(R)]
 persist("DIRECT-ADMISSION.json",{"at":now(),"providerIdentity":provider,"sourceControls":PLAN["controls"],"callerContract":PLAN["callerContract"],"command":command,"admissionSHA256":adsha,"environmentLoaderMetadataBefore":loaderBefore,"capacity":{"freeBytes":free,"requiredDiskBytes":needDisk,"availableRAMBytes":available,"requiredRAMBytes":needRAM,"pressure":pressure},"method":"GET","endpoint":PLAN["endpoint"],"getAttemptsMax":1,"writesMax":0,"GCPWrites":False})
 phase_stage="bounded caller transport or schema"
 assert remaining(40,work=True)>32
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(p)
 ident=m.process_identity(p.pid);assert ident and ident["pid"]==ident["pgid"]==p.pid and ident["ppid"]==os.getpid()
 persist("CALLER-LAUNCH.json",{"at":now(),"identity":ident,"command":command})
 print(json.dumps({"phase":"ASC_GET_CALLER_ENTRY","at":now(),"identity":ident,"ASCGETOnly":True}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():0,p.stderr.fileno():1}
 while streams or p.poll() is None:
  allowance=remaining(.1,work=True)
  assert shutil.disk_usage("/System/Volumes/Data").free>=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]
  assert allocated()<=PLAN["ownNEWBytes"]
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fileno in rd:
   b=os.read(fileno,16384)
   if b:
    assert sum(map(len,buffers))+len(b)<=65536,"Complete withheld caller output cap"
    buffers[streams[fileno]].extend(b)
   else:del streams[fileno]
 a,b=map(bytes,buffers)
 result["callerOutput"]={"stdoutBytes":len(a),"stdoutSHA256":hashlib.sha256(a).hexdigest(),"stderrBytes":len(b),"stderrSHA256":hashlib.sha256(b).hexdigest(),"rawOutputPublished":False}
 raw=read_raw(N/"RESULT.json",65536);caller=json.loads(raw)
 terminal=json.loads(a)
 assert not b and terminal["phase"]=="ASC_READ_TERMINAL" and terminal["result"]==caller and terminal["resultSHA256"]==hashlib.sha256(raw).hexdigest()
 result.update(outcome="CALLER_TERMINAL",callerOutcome=caller["outcome"],callerResultSHA256=hashlib.sha256(raw).hexdigest(),entryDirectChildExitCode=p.returncode)
except BaseException as exc:result.update(errorType=type(exc).__name__,errorStage=phase_stage,callerOutcomeUncertain=p is not None,getCallerDispatched=p is not None)
finally:
 if p is not None and p.poll() is None:stopped=True;stop_local(p)
 for probe in probes:
  if probe.poll() is None:stop_local(probe)
 result.update(at=now(),elapsedSeconds=time.monotonic()-start,entryDirectChildExitCode=p.poll() if p is not None else None,entryWasStopped=stopped,getCallerDispatched=p is not None,recordedProbeCount=len(probe_rows),recordedProbesTerminal=all(q.poll() is not None for q in probes),runRootExistsAtTerminal=os.path.lexists(R))
 try:persist("TRANSPORT-RESULT.json",result,terminal=True)
 except BaseException as exc:
  result["transportPersistenceError"]=type(exc).__name__
  print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","errorType":type(exc).__name__,"transport":result,"providerIdentity":provider}),flush=True)
# Automatic independent closure; it cannot be skipped by a transport persistence error.
try:
 assert p is not None and p.poll() is not None
 raw=read_raw(N/"RESULT.json",65536)
 request={"deadlineEpoch":end-2,"entryPID":p.pid,"entryPGID":p.pid,"entryTerminalObserved":True,"entryDirectChildExitCode":p.returncode,"entryWasStopped":stopped,"admissionSHA256":adsha,"resultSHA256":hashlib.sha256(raw).hexdigest()}
 physical=decoded["ASC-PHYSICAL.template.py"].decode()
 replacements={"REQUEST=ROOT_FILL_ASC_PHYSICAL_REQUEST":"REQUEST="+repr(request),"PLAN=ROOT_FILL_ASC_PLAN":"PLAN="+repr(PLAN)}
 for key,value in replacements.items():
  assert physical.splitlines().count(key)==1;physical=physical.replace("\n"+key+"\n","\n"+value+"\n")
 allowance=end-time.time()-2;assert allowance>6
 cp=subprocess.Popen(ownedargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:
  persist("PHYSICAL-LAUNCH.json",{"at":now(),"pid":cp.pid,"pgid":cp.pid})
  a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=131072 and len(b)<=65536 and not b
 j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL"
 rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True)
 assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"]
 save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr)
 mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
 assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:mac_closure.update(outcome="HANDOFF_REQUIRED",errorType=type(exc).__name__)
# A missing namespace/result cannot bypass an independent known-scope attempt.
if mac_closure.get("externalReadNaturalExit")!=0 or mac_closure.get("receipt",{}).get("outcome")!="FULL_PHYSICAL_RETURN":
 try:
  assert all(q.poll() is not None for q in procs+probes)
  request={"pids":[q.pid for q in procs+probes],"pgids":[q.pid for q in procs+probes],"deadlineEpoch":end-2,"metadataPSCapBytes":PLAN["metadataPSCapBytes"],"sampleIntervalSeconds":5}
  code="\"\"\"Independent known process/group return only; never ASC or import payload acceptance.\"\"\"\nimport os,sys,json,time,datetime,subprocess\nassert os.getuid()==0\nrequest=REQUEST\nknown=set(request[\"pids\"]);groups=set(request[\"pgids\"]);checks=[]\nfor i in range(2):\n left=request[\"deadlineEpoch\"]-time.time();assert left>0\n p=subprocess.run([\"/bin/ps\",\"-axo\",\"pid=,pgid=\"],capture_output=True,text=True,timeout=min(4,left))\n assert p.returncode==0 and len(p.stdout.encode())+len(p.stderr.encode())<=request[\"metadataPSCapBytes\"]\n rows=[]\n for line in p.stdout.splitlines():\n  fields=line.split();assert len(fields)==2 and all(x.isdigit() for x in fields)\n  pid,pg=map(int,fields)\n  if pid in known or pg in groups:rows.append({\"pid\":pid,\"pgid\":pg})\n checks.append({\"atUTC\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\"remainingRecordedOwnedRows\":rows})\n if not i:\n  assert request[\"deadlineEpoch\"]-time.time()>request[\"sampleIntervalSeconds\"]\n  time.sleep(request[\"sampleIntervalSeconds\"])\nfull=all(not x[\"remainingRecordedOwnedRows\"] for x in checks) and time.time()<request[\"deadlineEpoch\"]\nrecord={\"schema\":\"NotebookPreEntryKnownScopeReturn.v1\",\"outcome\":\"FULL_KNOWN_SCOPE_RETURN\" if full else \"HANDOFF_REQUIRED\",\"pids\":sorted(known),\"pgids\":sorted(groups),\"checks\":checks,\"payloadAcceptance\":False,\"unknownOwnershipExcludedFromClaim\":True,\"deadlineEpoch\":request[\"deadlineEpoch\"]}\nprint(json.dumps(record,sort_keys=True),flush=True)\nsys.exit(0 if full else 1)\n".replace("request=REQUEST","request="+repr(request))
  allowance=end-time.time()-2;assert allowance>6
  cp=subprocess.Popen(ownedargv(code),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_ENTRY","at":now(),"pid":cp.pid,"pgid":cp.pid,"knownPIDs":request["pids"],"knownPGIDs":request["pgids"]}),flush=True)
  try:a,b=cp.communicate(timeout=allowance)
  except BaseException:stop_local(cp);raise
  assert len(a)<=32768 and len(b)<=32768 and not b
  rr=json.loads(a);assert rr["outcome"]=="FULL_KNOWN_SCOPE_RETURN" and rr["payloadAcceptance"] is False and cp.returncode==0
  early_closure={"naturalExit":cp.returncode,"observerPID":cp.pid,"observerPGID":cp.pid,"sha256":hashlib.sha256(a).hexdigest(),"rawBase64":base64.b64encode(a).decode(),"record":rr}
  print(json.dumps({"phase":"PREENTRY_PHYSICAL_TERMINAL","closure":early_closure}),flush=True)
 except BaseException as exc:early_closure={"outcome":"HANDOFF_REQUIRED","errorType":type(exc).__name__}
known={x.pid for x in procs+probes}

try:
 for iteration in range(2):
  q=md(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],t=remaining(1),work=False);rows=[]
  for line in q.splitlines():
   f=line.split(None,3)
   if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
  local.append({"at":now(),"available":True,"remainingRecordedOwnedRows":rows})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"errorType":type(exc).__name__})
normal_physical=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "errorType" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
full=(normal_physical or early_closure.get("naturalExit")==0) and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and all(q.poll() is not None for q in probes) and time.time()<=end
physical={"at":now(),"outcome":("FULL_RECORDED_CHILD_RETURN" if normal_physical else "FULL_KNOWN_SCOPE_WITHOUT_PAYLOAD") if full else "HANDOFF_REQUIRED","remote":mac_closure,"preEntryKnownScope":early_closure,"recordedMetadataProbes":probe_rows,"payloadPhysicalQualified":normal_physical,"directKnownChildObservations":local,"providerIdentity":provider,"directProviderNaturalTerminalRequired":True,"withinOriginalWholeDeadline":time.time()<=end,"automaticSuccessor":False,"retainedBytesNotFreed":True}
physical_persisted=False
try:
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss<=PLAN["ownRAMBytes"]
 physical["allocatedBytesBeforeFinalReceipt"]=allocated()
 physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True);physical_persisted=True
except BaseException as exc:
 physical_sha=None
 raw=(json.dumps(physical,indent=2,sort_keys=True)+"\n").encode();assert len(raw)<=32768
 print(json.dumps({"phase":"PHYSICAL_PROVIDER_STDOUT_ONLY","errorType":type(exc).__name__,"sha256":hashlib.sha256(raw).hexdigest(),"rawPhysicalBase64":base64.b64encode(raw).decode(),"resourceScopeClosed":full,"payloadAcceptance":False}),flush=True)
caller=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
completed=full and normal_physical and physical_persisted and p is not None and p.returncode==0 and not stopped and result.get("outcome")=="CALLER_TERMINAL" and "transportPersistenceError" not in result and caller.get("completedRead") is True
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"providerIdentity":provider,"status":"COMPLETED_ASC_CIPRODUCT_READ" if completed else ("REFUSED_BEFORE_CALLER_WITH_KNOWN_SCOPE_RETURN" if full and p is None else "FAILED_OR_HANDOFF_REQUIRED"),"qualificationOutcome":caller.get("outcome"),"httpStatus":caller.get("httpStatus"),"errorCodes":caller.get("errorCodes"),"productID":caller.get("productID") if completed else None,"productAccessible":bool(completed and caller.get("productAccessible")),"physical":physical,"physicalSHA256":physical_sha,"physicalPersistedOnMac":physical_persisted,"resourceScopeClosed":full,"GETCallerDispatched":p is not None,"evidence":str(R),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"macPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"macPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"credentialsPrinted":False,"GCPWrites":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if completed else 1)
