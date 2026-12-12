# Existing authenticated root transport to normal m1 Aqua; no authorization is embedded.
import pathlib,os,sys,json,hashlib,base64,socket,datetime,time
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
PLAN_NAME="PLAN.source-transit.prepared.json"
planbytes=base64.b64decode(FILES[PLAN_NAME]["base64"],validate=True)
assert hashlib.sha256(planbytes).hexdigest()==AD["planSHA256"]
plan=json.loads(planbytes);cfg=plan["hosts"][AD["role"]];base=pathlib.Path(cfg["root"])
assert os.getuid()==0 and socket.gethostname()==cfg["hostname"]
assert AD["rootAllocationConfirmed"] is True and AD["owner"]=="/root/asana_quality_storage"
assert AD["sourceSHA"]==plan["sourceSHA"] and AD["rootAdmissionReference"]
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=120 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert not os.path.lexists(base),"Existing transit namespace must be reconciled, never overwritten"
for p in [base.parent,*base.parent.parents]:assert p.is_dir() and not p.is_symlink()
assert base.parent.stat().st_uid==501 and base.parent.stat().st_gid==20
# Both failed receivers remain intact. Require exact failed02/full02 before a new sibling root.
if AD["role"]=="import":
 prior=cfg["priorReceiver"]
 prior_root=pathlib.Path(prior["root"])
 assert prior_root.parent==base.parent and prior_root.name=="candidate-source-02" and base.name=="candidate-source-03"
 assert prior_root.is_dir() and not prior_root.is_symlink() and prior_root.stat().st_uid==501 and prior_root.stat().st_gid==20
 result_path=prior_root/"evidence/source-stage-01/RESULT.json"
 full_path=prior_root/"evidence/source-stage-01/PHYSICAL-CLOSURE.json"
 for p in [result_path,full_path]:
  assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501
 assert hashlib.sha256(result_path.read_bytes()).hexdigest()==prior["resultSHA256"]
 assert hashlib.sha256(full_path.read_bytes()).hexdigest()==prior["physicalSHA256"]
 result=json.loads(result_path.read_bytes());full=json.loads(full_path.read_bytes())
 assert result["outcome"]=="FAILED" and result["role"]=="import" and result["sourceSHA"]==plan["sourceSHA"]
 assert result["error"]=="ReadError: empty file"
 assert full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]==prior["resultSHA256"]
 assert not os.path.lexists(base.parent/"source") and not os.path.lexists(base.parent/"inputs")
 assert not os.path.lexists(prior_root/"source") and not os.path.lexists(prior_root/"inputs")
expected={plan["controllerFile"]:plan["controllerSHA256"],"finite_observer.py":plan["observerSHA256"],"transit_launcher.py":plan["launcherSHA256"],PLAN_NAME:AD["planSHA256"]}
assert set(FILES)==set(expected)
data={}
for n,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[n]
 data[n]=b
assert sum(map(len,data.values()))<131072
base.mkdir(mode=0o755);os.chown(base,501,20)
ctrl=base/"control-source-01";ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20)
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
