"""NEW PACK binding of the reviewed finite single-host operator, including automatic external closure."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,shlex,select,base64,signal,shutil,concurrent.futures
Q=Path(__file__).resolve().parent;ap,ev=map(Path,sys.argv[1:3])
planpath=Q/"PACK-SUPERVISOR-PLAN.json";plan=json.loads(planpath.read_bytes());ad=json.loads(ap.read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert ad["rootAllocationConfirmed"] is True and ad["planSHA256"]==sha(planpath) and ad["owner"]=="/root/apple_notes_sync"
assert ad["sourceSHA"]==plan["sourceSHA"] and ad["rootAdmissionReference"]
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
assert 30<end-time.time()<=180
active=end-30;start=time.monotonic();procs={};handles=[];entries={};terminal={};closures={}
assert not os.path.lexists(ev) and ev.parent.is_dir()
assert isinstance(ad["peerAdditionalGCPBudgetBytes"],int) and ad["peerAdditionalGCPBudgetBytes"]>=0
assert ad["GCPPeerScopeReference"]
assert shutil.disk_usage(ev.parent).free>=98*1024**2+ad["peerAdditionalGCPBudgetBytes"]
for name,digest in plan["transportFiles"].items():assert sha(Q/name)==digest
small={}
for name in [plan["controllerFile"],"PACK-LAUNCHER.py","finite_observer.py",planpath.name,"PACK-UNSIGNED-ARCHIVE.py","PACK-PLAN.json"]:
 b=(Q/name).read_bytes();small[name]={"bytes":len(b),"base64":base64.b64encode(b).decode()}
assert sum(x["bytes"] for x in small.values())<131072
ev.mkdir();(ev/"ADMISSION.actual.json").write_bytes(ap.read_bytes())
def persist(name,j):
 b=(json.dumps(j,indent=2,ensure_ascii=False)+"\n").encode()
 if name=="TRANSPORT-RESULT.json":assert len(b)<=16*1024,"Bounded transport terminal metadata"
 if name=="PHYSICAL-CLOSURE.json":assert len(b)<=32*1024,"Bounded final physical metadata"
 reserve=0 if name=="PHYSICAL-CLOSURE.json" else 32*1024 if name=="TRANSPORT-RESULT.json" else 64*1024
 disk_guard(len(b),reserve=reserve)
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def sshargv(role,remote):
 return ["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8",plan["hosts"][role]["sshAlias"],"sudo -n /usr/bin/python3 -c "+shlex.quote(remote)]
def spawn(role):
 assert active-time.time()>0
 actual={k:v for k,v in ad.items() if k!="hosts"}
 actual.update(ad["hosts"][role]);actual["role"]=role
 remote=(Q/"PACK-ROOT-ENTRY.template.py").read_text().replace("AD=ROOT_FILL_FRESH_ADMISSION","AD="+repr(actual)).replace("FILES=ROOT_FILL_SMALL_FILES","FILES="+repr(small))
 assert "ROOT_FILL_" not in remote
 disk_guard(len(remote.encode()))
 (ev/(role+"-REMOTE.actual.py")).write_text(remote)
 err=(ev/(role+"-STDERR.log")).open("wb",buffering=0);handles.append(err)
 assert active-time.time()>0
 p=subprocess.Popen(sshargv(role,remote),stdin=subprocess.PIPE if role=="pack" else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=err,start_new_session=True)
 os.set_blocking(p.stdout.fileno(),False)
 if role=="pack":os.set_blocking(p.stdin.fileno(),False)
 procs[role]=p;entries[role]={"sshPID":p.pid,"sshPGID":p.pid,"role":role,"at":now()}
 persist(role+"-SSH-ENTRY.json",entries[role])
 print(json.dumps(entries[role]),flush=True)
 return p
def allowance():
 r=active-time.time();assert r>0,"Original 150-second active PACK window expired";return min(1,r)
def disk_guard(additional=0,reserve=64*1024):
 assert type(additional) is int and additional>=0 and reserve in (0,32*1024,64*1024)
 # Reserve closure metadata inside the original 2 MiB cap; never enlarge it.
 limit=2*1024**2-reserve
 assert sum(p.stat().st_size for p in ev.iterdir() if p.is_file())+additional<=limit,"GCP projected metadata cap"
 assert shutil.disk_usage(ev.parent).free>=96*1024**2+ad["peerAdditionalGCPBudgetBytes"]+additional
def jsonlines(p):
 found=[]
 for b in p.read_bytes().splitlines():
  try:found.append(json.loads(b))
  except (UnicodeDecodeError,json.JSONDecodeError):pass
 return found
out=(ev/"pack-STDOUT.log").open("wb",buffering=0);handles.append(out)
result={"outcome":"FAILED","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"automaticRetry":False,"noResidentSourceArchive":True,"physicalClosureRequired":True}
sent=0;readbytes=0;wirehash=hashlib.sha256();ready=False;buf=bytearray();eof=False;closed_stdin=False
transport_hash=None
try:
 receiver=spawn("pack");receiver.stdin.close();ready=True;receiver_eof=False;lastdisk=0
 while not (receiver_eof and receiver.poll() is not None):
  seconds=allowance()
  if time.monotonic()-lastdisk>1:disk_guard();lastdisk=time.monotonic()
  rd,_,_=select.select([] if receiver_eof else [receiver.stdout.fileno()],[],[],seconds)
  if rd:
   b=os.read(receiver.stdout.fileno(),65536)
   if b:disk_guard(len(b));out.write(b)
   else:receiver_eof=True
 assert receiver.returncode==0,("pack",receiver.returncode)
 rows=jsonlines(ev/"pack-STDERR.log")
 ts=[r for r in rows if r.get("phase")=="TRANSIT_TERMINAL"];ls=[r for r in rows if r.get("phase")=="REMOTE_LAUNCHER"]
 assert len(ts)==len(ls)==1 and ts[0]["outcome"]=="PASS" and ts[0]["wireBytes"]==0
 terminal["pack"]=ts[0];entries["pack"].update(ls[0])
 result.update(outcome="PACK_AND_QUALIFICATION_PASS",sentBytes=0,readBytes=0,remoteTerminal=terminal)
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
 try:transport_hash=persist("TRANSPORT-RESULT.json",result)
 except BaseException as exc:
  result.update(outcome="HANDOFF_REQUIRED_TRANSPORT_RECEIPT",transportPersistenceError=type(exc).__name__+": "+str(exc)[:300])
  print(json.dumps({"phase":"TRANSPORT_RECEIPT_PERSISTENCE_FAILED","error":result["transportPersistenceError"],"independentPhysicalStillRequired":True}),file=sys.stderr,flush=True)
# Physical read is separate from the exited mutation process and uses only recorded IDs.
def close_role(role):
 p=procs[role];rows=jsonlines(ev/(role+"-STDERR.log"))
 ts=[r for r in rows if r.get("phase")=="TRANSIT_TERMINAL" and r.get("sha256")];ls=[r for r in rows if r.get("phase")=="REMOTE_LAUNCHER"]
 assert p.poll() is not None
 pre=[r for r in rows if r.get("phase")=="PACK_PRELAUNCH_REFUSAL"]
 request={"root":plan["hosts"][role]["root"],"hostname":plan["hosts"][role]["hostname"],"deadlineEpoch":end-3,"sourceSHA":plan["sourceSHA"]}
 if len(pre)==1 and not ls:
  request.update(prelaunch=pre[0],resultSHA256=None)
 else:
  assert len(ls)==1 and len(ts)<=1
  request.update(resultSHA256=ts[0]["sha256"] if ts else None,**{k:ls[0][k] for k in ["launcherPID","launcherPGID","childPID","childPGID"]})
 remote=(Q/"PACK-PHYSICAL.template.py").read_text().replace("REQUEST=ROOT_FILL_PHYSICAL_REQUEST","REQUEST="+repr(request))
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
 disk_guard(len(a)+len(b))
 (ev/(role+"-PHYSICAL-STDOUT.log")).write_bytes(a);(ev/(role+"-PHYSICAL-STDERR.log")).write_bytes(b)
 assert cp.returncode==0,(role,cp.returncode,b[-300:])
 j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL" and j["outcome"]=="FULL_PHYSICAL_RETURN"
 for item in j["rawFiles"]:
  raw=base64.b64decode(item["base64"],validate=True)
  assert len(raw)==item["bytes"] and hashlib.sha256(raw).hexdigest()==item["sha256"]
  assert item["name"] in {"PACK-RESULT.mac-raw.json","PACK-PHYSICAL.mac-raw.json"}
  disk_guard(len(raw))
  with (ev/item["name"]).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 # Exact raw bytes were retained above; do not duplicate their base64 in the aggregate.
 j["rawFiles"]=[{k:v for k,v in item.items() if k!="base64"} for item in j["rawFiles"]]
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
full=all(x.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" for x in closures.values()) and len(closures)==1 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local)
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","remote":closures,"GCPKnownChildObservations":local,"GCPControllerRequiresProviderNaturalTerminal":True,"futureBudgetsReleasedByRootOnly":True,"retainedBytesNotFreed":True,"transportReceiptSHA256":transport_hash,"transportPersistenceError":result.get("transportPersistenceError")}
persist("PHYSICAL-CLOSURE.json",physical)
print(json.dumps({"outcome":result["outcome"],"physical":physical["outcome"],"transportResultSHA256":transport_hash,"physicalSHA256":sha(ev/"PHYSICAL-CLOSURE.json"),"evidence":str(ev)}),flush=True)
sys.exit(0 if result["outcome"]=="PACK_AND_QUALIFICATION_PASS" and full and transport_hash is not None else 1)
