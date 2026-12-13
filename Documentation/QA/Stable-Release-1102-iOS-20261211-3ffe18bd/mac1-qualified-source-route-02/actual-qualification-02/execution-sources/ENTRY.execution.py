from pathlib import Path
import os,stat,socket,json,hashlib,datetime,subprocess
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
raw='{\n  "absoluteDeadlineUTC": "2026-12-12T04:38:32.596957+00:00",\n  "at": "2026-12-12T04:34:32.596957+00:00",\n  "automaticSuccessor": false,\n  "baselineIncludesOSUpliftAndOrdinary": true,\n  "baselineIsNotActualAllocation": false,\n  "controlStageGCPResultSHA256": "9f1d007126d849426bfa28e56804f290648dba59d544aa7b6d88fcd6e5641e09",\n  "controlStagePhysicalSHA256": "e5500ec82eaa52ce085300c44a8f0aeac4c49c34e6491cd6d18a6c51d1bbc6ca",\n  "controlStageProvider": {\n    "exitCode": 0,\n    "finishedAt": "2026-12-12T04:32:47.774871+00:00",\n    "job": "job_008cb42d330f"\n  },\n  "controlStageResultSHA256": "97a9ee5eca24dd97ab5c960520e181aeef694ecdb5c9a8cdf2e9b5f4d8e14d71",\n  "conversation": "conv-3ffe18bd91cf4ed6903e9176b701739a",\n  "currentActualPeerFutureDiskBytes": 0,\n  "currentActualPeerFutureRAMBytes": 0,\n  "currentPeerEvidenceReference": {\n    "AppleFullAt": "2026-12-12T04:26:10.156380+00:00",\n    "ApplePreflightFULL": "2fabed03411b105feb4cb646d1b91db913a3f1fa331a9920207bae27e8fa46d3",\n    "P1ParseFULL": "7a3dcca",\n    "ef97": "not entered as latest root authority; original fresh producer/locks checks mandatory"\n  },\n  "nativeAuthorized": false,\n  "owner": "/root/asana_quality_storage",\n  "peerAdditionalBudgetBytes": 3758096384,\n  "peerAdditionalRAMBytes": 2147483648,\n  "phase": "callback-bft",\n  "planSHA256": "53e9a5799d49d15936b30cb811243242ba35c25da2f7f205fb1a276026c66a2e",\n  "preparedPlanSHA256": "bf7b9911bd33aae563add6565ccfabb7b1b45d0f039080e7c52868326b5f0360",\n  "rootAdmissionReference": "/root CONTROL CONFIRMATION + ONE EXECUTION AUTHORIZATION, stage by04:38/qualification by04:40UTC; sole owner ACK3a02",\n  "rootAllocationConfirmed": true,\n  "sourceSHA": "57f8ff693807700e6dc9f177a845c5f1ebc38a91",\n  "templateOnly": false\n}\n'.encode("utf-8")
admission_sha="16081b34bfcdfc1f36a360df32cfa3d3ba306ce0ac3cf6d77d904abfc66646dc"
assert admission_sha!="ROOT_FILL_FRESH_ADMISSION_SHA256"
assert hashlib.sha256(raw).hexdigest()==admission_sha
a=json.loads(raw);now=datetime.datetime.now(datetime.timezone.utc)
assert 0 <= (now-datetime.datetime.fromisoformat(a["at"])).total_seconds() <= 300
assert 45 < (datetime.datetime.fromisoformat(a["absoluteDeadlineUTC"])-now).total_seconds() <= 240
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
stage=base/"control-callback-qualification-mac1-02/callback-qualification"
ev=base/"evidence/callback-qualification-mac1-02"
for p in [base,base/"evidence",base/"control-callback-qualification-mac1-02",stage]:
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_uid==501 and s.st_gid==20
assert not os.path.lexists(ev)
bindings={"callback_recovery.py":"9952534c942ad4466e23d81d87d8e2d089300b10a9cb06c9519ccddd68d93f39","PLAN.callbacks.prepared.json":"bf7b9911bd33aae563add6565ccfabb7b1b45d0f039080e7c52868326b5f0360","PLAN.callback-bft.execution.json":"53e9a5799d49d15936b30cb811243242ba35c25da2f7f205fb1a276026c66a2e","finite_observer.py":"e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5","callback_launcher.prepared.py":"84531682c904575979e88be54735735487c676e1476915f56b6354a85585edd2"}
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
filled=template.replace('mode="ROOT_FILL_CALLBACK_MODE"','mode="bft"').replace('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"','admission_sha="'+admission_sha+'"')
ev.mkdir(mode=0o755);os.chown(ev,501,20)
for name,data in [("ADMISSION.json",raw),("callback_launcher.execution.py",filled.encode())]:
 p=ev/name
 with p.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);os.chmod(p,0o644)
entry={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"host":"Mac1","phase":"callback-bft","owner":"/root/asana_quality_storage","entryPID":os.getpid(),"entryPGID":os.getpgrp(),"admissionSHA256":hashlib.sha256(raw).hexdigest(),"launcherTemplateSHA256":bindings["callback_launcher.prepared.py"],"launcherFilledSHA256":hashlib.sha256(filled.encode()).hexdigest(),"producerCensus":census,"absoluteDeadlineUTC":a["absoluteDeadlineUTC"],"budgetsReleased":False,"automaticSuccessor":False}
with (ev/"ADMISSION-STAGE-ENTRY.json").open("x") as f:json.dump(entry,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(ev/"ADMISSION-STAGE-ENTRY.json",501,20)
print(json.dumps({"state":"MAC1_QUALIFICATION_ENTRY",**entry}),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3","-B",str(ev/"callback_launcher.execution.py")])
