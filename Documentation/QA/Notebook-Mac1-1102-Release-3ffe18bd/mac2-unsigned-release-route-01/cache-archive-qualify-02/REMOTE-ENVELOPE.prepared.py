# Existing authenticated root transport to normal m1 Aqua; no authorization is embedded.
import pathlib,os,sys,json,hashlib,base64,socket,datetime,time
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
PLAN_NAME="PLAN.archive-cache-copy.prepared.json"
planbytes=base64.b64decode(FILES[PLAN_NAME]["base64"],validate=True)
assert hashlib.sha256(planbytes).hexdigest()==AD["planSHA256"]
plan=json.loads(planbytes);cfg=plan["hosts"][AD["role"]];base=pathlib.Path(cfg["root"])
assert os.getuid()==0 and socket.gethostname()==cfg["hostname"]
assert AD["rootAllocationConfirmed"] is True and AD["owner"]=="/root/apple_notes_sync"
assert AD["sourceSHA"]==plan["sourceSHA"] and AD["rootAdmissionReference"]
assert AD["preservedCacheQualificationAuthorized"] is True and AD["acceptedCompletedRestoreFailureReference"]
assert AD["newCacheArtifactAuthorized"] is False and AD["acceptedPriorCopyFailureReference"]
assert AD["packageCacheRestorationAuthorized"] is False and AD["retainedArtifactVerificationAuthorized"] is True and AD["acceptedCompletedPreservationReference"]
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=120 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert AD["role"]=="import" and base.is_dir() and not base.is_symlink()
for p in [base,*base.parents]:assert p.is_dir() and not p.is_symlink()
assert base.stat().st_uid==501 and base.stat().st_gid==20
previous={}
for key in ["sourceStageResult","sourceStageFull","archiveProfileRead","archiveProfileFull","archiveManagedPlan","priorCopyResult","priorCopyFull"]:
 binding=plan[key];p=pathlib.Path(binding["path"])
 assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501 and p.stat().st_size<2097152
 assert all(not parent.is_symlink() for parent in p.parents)
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==binding["sha256"]
 previous[key]=json.loads(b)
assert previous["sourceStageResult"]["outcome"]=="PASS" and previous["sourceStageResult"]["sourceSHA"]==plan["sourceSHA"]
assert previous["sourceStageFull"]["outcome"]=="FULL_PHYSICAL_RETURN" and previous["sourceStageFull"]["resultSHA256"]==plan["sourceStageResult"]["sha256"]
assert previous["archiveProfileFull"]["outcome"]=="FULL_PHYSICAL_RETURN" and previous["archiveProfileFull"]["resultSHA256"]==plan["archiveProfileRead"]["sha256"]
assert previous["archiveManagedPlan"]==plan["cachePlan"]
prior=previous["priorCopyResult"];prior_full=previous["priorCopyFull"]
assert prior["outcome"]=="FAILED" and prior["sourceSHA"]==plan["sourceSHA"] and prior["source"]==plan["source"] and prior["destination"]==plan["destination"]
assert prior["cacheCopyStarted"] is False and prior["partialDestinationPreserved"] is False and prior["resolverInvoked"] is False and prior["archiveDispatched"] is False
assert prior_full["outcome"]=="FULL_PHYSICAL_RETURN" and prior_full["resultSHA256"]==plan["priorCopyResult"]["sha256"]
assert not os.path.lexists(base/"control-archive-cache-qualify-02") and not os.path.lexists(plan["evidenceRoot"])
assert pathlib.Path(plan["destination"]).is_dir() and not pathlib.Path(plan["destination"]).is_symlink()
expected={plan["controllerFile"]:plan["controllerSHA256"],"finite_observer.py":plan["observerSHA256"],"transit_launcher.py":plan["launcherSHA256"],PLAN_NAME:AD["planSHA256"]}
assert set(FILES)==set(expected)
data={}
for n,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[n]
 data[n]=b
assert sum(map(len,data.values()))<131072
ctrl=base/"control-archive-cache-qualify-02";ctrl.mkdir(mode=0o755);os.chown(ctrl,501,20)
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
