"""Attempt04 of the original root-to-Aqua route; original controls and failed history remain intact."""
from pathlib import Path
import os,sys,json,hashlib,socket,datetime,time,stat
AD=ROOT_FILL_FRESH_ADMISSION
CFG=ROOT_FILL_EXECUTION_BINDING
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
spec=CFG["attempt04"];ctrl=Path(spec["originalControlRoot"]);old_ctrl=ctrl;p=ctrl/"PLAN.archive.actual.json"
assert CFG["controlRoot"]==spec["controlRoot"] and spec["phaseIdentity"]=="unsigned-archive-direct-04"
assert os.getuid()==0 and socket.gethostname()==CFG["hostname"]
assert AD["phase"]=="unsigned-archive" and AD["rootAllocationConfirmed"] is True
assert AD["owner"]==CFG["owner"]=="/root/apple_notes_sync" and AD["rootAdmissionReference"]
assert AD["sourceSHA"]==CFG["sourceSHA"] and AD["executionBindingSHA256"]==CFG["_sha256"]
assert AD["planSHA256"]==spec["archivePlanSHA256"]
assert AD["priorKnownScopeAcceptanceReference"] and AD["priorAttemptResultSHA256"]==spec["historyRequiredSHA256"][spec["priorAttemptEvidencePath"]+"/RESULT.json"]
end=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 180<end-time.time()<=3180 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert ctrl.is_dir() and not ctrl.is_symlink() and ctrl.stat().st_uid==501 and ctrl.stat().st_gid==20
assert all(q.is_dir() and not q.is_symlink() for q in [ctrl,*ctrl.parents])
assert sorted(q.name for q in ctrl.iterdir())==sorted(list(CFG["archiveFiles"])+["ADMISSION.archive.actual.json"])
prior_ad=ctrl/"ADMISSION.archive.actual.json";prior_s=prior_ad.lstat()
assert stat.S_ISREG(prior_s.st_mode) and not prior_ad.is_symlink() and prior_s.st_uid==501 and prior_s.st_gid==20 and prior_s.st_size<=65536 and sha(prior_ad)==spec["originalAdmissionSHA256"]
for name,row in CFG["archiveFiles"].items():
 q=ctrl/name;s=q.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and stat.S_IMODE(s.st_mode)==0o644
 assert s.st_size==row["bytes"] and sha(q)==row["sha256"]
for key,name in (("stageResultSHA256","RESULT.json"),("stagePhysicalSHA256","PHYSICAL-CLOSURE.json")):
 q=Path(CFG["stageEvidencePath"])/name
 assert q.is_file() and not q.is_symlink() and q.stat().st_size<2097152 and sha(q)==AD[key]
stage=json.loads((Path(CFG["stageEvidencePath"])/"RESULT.json").read_bytes())
physical=json.loads((Path(CFG["stageEvidencePath"])/"PHYSICAL-CLOSURE.json").read_bytes())
assert stage["outcome"]=="PASS_ARCHIVE_CONTROL_STAGE" and stage["files"]==CFG["archiveFiles"] and stage["archiveDispatched"] is False
assert physical["outcome"]=="FULL_PHYSICAL_RETURN" and physical["resultSHA256"]==AD["stageResultSHA256"]
original_plan=json.loads(p.read_bytes())
original_recipe=json.loads((old_ctrl/"UNSIGNED-ARCHIVE.actual.json").read_bytes())
assert original_recipe["command"]==original_plan["command"] and original_recipe["effectiveXcodeArgv"]==original_plan["effectiveXcodeArgv"]
plan=json.loads(json.dumps(original_plan));recipe=json.loads(json.dumps(original_recipe))
assert original_plan["evidencePath"]==spec["originalEvidencePath"]
assert spec["originalResultBundlePath"]==original_plan["evidencePath"]+"/result.xcresult"
assert spec["resultBundlePath"]==spec["evidencePath"]+"/result.xcresult"
for obj in (plan,recipe):
 for key in ("command","effectiveXcodeArgv"):
  assert obj[key].count(spec["originalResultBundlePath"])==1
  obj[key]=[spec["resultBundlePath"] if v==spec["originalResultBundlePath"] else v for v in obj[key]]
plan["evidencePath"]=spec["evidencePath"]
for key in ("cacheStageReceiptPath","cacheStageReceiptSHA256","cacheFilesSHA256"):plan[key]=CFG["archivePlan"][key]
recipe["cacheStageReceiptSHA256"]=plan["cacheStageReceiptSHA256"]
recipe["cacheFilesSHA256"]=plan["cacheFilesSHA256"]
recipe["cacheCopyContract"]["source"]=str(Path(plan["stageRoot"])/"inputs/five-pins15.tar.gz")
recipe["cacheCopyContract"]["artifactKind"]="NEW_VERIFIED_ARCHIVE_CACHE"
plan["preparedRecipePath"]=str(Path(spec["controlRoot"])/"UNSIGNED-ARCHIVE.actual.json")
plan["preparedRecipeSHA256"]=spec["archiveRecipeSHA256"]
assert plan==CFG["archivePlan"]
plan_bytes=(json.dumps(plan,indent=2,sort_keys=True)+"\n").encode()
recipe_bytes=(json.dumps(recipe,indent=2,sort_keys=True)+"\n").encode()
assert hashlib.sha256(plan_bytes).hexdigest()==spec["archivePlanSHA256"]
assert hashlib.sha256(recipe_bytes).hexdigest()==spec["archiveRecipeSHA256"]
assert plan["archivePath"]==original_plan["archivePath"] and plan["cachePlan"]==original_plan["cachePlan"]
assert not os.path.lexists(plan["evidencePath"]) and not os.path.lexists(plan["archivePath"]) and not os.path.lexists(plan["cachePlan"]["derived"])
for key in ("copyResult","copyPhysical","managedPlan"):
 row=CFG[key];q=Path(row["path"]);assert q.is_file() and not q.is_symlink() and sha(q)==row["sha256"]
ctrl=Path(spec["controlRoot"]);assert not os.path.lexists(ctrl)
assert ctrl.parent==old_ctrl.parent and ctrl.parent.is_dir() and not ctrl.parent.is_symlink()
for parent in [ctrl.parent,*ctrl.parent.parents]:assert parent.is_dir() and not parent.is_symlink()
assert end-time.time()>180
ctrl.mkdir(mode=0o700);os.chown(ctrl,501,20)
def put_control(name,data):
 row=spec["files"][name]
 assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
 q=ctrl/name;assert not os.path.lexists(q)
 with q.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chmod(q,0o644);os.chown(q,501,20)
 t=q.lstat();assert stat.S_ISREG(t.st_mode) and t.st_nlink==1 and t.st_uid==501 and t.st_gid==20 and sha(q)==row["sha256"]
for name in ("archive_execution.py","archive_launcher.py","finite_observer.py"):put_control(name,(old_ctrl/name).read_bytes())
put_control("PLAN.archive.actual.json",plan_bytes);put_control("UNSIGNED-ARCHIVE.actual.json",recipe_bytes)
assert sorted(q.name for q in ctrl.iterdir())==sorted(spec["files"])
p=ctrl/"PLAN.archive.actual.json"
a=ctrl/"ADMISSION.archive.actual.json";assert not os.path.lexists(a)
assert end-time.time()>180
b=(json.dumps(AD,indent=2,sort_keys=True)+"\n").encode()
with a.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chmod(a,0o644);os.chown(a,501,20)
print(json.dumps({"phase":"ROOT_ARCHIVE_ENTRY","at":now(),"rootPID":os.getpid(),"rootPGID":os.getpgrp(),"planSHA256":sha(p),"admissionSHA256":sha(a)}),file=sys.stderr,flush=True)
assert end-time.time()>180
os.execv("/usr/bin/python3",["/usr/bin/python3",str(ctrl/"archive_launcher.py"),str(p),str(a)])
