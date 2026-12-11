# Existing authenticated root transport to normal m1 Aqua; no authorization is embedded.
import pathlib,os,sys,json,hashlib,base64,socket,datetime,time
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
PLAN_NAME="PLAN.products-transit.prepared.json"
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
expected={plan["controllerFile"]:plan["controllerSHA256"],"finite_observer.py":plan["observerSHA256"],"transit_launcher.py":plan["launcherSHA256"],PLAN_NAME:AD["planSHA256"]}
assert set(FILES)==set(expected)
data={}
for n,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[n]
 data[n]=b
assert sum(map(len,data.values()))<131072
# Attempt01 remains immutable; verify the actual sole-host FULL and fresh payload absence.
prior=plan["priorAttempt"]
if AD["role"]=="export":
 assert not os.path.lexists(prior["exportRoot"]),"Attempt01 never exported; unexpected namespace requires reconciliation"
else:
 assert AD["role"]=="import"
 old=pathlib.Path(prior["importRoot"])
 for p in [old,*old.parents]:assert p.is_dir() and not p.is_symlink()
 assert old.stat().st_uid==501 and old.stat().st_gid==20 and old!=base
 previous={}
 for name,pathkey,hashkey in [("result","importResultPath","importResultSHA256"),("physical","importPhysicalPath","importPhysicalSHA256")]:
  p=pathlib.Path(prior[pathkey])
  assert p.parent==old/"evidence/products-transfer-01" and p.is_file() and not p.is_symlink()
  for parent in [p.parent,*p.parent.parents]:assert parent.is_dir() and not parent.is_symlink()
  assert p.stat().st_size<=65536
  b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==prior[hashkey]
  previous[name]=json.loads(b)
 r=previous["result"];f=previous["physical"]
 assert r["outcome"]=="FAILED" and r["role"]=="import" and r["sourceSHA"]==plan["sourceSHA"]
 assert f["outcome"]=="FULL_PHYSICAL_RETURN" and f["resultSHA256"]==prior["importResultSHA256"]
 assert len(f["observations"])==2
 assert all(not o["remainingRecordedOwnedRows"] and all(x["available"] and x["absent"] for x in o["pids"]+o["groups"]) and all(x["free"] for x in o["locks"]) for o in f["observations"])
 assert all(not os.path.lexists(old/n) for n in prior["payloadAbsenceNames"]),"Prior payload appeared; stop without retry"
base.mkdir(mode=0o755);os.chown(base,501,20)
ctrl=base/"control-products-01";ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20)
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
