#!/usr/bin/env python3
"""Persisted single-host sequencing of reviewed ENTRY -> natural SSH terminal -> independent PHYSICAL.
No second worker, retry, altered selection, or native successor. Original 60/40/20 and16MiB caps apply.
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
assert A["authorizedByRoot"] is True and A["authorizeRetirement"] is True
assert A["authorizeExactCurrent0721Retirement"] is True and A["rootAdmissionReference"]
assert A["owner"]==P["owner"]=="/root/asana_quality_storage"
assert sha((Q/"PLAN.prepared.json").read_bytes())==A["planSHA256"]
assert sha((Q/"ENTRY-ENVELOPE.prepared.py").read_bytes())==P["entrySHA256"]
assert sha((Q/"PHYSICAL.prepared.py").read_bytes())==P["physicalSHA256"]
provider_binding=P["priorReadProvider"]
provider_raw=Path(provider_binding["path"]).read_bytes()
assert sha(provider_raw)==provider_binding["sha256"]
prior_provider=json.loads(provider_raw)["job"]
assert prior_provider["id"]=="job_af23399cd9b3" and prior_provider["status"]=="succeeded" and prior_provider["exit_code"]==0
assert prior_provider["error"] is None and prior_provider["output_truncated"] is False
now=lambda:dt.datetime.now(dt.timezone.utc)
start=time.monotonic();start_utc=now()
assert start_utc<dt.datetime.fromisoformat(A["startByUTC"])
remaining=(dt.datetime.fromisoformat(A["hardDeadlineUTC"])-start_utc).total_seconds()
assert 20<remaining<=60
end=start+remaining
ev=Path(sys.argv[3])
allowed=Path("/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd")
assert ev.parent==allowed and ev.name.startswith("stable-release-1102-current0721-sdkexplicit-retirement-")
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
R={"schema":"NotebookCurrentSDK267PersistedDispatch.v1","startedUTC":start_utc.isoformat(),
   "outcome":"HANDOFF_REQUIRED","retirementCompleted":False,"physicalClosureConfirmed":False,
   "originalWholeSeconds":60,"originalActiveSeconds":40,"originalClosureSeconds":20,
   "noAutomaticRetry":True,"noAutomaticSuccessor":True,"outerProviderNaturalTerminalStillRequired":True}
try:
 files={}
 for n in ("PLAN.prepared.json",P["controllerFile"],"INPUTS.json","finite_observer.py","small_phase_launcher.py"):
  b=(Q/n).read_bytes();files[n]={"base64":base64.b64encode(b).decode(),"bytes":len(b),"sha256":sha(b)}
 bound={"files":files,"totalBytes":sum(x["bytes"] for x in files.values())}
 entry=(Q/"ENTRY-ENVELOPE.prepared.py").read_text()
 entry=entry.replace('BOUND=json.loads("__BOUND_INPUTS_JSON__")',"BOUND=json.loads("+repr(json.dumps(bound))+")")
 entry=entry.replace('AUTH=json.loads("__ROOT_ADMISSION_JSON__")',"AUTH=json.loads("+repr(json.dumps(A))+")")
 assert "__BOUND_INPUTS_JSON__" not in entry and "__ROOT_ADMISSION_JSON__" not in entry
 persist("ADMISSION.actual.json",raw_ad);persist("ENTRY.actual.py",entry.encode())
 entry_terminal,stdout,stderr=invoke("entry",entry,12)
 assert entry_terminal["naturalTerminal"] and entry_terminal["exitCode"] in (0,1)
 decoded=[]
 for line in stdout.splitlines():
  try:decoded.append(json.loads(line))
  except (ValueError,UnicodeDecodeError):pass
 fact=next(x for x in decoded if x.get("state")=="ENTERED_CURRENT0721_SDKEXPLICIT_RETIREMENT")
 launch=next(x for x in decoded if "launcherPID" in x and "childPID" in x)
 result=next(x for x in decoded if x.get("schema")=="NotebookCurrent0721SDKRetirement.v1")
 terminal=next(x for x in decoded if "outerDeadlineExceeded" in x)
 assert terminal["outerDeadlineExceeded"] is False and terminal["childExitCode"] in (0,1)
 result_raw=(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
 result_ref=persist("RESULT.worker.json",result_raw,terminal=True)
 persist("ENTRY.mac.json",fact["entry"],terminal=True)
 actual={"providerNaturalTerminal":True,"providerFinishedAt":entry_terminal["finishedAt"],
         "providerKind":"natural SSH entry transport; outer GCP provider terminal remains separate",
         "resultSHA256":result_ref["sha256"],"actualWorkerPID":result["controllerPID"],
         "actualWorkerPGID":result["controllerPGID"],"launcherChildPID":launch["childPID"],
         "launcherChildPGID":launch["childPGID"],"workerResultRaw":result_raw.decode()}
 physical=(Q/"PHYSICAL.prepared.py").read_text().replace(
  'ACTUAL=json.loads("__ACTUAL_RESULT_AND_LAUNCHER_JSON__")',"ACTUAL=json.loads("+repr(json.dumps(actual))+")")
 assert "__ACTUAL_RESULT_AND_LAUNCHER_JSON__" not in physical
 persist("PHYSICAL.actual.py",physical.encode(),terminal=True)
 closed,out,err=invoke("physical",physical,2)
 assert closed["naturalTerminal"] and closed["exitCode"]==0
 physical_result=json.loads(out)
 assert physical_result["physicalSHA256"] and physical_result["physicalPath"]==P["physicalReceiptPath"]
 physical_raw=physical_result.pop("physicalRaw").encode()
 assert sha(physical_raw)==physical_result["physicalSHA256"]
 f=json.loads(physical_raw)
 assert f["physicalClosureConfirmed"] is True and f["withinOriginalWholeDeadline"] is True and f["resultSHA256"]==result_ref["sha256"]
 persist("PHYSICAL.mac-raw.json",physical_raw,terminal=True)
 exact_result=physical_result.pop("workerResultRaw").encode();assert exact_result==result_raw
 proofs=physical_result.pop("retainedEvidence")
 for name,b in proofs.items():
  assert name in ("PATH-OUTCOMES.jsonl","PRESERVATION-BEFORE.json","NATIVE-PRESERVATION-BEFORE.json")
  raw=b.pop("raw").encode();assert len(raw)==b["bytes"] and sha(raw)==b["sha256"]
  b["GCP"]=persist(name,raw,terminal=True)
 R.update(outcome="WORKER_AND_PHYSICAL_RETURNED",retirementCompleted=result["retirementCompleted"],
          workerOutcome=result["outcome"],resultSHA256=result_ref["sha256"],physical=physical_result,
          retainedEvidence=proofs,retentionEvidenceCustodyComplete=f["retentionEvidenceCustodyComplete"],
          physicalClosureConfirmed=True,providerKind="natural SSH entry and physical transports; outer provider still required")
 if result["retirementCompleted"] and not f["retentionEvidenceCustodyComplete"]:
  R["outcome"]="RETIREMENT_EVIDENCE_HANDOFF_REQUIRED"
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
