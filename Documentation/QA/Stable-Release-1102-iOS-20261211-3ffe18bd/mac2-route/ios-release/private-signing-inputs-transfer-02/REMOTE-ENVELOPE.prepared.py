# Existing authenticated root transport to normal m1 Aqua; no authorization is embedded.
import pathlib,os,sys,json,hashlib,base64,socket,datetime,time,stat
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
PLAN_NAME="PLAN.signing-inputs-transit.prepared.json"
planbytes=base64.b64decode(FILES[PLAN_NAME]["base64"],validate=True)
assert hashlib.sha256(planbytes).hexdigest()==AD["planSHA256"]
plan=json.loads(planbytes);cfg=plan["hosts"][AD["role"]];base=pathlib.Path(cfg["root"])
assert os.getuid()==0 and socket.gethostname()==cfg["hostname"]
assert AD["rootAllocationConfirmed"] is True and AD["owner"]=="/root/asana_quality_storage"
assert AD["sourceSHA"]==plan["sourceSHA"] and AD["rootAdmissionReference"]
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=60 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert not os.path.lexists(base),"Existing transit namespace must be reconciled, never overwritten"
for p in [base.parent,*base.parent.parents]:assert p.is_dir() and not p.is_symlink()
assert base.parent.stat().st_uid==501 and base.parent.stat().st_gid==20
# Attempt01 is immutable and closed; only its already-recorded importing host entered.
if AD["role"]=="import":
 prior={}
 for key in ("macResult","macPhysical"):
  binding=plan["priorAttempt"][key];p=pathlib.Path(binding["path"])
  for q in [p,*p.parents]:assert not q.is_symlink()
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20)
  b=p.read_bytes();assert len(b)<16384 and hashlib.sha256(b).hexdigest()==binding["sha256"]
  prior[key]=json.loads(b)
 assert prior["macResult"]["outcome"]=="FAILED" and prior["macResult"]["sourceSHA"]==plan["sourceSHA"]
 assert prior["macResult"]["role"]=="import" and prior["macResult"]["wireBytes"]==0 and prior["macResult"]["groups"]==[] and prior["macResult"]["lockPaths"]==[]
 assert prior["macPhysical"]["outcome"]=="FULL_PHYSICAL_RETURN" and prior["macPhysical"]["sourceSHA"]==plan["sourceSHA"] and prior["macPhysical"]["resultSHA256"]==plan["priorAttempt"]["macResult"]["sha256"]
expected={plan["controllerFile"]:plan["controllerSHA256"],"finite_observer.py":plan["observerSHA256"],"transit_launcher.py":plan["launcherSHA256"],PLAN_NAME:AD["planSHA256"]}
assert set(FILES)==set(expected)
data={}
for n,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[n]
 data[n]=b
assert sum(map(len,data.values()))<131072
base.mkdir(mode=0o755);os.chown(base,501,20)
ctrl=base/"control-signing-inputs-02";ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20)
for name,b in data.items():
 f=ctrl/name
 with f.open("xb") as out:out.write(b);out.flush();os.fsync(out.fileno())
 os.chmod(f,0o644);os.chown(f,501,20)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==expected[name]
a=ctrl/"ADMISSION.actual.json"
with a.open("x") as out:out.write(json.dumps(AD,indent=2)+"\n");out.flush();os.fsync(out.fileno())
os.chown(a,501,20)
assert deadline-time.time()>20
os.execv("/usr/bin/python3",["/usr/bin/python3",str(ctrl/"transit_launcher.py"),str(ctrl/PLAN_NAME),str(a)])
