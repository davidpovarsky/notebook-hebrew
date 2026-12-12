#!/usr/bin/env python3
"""Persist unchanged original native ENTRY -> natural terminal -> exact RESULT binding -> independent PHYSICAL.
No new tests, retry, device recovery, producer policy, or native acceptance. Original1500/60 remains.
"""
import base64,datetime as dt,hashlib,json,os,resource,shlex,signal,stat,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent
assert len(sys.argv)==4,"operator ADMISSION.native.json ADMISSION_SHA256 absent_GCP_evidence"
ad_path=Path(sys.argv[1]);raw_ad=ad_path.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw_ad)==sys.argv[2]
A=json.loads(raw_ad);P=json.loads((Q/"PLAN.dispatch.prepared.json").read_bytes())
assert A["rootNativeGranted"] is True and A["rootAllocationConfirmed"] is True and A["rootAdmissionReference"]
assert A["templateOnly"] is False and A["automaticSuccessor"] is False
assert A["owner"]==P["owner"]=="/root/asana_quality_storage"
assert A["phase"]=="callback-native" and A["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert A["planSHA256"]==P["nativeExecutionPlanSHA256"]=="07bd75e0f7040e7c820e0f0cfcd48f621b99d3a96d70154f211414e040625033"
assert sha((Q/"PLAN.dispatch.prepared.json").read_bytes())==A["dispatchPlanSHA256"]
for name,row in P["controls"].items():
 assert Path(name).name==name and sha((Q/name).read_bytes())==row["sha256"]
assert P["originalWholeSeconds"]==1500 and P["originalClosureSeconds"]==60
now=lambda:dt.datetime.now(dt.timezone.utc)
start=time.monotonic();start_utc=now()
assert 0<=(start_utc-dt.datetime.fromisoformat(A["at"])).total_seconds()<=300
remaining=(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-start_utc).total_seconds()
assert 60<remaining<=1500
end=start+remaining
ev=Path(sys.argv[3])
allowed=Path("/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd")
assert ev.parent==allowed and ev.name.startswith("stable-release-1102-mac1-callback-native-")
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
R={"schema":"NotebookOriginalNativePersistedDispatch.v1","startedUTC":start_utc.isoformat(),
   "outcome":"HANDOFF_REQUIRED","nativeOutcome":None,"physicalClosureConfirmed":False,
   "originalWholeSeconds":1500,"originalClosureSeconds":60,
   "originalNativeControlsUnchanged":True,"noAutomaticRetry":True,"noAutomaticSuccessor":True,
   "outerProviderNaturalTerminalStillRequired":True}
try:
 entry=(Q/"NATIVE-ENTRY.prepared.py").read_text()
 assert entry.count('raw="ROOT_FILL_NATIVE_ADMISSION_JSON".encode("utf-8")')==1
 assert entry.splitlines().count('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"')==1
 entry=entry.replace('raw="ROOT_FILL_NATIVE_ADMISSION_JSON".encode("utf-8")',"raw="+repr(raw_ad.decode())+'.encode("utf-8")')
 entry=entry.replace('\nadmission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"\n',"\nadmission_sha="+repr(sha(raw_ad))+"\n")
 assert 'assert admission_sha!="ROOT_FILL_FRESH_ADMISSION_SHA256"' in entry
 persist("ADMISSION.native.actual.json",raw_ad);persist("NATIVE-ENTRY.actual.py",entry.encode())
 # Original native controller owns its60-second reserve; no earlier outer timeout is added.
 # An overrun remains HANDOFF rather than extending the original absolute deadline.
 entry_terminal,stdout,stderr=invoke("entry",entry,0)
 assert entry_terminal["naturalTerminal"] and entry_terminal["exitCode"] in (0,1)
 decoded=[]
 for line in stdout.splitlines():
  try:decoded.append(json.loads(line))
  except (ValueError,UnicodeDecodeError):pass
 fact=next(x for x in decoded if x.get("state")=="MAC1_NATIVE_ENTRY")
 dispatch=next(x for x in decoded if x.get("state")=="DISPATCHED_ONCE")
 terminal=next(x for x in decoded if x.get("state")=="WRAPPER_TERMINAL")
 assert fact["admissionSHA256"]==sha(raw_ad)
 assert terminal["exitCode"]==entry_terminal["exitCode"]
 assert dispatch["wrapperPID"]==terminal["wrapperPID"] and dispatch["wrapperPGID"]==terminal["wrapperPGID"]
 persist("ENTRY.mac.json",fact,terminal=True);persist("NATIVE-TERMINAL.mac.json",terminal,terminal=True)
 actual={"entryNaturalTerminal":True,"entryExitCode":entry_terminal["exitCode"],
         "wrapperPID":terminal["wrapperPID"],"wrapperPGID":terminal["wrapperPGID"],
         "admissionSHA256":sha(raw_ad),"absoluteDeadlineUTC":A["absoluteDeadlineUTC"],
         "entryTransportReference":"ssh-native-entry:"+str(entry_terminal["pid"])+":"+entry_terminal["at"],
         "entryFinishedAt":entry_terminal["finishedAt"],
         "physicalTemplateBase64":base64.b64encode((Q/"NATIVE-PHYSICAL.prepared.py").read_bytes()).decode()}
 binder=(Q/"BIND-AND-CLOSE-NATIVE.prepared.py").read_text().replace(
  'ACTUAL=json.loads("__ACTUAL_NATIVE_TERMINAL_JSON__")',"ACTUAL=json.loads("+repr(json.dumps(actual))+")")
 assert "__ACTUAL_NATIVE_TERMINAL_JSON__" not in binder
 persist("BIND-AND-CLOSE-NATIVE.actual.py",binder.encode(),terminal=True)
 closed,out,err=invoke("physical",binder,2)
 decoded=[]
 for line in out.splitlines():
  try:decoded.append(json.loads(line))
  except (ValueError,UnicodeDecodeError):pass
 custody=next(x for x in decoded if x.get("schema")=="NotebookNativeTerminalCustody.v1")
 result_raw=base64.b64decode(custody.pop("resultBase64"),validate=True)
 assert len(result_raw)==custody["resultBytes"]<=1048576 and sha(result_raw)==custody["resultSHA256"]
 assert custody["resultPath"]==P["nativeEvidenceRoot"]+"/RESULT.json" and custody["readOnly"] is True
 result=json.loads(result_raw);assert result["admission"]==A
 result_ref=persist("RESULT.mac-raw.json",result_raw,terminal=True)
 persist("TERMINAL-CUSTODY.json",custody,terminal=True)
 assert closed["naturalTerminal"] and closed["exitCode"]==0
 physical_result=next(x for x in decoded if "physicalSHA256" in x and "physical" in x)
 full=physical_result["physical"];full_raw=(json.dumps(full,indent=2)+"\n").encode()
 assert sha(full_raw)==physical_result["physicalSHA256"]
 assert physical_result["physicalPath"]==P["nativeEvidenceRoot"]+"/PHYSICAL-CLOSURE.json"
 assert full["physicalClosureConfirmed"] is True and full["resultSHA256"]==result_ref["sha256"]
 assert full["observerPID"]==custody["observerPID"] and full["observerPGID"]==custody["observerPGID"]
 assert full["originalAbsoluteDeadlineUTC"]==dt.datetime.fromisoformat(A["absoluteDeadlineUTC"]).isoformat()
 physical_ref=persist("PHYSICAL.mac-raw.json",full_raw,terminal=True)
 R.update(outcome="NATIVE_AND_PHYSICAL_RETURNED",nativeOutcome=result["outcome"],
          runtimeExecuted=result["runtimeExecuted"],resultSHA256=result_ref["sha256"],
          physicalSHA256=physical_ref["sha256"],physicalClosureConfirmed=True,
          freeBytes=full["freeBytes"],actualNativeTests=result.get("testSummary"),
          providerMeaning="Physical providerJob explicitly identifies natural SSH native-entry transport; outer GCP Sentinel provider terminal remains separate.")
except BaseException as exc:
 R["error"]={"type":type(exc).__name__,"message":str(exc)}
finally:
 R.update(endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-start,
          withinOriginalWholeDeadline=time.monotonic()<=end,children=children)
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
 R.update(endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-start,withinOriginalWholeDeadline=time.monotonic()<=end)
 persist("DISPATCH-RESULT.json",R,terminal=True)
 print(json.dumps(R,sort_keys=True),flush=True)
sys.exit(0 if R["physicalClosureConfirmed"] and R["outcome"]=="NATIVE_AND_PHYSICAL_RETURNED" else 1)
