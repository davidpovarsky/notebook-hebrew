# Existing authenticated root transport to normal m1 Aqua; no authorization is embedded.
import pathlib,os,sys,json,hashlib,base64,socket,datetime,time
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
PLAN_NAME="PLAN.cache-completion.prepared.json"
planbytes=base64.b64decode(FILES[PLAN_NAME]["base64"],validate=True)
assert hashlib.sha256(planbytes).hexdigest()==AD["planSHA256"]
plan=json.loads(planbytes);cfg=plan["hosts"][AD["role"]];base=pathlib.Path(cfg["root"])
assert os.getuid()==0 and socket.gethostname()==cfg["hostname"]
assert AD["rootAllocationConfirmed"] is True and AD["owner"]=="/root/asana_quality_storage"
assert AD["sourceSHA"]==plan["sourceSHA"] and AD["rootAdmissionReference"]
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=120 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert AD["role"]=="import" and base.is_dir() and not base.is_symlink()
for p in [base,*base.parents]:assert p.is_dir() and not p.is_symlink()
assert base.stat().st_uid==501 and base.stat().st_gid==20
prior=base/"evidence/source-stage-01"
for name,want in [("RESULT.json",plan["priorImportResultSHA256"]),("PHYSICAL-CLOSURE.json",plan["priorImportPhysicalSHA256"]),("MANAGED-PLAN.json",plan["retainedManagedPlanSHA256"])]:
 p=prior/name;assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501
 assert hashlib.sha256(p.read_bytes()).hexdigest()==want
result=json.loads((prior/"RESULT.json").read_bytes());full=json.loads((prior/"PHYSICAL-CLOSURE.json").read_bytes())
assert result["outcome"]=="FAILED" and result["sourceSHA"]==plan["sourceSHA"] and result["error"]=="TimeoutError: No positive remaining operation budget"
assert full["outcome"]=="FULL_PHYSICAL_RETURN" and full["resultSHA256"]==plan["priorImportResultSHA256"]
assert not os.path.lexists(base/"control-cache-completion-01") and not os.path.lexists(base/"evidence/cache-completion-01")
expected={plan["controllerFile"]:plan["controllerSHA256"],"finite_observer.py":plan["observerSHA256"],"transit_launcher.py":plan["launcherSHA256"],PLAN_NAME:AD["planSHA256"]}
assert set(FILES)==set(expected)
data={}
for n,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[n]
 data[n]=b
assert sum(map(len,data.values()))<131072
ctrl=base/"control-cache-completion-01";ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20)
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
