from pathlib import Path
import os,stat,socket,json,hashlib,datetime,subprocess
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
raw="{\n  \"absoluteDeadlineUTC\": \"2026-12-12T03:42:28.131148+00:00\",\n  \"at\": \"2026-12-12T03:12:28.131148+00:00\",\n  \"baselineIncludesOSUpliftAndOrdinary\": true,\n  \"baselineIsNotActualAllocation\": true,\n  \"conversation\": \"conv-3ffe18bd91cf4ed6903e9176b701739a\",\n  \"currentActualPeerFutureDiskBytes\": 0,\n  \"currentActualPeerFutureRAMBytes\": 0,\n  \"owner\": \"/root/asana_quality_storage\",\n  \"peerAdditionalBudgetBytes\": 3758096384,\n  \"peerAdditionalRAMBytes\": 2147483648,\n  \"phase\": \"callback-bft\",\n  \"planSHA256\": \"4cc51af077f858b6d0e97929c38ccb983f833f5fbd40d72a59a8df8276262e73\",\n  \"preparedPlanSHA256\": \"aa4bd906750aa456c73fb62d882923acfaa091191888339cf206f9a31c8422b5\",\n  \"rootAdmissionReference\": \"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/root-control-recovery-2312/MAC1-1102-BFT-ADMISSION-20261212T031228Z.json\",\n  \"rootAllocationConfirmed\": true,\n  \"sourceSHA\": \"57f8ff693807700e6dc9f177a845c5f1ebc38a91\",\n  \"templateOnly\": false,\n  \"host\": \"Mac1\",\n  \"controllerSHA256\": \"12c9cea2fa5f318192a934d2df479a7e797c18ee726f300ee4da784a97e07d26\",\n  \"launcherTemplateSHA256\": \"cd519356d34d9dcc779dc9c2641ade4406d70c243f18fb69173f60165d9e2d9a\",\n  \"observerSHA256\": \"e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5\",\n  \"actualControlStageCommit\": \"e380c9e307eba894c1f95886510a3c1321548b20\",\n  \"actualControlStageResultSHA256\": \"82df7b08eb3c7bca8f3b4d1248e8e2cb0323c88626cbfebeb73f4cc0f833c386\",\n  \"actualControlStageFullSHA256\": \"8a5e3fbe2a38cac84aaf9b74855969a74744362f31d9e964f68b49a69ad7f0d3\",\n  \"predecessorPhysicalReturn\": {\n    \"path\": \"/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd/retire-archived-c846-intermediates-01/PHYSICAL-CLOSURE.json\",\n    \"sha256\": \"685664950794cfa28fa85565fcead74867d1781029faaf137e5cb4341e0e9515\",\n    \"at\": \"2026-12-12T03:09:59.065698+00:00\",\n    \"observedFreeBytes\": 8518033408,\n    \"isFreshBuildFit\": false\n  },\n  \"peerScopeEvidence\": [\n    \"C846retirementPASS813d/FULL6856 all.25RAM64MiBreturned; all710source7627Products/4pins/2ZIPs preserved.\",\n    \"Storage43964read03FULL82107603:00:31 returned, simulatorNOT_QUALIFIED anduntouched.\",\n    \"PRO01tinyparsePHYSICAL698935f5 returnedall.25RAM8MiB, actualcompile03:06:55done, no new heavy.\",\n    \"EditorstageFULL47a2 current0, supportedUIKitBFTunentered preservingstable1102priority.\",\n    \"Inspector latestactualFULL6dfc/d01a allreturned, coldBFTproposalunentered; original freshfit/locks required.\",\n    \"ShortcutsHost2aa archive .5RAM200MiB lastreportedunentered, originalordinary.5/.5 remains coveringthatpotentialordinaryoperation; no heavy allocation inferred.\",\n    \"Applechild releasequalification source-onlynotgranted; noP2Mac2scope.\"\n  ],\n  \"scope\": [\n    \"Onlyoriginalfrozen57 iOS callback build-for-testing,1500command1800whole180closure,3GiBNEW3GiBRAM/jobs2\",\n    \"Original e4c qualifiedsharedpackage4repo and8source-tree copies; noresolver/download/Mac2freshvariant\",\n    \"No app Archive/sign/upload/nativeGUI or devicecreation underthisBFT grant\",\n    \"Actual native phase requiresnew BFTPASS+genuineFULL+artifactreceipts andseparategrant\"\n  ],\n  \"automaticSuccessor\": false\n}\n".encode("utf-8")
assert hashlib.sha256(raw).hexdigest()=="c4937ec87af0fde8f616c83e2a286c7ff016b38391bf7c5a0c22e73f036bd4fe"
a=json.loads(raw);now=datetime.datetime.now(datetime.timezone.utc)
assert 0 <= (now-datetime.datetime.fromisoformat(a["at"])).total_seconds() <= 300
assert 180 < (datetime.datetime.fromisoformat(a["absoluteDeadlineUTC"])-now).total_seconds() <= 1800
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
stage=base/"control-callback-mac1-01/callback-build"
ev=base/"evidence/callback-bft-mac1-01"
for p in [base,base/"evidence",base/"control-callback-mac1-01",stage]:
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_uid==501 and s.st_gid==20
assert not os.path.lexists(ev)
bindings={"callback_recovery.py":"12c9cea2fa5f318192a934d2df479a7e797c18ee726f300ee4da784a97e07d26","PLAN.callbacks.prepared.json":"aa4bd906750aa456c73fb62d882923acfaa091191888339cf206f9a31c8422b5","PLAN.callback-bft.execution.json":"4cc51af077f858b6d0e97929c38ccb983f833f5fbd40d72a59a8df8276262e73","finite_observer.py":"e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5","callback_launcher.prepared.py":"cd519356d34d9dcc779dc9c2641ade4406d70c243f18fb69173f60165d9e2d9a"}
for name,digest in bindings.items():
 p=stage/name;s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
pred=a["predecessorPhysicalReturn"];assert hashlib.sha256(Path(pred["path"]).read_bytes()).hexdigest()==pred["sha256"]
census={}
for name in ["xcodebuild","swift-build","swift-frontend","swiftc","clang"]:
 q=subprocess.run(["/usr/bin/pgrep","-x",name],capture_output=True,text=True,timeout=3)
 assert q.returncode in (0,1) and not q.stderr
 census[name]=[int(v) for v in q.stdout.split()]
assert not any(census.values()),"New actual compiler producer; do not dispatch"
template=(stage/"callback_launcher.prepared.py").read_text()
assert template.count('mode="ROOT_FILL_CALLBACK_MODE"')==1 and template.count('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"')==1
filled=template.replace('mode="ROOT_FILL_CALLBACK_MODE"','mode="bft"').replace('admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"','admission_sha="c4937ec87af0fde8f616c83e2a286c7ff016b38391bf7c5a0c22e73f036bd4fe"')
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
