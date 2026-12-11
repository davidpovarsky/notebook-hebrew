"""Retained finite two-Mac relay, path-bound to historical product bytes; no resident archive."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil,concurrent.futures
Q=Path(__file__).resolve().parent;ap,ev=map(Path,sys.argv[1:3])
planpath=Q/"PLAN.products-transit.prepared.json";plan=json.loads(planpath.read_bytes());ad=json.loads(ap.read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert ad["rootAllocationConfirmed"] is True and ad["planSHA256"]==sha(planpath) and ad["owner"]=="/root/asana_quality_storage"
assert ad["sourceSHA"]==plan["sourceSHA"] and ad["rootAdmissionReference"]
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
assert 20<end-time.time()<=120
active=end-20;start=time.monotonic();procs={};handles=[];entries={};terminal={};closures={}
assert not os.path.lexists(ev) and ev.parent.is_dir()
assert isinstance(ad["peerAdditionalGCPBudgetBytes"],int) and ad["peerAdditionalGCPBudgetBytes"]>=0
assert ad["GCPPeerScopeReference"]
assert shutil.disk_usage(ev.parent).free>=112*1024**2+ad["peerAdditionalGCPBudgetBytes"]
for name,digest in plan["transportFiles"].items():assert sha(Q/name)==digest
small={}
for name in [plan["controllerFile"],"transit_launcher.py","finite_observer.py",planpath.name]:
 b=(Q/name).read_bytes();small[name]={"bytes":len(b),"base64":base64.b64encode(b).decode()}
assert sum(x["bytes"] for x in small.values())<131072
# Exact zero-payload, fully returned attempt02 is a prerequisite; preserve its evidence.
prior=plan["priorAttempt"];prior_rows={}
for name,item in prior["gcpProofs"].items():
 p=Path(item["path"])
 assert p.parent==Path(prior["gcpEvidenceRoot"]) and p.is_file() and not p.is_symlink()
 assert p.stat().st_size<=65536 and sha(p)==item["sha256"]
 prior_rows[name]=json.loads(p.read_bytes())
scope=prior_rows["SCOPE-RETURN.json"];transport=prior_rows["TRANSPORT-RESULT.json"]
provider=prior_rows["PROVIDER-TERMINAL.json"];prior_physical=prior_rows["PHYSICAL-CLOSURE.json"]
assert scope["classification"]=="PRE_PAYLOAD_UNJOINED_PRODUCER_REFUSAL_FULL_ACTUAL_SCOPE_RETURN"
assert scope["allActualP2TransferScopeReturned"] is True and scope["acceptedProductTransfer"] is False
assert scope["nativeResultSHA256"]==prior["importResultSHA256"] and scope["nativePhysicalSHA256"]==prior["importPhysicalSHA256"]
assert scope["Mac1"]["entered"] is False and scope["Mac1"]["exportSSHEntryExists"] is False
assert scope["Mac2"]["productsProofsAcceptedProductsAllAbsent"] is True
assert transport["outcome"]=="FAILED" and transport["sentBytes"]==transport["readBytes"]==0
assert transport["remoteMutationUnknown"] is False and transport["sshExit"]=={"import":1}
assert provider["ok"] is True and provider["job"]["id"]==prior["providerJob"]
assert provider["job"]["status"]=="failed" and provider["job"]["exit_code"]==1 and provider["job"]["error"] is None
assert provider["job"]["finished_at"]==scope["GCP"]["providerFinishedAt"]
assert scope["GCP"]["providerReceiptSHA256"]==prior["gcpProofs"]["PROVIDER-TERMINAL.json"]["sha256"]
assert set(prior_physical["remote"])=={"import"}
assert prior_physical["remote"]["import"]["receipt"]["outcome"]=="FULL_PHYSICAL_RETURN"
assert prior_physical["remote"]["import"]["receipt"]["sha256"]==prior["importPhysicalSHA256"]
assert len(prior_physical["GCPKnownChildObservations"])==2
assert all(x["available"] and not x["remainingRecordedOwnedRows"] for x in prior_physical["GCPKnownChildObservations"])
assert not os.path.lexists(Path(prior["gcpEvidenceRoot"])/"export-SSH-ENTRY.json")
ev.mkdir();(ev/"ADMISSION.actual.json").write_bytes(ap.read_bytes())
def persist(name,j):
 b=(json.dumps(j,indent=2,ensure_ascii=False)+"\n").encode()
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def sshargv(role,remote):
 return ["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8",plan["hosts"][role]["sshAlias"],"sudo -n /usr/bin/python3 -c "+shlex.quote(remote)]
def spawn(role):
 assert active-time.time()>0
 actual={k:v for k,v in ad.items() if k!="hosts"}
 actual.update(ad["hosts"][role]);actual["role"]=role
 remote=(Q/"REMOTE-ENVELOPE.prepared.py").read_text().replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(actual)).replace("FILES=ROOT_FILL_SMALL_FILES","FILES="+repr(small))
 assert "ROOT_FILL_" not in remote
 (ev/(role+"-REMOTE.actual.py")).write_text(remote)
 err=(ev/(role+"-STDERR.log")).open("wb",buffering=0);handles.append(err)
 assert active-time.time()>0
 p=subprocess.Popen(sshargv(role,remote),stdin=subprocess.PIPE if role=="import" else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=err,start_new_session=True)
 os.set_blocking(p.stdout.fileno(),False)
 if role=="import":os.set_blocking(p.stdin.fileno(),False)
 procs[role]=p;entries[role]={"sshPID":p.pid,"sshPGID":p.pid,"role":role,"at":now()}
 persist(role+"-SSH-ENTRY.json",entries[role])
 print(json.dumps(entries[role]),flush=True)
 return p
def allowance():
 r=active-time.time();assert r>0,"Original 100-second active source window expired";return min(1,r)
def disk_guard():
 assert sum(p.stat().st_size for p in ev.iterdir() if p.is_file())<=16*1024**2,"GCP metadata cap"
 assert shutil.disk_usage(ev.parent).free>=96*1024**2+ad["peerAdditionalGCPBudgetBytes"]
def jsonlines(p):
 found=[]
 for b in p.read_bytes().splitlines():
  try:found.append(json.loads(b))
  except (UnicodeDecodeError,json.JSONDecodeError):pass
 return found
out=(ev/"import-STDOUT.log").open("wb",buffering=0);handles.append(out)
result={"outcome":"FAILED","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"noResidentSourceArchive":True,"physicalClosureRequired":True}
sent=0;readbytes=0;wirehash=hashlib.sha256();ready=False;buf=bytearray();eof=False;closed_stdin=False
try:
 receiver=spawn("import");pending=b""
 while not ready:
  rd,_,_=select.select([receiver.stdout.fileno()],[],[],allowance())
  if not rd:assert receiver.poll() is None,"Receiver exited before fresh admission";continue
  b=os.read(receiver.stdout.fileno(),65536);assert b,"Receiver ended before fresh admission"
  out.write(b);pending+=b;assert len(pending)<1048576
  while b"\n" in pending:
   line,pending=pending.split(b"\n",1)
   try:row=json.loads(line)
   except (UnicodeDecodeError,json.JSONDecodeError):continue
   if row.get("phase")=="FRESH_FIT_READY_FOR_SOURCE_STREAM":
    assert row["absoluteDeadlineUTC"]==ad["absoluteDeadlineUTC"] and row["wireCapBytes"]==plan["wireCapBytes"]
    ready=True;result["receiverFreshFit"]=row
 donor=spawn("export")
 donorfd=donor.stdout.fileno();receiverout=receiver.stdout.fileno();receiverin=receiver.stdin.fileno()
 receiver_eof=False;lastdisk=0
 while not(eof and not buf and receiver_eof and donor.poll() is not None and receiver.poll() is not None):
  seconds=allowance()
  if time.monotonic()-lastdisk>1:disk_guard();lastdisk=time.monotonic()
  if donor.poll() not in (None,0):raise RuntimeError("Source exporter failed; preserve partial target")
  if receiver.poll() not in (None,0):raise RuntimeError("Source receiver failed; preserve partial target")
  reads=[]
  if not eof and len(buf)<1048576:reads.append(donorfd)
  if not receiver_eof:reads.append(receiverout)
  writes=[receiverin] if buf and not closed_stdin else []
  rd,wr,_=select.select(reads,writes,[],seconds)
  if donorfd in rd:
   b=os.read(donorfd,min(65536,1048576-len(buf)))
   if b:buf.extend(b);readbytes+=len(b);wirehash.update(b);assert readbytes<=plan["wireCapBytes"]
   else:eof=True
  if receiverout in rd:
   b=os.read(receiverout,65536)
   if b:out.write(b)
   else:receiver_eof=True
  if receiverin in wr:
   try:n=os.write(receiverin,buf[:65536])
   except BlockingIOError:n=0
   if n:del buf[:n];sent+=n
  if eof and not buf and not closed_stdin:
   receiver.stdin.close();closed_stdin=True
 assert sent==readbytes and sent>0
 for role,p in procs.items():
  assert p.returncode==0,(role,p.returncode)
  rows=jsonlines(ev/(role+"-STDERR.log"))
  ts=[r for r in rows if r.get("phase")=="TRANSIT_TERMINAL"];ls=[r for r in rows if r.get("phase")=="REMOTE_LAUNCHER"]
  assert len(ts)==len(ls)==1 and ts[0]["outcome"]=="PASS"
  assert ts[0]["wireBytes"]==sent and ts[0]["wireSHA256"]==wirehash.hexdigest()
  terminal[role]=ts[0];entries[role].update(ls[0])
 result.update(outcome="TRANSFER_AND_BOTH_QUALIFICATIONS_PASS",sentBytes=sent,wireSHA256=wirehash.hexdigest(),remoteTerminal=terminal)
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc),sentBytes=sent,readBytes=readbytes,remoteMutationUnknown=ready)
finally:
 for role,p in procs.items():
  if p.poll() is None:
   for sig,seconds in [(signal.SIGTERM,3),(signal.SIGKILL,2)]:
    if p.poll() is not None:break
    try:os.killpg(p.pid,sig)
    except ProcessLookupError:pass
    try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
    except subprocess.TimeoutExpired:pass
 for f in handles:f.close()
 result.update(transportEndedAt=now(),elapsedSeconds=time.monotonic()-start,sshExit={k:p.poll() for k,p in procs.items()})
 persist("TRANSPORT-RESULT.json",result)
# Physical read is separate from the exited mutation process and uses only recorded IDs.
def close_role(role):
 p=procs[role];rows=jsonlines(ev/(role+"-STDERR.log"))
 ts=[r for r in rows if r.get("phase")=="TRANSIT_TERMINAL" and r.get("sha256")];ls=[r for r in rows if r.get("phase")=="REMOTE_LAUNCHER"]
 assert p.poll() is not None and len(ts)==len(ls)==1
 request={"root":plan["hosts"][role]["root"],"hostname":plan["hosts"][role]["hostname"],"deadlineEpoch":end-3,"resultSHA256":ts[0]["sha256"],**{k:ls[0][k] for k in ["launcherPID","launcherPGID","childPID","childPGID"]}}
 remote=(Q/"PHYSICAL.prepared.py").read_text().replace("REQUEST=ROOT_FILL_PHYSICAL_REQUEST","REQUEST="+repr(request))
 remaining=end-time.time()-3;assert remaining>3
 cp=subprocess.Popen(sshargv(role,remote),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 try:a,b=cp.communicate(timeout=max(.01,end-time.time()-3))
 except BaseException:
  for sig in [signal.SIGTERM,signal.SIGKILL]:
   if cp.poll() is not None:break
   try:os.killpg(cp.pid,sig)
   except ProcessLookupError:pass
   try:cp.wait(timeout=max(.01,min(1,end-time.time())))
   except subprocess.TimeoutExpired:pass
  raise
 (ev/(role+"-PHYSICAL-STDOUT.log")).write_bytes(a);(ev/(role+"-PHYSICAL-STDERR.log")).write_bytes(b)
 assert cp.returncode==0,(role,cp.returncode,b[-300:])
 j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL" and j["outcome"]=="FULL_PHYSICAL_RETURN"
 return {"role":role,"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
futures={}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 for role in procs:futures[role]=pool.submit(close_role,role)
 for role,f in futures.items():
  try:closures[role]=f.result(timeout=max(.01,end-time.time()))
  except BaseException as exc:closures[role]={"role":role,"outcome":"HANDOFF_REQUIRED","error":type(exc).__name__+": "+str(exc)}
# The relay cannot claim its own PID disappeared. This is returned by the GCP provider afterward.
known={p.pid for p in procs.values()};known|={x["externalReadPID"] for x in closures.values() if "externalReadPID" in x}
local=[]
for iteration in range(2):
 remaining=end-time.time();assert remaining>0
 q=subprocess.run(["ps","-eo","pid=,ppid=,pgid=,comm="],text=True,capture_output=True,timeout=min(1,remaining))
 ownedrows=[]
 if q.returncode==0:
  for line in q.stdout.splitlines():
   f=line.split(None,3)
   if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):ownedrows.append(line.strip())
 local.append({"at":now(),"available":q.returncode==0,"remainingRecordedOwnedRows":ownedrows})
 if iteration==0:
  assert end-time.time()>1;time.sleep(.5)
full=all(x.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" for x in closures.values()) and len(closures)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local)
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","remote":closures,"GCPKnownChildObservations":local,"GCPControllerRequiresProviderNaturalTerminal":True,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True}
persist("PHYSICAL-CLOSURE.json",physical)
print(json.dumps({"outcome":result["outcome"],"physical":physical["outcome"],"transportResultSHA256":sha(ev/"TRANSPORT-RESULT.json"),"physicalSHA256":sha(ev/"PHYSICAL-CLOSURE.json"),"evidence":str(ev)}),flush=True)
sys.exit(0 if result["outcome"]=="TRANSFER_AND_BOTH_QUALIFICATIONS_PASS" and full else 1)
