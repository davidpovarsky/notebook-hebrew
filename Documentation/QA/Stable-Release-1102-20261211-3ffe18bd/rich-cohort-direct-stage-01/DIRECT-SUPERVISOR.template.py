"""Direct Mac1 transport binding of e640's finite stage and automatic physical sequence."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil,stat,socket,importlib.util,re
sys.dont_write_bytecode=True
MODE="stage"
PLAN=ROOT_FILL_DIRECT_PLAN
AD=ROOT_FILL_FRESH_ADMISSION
OPAQUE=ROOT_FILL_OPAQUE_CONTROLS
FILES=ROOT_FILL_SMALL_FILES
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert PLAN["state"]=="SOURCE_ONLY_REQUIRES_SEPARATE_DIRECT_GRANT"
ad=AD
assert ad["directProvider"] is True and ad["GCPWrites"] is False
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"] and isinstance(ad["peerScopes"],list)
assert ad["transportPhase"]=="rich-input-direct-stage" and ad["phase"]=="rich-input-file-stage"
assert ad["directPlanSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
assert ad["peerAdditionalGCPBudgetBytes"]==0 and ad["GCPPeerScopeReference"]=="DIRECT_MAC_PROVIDER_NO_GCP_OPERATION_OR_RESERVATION"
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert 20<end-time.time()<=120 and end-datetime.datetime.fromisoformat(ad["at"]).timestamp()==120
active=end-20
assert type(ad["peerAdditionalBudgetBytes"]) is int and ad["peerAdditionalBudgetBytes"]>=536870912
assert type(ad["peerAdditionalRAMBytes"]) is int and ad["peerAdditionalRAMBytes"]>=536870912
assert PLAN["wholeSeconds"]==120 and PLAN["activeSeconds"]==100 and PLAN["closureReserveSeconds"]==20
assert PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==33554432
assert PLAN["osDiskBytes"]==4294967296 and PLAN["osRAMBytes"]==2684354560
decoded={}
for name,row in OPAQUE.items():
 assert name in ("FILE-STAGE-ENTRY.template.py","PHYSICAL-FILE-STAGE.template.py","EXECUTION-BINDING.json")
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]==PLAN["controls"][name]
 decoded[name]=b
assert len(decoded)==3
cfgbytes=decoded["EXECUTION-BINDING.json"];cfg=json.loads(cfgbytes)
assert ad["executionBindingSHA256"]==hashlib.sha256(cfgbytes).hexdigest()==PLAN["originalExecutionBindingSHA256"]
assert ad["owner"]==cfg["owner"] and ad["sourceSHA"]==cfg["sourceSHA"]
assert ad["fixtureManifestSHA256"]==cfg["inputFiles"]["FIXTURE-MANIFEST.json"]["sha256"]
assert cfg["stageRoot"]==PLAN["stageRoot"] and cfg["inputRoot"]==PLAN["inputRoot"] and cfg["stageEvidencePath"]==PLAN["stageEvidencePath"]
assert set(FILES)==set(cfg["inputFiles"]) and len(FILES)==30 and sum(x["bytes"] for x in FILES.values())==42161
for name,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True);expected=cfg["inputFiles"][name]
 assert len(b)==row["bytes"]==expected["bytes"] and hashlib.sha256(b).hexdigest()==expected["sha256"]
archive_files=FILES
cfg["_sha256"]=hashlib.sha256(cfgbytes).hexdigest()
remote=decoded["FILE-STAGE-ENTRY.template.py"].decode()
replacements={"AD=ROOT_FILL_FRESH_ADMISSION":"AD="+repr(ad),"CFG=ROOT_FILL_EXECUTION_BINDING":"CFG="+repr(cfg),"FILES=ROOT_FILL_SMALL_FILES":"FILES="+repr(archive_files)}
for key,value in replacements.items():
 assert remote.splitlines().count(key)==1
 remote=remote.replace("\n"+key+"\n","\n"+value+"\n")
assert "ROOT_FILL_" not in remote and len(remote.encode())<120000
Q=Path(PLAN["controlRoot"]);ev=Q;N=Path(cfg["stageRoot"])
assert Q.parent==N.parent and Q!=N and not Q.is_relative_to(N) and not N.is_relative_to(Q)
assert not os.path.lexists(Q) and not os.path.lexists(N) and Q.parent.is_dir()
for p in (Q.parent,*Q.parent.parents):assert not p.is_symlink()
assert Q.parent.stat().st_uid==501 and Q.parent.stat().st_gid==20
assert os.stat("/dev/console").st_uid==501
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_direct_identity",PLAN["identityModulePath"])
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"ownRAMBytes":PLAN["ownRAMBytes"],"ownNEWBytes":PLAN["ownNEWBytes"],"GCPWrites":False,"nativeAppLaunches":0,"nativeNotesCalls":0}),flush=True)
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];entry={};terminal={};mac_closure={};local=[]
start=time.monotonic()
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
pre=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
assert md(pre+["/bin/launchctl","managername"]).strip()=="Aqua"
pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
report=md(["/usr/bin/memory_pressure","-Q"]);match=re.search(r"free percentage:\s*(\d+)%",report);assert match
available=total*int(match.group(1))//100
free=shutil.disk_usage("/System/Volumes/Data").free
needDisk=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]+PLAN["ownNEWBytes"]
needRAM=PLAN["osRAMBytes"]+ad["peerAdditionalRAMBytes"]+PLAN["ownRAMBytes"]
assert pressure==1 and free>=needDisk and available>=needRAM,{"free":free,"needDisk":needDisk,"freeRAM":available,"needRAM":needRAM,"pressure":pressure}
rows=[]
for line in md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
 x=line.strip().split(None,4)
 if len(x)==5 and any(k in x[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(x)
assert not rows,{"unexpectedProducerRows":rows}
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"]) and active>time.time()
ev.mkdir(mode=0o700);os.chown(ev,501,20)
for name,b in decoded.items():save(name,b)
save("DIRECT-PLAN.json",(json.dumps(PLAN,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode())
save("ADMISSION.actual.json",(json.dumps(ad,indent=2,sort_keys=True)+"\n").encode())
assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
persist("DIRECT-ADMISSION.json",{"at":now(),"providerIdentity":provider,"capacity":{"freeBytes":free,"needDiskBytes":needDisk,"availableRAMBytes":available,"needRAMBytes":needRAM,"pressure":pressure},"directPlanSHA256":ad["directPlanSHA256"],"originalBindingSHA256":cfg["_sha256"],"controlHashes":{name:hashlib.sha256(b).hexdigest() for name,b in decoded.items()},"stageExecutionSourceSHA256":hashlib.sha256(remote.encode()).hexdigest(),"directExecutionSourceSHA256":hashlib.sha256(ACTUAL_SOURCE).hexdigest(),"directExecutionSourceBytes":len(ACTUAL_SOURCE),"nativeAppLaunches":0,"nativeNotesCalls":0,"GCPWrites":False})
save("REMOTE.actual.py",remote.encode())
result={"outcome":"FAILED","mode":MODE,"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"automaticSuccessor":False,"noResidentArchive":True,"physicalClosureRequired":True}
p=None
try:
 out=(ev/"STDOUT.log").open("xb",buffering=0);err=(ev/"STDERR.log").open("xb",buffering=0);handles.extend((out,err))
 for f in handles:os.fchown(f.fileno(),501,20);os.fchmod(f.fileno(),0o600)
 remaining(work=True)
 p=subprocess.Popen(ownedargv(remote),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(p)
 persist("OWNED-STAGE-ENTRY.json",{"at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE})
 print(json.dumps({"phase":"OWNED_STAGE_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():out,p.stderr.fileno():err}
 while streams or p.poll() is None:
  allowance=remaining(work=True)
  assert shutil.disk_usage("/System/Volumes/Data").free>=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]
  assert allocated()<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,65536)
   if b:
    assert used()+len(b)<=CAP-RESERVE,"Original metadata cap, now inside the unchanged Mac forecast"
    streams[fd].write(b)
   else:del streams[fd]
 rows=jsonlines(ev/"STDERR.log")+jsonlines(ev/"STDOUT.log")
 roots=[r for r in rows if r.get("phase")==("ROOT_STAGE_ENTRY" if MODE=="stage" else "ROOT_ARCHIVE_ENTRY")]
 assert len(roots)==1;entry=roots[0]
 if MODE=="stage":
  terms=[r for r in rows if r.get("phase")=="STAGE_TERMINAL"];assert len(terms)==1;terminal=terms[0]
  result["remoteResultOutcome"]=terminal["outcome"]
 else:
  launches=[r for r in rows if "launcherPID" in r and "childPID" in r and "childPGID" in r]
  terms=[r for r in rows if "childExitCode" in r and "outerDeadlineExceeded" in r]
  assert len(launches)==len(terms)==1
  assert launches[0]["launcherPID"]==entry["rootPID"]
  entry.update(launches[0]);terminal=terms[0]
 terminal={k:v for k,v in terminal.items() if k!="rawResultBase64"}
 result.update(outcome="ORIGINAL_ROUTE_TERMINAL",rootEntry=entry,remoteTerminal=terminal,stageChildExitCode=p.returncode)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc)[:2000],remoteOutcomeUncertain=p is not None)
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for f in handles:f.close()
 result.update(transportEndedAt=now(),elapsedSeconds=time.monotonic()-start,stageChildExitCode=p.poll() if p is not None else None)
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
  terms=[r for r in rows if r.get("phase")=="STAGE_TERMINAL"];assert len(terms)<=1
  request.update(resultSHA256=terms[0]["sha256"] if terms else None,rawResultBase64=terms[0]["rawResultBase64"] if terms else None,admissionCanonicalSHA256=hashlib.sha256(json.dumps(ad,sort_keys=True,separators=(",",":")).encode()).hexdigest(),entryDirectChildExitCode=p.returncode)
 else:
  launches=[r for r in rows if "launcherPID" in r and "childPID" in r and "childPGID" in r]
  terms=[r for r in rows if "childExitCode" in r and "outerDeadlineExceeded" in r]
  assert len(launches)==len(terms)==1
  assert launches[0]["launcherPID"]==root["rootPID"]
  request.update({k:launches[0][k] for k in ("childPID","childPGID")})
  request["launcherTerminalObserved"]=True
 physical=(Q/"PHYSICAL-FILE-STAGE.template.py").read_text().replace("REQUEST=ROOT_FILL_PHYSICAL_REQUEST","REQUEST="+repr(request)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
 assert "ROOT_FILL_" not in physical
 allowance=end-time.time()-2;assert allowance>6
 cp=subprocess.Popen(ownedargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:a,b=cp.communicate(timeout=allowance)
 except BaseException:
  stop_local(cp);raise
 assert len(a)<=8*1024**2 and len(b)<=128*1024,"Physical metadata exceeded bound"
 save("PHYSICAL-STDERR.log",b)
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
  q=md(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],t=allowance,work=False)
  rows=[]
  if isinstance(q,str):
   for line in q.splitlines():
    f=line.split(None,3)
    if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
  local.append({"at":now(),"available":isinstance(q,str),"remainingRecordedOwnedRows":rows})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
full=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":MODE,"remote":mac_closure,"directKnownChildObservations":local,"directProviderNaturalTerminalRequired":True,"providerIdentity":provider,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True,"withinOriginalWholeDeadline":time.time()<=end}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
 physical_sha=None;full=False
 print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
raw_result=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
success=full and p is not None and p.returncode==0 and raw_result.get("outcome")==("PASS_RICH_INPUT_STAGE" if MODE=="stage" else "PASS_UNSIGNED_ARCHIVE_CUSTODY") and "transportPersistenceError" not in result
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"providerIdentity":provider,"status":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","mode":MODE,"physical":physical,"physicalSHA256":physical_sha,"evidence":str(ev),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"macPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"macPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"providerNaturalTerminalRequired":True,"GCPWrites":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
