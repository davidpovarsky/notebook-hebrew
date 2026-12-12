"""Original finite two-observation/three-lock closure, with exact device metadata-only binding.
Durable START records are recovered even without a terminal worker result; unknown remains HANDOFF.
"""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat,socket
sys.dont_write_bytecode=True
ACTUAL=json.loads('{"providerNaturalTerminal": true, "providerFinishedAt": "2026-12-12T07:49:33.255029+00:00", "providerKind": "actual SSH entry transport; outer GCP provider terminal remains separate", "physicalTemplateSHA256": "ee84ed7bee1906f7c9911162cad135111c6624fc886a7505e4eb19a728bf0076", "resultSHA256": "d26567221fb72053dbf2c0c1b058cf594c934065f61e1595a1e6d97fbbae9783", "actualWorkerPID": 91362, "actualWorkerPGID": 91361, "launcherChildPID": 91361, "launcherChildPGID": 91361, "workerResultRaw": "{\\n  \\"after\\": {\\n    \\"RAMPercentageRounded\\": true,\\n    \\"at\\": \\"2026-12-12T07:49:33.120739+00:00\\",\\n    \\"availableDiskBytes\\": 5653069824,\\n    \\"estimatedAvailableRAMBytes\\": 8246337208,\\n    \\"freePercent\\": 48,\\n    \\"memoryTotalBytes\\": 17179869184,\\n    \\"pressure\\": 1\\n  },\\n  \\"at\\": \\"2026-12-12T07:49:33.120761+00:00\\",\\n  \\"before\\": {\\n    \\"RAMPercentageRounded\\": true,\\n    \\"at\\": \\"2026-12-12T07:49:30.495861+00:00\\",\\n    \\"availableDiskBytes\\": 5655072768,\\n    \\"estimatedAvailableRAMBytes\\": 8246337208,\\n    \\"freePercent\\": 48,\\n    \\"memoryTotalBytes\\": 17179869184,\\n    \\"pressure\\": 1\\n  },\\n  \\"children\\": [\\n    {\\n      \\"argv\\": [\\n        \\"/bin/launchctl\\",\\n        \\"managername\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.486302+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:30.489400+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"bootstrap\\",\\n      \\"pgid\\": 91364,\\n      \\"pid\\": 91364\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/memory_pressure\\",\\n        \\"-Q\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.492174+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:30.493243+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"entry-memory\\",\\n      \\"pgid\\": 91365,\\n      \\"pid\\": 91365\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/sysctl\\",\\n        \\"-n\\",\\n        \\"hw.memsize\\",\\n        \\"kern.memorystatus_vm_pressure_level\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.494442+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:30.495471+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"entry-sysctl\\",\\n      \\"pgid\\": 91366,\\n      \\"pid\\": 91366\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/xcrun\\",\\n        \\"simctl\\",\\n        \\"list\\",\\n        \\"devices\\",\\n        \\"--json\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.497376+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:30.847411+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"before-devices\\",\\n      \\"pgid\\": 91367,\\n      \\"pid\\": 91367\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/bin/ps\\",\\n        \\"-axo\\",\\n        \\"pid=,ppid=,pgid=,rss=,comm=,args=\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.849713+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:30.960986+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"before-process-census\\",\\n      \\"pgid\\": 91379,\\n      \\"pid\\": 91379\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/lsof\\",\\n        \\"-n\\",\\n        \\"-P\\",\\n        \\"-F\\",\\n        \\"pn\\",\\n        \\"+D\\",\\n        \\"/Users/m1/Library/Developer/CoreSimulator/Devices/35DB48BE-186C-4889-A87E-44A3B8519E8B\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:30.973009+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:31.766380+00:00\\",\\n      \\"exitCode\\": 1,\\n      \\"label\\": \\"before-device-handles\\",\\n      \\"pgid\\": 91380,\\n      \\"pid\\": 91380\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/xcrun\\",\\n        \\"simctl\\",\\n        \\"list\\",\\n        \\"devices\\",\\n        \\"--json\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:32.301567+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:32.444273+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"after-devices\\",\\n      \\"pgid\\": 91433,\\n      \\"pid\\": 91433\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/bin/ps\\",\\n        \\"-axo\\",\\n        \\"pid=,ppid=,pgid=,rss=,comm=,args=\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:32.446707+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:32.559291+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"after-process-census\\",\\n      \\"pgid\\": 91442,\\n      \\"pid\\": 91442\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/lsof\\",\\n        \\"-n\\",\\n        \\"-P\\",\\n        \\"-F\\",\\n        \\"pn\\",\\n        \\"+D\\",\\n        \\"/Users/m1/Library/Developer/CoreSimulator/Devices/35DB48BE-186C-4889-A87E-44A3B8519E8B\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:32.570138+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:33.110722+00:00\\",\\n      \\"exitCode\\": 1,\\n      \\"label\\": \\"after-device-handles\\",\\n      \\"pgid\\": 91443,\\n      \\"pid\\": 91443\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/memory_pressure\\",\\n        \\"-Q\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:33.115694+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:33.117164+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"after-memory\\",\\n      \\"pgid\\": 91449,\\n      \\"pid\\": 91449\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/sysctl\\",\\n        \\"-n\\",\\n        \\"hw.memsize\\",\\n        \\"kern.memorystatus_vm_pressure_level\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T07:49:33.119176+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T07:49:33.120299+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"after-sysctl\\",\\n      \\"pgid\\": 91450,\\n      \\"pid\\": 91450\\n    }\\n  ],\\n  \\"completeTraversal\\": true,\\n  \\"controllerPGID\\": 91361,\\n  \\"controllerPID\\": 91362,\\n  \\"deleteDispatched\\": false,\\n  \\"deletedDeviceCount\\": 0,\\n  \\"deviceUnchanged\\": true,\\n  \\"diagnosisCompleted\\": true,\\n  \\"elapsedSeconds\\": 2.636899875,\\n  \\"eligibilityClaimed\\": false,\\n  \\"finishedLeaseSHA256\\": \\"f645f32d1639d05c60efa37c17b6d3f0f31074764c7d3c084914a38af5c5daa8\\",\\n  \\"fullSourceProductsRehashClaimed\\": false,\\n  \\"futureOperationFitClaimed\\": false,\\n  \\"hardlinkAmbiguityCount\\": 0,\\n  \\"metadataPath\\": \\"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/native35db-device-link-diagnosis-01/DEVICE-LINK-METADATA.json\\",\\n  \\"metadataRecorded\\": true,\\n  \\"metadataSHA256\\": \\"fe994605e65dd078faac85fdbe5dbc372d7fd04c7f2315a9a78afce14406c006\\",\\n  \\"nativePhysicalSHA256\\": \\"66cec883b68735e3f8e9ce284ac7497d40556cea69f6c29449eda54d19f8f332\\",\\n  \\"nativeResultSHA256\\": \\"1f9961ad53684231dcac5e7380aa38c9bc3f31afc6adc020b5881361e225fdda\\",\\n  \\"originalNativeReceiptHashesPreserved\\": true,\\n  \\"otherDeviceWrites\\": 0,\\n  \\"outcome\\": \\"DIAGNOSED\\",\\n  \\"owner\\": \\"/root/asana_quality_storage\\",\\n  \\"priorRefusalPreserved\\": true,\\n  \\"protectedRetentionVerified\\": false,\\n  \\"protectedWrites\\": 0,\\n  \\"rejectedSymlinkCount\\": 5,\\n  \\"requiresExternalPhysicalClosure\\": true,\\n  \\"retirementCompleted\\": false,\\n  \\"schema\\": \\"NotebookCompletedDeviceLinkDiagnosis.v1\\",\\n  \\"symlinkTargetsFollowed\\": false,\\n  \\"targetContentsRead\\": false,\\n  \\"udid\\": \\"35DB48BE-186C-4889-A87E-44A3B8519E8B\\",\\n  \\"wholeDeadlineUTC\\": \\"2026-12-12T07:51:28.060489+00:00\\"\\n}\\n"}')
ROOT=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
C=ROOT/"control-native35db-device-link-diagnosis-01";E=ROOT/"evidence/native35db-device-link-diagnosis-01"
sha=lambda b:hashlib.sha256(b).hexdigest()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
def raw_file(p,cap=4*1024**2):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_size<=cap and (a.st_uid,a.st_gid)==(501,20)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd);assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)
  chunks=[];n=0
  while True:
   b=os.read(fd,min(65536,cap+1-n))
   if not b:break
   chunks.append(b);n+=len(b);assert n<=cap
  t=os.fstat(fd);assert (t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
 finally:os.close(fd)
 z=p.lstat();assert (z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)
 return b"".join(chunks)
A=json.loads(raw_file(C/"ADMISSION.actual.json"));ENTRY=json.loads(raw_file(C/"ENTRY.json"));pb=raw_file(C/"PLAN.prepared.json");P=json.loads(pb)
assert sha(pb)==A["planSHA256"] and A["authorizeExactCompletedDeviceDiagnosis"] is True and A["authorizeRetirement"] is False
assert P["udid"]=="35DB48BE-186C-4889-A87E-44A3B8519E8B"
assert P["physicalSHA256"]==ACTUAL["physicalTemplateSHA256"]
assert sha(raw_file(C/"finite_observer.py"))=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("original_finite",C/"finite_observer.py");H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
started=time.monotonic();original=started+(dt.datetime.fromisoformat(A["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds();deadline=min(original,started+30)
assert deadline-started>6
R=None;result_raw=None;result_origin="missing"
if (E/"RESULT.json").is_file():
 result_raw=raw_file(E/"RESULT.json");R=json.loads(result_raw);result_origin="worker evidence file"
 if ACTUAL.get("resultSHA256"):assert sha(result_raw)==ACTUAL["resultSHA256"]
elif ACTUAL.get("workerResultRaw"):
 result_raw=ACTUAL["workerResultRaw"].encode();assert len(result_raw)<4*1024**2 and sha(result_raw)==ACTUAL["resultSHA256"]
 R=json.loads(result_raw);result_origin="actual terminal stdout; result file absent"
known={ENTRY["outerPID"]};groups={ENTRY["outerPGID"]};records=list(ENTRY["guardCommands"]);unknown=R is None
if ACTUAL.get("launcherChildPID"):known.add(ACTUAL["launcherChildPID"])
if ACTUAL.get("launcherChildPGID"):groups.add(ACTUAL["launcherChildPGID"])
if (E/"WORKER-ENTRY.json").is_file():
 w=json.loads(raw_file(E/"WORKER-ENTRY.json"));assert w["udid"]==P["udid"];known.add(w["controllerPID"]);groups.add(w["controllerPGID"])
else:w=None
starts=sorted(E.glob("*-START.json")) if E.is_dir() else []
assert len(starts)<=256
for path in starts:
 j=json.loads(raw_file(path,65536));assert isinstance(j["argv"],list) and all(isinstance(x,str) for x in j["argv"])
 records.append(j)
if R is not None:
 assert R["schema"]=="NotebookCompletedDeviceLinkDiagnosis.v1" and R["udid"]==P["udid"] and R["owner"]==P["owner"]
 assert R["otherDeviceWrites"]==R["protectedWrites"]==0 and R["futureOperationFitClaimed"] is False
 assert R["outcome"] in ("REFUSED","DIAGNOSED")
 assert R["retirementCompleted"] is False and R["deleteDispatched"] is False and R["deletedDeviceCount"]==0
 assert R["nativeResultSHA256"]==P["passSHA256"] and R["nativePhysicalSHA256"]==P["closureSHA256"]
 known.add(R["controllerPID"]);groups.add(R["controllerPGID"]);records+=R["children"]
 if w is not None:assert (R["controllerPID"],R["controllerPGID"])==(w["controllerPID"],w["controllerPGID"])
 for row in starts:
  j=json.loads(raw_file(row,65536));assert any(x["pid"]==j["pid"] and x["pgid"]==j["pgid"] for x in R["children"]),"Terminal inventory omitted a durable child"
for x in records:
 assert type(x["pid"]) is int and x["pid"]>1 and type(x["pgid"]) is int and x["pgid"]>1
 known.add(x["pid"]);groups.add(x["pgid"])
metadata=None;metadata_raw=None;metadata_custody=False;metadata_error=None
DIAGNOSED=False
if R is not None and R.get("metadataRecorded"):
 try:
  assert R["metadataPath"]==str(E/"DEVICE-LINK-METADATA.json")
  candidate=raw_file(E/"DEVICE-LINK-METADATA.json",P["diagnosisLimits"]["outputBytes"])
  assert sha(candidate)==R["metadataSHA256"]
  value=json.loads(candidate)
  assert value["udid"]==P["udid"] and value["targetContentsRead"] is False and value["symlinkTargetsFollowed"] is False
  metadata=value;metadata_raw=candidate;metadata_custody=True
 except BaseException as exc:
  metadata_error=type(exc).__name__+": "+str(exc)
if R is not None and R["diagnosisCompleted"] is True:
 assert R["outcome"]=="DIAGNOSED" and R["completeTraversal"] is True
 assert R["deviceUnchanged"] is True and R["eligibilityClaimed"] is False
 assert R["finishedLeaseSHA256"]==P["finishedLease"]["sha256"]
 DIAGNOSED=metadata_custody and metadata["completeTraversal"] is True
 if not DIAGNOSED and metadata_error is None:metadata_error="Worker diagnosis reported complete, but exact complete metadata custody is unavailable"
lease=Path(P["finishedLease"]["path"]);lease_raw=raw_file(lease)
assert sha(lease_raw)==P["finishedLease"]["sha256"]=="f645f32d1639d05c60efa37c17b6d3f0f31074764c7d3c084914a38af5c5daa8"
lj=json.loads(lease_raw);assert lj["state"]=="finished" and lj["exit_code"]==0 and lj["job_key"]=="0721da7b4bbcb2bb428dd750"
receipt_rows=[]
for name,item in P["immutableReceipts"].items():
 b=raw_file(item["path"]);assert sha(b)==item["sha256"],name;receipt_rows.append({"name":name,"path":item["path"],"sha256":sha(b)})
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/xcrun","simctl","list","devices","--json"]
timeout=H.bounded_timeout(deadline,8)
probe=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);known.add(probe.pid);groups.add(probe.pid)
try:out,err=probe.communicate(timeout=timeout)
except BaseException:H.terminate_owned(probe,probe.pid,deadline);raise
assert probe.returncode==0 and not err and len(out)<=4*1024**2
observed=[]
for runtime,devices in json.loads(out)["devices"].items():
 for d in devices:
  if d["udid"]==P["udid"]:observed.append(dict(d,runtime=runtime))
assert len(observed)<=1
if DIAGNOSED:assert len(observed)==1 and observed[0]["state"]=="Shutdown" and os.path.isdir(P["devicePath"])
samples=[]
for i in range(2):
 rows=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],capture_output=True,text=True,timeout=H.bounded_timeout(deadline,3),check=True).stdout.splitlines()
 matches=[]
 for line in rows:
  v=line.strip().split(None,3)
  if len(v)==4 and (int(v[0]) in known or int(v[2]) in groups):matches.append({"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"executable":v[3]})
 locks=[]
 for expected in P["locks"]:
  path=Path(expected["path"]);s=path.lstat()
  assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1
  assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode))==tuple(expected[k] for k in ("device","inode","uid","gid","mode"))
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   q=os.fstat(fd);assert (q.st_dev,q.st_ino)==(s.st_dev,s.st_ino)
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append({"path":str(path),"device":s.st_dev,"inode":s.st_ino,"free":True})
  finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
 samples.append({"at":H.now(),"matches":matches,"locks":locks})
 if i==0:
  assert H.bounded_timeout(deadline,5)>=5;time.sleep(5)
assert sha(raw_file(lease))==P["finishedLease"]["sha256"]
if result_raw is not None and (E/"RESULT.json").is_file():assert raw_file(E/"RESULT.json")==result_raw
complete=not unknown and all(not x["matches"] for x in samples) and ACTUAL["providerNaturalTerminal"] is True and time.monotonic()<=deadline
s=os.statvfs("/System/Volumes/Data")
F={"schema":"NotebookExactDeviceLinkDiagnosisPhysical.v1","at":H.now(),"owner":P["owner"],"udid":P["udid"],"outcome":R["outcome"] if R is not None else "HANDOFF_REQUIRED_MISSING_WORKER_RESULT","physicalClosureConfirmed":complete,"unknownWorkerCommandInventory":unknown,"resultOrigin":result_origin,"resultSHA256":sha(result_raw) if result_raw else None,"retirementCompleted":False,"diagnosisCompleted":DIAGNOSED and complete,"diagnosisMetadataCustodyVerified":metadata_custody,"diagnosisMetadataSHA256":sha(metadata_raw) if metadata_raw is not None else None,"diagnosisMetadataExpectedSHA256":R.get("metadataSHA256") if R else None,"metadataCustodyError":metadata_error,"deletedDeviceCountFromWorker":R.get("deletedDeviceCount") if R else None,"protectedRetentionVerifiedFromWorker":R.get("protectedRetentionVerified",False) if R else False,"externalFullProductRehashClaimed":False,"nativeReceiptRetention":receipt_rows,"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"durableStartRecordCount":len(starts),"samples":samples,"finishedLeaseSHA256":P["finishedLease"]["sha256"],"ownedDeviceObserved":observed,"deviceAbsentObserved":not observed,"deviceDirectoryAbsentObserved":not os.path.lexists(P["devicePath"]),"deviceProbe":{"pid":probe.pid,"pgid":probe.pid,"exitCode":0,"stdoutBytes":len(out),"stdoutSHA256":sha(out)},"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=original,"elapsedSeconds":time.monotonic()-started,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticRetry":True,"noAutomaticSuccessor":True,"futureOperationFitClaimed":False,"budgetReturned":{"RAMBytes":P["ownRAMForecastBytes"],"futureNEWBytes":P["newDiskForecastBytes"]} if complete else None,"entryTransportNaturalTerminal":ACTUAL["providerNaturalTerminal"],"entryTransportFinishedAt":ACTUAL.get("providerFinishedAt"),"physicalObserverPID":os.getpid(),"physicalObserverPGID":os.getpgrp(),"physicalObserverProviderTerminalStillRequired":True}
raw=(json.dumps(F,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode();path=C/"PHYSICAL-CLOSURE.json"
with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(path,501,20);os.chmod(path,0o644)
print(json.dumps({"physicalSHA256":sha(raw),"physicalPath":str(path),"physical":F,"workerResultRaw":result_raw.decode() if result_raw is not None else None,"diagnosticMetadataRaw":metadata_raw.decode() if metadata_raw is not None else None,"diagnosticMetadataSHA256":sha(metadata_raw) if metadata_raw is not None else None},ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if complete else 1)
