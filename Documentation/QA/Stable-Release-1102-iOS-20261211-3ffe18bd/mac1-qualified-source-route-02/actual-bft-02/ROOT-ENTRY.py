from pathlib import Path
import os,stat,socket,json,hashlib,datetime,subprocess
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
raw="{\n  \"absoluteDeadlineUTC\": \"2026-12-12T04:11:29.121780+00:00\",\n  \"at\": \"2026-12-12T03:41:29.121780+00:00\",\n  \"baselineIncludesOSUpliftAndOrdinary\": true,\n  \"baselineIsNotActualAllocation\": true,\n  \"conversation\": \"conv-3ffe18bd91cf4ed6903e9176b701739a\",\n  \"currentActualPeerFutureDiskBytes\": 0,\n  \"currentActualPeerFutureRAMBytes\": 0,\n  \"owner\": \"/root/asana_quality_storage\",\n  \"peerAdditionalBudgetBytes\": 3758096384,\n  \"peerAdditionalRAMBytes\": 2147483648,\n  \"phase\": \"callback-bft\",\n  \"planSHA256\": \"0faed907434904e9d96d15d71cce33e880b5aced828079f7f71e8262a920cc31\",\n  \"preparedPlanSHA256\": \"a2c9c3b29e9b2177adb55313528ae9481e0a0613b3cacb4c622118f566c65e98\",\n  \"rootAdmissionReference\": \"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/root-control-recovery-2312/MAC1-1102-BFT02-ADMISSION-20261212T034129Z.json; SOURCE_GO e556/6344/a2c9/0fae/ce7a, independent and root review. Actual stage PASSd611/FULLd6e540/GCP715864/provider0aef natural0. Archive READ337d/FULLa1e619 returned. Inbox1797046675:Mac1peers0,UIKit original BFT waiting this actual boundary. One BFT only,1500command1800whole180closure,3GiBNEW3GiBRAM,jobs2. Fresh resourcefit/census/lease/locks mandatory; no native automatic.\",\n  \"rootAllocationConfirmed\": true,\n  \"sourceSHA\": \"57f8ff693807700e6dc9f177a845c5f1ebc38a91\",\n  \"templateOnly\": false,\n  \"controlStageResultSHA256\": \"d611025dadc659e38cbe2a5b9675b79a2c12af31bc8ee7953ed1e5e42c98b770\",\n  \"controlStagePhysicalSHA256\": \"d6e540aef3f688157bed632e01edc09b4b420e930abdff37454735f5d55da37f\",\n  \"controlStageGCPResultSHA256\": \"7158640f65c84f061f71fbe78a0563646d39195fb38afaa749088ff3022b52f9\",\n  \"controlStageProvider\": \"job_0aefbf7418dd natural0 2026-12-12T03:40:15.480477+00:00\",\n  \"currentPeerEvidenceReference\": \"Root actual peer inbox1797046675 and stage03:40:14 census empty; no known current Mac1 heavy peer. Ordinary.5/.5 remains baseline, add any actual changed peers before dispatch; no future holds.\"\n}\n".encode("utf-8")
assert hashlib.sha256(raw).hexdigest()=="a9b31ca7e53bf5cca5f4fe24c2a6b69423cfd142366d4c0f823c6633349065cf"
a=json.loads(raw);now=datetime.datetime.now(datetime.timezone.utc)
assert 0 <= (now-datetime.datetime.fromisoformat(a["at"])).total_seconds() <= 300
assert 180 < (datetime.datetime.fromisoformat(a["absoluteDeadlineUTC"])-now).total_seconds() <= 1800
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
stage=base/"control-callback-mac1-02/callback-build"
ev=base/"evidence/callback-bft-mac1-02"
for p in [base,base/"evidence",base/"control-callback-mac1-02",stage]:
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_uid==501 and s.st_gid==20
assert not os.path.lexists(ev)
bindings={"callback_recovery.py":"6344a00419664fe430142f47f5c7d06cca9529c1b9f143a2e69dc746b7388558","PLAN.callbacks.prepared.json":"a2c9c3b29e9b2177adb55313528ae9481e0a0613b3cacb4c622118f566c65e98","PLAN.callback-bft.execution.json":"0faed907434904e9d96d15d71cce33e880b5aced828079f7f71e8262a920cc31","finite_observer.py":"e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5","callback_launcher.prepared.py":"ce7a5ed3c073a4da62d0ba6e7f0c18a31870eb4ca71bf115930ba95ff0190e40"}
for name,digest in bindings.items():
 p=stage/name;s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
assert hashlib.sha256((stage.parent/"STAGE-RESULT.json").read_bytes()).hexdigest()==a["controlStageResultSHA256"]
assert hashlib.sha256((stage.parent/"STAGE-PHYSICAL-CLOSURE.json").read_bytes()).hexdigest()==a["controlStagePhysicalSHA256"]
census={}
for name in ["xcodebuild","swift-build","swift-frontend","swiftc","clang"]:
 q=subprocess.run(["/usr/bin/pgrep","-x",name],capture_output=True,text=True,timeout=3)
 assert q.returncode in (0,1) and not q.stderr
 census[name]=[int(v) for v in q.stdout.split()]
assert not any(census.values()),"New actual compiler producer; do not dispatch"
template=(stage/"callback_launcher.prepared.py").read_text()
assert template.count('mode="ROOT_FILL_CALLBACK_MODE"')==1 and template.count('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"')==1
filled=template.replace('mode="ROOT_FILL_CALLBACK_MODE"','mode="bft"').replace('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"','admission_sha="a9b31ca7e53bf5cca5f4fe24c2a6b69423cfd142366d4c0f823c6633349065cf"')
ev.mkdir(mode=0o755);os.chown(ev,501,20)
for name,data in [("ADMISSION.json",raw),("callback_launcher.execution.py",filled.encode())]:
 p=ev/name
 with p.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);os.chmod(p,0o644)
entry={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"host":"Mac1","phase":"callback-bft","owner":"/root/asana_quality_storage","entryPID":os.getpid(),"entryPGID":os.getpgrp(),"admissionSHA256":hashlib.sha256(raw).hexdigest(),"launcherTemplateSHA256":bindings["callback_launcher.prepared.py"],"launcherFilledSHA256":hashlib.sha256(filled.encode()).hexdigest(),"producerCensus":census,"absoluteDeadlineUTC":a["absoluteDeadlineUTC"],"budgetsReleased":False,"automaticSuccessor":False}
with (ev/"ADMISSION-STAGE-ENTRY.json").open("x") as f:json.dump(entry,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(ev/"ADMISSION-STAGE-ENTRY.json",501,20)
print(json.dumps({"state":"MAC1_BFT_ENTRY",**entry}),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3","-B",str(ev/"callback_launcher.execution.py")])
