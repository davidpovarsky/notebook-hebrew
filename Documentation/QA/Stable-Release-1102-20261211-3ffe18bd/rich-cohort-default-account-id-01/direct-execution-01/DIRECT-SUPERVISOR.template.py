"""Separate direct Mac1 default-account-ID qualification; original staged producer remains unchanged."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re,fcntl
sys.dont_write_bytecode=True
PLAN=ROOT_FILL_ACCOUNT_ID_PLAN
AD=ROOT_FILL_ACCOUNT_ID_ADMISSION
OPAQUE=ROOT_FILL_ACCOUNT_ID_CONTROLS
PROVIDER_RAW=ROOT_FILL_STAGE_PROVIDER_BYTES
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert PLAN["runtimeAdmission"] is False and PLAN["runtimeAuthority"] is None
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-default-account-id" and ad["transportPhase"]=="default-account-id-direct-execution-01"
assert ad["defaultAccountIDReadOnly"] is True and ad["automaticSuccessor"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["notesReadCommandsMax"]==1 and ad["notesWritesMax"]==0
assert ad["expectedTarget"]==PLAN["expectedTarget"]
assert ad["directProvider"] is True and ad["GCPWrites"] is False and ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"]
assert isinstance(ad["peerScopes"],list)
assert ad["callerContract"]==PLAN["callerContract"]
assert ad["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
assert 32<end-time.time()<=120 and end-datetime.datetime.fromisoformat(ad["at"]).timestamp()==120
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert PLAN["wholeSeconds"]==120 and PLAN["activeSeconds"]==100 and PLAN["closureReserveSeconds"]==20
assert PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==33554432 and PLAN["osDiskBytes"]==4294967296 and PLAN["osRAMBytes"]==2684354560
for key in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=536870912
Q=Path(PLAN["controlRoot"]);ev=Q;N=Path(PLAN["evidenceRoot"]);C=N/"caller";I=Path(PLAN["inputRoot"])
assert Q.parent==N.parent==I.parent and Q!=N and not os.path.lexists(Q) and not os.path.lexists(N)
for p in (I,*I.parents):assert p.is_dir() and not p.is_symlink()
assert I.stat().st_uid==I.parent.stat().st_uid==501 and I.stat().st_gid==I.parent.stat().st_gid==20
assert os.stat("/dev/console").st_uid==501
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_permission_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"defaultAccountIDReadOnly":True,"GCPWrites":False}),flush=True)
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];local=[];mac_closure={}
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())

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
 total=0
 for root in (ev,N):
  if os.path.lexists(root):
   assert root.is_dir() and not root.is_symlink()
   total+=root.lstat().st_blocks*512
   for p in root.rglob("*"):
    assert not p.is_symlink()
    total+=p.lstat().st_blocks*512
 return total

def md(args,t=4,work=True):
 timeout=remaining(t,work);q=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 stdout=q.stdout.encode();stderr=q.stderr.encode()
 limit=PLAN["metadataPSCapBytes"] if args[:2]==["/bin/ps","-axo"] else 262144
 diagnostic={"command":args[0],"returncode":q.returncode,"stdoutBytes":len(stdout),"stderrBytes":len(stderr),"stdoutRowCount":len(q.stdout.splitlines()),"stdoutSHA256":hashlib.sha256(stdout).hexdigest(),"stderrSHA256":hashlib.sha256(stderr).hexdigest(),"limitBytes":limit}
 assert q.returncode==0 and len(stdout)+len(stderr)<=limit,diagnostic
 return q.stdout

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
proof={}
for name,row in PLAN["stageReceipts"].items():
    b=read_raw(row["path"],65536);assert hashlib.sha256(b).hexdigest()==row["sha256"];proof[name]=json.loads(b)
assert hashlib.sha256(PROVIDER_RAW).hexdigest()==PLAN["stageProviderSHA256"]
pv=json.loads(PROVIDER_RAW);j=pv["job"]
assert pv["ok"] is True and j["id"]==PLAN["stageProviderJobID"] and j["status"]=="succeeded" and j["exit_code"]==0 and j["error"] is None and j["output_truncated"] is False
r=proof["result"];ph=proof["physical"];ag=proof["aggregate"]
assert r["outcome"]=="PASS_RICH_INPUT_STAGE" and r["fileCount"]==30 and r["payloadBytes"]==42161 and r["unchanged"] is True and r["protectedBefore"]==r["protectedAfter"]
assert {x["name"]:{"bytes":x["bytes"],"sha256":x["sha256"]} for x in r["files"]}==PLAN["originalInputFiles"]
assert r["nativeAppLaunches"]==r["nativeNotesCalls"]==r["syntaxCalls"]==0
assert ph["outcome"]=="FULL_PHYSICAL_RETURN" and ph["stageResultSHA256"]==PLAN["stageReceipts"]["result"]["sha256"] and ph["completeStageFilesVerified"] is True and ph["ledgerReadOnlyLockFree"] is True
assert len(ph["samples"])==2 and all(not x["remaining"] for x in ph["samples"])
assert ag["outcome"]=="FULL_RECORDED_CHILD_RETURN" and ag["remote"]["externalReadNaturalExit"]==0 and ag["remote"]["receipt"]["sha256"]==PLAN["stageReceipts"]["physical"]["sha256"]
assert len(ag["directKnownChildObservations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in ag["directKnownChildObservations"])
last=json.loads(j["output"].splitlines()[-1])
assert last["status"]=="PASS" and last["physicalSHA256"]==PLAN["stageReceipts"]["aggregate"]["sha256"] and last["workerResultSHA256"]==PLAN["stageReceipts"]["result"]["sha256"] and last["macPhysicalSHA256"]==PLAN["stageReceipts"]["physical"]["sha256"]
assert datetime.datetime.fromisoformat(j["finished_at"])<datetime.datetime.fromisoformat(r["phaseDeadlineUTC"])
for name,want in PLAN["producerInputHashes"].items():assert hashlib.sha256(read_raw(I/name,65536)).hexdigest()==want
decoded={}
assert set(OPAQUE)==set(PLAN["controls"])
for name,row in OPAQUE.items():
    assert Path(name).name==name
    b=base64.b64decode(row["base64"],validate=True)
    assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["controls"][name]
    decoded[name]=b
# Bind the completed permission observation as historical custody only; the new JXA checks permission afresh.
previous={}
for name,row in PLAN["permissionReceipts"].items():
    b=read_raw(row["path"],65536);assert hashlib.sha256(b).hexdigest()==row["sha256"];previous[name]=json.loads(b)
pp=json.loads(decoded["PERMISSION-PROVIDER.raw.json"]);pj=pp["job"]
assert pp["ok"] is True and pj["id"]==PLAN["permissionProviderJobID"] and pj["status"]=="succeeded" and pj["exit_code"]==0 and pj["error"] is None and pj["output_truncated"] is False
pr=previous["result"];pf=previous["physical"];pa=previous["aggregate"]
assert pr["outcome"]=="PERMITTED_AT_CHECK" and pr["permissionGrantedAtCheck"] is True and pr["producerInputsUnchanged"] is True and pr["notesEvents"]==pr["notesWrites"]==0
assert pr["nativeResult"]["rawOSStatus"]==0 and pr["nativeResult"]["before"]==pr["nativeResult"]["after"] and pr["nativeResult"]["before"]["instance"]==PLAN["expectedTarget"]
assert pf["outcome"]=="FULL_PHYSICAL_RETURN" and pf["resultSHA256"]==PLAN["permissionReceipts"]["result"]["sha256"] and pf["sourceAndProducerInputsUnchanged"] is True and pf["ledgerReadOnlyLockFree"] is True
assert pf["callerContract"]["prefix"]==PLAN["callerContract"]["prefix"] and pf["callerContract"]["pythonPath"]==PLAN["callerContract"]["pythonPath"] and pf["callerContract"]["osascriptPath"]==PLAN["callerContract"]["osascriptPath"]
assert len(pf["samples"])==2 and all(not x["remaining"] for x in pf["samples"])
assert pa["outcome"]=="FULL_RECORDED_CHILD_RETURN" and pa["remote"]["externalReadNaturalExit"]==0 and pa["remote"]["receipt"]["sha256"]==PLAN["permissionReceipts"]["physical"]["sha256"]
assert len(pa["directKnownChildObservations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in pa["directKnownChildObservations"])
pt=json.loads(pj["output"].splitlines()[-1])
assert pt["status"]=="COMPLETED_PERMISSION_READ" and pt["permissionGrantedAtCheck"] is True and pt["physicalSHA256"]==PLAN["permissionReceipts"]["aggregate"]["sha256"] and pt["workerResultSHA256"]==PLAN["permissionReceipts"]["result"]["sha256"] and pt["macPhysicalSHA256"]==PLAN["permissionReceipts"]["physical"]["sha256"]
assert datetime.datetime.fromisoformat(pj["finished_at"])<datetime.datetime.fromisoformat(pf["absoluteDeadlineUTC"])
pre=PLAN["callerContract"]["prefix"]
assert pre==["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
assert md(pre+["/bin/launchctl","managername"]).strip()=="Aqua"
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
ledger=Path(PLAN["ledgerLock"])
assert all(not p.is_symlink() for p in (ledger,*ledger.parents))
fd=os.open(ledger,os.O_RDONLY|os.O_NOFOLLOW)
try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
finally:os.close(fd)
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"]) and active-time.time()>32
for p in (Q,N):p.mkdir(mode=0o700);os.chown(p,501,20)
for name,b in decoded.items():save(name,b);os.chmod(Q/name,0o644)
adraw=(json.dumps(ad,ensure_ascii=False,indent=2)+"\n").encode();adsha=save("ADMISSION.actual.json",adraw)
save("PLAN.actual.json",(json.dumps(PLAN,ensure_ascii=False,indent=2)+"\n").encode())
save("STAGE-PROVIDER.raw.json",PROVIDER_RAW)
assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
pythonDeadline=datetime.datetime.fromtimestamp(active,datetime.timezone.utc).isoformat()
command=pre+["/usr/bin/python3",str(Q/"default_account_id.py"),"--fixtures",str(I),"--evidence",str(C),"--deadline-utc",pythonDeadline,"--admission",str(Q/"ADMISSION.actual.json"),"--admission-sha256",adsha]
persist("DIRECT-ADMISSION.json",{"at":now(),"providerIdentity":provider,"sourceControls":PLAN["controls"],"callerContract":PLAN["callerContract"],"command":command,"admissionSHA256":adsha,"capacity":{"freeBytes":free,"requiredDiskBytes":needDisk,"availableRAMBytes":available,"requiredRAMBytes":needRAM,"pressure":pressure},"stageAuthority":PLAN["stageReceipts"],"permissionPredecessor":PLAN["permissionReceipts"],"nativePermissionCallAttemptsMax":1,"notesReadCommandsMax":1,"notesWritesMax":0,"GCPWrites":False})
result={"outcome":"FAILED_OR_UNKNOWN","mode":"default-account-id","at":now(),"automaticRetry":False,"automaticSuccessor":False,"defaultAccountIDReadOnly":True,"physicalClosureRequired":True}
p=None;stopped=False;start=time.monotonic()
try:
    out=(ev/"STDOUT.log").open("xb",buffering=0);err=(ev/"STDERR.log").open("xb",buffering=0);handles.extend((out,err))
    for f in handles:os.fchown(f.fileno(),501,20);os.fchmod(f.fileno(),0o600)
    assert remaining(100,work=True)>32
    p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(p)
    identity=m.process_identity(p.pid);assert identity and identity["pid"]==identity["pgid"]==p.pid and identity["ppid"]==os.getpid()
    persist("CALLER-LAUNCH.json",{"at":now(),"identity":identity,"command":command})
    print(json.dumps({"phase":"DEFAULT_ACCOUNT_CALLER_ENTRY","at":now(),"identity":identity,"defaultAccountIDReadOnly":True}),flush=True)
    for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
    streams={p.stdout.fileno():out,p.stderr.fileno():err}
    while streams or p.poll() is None:
        allowance=remaining(work=True)
        assert shutil.disk_usage("/System/Volumes/Data").free>=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]
        assert allocated()<=PLAN["ownNEWBytes"]
        rd,_,_=select.select(list(streams),[],[],allowance)
        for fileno in rd:
            b=os.read(fileno,65536)
            if b:
                assert used()+len(b)<=CAP-RESERVE
                streams[fileno].write(b)
            else:del streams[fileno]
    raw=read_raw(C/"RESULT.json",65536);caller=json.loads(raw)
    terms=jsonlines(ev/"STDOUT.log");assert len(terms)==1 and terms[0]==caller
    result.update(outcome="CALLER_TERMINAL",callerOutcome=caller["outcome"],callerResultSHA256=hashlib.sha256(raw).hexdigest(),entryDirectChildExitCode=p.returncode)
except BaseException as exc:result.update(error=type(exc).__name__+": "+str(exc)[:2000],callerOutcomeUncertain=p is not None)
finally:
    if p is not None and p.poll() is None:stopped=True;stop_local(p)
    for f in handles:f.close()
    result.update(at=now(),elapsedSeconds=time.monotonic()-start,entryDirectChildExitCode=p.poll() if p is not None else None,entryWasStopped=stopped)
    try:persist("TRANSPORT-RESULT.json",result,terminal=True)
    except BaseException as exc:
        result["transportPersistenceError"]=type(exc).__name__+": "+str(exc)[:2000]
        print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","error":result["transportPersistenceError"]}),flush=True)
# A transport failure never skips the independent physical attempt.
try:
    assert p is not None and p.poll() is not None
    raw=read_raw(C/"RESULT.json",65536)
    request={"mode":"default-account-id","deadlineEpoch":end-2,"entryPID":p.pid,"entryPGID":p.pid,"entryTerminalObserved":True,"entryDirectChildExitCode":p.returncode,"entryWasStopped":stopped,"admissionSHA256":adsha,"resultSHA256":hashlib.sha256(raw).hexdigest()}
    physical=decoded["ACCOUNT-ID-PHYSICAL.template.py"].decode()
    replacements={"REQUEST=ROOT_FILL_PHYSICAL_REQUEST":"REQUEST="+repr(request),"PLAN=ROOT_FILL_ACCOUNT_ID_PLAN":"PLAN="+repr(PLAN)}
    for key,value in replacements.items():
        assert physical.splitlines().count(key)==1;physical=physical.replace("\n"+key+"\n","\n"+value+"\n")
    allowance=end-time.time()-2;assert allowance>6
    cp=subprocess.Popen(ownedargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
    try:
        persist("PHYSICAL-LAUNCH.json",{"at":now(),"pid":cp.pid,"pgid":cp.pid})
        a,b=cp.communicate(timeout=allowance)
    except BaseException:stop_local(cp);raise
    assert len(a)<=256*1024 and len(b)<=128*1024
    save("PHYSICAL-STDERR.log",b);j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL"
    rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True)
    assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"]
    save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr)
    mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
    assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:mac_closure.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
    for iteration in range(2):
        q=md(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],t=remaining(1),work=False)
        rows=[]
        for line in q.splitlines():
            f=line.split(None,3)
            if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
        local.append({"at":now(),"available":True,"remainingRecordedOwnedRows":rows})
        if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
full=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":"default-account-id","remote":mac_closure,"directKnownChildObservations":local,"providerIdentity":provider,"directProviderNaturalTerminalRequired":True,"withinOriginalWholeDeadline":time.time()<=end,"automaticSuccessor":False,"retainedBytesNotFreed":True}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
    physical_sha=None;full=False
    print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
caller=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
completed=full and p is not None and p.returncode==0 and not stopped and result.get("outcome")=="CALLER_TERMINAL" and "transportPersistenceError" not in result
permitted=completed and caller.get("permissionGrantedAtCheck") is True
qualified=completed and caller.get("defaultAccountIDReadCompleted") is True and caller.get("outcome")=="QUALIFIED_DEFAULT_ACCOUNT_ID"
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"providerIdentity":provider,"status":"COMPLETED_DEFAULT_ACCOUNT_READ" if completed else "FAILED_OR_HANDOFF_REQUIRED","qualificationOutcome":caller.get("outcome"),"permissionGrantedAtCheck":permitted,"defaultAccountIDReadCompleted":qualified,"defaultAccountID":caller.get("defaultAccountID") if qualified else None,"notesReadCommandAttempts":caller.get("notesReadCommandAttempts"),"notesLowLevelAppleEventCount":None,"permissionPortableToDifferentCaller":False,"callerContract":PLAN["callerContract"],"physical":physical,"physicalSHA256":physical_sha,"evidence":str(ev),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"macPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"macPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"GCPWrites":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if completed else 1)
