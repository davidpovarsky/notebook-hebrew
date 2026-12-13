"""One bounded GCP-to-Mac binary continuation; actual admission is supplied separately."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil
q=Path(__file__).resolve().parent
admission_path,evidence_path=map(Path,sys.argv[1:3])
ad=json.loads(admission_path.read_bytes());plan_path=q/"PLAN.source-completion.prepared.json"
plan=json.loads(plan_path.read_bytes())
def sha(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
 return h.hexdigest()
assert ad["rootAllocationConfirmed"] is True and sha(plan_path)==ad["planSHA256"]
start=time.monotonic();deadline=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=120
assert not evidence_path.exists()
assert shutil.disk_usage(evidence_path.parent).free>=96*1024**2+2*1024**2
for row in plan["objectFiles"]:
 p=Path(row["gcpPath"]);assert p.is_file() and not p.is_symlink() and p.stat().st_size==row["bytes"]
 assert sha(p)==row["sha256"]
small={}
for name in [plan["controllerFile"],plan["launcherFile"],"finite_observer.py","PLAN.source-completion.prepared.json",plan["priorPhysicalReceiptFile"]]:
 b=(q/name).read_bytes();small[name]={"bytes":len(b),"base64":base64.b64encode(b).decode()}
remote=(q/"REMOTE-ENVELOPE.prepared.py").read_text().replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(ad)).replace("FILES=ROOT_FILL_SMALL_CONTROL_FILES","FILES="+repr(small))
assert "ROOT_FILL_" not in remote
assert deadline-time.time()>35
evidence_path.mkdir()
(evidence_path/"ADMISSION.actual.json").write_bytes(admission_path.read_bytes())
(evidence_path/"REMOTE-ENVELOPE.actual.py").write_text(remote)
argv=["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8","scaleway-mac","sudo -n /usr/bin/python3 -c "+shlex.quote(remote)]
err=(evidence_path/"SSH-STDERR.log").open("wb");out=(evidence_path/"SSH-STDOUT.log").open("wb")
proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,start_new_session=True)
entry={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"senderPID":os.getpid(),"senderPGID":os.getpgrp(),"sshPID":proc.pid,"sshPGID":proc.pid,"deadlineUTC":ad["absoluteDeadlineUTC"],"exactBinaryBytes":plan["objectTransferBytes"],"planSHA256":sha(plan_path)}
(evidence_path/"ENTRY.json").write_text(json.dumps(entry,indent=2)+"\n");print(json.dumps(entry),flush=True)
sent=0;ready=False;result={**entry,"outcome":"FAILED","automaticRetry":False,"physicalClosureRequired":True}
try:
 pending=b""
 while not ready:
  remaining=deadline-time.time()-20;assert remaining>0
  rd,_,_=select.select([proc.stdout.fileno()],[],[],min(1,remaining))
  if not rd:
   assert proc.poll() is None,"SSH ended before fresh admission";continue
  block=os.read(proc.stdout.fileno(),65536);assert block,"No fresh-fit receipt"
  out.write(block);out.flush();pending+=block
  while b"\n" in pending:
   line,pending=pending.split(b"\n",1)
   try:msg=json.loads(line)
   except (json.JSONDecodeError,UnicodeDecodeError):continue
   if msg.get("phase")=="FRESH_FIT_READY_FOR_EXACT_BINARY_TRANSFER":
    assert msg["exactBinaryBytes"]==plan["objectTransferBytes"] and msg["absoluteDeadlineUTC"]==ad["absoluteDeadlineUTC"]
    ready=True;result["freshAdmission"]=msg
 os.set_blocking(proc.stdin.fileno(),False)
 for row in plan["objectFiles"]:
  with Path(row["gcpPath"]).open("rb") as f:
   while True:
    block=f.read(1024*1024)
    if not block:break
    offset=0
    while offset<len(block):
     remaining=deadline-time.time()-20;assert remaining>0
     assert shutil.disk_usage(evidence_path.parent).free>=96*1024**2
     _,wr,_=select.select([],[proc.stdin.fileno()],[],min(1,remaining))
     if wr:
      n=os.write(proc.stdin.fileno(),block[offset:]);offset+=n;sent+=n
  assert proc.poll() is None or proc.returncode==0
 assert sent==plan["objectTransferBytes"]
 proc.stdin.close()
 while proc.poll() is None:
  remaining=deadline-time.time()-15;assert remaining>0
  rd,_,_=select.select([proc.stdout.fileno()],[],[],min(1,remaining))
  if rd:
   block=os.read(proc.stdout.fileno(),65536)
   if block:out.write(block);out.flush()
 # Even an exited SSH process does not prove that every inherited pipe writer closed.
 while True:
  remaining=deadline-time.time()-15
  assert remaining>0,"Terminal output drain exceeded the original finite allowance"
  rd,_,_=select.select([proc.stdout.fileno()],[],[],min(1,remaining))
  if not rd:continue
  block=os.read(proc.stdout.fileno(),65536)
  if not block:break
  out.write(block);out.flush()
 result.update(outcome="TRANSPORT_AND_REMOTE_EXIT_ZERO" if proc.returncode==0 else "REMOTE_NONZERO_RECONCILE",sshExit=proc.returncode,sentBytes=sent)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc),sentBytes=sent,remoteOutcomeUnknown=ready)
 if proc.poll() is None:
  for sig,wait in [(signal.SIGTERM,5),(signal.SIGKILL,5)]:
   if proc.poll() is not None:break
   try:os.killpg(proc.pid,sig)
   except ProcessLookupError:pass
   try:proc.wait(timeout=min(wait,max(.1,deadline-time.time())))
   except subprocess.TimeoutExpired:pass
 result["sshExit"]=proc.poll()
finally:
 result.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-start,freeGCPBytes=shutil.disk_usage(evidence_path.parent).free)
 out.close();err.close()
 (evidence_path/"TRANSPORT-RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({"outcome":result["outcome"],"sentBytes":sent,"sshExit":proc.poll(),"resultPath":str(evidence_path/"TRANSPORT-RESULT.json"),"resultSHA256":sha(evidence_path/"TRANSPORT-RESULT.json"),"externalPairedPhysicalClosureRequired":True}),flush=True)
sys.exit(0 if result["outcome"]=="TRANSPORT_AND_REMOTE_EXIT_ZERO" and sent==plan["objectTransferBytes"] else 1)
