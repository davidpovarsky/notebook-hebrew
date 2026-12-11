from pathlib import Path
import os,sys,json,hashlib,datetime,time,subprocess,signal,socket,base64
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert AD["rootAllocationConfirmed"] is True and AD["owner"]=="/root/asana_quality_storage" and AD["rootAdmissionReference"]
now=datetime.datetime.now(datetime.timezone.utc)
assert now<=datetime.datetime.fromisoformat(AD["startByUTC"])
end=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp();assert 20<end-time.time()<=60
active=end-20
assert set(FILES)=={"WORKER.py","PLAN.prepared.json"}
raw={n:base64.b64decode(row["base64"],validate=True) for n,row in FILES.items()}
for n,b in raw.items():assert len(b)==FILES[n]["bytes"]
assert hashlib.sha256(raw["PLAN.prepared.json"]).hexdigest()==AD["planSHA256"]
plan=json.loads(raw["PLAN.prepared.json"])
assert hashlib.sha256(raw["WORKER.py"]).hexdigest()==plan["workerSHA256"]
assert plan["consumerSourceSHA"]==AD["consumerSourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert sum(map(len,raw.values()))<32768
ev=Path(plan["evidenceRoot"]);assert not os.path.lexists(ev)
for p in [ev.parent,*ev.parent.parents]:assert p.is_dir() and not p.is_symlink()
assert ev.parent.stat().st_uid==501 and ev.parent.stat().st_gid==20
ev.mkdir(mode=0o755);os.chown(ev,501,20)
for n,b in raw.items():
 with (ev/n).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/n,501,20)
cfg={"top":{k:plan[k] for k in ["historicalReleaseSourceSHA","consumerSourceSHA","historicalPreflightReference"]},"step":{k:plan[k] for k in ["extraExactReadOnlyInputs","additionalExistenceOnlyPaths"]},"admission":AD}
def put(n,j):
 b=(json.dumps(j,indent=2)+"\n").encode()
 with (ev/n).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/n,501,20);return hashlib.sha256(b).hexdigest()
put("ADMISSION.json",AD);put("INPUT.json",cfg)
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/python3","-B",str(ev/"WORKER.py"),json.dumps(cfg),str(ev),str(active)]
assert active-time.time()>0
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
entry={"atUTC":now.isoformat(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"workerPID":p.pid,"workerPGID":p.pid,"absoluteDeadlineUTC":AD["absoluteDeadlineUTC"],"evidence":str(ev),"workerSHA256":plan["workerSHA256"],"planSHA256":AD["planSHA256"]}
put("ENTRY.json",entry);print(json.dumps(entry),flush=True)
timedout=False
try:a,b=p.communicate(timeout=max(.01,active-time.time()))
except subprocess.TimeoutExpired:
 timedout=True
 for sig in (signal.SIGTERM,signal.SIGKILL):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(3,end-time.time())))
  except subprocess.TimeoutExpired:pass
 a,b=p.communicate(timeout=max(.01,min(2,end-time.time())))
for n,data in [("STDOUT.json",a),("STDERR.txt",b)]:
 with (ev/n).open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chown(ev/n,501,20)
result={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"exitCode":p.returncode,"timedOut":timedout,"workerPID":p.pid,"workerPGID":p.pid,"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"evidence":str(ev),"providerNaturalTerminalAndExternalClosureRequired":True,"absoluteDeadlineUTC":AD["absoluteDeadlineUTC"]}
if (ev/"RESULT.json").exists():result["resultSHA256"]=hashlib.sha256((ev/"RESULT.json").read_bytes()).hexdigest();result["result"]=json.loads((ev/"RESULT.json").read_bytes())
put("WRAPPER-RESULT.json",result);print(json.dumps(result),flush=True)
sys.exit(p.returncode if p.returncode is not None else 124)
