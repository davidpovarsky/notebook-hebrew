#!/usr/bin/env python3
"""Persisted single-host sequencing of reviewed ENTRY -> natural SSH terminal -> independent PHYSICAL.
One exact owned-device metadata diagnosis; no mutation, retry, or successor. Original120s with90/30 and16MiB GCP caps.
"""
import base64,datetime as dt,hashlib,json,os,resource,shlex,signal,stat,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent
assert len(sys.argv)==4,"operator ADMISSION.json ADMISSION_SHA256 absent_GCP_evidence"
ad_path=Path(sys.argv[1]);raw_ad=ad_path.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw_ad)==sys.argv[2]
A=json.loads(raw_ad);P=json.loads((Q/"PLAN.prepared.json").read_bytes())
assert A["authorizedByRoot"] is True and A["authorizeRetirement"] is False
assert A["authorizeExactCompletedDeviceDiagnosis"] is True and A["rootAdmissionReference"]
assert A["owner"]==P["owner"]=="/root/asana_quality_storage"
assert sha((Q/"PLAN.prepared.json").read_bytes())==A["planSHA256"]
assert sha((Q/"ENTRY-ENVELOPE.prepared.py").read_bytes())==P["entrySHA256"]
assert sha((Q/"PHYSICAL.prepared.py").read_bytes())==P["physicalSHA256"]
prior=Path(P["priorRetirement"]["providerGCPPath"]);prior_raw=prior.read_bytes()
assert sha(prior_raw)==P["priorRetirement"]["providerSHA256"]
prior_job=json.loads(prior_raw)["job"]
assert prior_job["id"]=="job_ba0e2695d3b2" and prior_job["status"]=="succeeded" and prior_job["exit_code"]==0 and not prior_job["output_truncated"]
now=lambda:dt.datetime.now(dt.timezone.utc)
start=time.monotonic();start_utc=now()
assert start_utc<dt.datetime.fromisoformat(A["startByUTC"])
remaining=(dt.datetime.fromisoformat(A["hardDeadlineUTC"])-start_utc).total_seconds()
assert 30<remaining<=120
end=start+remaining
ev=Path(sys.argv[3])
allowed=Path("/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd")
assert ev.parent==allowed and ev.name.startswith("stable-release-1102-native35db-link-diagnosis-")
assert not os.path.lexists(ev)
assert type(A["gcpPeerAdditionalBudgetBytes"]) is int and A["gcpPeerAdditionalBudgetBytes"]>=16*1024**2
v=os.statvfs(str(allowed));assert v.f_bavail*v.f_frsize>=96*1024**2+16*1024**2+A["gcpPeerAdditionalBudgetBytes"]
assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024<=268435456
ev.mkdir(mode=0o700)
def budget(extra=0,terminal=False):
 total=sum(x.lstat().st_blocks*512 for x in ev.iterdir())
 assert total+((extra+4095)//4096)*4096<=16777216-(0 if terminal else 1048576)
 return total
def persist(name,value,terminal=False):
 b=value if isinstance(value,bytes) else (json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
 budget(len(b),terminal)
 p=ev/name
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {"path":str(p),"bytes":len(b),"sha256":sha(b)}
def left(reserve=0):
 n=end-time.monotonic()-reserve
 assert n>0,"Original whole/closure deadline exhausted"
 assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024<=268435456
 v=os.statvfs(str(allowed));assert v.f_bavail*v.f_frsize>=96*1024**2+A["gcpPeerAdditionalBudgetBytes"],"Original running GCP reserve and actual peers"
 return n
def sshargv(remote):
 return ["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes",
         "-oConnectTimeout=8","scaleway-mac","sudo -n /usr/bin/python3 -c "+shlex.quote(remote)]
children=[]
def invoke(label,remote,reserve):
 timeout=left(reserve)
 outpath=ev/(label+".stdout");errpath=ev/(label+".stderr")
 budget(3*1024**2)
 with outpath.open("xb") as out,errpath.open("xb") as err:
  timeout=min(timeout,left(reserve))
  p=subprocess.Popen(sshargv(remote),stdout=out,stderr=err,start_new_session=True)
  row={"pid":p.pid,"pgid":p.pid,"at":now().isoformat(),"label":label,"remoteSHA256":sha(remote.encode())}
  children.append(row);persist(label+"-SSH-ENTRY.json",row)
  try:
   while p.poll() is None:
    assert outpath.stat().st_size<=2*1024**2 and errpath.stat().st_size<=65536,"Bounded original metadata output"
    left(reserve);budget()
    time.sleep(min(.1,left(reserve)))
   p.wait(timeout=left(reserve))
  except BaseException as exc:
   row["error"]=type(exc).__name__+": "+str(exc)
   for sig in (signal.SIGTERM,signal.SIGKILL):
    if p.poll() is not None:break
    try:os.killpg(p.pid,sig)
    except ProcessLookupError:pass
    try:p.wait(timeout=min(.25,max(.01,end-time.monotonic())))
    except subprocess.TimeoutExpired:pass
   row["forcedOwnSSHStop"]=True
   raise
  finally:
   row.update(exitCode=p.poll(),finishedAt=now().isoformat(),naturalTerminal=p.poll() is not None and not row.get("forcedOwnSSHStop",False))
   persist(label+"-SSH-TERMINAL.json",row,terminal=True)
 b=outpath.read_bytes();e=errpath.read_bytes()
 assert len(b)<=2*1024**2 and len(e)<=65536
 return row,b,e
R={"schema":"NotebookExactDeviceLinkDiagnosisPersistedDispatch.v1","startedUTC":start_utc.isoformat(),
   "outcome":"HANDOFF_REQUIRED","retirementCompleted":False,"diagnosisCompleted":False,"physicalClosureConfirmed":False,
   "originalWholeSeconds":120,"activeSeconds":90,"closureSeconds":30,
   "noAutomaticRetry":True,"noAutomaticSuccessor":True,"outerProviderNaturalTerminalStillRequired":True,
   "MacEntryObserved":False,"workerResultKnown":False}
entry_terminal=None;fact=None;launch=None;result=None;result_raw=None
try:
 files={}
 for n in ("PLAN.prepared.json",P["controllerFile"],"INPUTS.json","finite_observer.py","small_phase_launcher.py"):
  b=(Q/n).read_bytes();files[n]={"base64":base64.b64encode(b).decode(),"bytes":len(b),"sha256":sha(b)}
 bound={"files":files,"totalBytes":sum(x["bytes"] for x in files.values())}
 entry=(Q/"ENTRY-ENVELOPE.prepared.py").read_text()
 entry_marker='BOUND=json.loads("__BOUND_INPUTS_JSON__")'
 auth_marker='AUTH=json.loads("__ROOT_ADMISSION_JSON__")'
 assert entry.splitlines().count(entry_marker)==entry.splitlines().count(auth_marker)==1
 entry=entry.replace("\n"+entry_marker+"\n","\nBOUND=json.loads("+repr(json.dumps(bound))+")\n")
 entry=entry.replace("\n"+auth_marker+"\n","\nAUTH=json.loads("+repr(json.dumps(A))+")\n")
 assert "__BOUND_INPUTS_JSON__" not in entry and "__ROOT_ADMISSION_JSON__" not in entry
 persist("ADMISSION.actual.json",raw_ad);persist("ENTRY.actual.py",entry.encode())
 try:
  entry_terminal,stdout,stderr=invoke("entry",entry,12)
 except BaseException as exc:
  R["entryTransportError"]={"type":type(exc).__name__,"message":str(exc)}
  entry_terminal=next((x for x in children if x["label"]=="entry"),None)
  stdout=(ev/"entry.stdout").read_bytes() if (ev/"entry.stdout").is_file() else b""
  stderr=(ev/"entry.stderr").read_bytes() if (ev/"entry.stderr").is_file() else b""
  assert len(stdout)<=2*1024**2 and len(stderr)<=65536
 decoded=[]
 for line in stdout.splitlines():
  try:
   value=json.loads(line)
   if isinstance(value,dict):decoded.append(value)
  except (ValueError,UnicodeDecodeError):pass
 facts=[x for x in decoded if x.get("state")=="ENTERED_COMPLETED_DEVICE_LINK_DIAGNOSIS"]
 launches=[x for x in decoded if "launcherPID" in x and "childPID" in x]
 results=[x for x in decoded if x.get("schema")=="NotebookCompletedDeviceLinkDiagnosis.v1"]
 terminals=[x for x in decoded if "outerDeadlineExceeded" in x]
 assert len(facts)<=1 and len(launches)<=1 and len(results)<=1 and len(terminals)<=1
 fact=facts[0] if facts else None;launch=launches[0] if launches else None;result=results[0] if results else None
 R["MacEntryObserved"]=fact is not None
 R["entryTransport"]=entry_terminal
 if terminals:R["originalLauncherTerminal"]=terminals[0]
 assert fact is not None,"No authenticated entry record; remote state is not inferred or retried"
 persist("ENTRY.mac.json",fact["entry"],terminal=True)
 if result is not None:
  result_raw=(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
  result_ref=persist("RESULT.mac-raw.json",result_raw,terminal=True)
  R.update(workerResultKnown=True,resultSHA256=result_ref["sha256"],workerOutcome=result["outcome"])
 actual={"providerNaturalTerminal":bool(entry_terminal and entry_terminal.get("naturalTerminal") is True),
         "providerFinishedAt":entry_terminal.get("finishedAt") if entry_terminal else None,
         "providerKind":"actual SSH entry transport; outer GCP provider terminal remains separate",
         "physicalTemplateSHA256":P["physicalSHA256"],
         "resultSHA256":sha(result_raw) if result_raw is not None else None,
         "actualWorkerPID":result.get("controllerPID") if result is not None else None,
         "actualWorkerPGID":result.get("controllerPGID") if result is not None else None,
         "launcherChildPID":launch.get("childPID") if launch is not None else None,
         "launcherChildPGID":launch.get("childPGID") if launch is not None else None,
         "workerResultRaw":result_raw.decode() if result_raw is not None else None}
 physical=(Q/"PHYSICAL.prepared.py").read_text()
 marker='ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")'
 assert physical.splitlines().count(marker)==1
 physical=physical.replace("\n"+marker+"\n","\nACTUAL=json.loads("+repr(json.dumps(actual))+")\n")
 assert "__ACTUAL_RESULT_AND_LAUNCHER_JSON__" not in physical
 persist("PHYSICAL.actual.py",physical.encode(),terminal=True)
 # A known entry reaches independent closure even without worker terminal stdout.
 closed,out,err=invoke("physical",physical,2)
 physical_result=json.loads(out)
 assert physical_result["physicalPath"]==P["physicalReceiptPath"]
 F=physical_result["physical"]
 full_raw=(json.dumps(F,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
 assert sha(full_raw)==physical_result["physicalSHA256"]
 full_ref=persist("PHYSICAL.mac-raw.json",full_raw,terminal=True)
 if physical_result.get("workerResultRaw") is not None:
  recovered=physical_result["workerResultRaw"].encode()
  assert sha(recovered)==F["resultSHA256"]
  if result_raw is None:
   result_raw=recovered;result=json.loads(recovered)
   result_ref=persist("RESULT.mac-raw.json",recovered,terminal=True)
   R.update(workerResultKnown=True,resultSHA256=result_ref["sha256"],workerOutcome=result["outcome"])
  else:assert recovered==result_raw
 diagnostic_mirrored=False
 try:
  if physical_result.get("diagnosticMetadataRaw") is not None:
   diagnostic_raw=physical_result["diagnosticMetadataRaw"].encode()
   assert len(diagnostic_raw)<=P["diagnosisLimits"]["outputBytes"]
   assert sha(diagnostic_raw)==physical_result["diagnosticMetadataSHA256"]==F["diagnosisMetadataSHA256"]==F["diagnosisMetadataExpectedSHA256"]
   diagnostic_ref=persist("DEVICE-LINK-METADATA.mac-raw.json",diagnostic_raw,terminal=True)
   R["diagnosticMetadata"]=diagnostic_ref
   diagnostic_mirrored=True
  elif F["diagnosisCompleted"]:raise RuntimeError("Complete diagnosis requires exact metadata custody")
 except BaseException as exc:
  R["diagnosisMetadataCustodyError"]={"type":type(exc).__name__,"message":str(exc)}
 R["diagnosticMetadataMirrored"]=diagnostic_mirrored
 R["physical"]={"path":physical_result["physicalPath"],"sha256":full_ref["sha256"],"receipt":F}
 assert closed["naturalTerminal"] and closed["exitCode"]==0 and F["physicalClosureConfirmed"] is True
 assert entry_terminal and entry_terminal["naturalTerminal"] and entry_terminal["exitCode"] in (0,1)
 R.update(outcome="WORKER_AND_PHYSICAL_RETURNED",retirementCompleted=False,diagnosisCompleted=F["diagnosisCompleted"] and diagnostic_mirrored,
          workerOutcome=F["outcome"],resultSHA256=F["resultSHA256"],
          physicalClosureConfirmed=True,providerKind="natural SSH entry and physical transports; outer provider still required")
except BaseException as exc:
 R["error"]={"type":type(exc).__name__,"message":str(exc)}
finally:
 R.update(endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-start,
          withinOriginalWholeDeadline=time.monotonic()<=end,children=children)
 # Actual known GCP children only, twice; no foreign process signals.
 observations=[]
 for i in range(2):
  alive=[]
  for c in children:
   for kind,value in (("pid",c["pid"]),("pgid",c["pgid"])):
    try:os.kill(value if kind=="pid" else -value,0);alive.append({"kind":kind,"value":value})
    except ProcessLookupError:pass
    except PermissionError:alive.append({"kind":kind,"value":value,"permissionUnknown":True})
  observations.append({"at":now().isoformat(),"alive":alive})
  if i==0 and end-time.monotonic()>.2:time.sleep(.1)
 R["GCPKnownChildren"]=observations
 if any(x["alive"] for x in observations) or time.monotonic()>end:
  R["outcome"]="HANDOFF_REQUIRED";R["physicalClosureConfirmed"]=False
 persist("DISPATCH-RESULT.json",R,terminal=True)
 print(json.dumps(R,sort_keys=True),flush=True)
sys.exit(0 if R["physicalClosureConfirmed"] and R["outcome"]=="WORKER_AND_PHYSICAL_RETURNED" else 1)
