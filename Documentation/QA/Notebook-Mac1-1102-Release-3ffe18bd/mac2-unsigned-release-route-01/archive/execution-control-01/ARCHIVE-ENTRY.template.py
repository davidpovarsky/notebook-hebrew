"""Existing root-to-Aqua Archive route with actual file-stage and predecessor bindings."""
from pathlib import Path
import os,sys,json,hashlib,socket,datetime,time,stat
AD=ROOT_FILL_FRESH_ADMISSION
CFG=ROOT_FILL_EXECUTION_BINDING
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
ctrl=Path(CFG["controlRoot"]);p=ctrl/"PLAN.archive.actual.json"
assert os.getuid()==0 and socket.gethostname()==CFG["hostname"]
assert AD["phase"]=="unsigned-archive" and AD["rootAllocationConfirmed"] is True
assert AD["owner"]==CFG["owner"]=="/root/apple_notes_sync" and AD["rootAdmissionReference"]
assert AD["sourceSHA"]==CFG["sourceSHA"] and AD["executionBindingSHA256"]==CFG["_sha256"]
assert AD["planSHA256"]==CFG["archiveFiles"][p.name]["sha256"]
end=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 180<end-time.time()<=3180 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
assert ctrl.is_dir() and not ctrl.is_symlink() and ctrl.stat().st_uid==501 and ctrl.stat().st_gid==20
assert all(q.is_dir() and not q.is_symlink() for q in [ctrl,*ctrl.parents])
assert sorted(q.name for q in ctrl.iterdir())==sorted(CFG["archiveFiles"])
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
plan=json.loads(p.read_bytes());assert plan==CFG["archivePlan"]
assert not os.path.lexists(plan["evidencePath"]) and not os.path.lexists(plan["archivePath"]) and not os.path.lexists(plan["cachePlan"]["derived"])
for key in ("copyResult","copyPhysical","managedPlan"):
 row=CFG[key];q=Path(row["path"]);assert q.is_file() and not q.is_symlink() and sha(q)==row["sha256"]
a=ctrl/"ADMISSION.archive.actual.json";assert not os.path.lexists(a)
assert end-time.time()>180
b=(json.dumps(AD,indent=2,sort_keys=True)+"\n").encode()
with a.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chmod(a,0o644);os.chown(a,501,20)
print(json.dumps({"phase":"ROOT_ARCHIVE_ENTRY","at":now(),"rootPID":os.getpid(),"rootPGID":os.getpgrp(),"planSHA256":sha(p),"admissionSHA256":sha(a)}),file=sys.stderr,flush=True)
assert end-time.time()>180
os.execv("/usr/bin/python3",["/usr/bin/python3",str(ctrl/"archive_launcher.py"),str(p),str(a)])
