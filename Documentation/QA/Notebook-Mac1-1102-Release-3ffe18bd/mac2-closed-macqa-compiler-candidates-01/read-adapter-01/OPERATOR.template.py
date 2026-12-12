"""Five exact typed-cache metadata reads; adapted from retained 2c7f operator."""
from pathlib import Path
import os,sys,socket,time,datetime,json,hashlib,subprocess,signal,base64
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
CFG=ROOT_FILL_EXECUTION_BINDING
assert os.getuid()==0 and socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae"
if os.getpgrp()!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp();active=end-20
assert AD["rootAllocationConfirmed"] is True and AD["owner"]==CFG["owner"]=="/root/apple_notes_sync"
assert AD["phase"]=="macqa-typed-cache-read" and AD["rootAdmissionReference"] and AD["peerJoinReference"]
assert AD["executionBindingSHA256"]==CFG["_sha256"] and AD["sourceSHA"]==CFG["sourceSHA"]
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert 20<end-time.time()<=60
assert set(FILES)=={"WORKER.py","PLAN.prepared.json"}
raw={n:base64.b64decode(row["base64"],validate=True) for n,row in FILES.items()}
for n,b in raw.items():
 assert len(b)==FILES[n]["bytes"]==CFG["readFiles"][n]["bytes"]
 assert hashlib.sha256(b).hexdigest()==CFG["readFiles"][n]["sha256"]
assert sum(map(len,raw.values()))<32768 and hashlib.sha256(raw["PLAN.prepared.json"]).hexdigest()==AD["planSHA256"]
plan=json.loads(raw["PLAN.prepared.json"]);assert hashlib.sha256(raw["WORKER.py"]).hexdigest()==plan["workerSHA256"]
ev=Path(plan["evidenceRoot"]);assert ev==Path(CFG["evidenceRoot"]) and not os.path.lexists(ev)
assert ev.parent.is_dir() and ev.parent.stat().st_uid==501 and ev.parent.stat().st_gid==20
for p in [ev.parent,*ev.parent.parents]:assert p.is_dir() and not p.is_symlink()
ev.mkdir(mode=0o755);os.chown(ev,501,20)
CAP=16*1024**2;RESERVE=128*1024
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def save(n,b,terminal=False):
 assert len(b)<(64*1024 if terminal else 1024*1024)
 assert used()+len(b)<=CAP-(64*1024 if terminal else RESERVE),"Aggregate native evidence bound"
 with (ev/n).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/n,501,20);return hashlib.sha256(b).hexdigest()
def put(n,j,terminal=False):return save(n,(json.dumps(j,indent=2)+"\n").encode(),terminal)
for n,b in raw.items():save(n,b)
put("ADMISSION.json",AD)
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/python3","-B",str(ev/"WORKER.py"),str(ev),str(active)]
assert active-time.time()>0
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
entry={"phase":"ROOT_READ_ENTRY","at":now(),"rootPID":os.getpid(),"rootPGID":os.getpgrp(),"workerPID":p.pid,"workerPGID":p.pid,"absoluteDeadlineUTC":AD["absoluteDeadlineUTC"],"workerSHA256":plan["workerSHA256"],"planSHA256":AD["planSHA256"],"evidence":str(ev)}
put("ENTRY.json",entry);print(json.dumps(entry),flush=True)
timedout=False;extra=[];root_children=[]
out={"outcome":"WRAPPER_REFUSED","rootExtraGroups":extra,"physicalClosureRequired":True,"evidence":str(ev)}
def stop_owned(child):
 for sig in (signal.SIGTERM,signal.SIGKILL):
  if child.poll() is not None:break
  try:os.killpg(child.pid,sig)
  except ProcessLookupError:pass
  try:child.wait(timeout=max(.01,min(1,end-time.time())))
  except subprocess.TimeoutExpired:pass
try:
 try:a,b=p.communicate(timeout=max(.01,active-time.time()))
 except subprocess.TimeoutExpired:
  timedout=True;stop_owned(p);a,b=p.communicate(timeout=max(.01,min(1,end-time.time())))
 save("STDOUT.txt",a);save("STDERR.txt",b)
 out.update(workerExit=p.returncode,timedOut=timedout)
 if (ev/"RESULT.json").is_file():
  rb=(ev/"RESULT.json").read_bytes();assert len(rb)<64*1024
  out["resultSHA256"]=hashlib.sha256(rb).hexdigest();out["result"]=json.loads(rb)
 if p.returncode==0:
  assert out["result"]["outcome"]=="READ_ONLY_INVENTORY_COMPLETE"
  observations=[]
  for row in out["result"]["roots"]:
   if not row["exists"]:continue
   target=row["path"];assert target in plan["literalTargets"]
   allowance=min(8,active-time.time());assert allowance>0
   # Existing root-only holder observation, with options before the one literal path.
   argv=["/usr/sbin/lsof","-nP","-F","pftn","+D",target]
   h=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
   root_children.append(h);extra.append({"pid":h.pid,"pgid":h.pid,"argv":argv})
   name="ROOT-CHILDREN-"+str(len(extra))+".json";put(name,extra)
   try:ha,hb=h.communicate(timeout=allowance)
   except BaseException:
    stop_owned(h);raise
   assert len(ha)+len(hb)<1024*1024
   save("HANDLES-"+str(len(extra))+".stdout",ha);save("HANDLES-"+str(len(extra))+".stderr",hb)
   observations.append({"path":target,"exit":h.returncode,"stdoutBytes":len(ha),"stderrBytes":len(hb),"stdoutSHA256":hashlib.sha256(ha).hexdigest(),"stderrSHA256":hashlib.sha256(hb).hexdigest(),"complete":h.returncode in (0,1) and not hb,"noOpenHandles":h.returncode==1 and not ha and not hb})
  out["rootHandleObservations"]=observations
  out["outcome"]="READ_WRAPPER_COMPLETE"
except BaseException as exc:
 out["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if p.poll() is None:stop_owned(p)
 for child in root_children:
  if child.poll() is None:stop_owned(child)
 out.update(at=now(),workerExit=p.returncode,timedOut=timedout,noDeletionEligibilityClaim=True,withinOriginalWholeDeadline=time.time()<=end)
 if (ev/"RESULT.json").is_file() and "resultSHA256" not in out:
  rb=(ev/"RESULT.json").read_bytes()
  if len(rb)<64*1024:out["resultSHA256"]=hashlib.sha256(rb).hexdigest();out["result"]=json.loads(rb)
 digest=put("WRAPPER-RESULT.json",out,terminal=True)
 print(json.dumps({"phase":"READ_TERMINAL","outcome":out["outcome"],"wrapperSHA256":digest,"resultSHA256":out.get("resultSHA256"),"workerExit":p.returncode,"evidence":str(ev)}),flush=True)
sys.exit(0 if p.returncode==0 and out["outcome"]=="READ_WRAPPER_COMPLETE" else 1)
