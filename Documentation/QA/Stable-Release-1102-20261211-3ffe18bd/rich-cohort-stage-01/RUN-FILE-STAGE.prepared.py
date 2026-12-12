"""One finite original-route phase, followed automatically by an independent physical read."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil
MODE="stage"
Q=Path(__file__).resolve().parent;ap,ev=map(Path,sys.argv[1:3])
cfgpath=Q/"EXECUTION-BINDING.json";cfgbytes=cfgpath.read_bytes();cfg=json.loads(cfgbytes)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
ad=json.loads(ap.read_bytes())
assert ad["rootAllocationConfirmed"] is True and ad["executionBindingSHA256"]==hashlib.sha256(cfgbytes).hexdigest()
assert ad["owner"]==cfg["owner"]=="/root/apple_notes_sync" and ad["sourceSHA"]==cfg["sourceSHA"]
assert ad["rootAdmissionReference"] and ad["peerJoinReference"] and isinstance(ad["peerScopes"],list)
expected_phase="rich-input-file-stage"
assert ad["phase"]==expected_phase and MODE=="stage"
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert (20<end-time.time()<=120) if MODE=="stage" else (180<end-time.time()<=3180)
active=end-20 if MODE=="stage" else end
assert type(ad["peerAdditionalGCPBudgetBytes"]) is int and ad["peerAdditionalGCPBudgetBytes"]>=0 and ad["GCPPeerScopeReference"]
assert not os.path.lexists(ev) and ev.parent.is_dir()
assert shutil.disk_usage(ev.parent).free>=112*1024**2+ad["peerAdditionalGCPBudgetBytes"]
for name,digest in cfg["controls"].items():assert sha(Q/name)==digest
archive_files={}
for name,row in cfg["inputFiles"].items():
 p=(Q/row["GCPRelativePath"]).resolve()
 assert p.is_file() and not p.is_symlink() and p.is_relative_to(Q/"inputs")
 b=p.read_bytes();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 archive_files[name]={"bytes":len(b),"base64":base64.b64encode(b).decode()}
assert len(archive_files)==30 and sum(x["bytes"] for x in archive_files.values())==42161
assert ad["fixtureManifestSHA256"]==cfg["inputFiles"]["FIXTURE-MANIFEST.json"]["sha256"]
cfg["_sha256"]=hashlib.sha256(cfgbytes).hexdigest()
remote=(Q/("FILE-STAGE-ENTRY.template.py" if MODE=="stage" else "ARCHIVE-ENTRY.template.py")).read_text()
remote=remote.replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(ad)).replace("CFG=ROOT_FILL_EXECUTION_BINDING","CFG="+repr(cfg))
if MODE=="stage":remote=remote.replace("FILES=ROOT_FILL_SMALL_FILES","FILES="+repr(archive_files))
assert "ROOT_FILL_" not in remote and len(remote.encode())<120000
ev.mkdir()
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];entry={};terminal={};mac_closure={};local=[]
start=time.monotonic()
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original GCP metadata cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)
def sshargv(code):
 return ["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8",cfg["sshAlias"],"sudo -n /usr/bin/python3 -c "+shlex.quote(code)]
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
save("ADMISSION.actual.json",ap.read_bytes())
save("REMOTE.actual.py",remote.encode())
result={"outcome":"FAILED","mode":MODE,"at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"automaticSuccessor":False,"noResidentArchive":True,"physicalClosureRequired":True}
p=None
try:
 out=(ev/"STDOUT.log").open("xb",buffering=0);err=(ev/"STDERR.log").open("xb",buffering=0);handles.extend((out,err))
 remaining(work=True)
 p=subprocess.Popen(sshargv(remote),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 procs.append(p)
 persist("SSH-ENTRY.json",{"at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE})
 print(json.dumps({"phase":"SSH_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid,"mode":MODE}),flush=True)
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():out,p.stderr.fileno():err}
 while streams or p.poll() is None:
  allowance=remaining(work=True)
  assert shutil.disk_usage(ev.parent).free>=96*1024**2+ad["peerAdditionalGCPBudgetBytes"]
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,65536)
   if b:
    assert used()+len(b)<=CAP-RESERVE,"Original GCP metadata cap"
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
 result.update(outcome="ORIGINAL_ROUTE_TERMINAL",rootEntry=entry,remoteTerminal=terminal,sshExitCode=p.returncode)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc)[:2000],remoteOutcomeUncertain=p is not None)
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for f in handles:f.close()
 result.update(transportEndedAt=now(),elapsedSeconds=time.monotonic()-start,sshExitCode=p.poll() if p is not None else None)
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
  request.update(resultSHA256=terms[0]["sha256"] if terms else None,rawResultBase64=terms[0]["rawResultBase64"] if terms else None,admissionCanonicalSHA256=hashlib.sha256(json.dumps(ad,sort_keys=True,separators=(",",":")).encode()).hexdigest(),entrySSHNaturalExitCode=p.returncode)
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
 cp=subprocess.Popen(sshargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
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
  q=subprocess.run(["ps","-eo","pid=,ppid=,pgid=,comm="],text=True,capture_output=True,timeout=allowance)
  rows=[]
  if q.returncode==0:
   for line in q.stdout.splitlines():
    f=line.split(None,3)
    if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
  local.append({"at":now(),"available":q.returncode==0,"remainingRecordedOwnedRows":rows})
  if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
full=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":MODE,"remote":mac_closure,"GCPKnownChildObservations":local,"GCPControllerRequiresProviderNaturalTerminal":True,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True,"withinOriginalWholeDeadline":time.time()<=end}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
 physical_sha=None;full=False
 print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
raw_result=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
success=full and p is not None and p.returncode==0 and raw_result.get("outcome")==("PASS_RICH_INPUT_STAGE" if MODE=="stage" else "PASS_UNSIGNED_ARCHIVE_CUSTODY") and "transportPersistenceError" not in result
print(json.dumps({"outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","mode":MODE,"physical":physical["outcome"],"physicalSHA256":physical_sha,"evidence":str(ev),"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
