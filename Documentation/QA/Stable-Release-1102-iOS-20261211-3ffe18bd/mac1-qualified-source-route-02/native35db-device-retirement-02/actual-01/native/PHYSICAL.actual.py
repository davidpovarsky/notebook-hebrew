"""Original finite two-observation/three-lock closure, with exact completed-device binding.
Durable START records are recovered even without a terminal worker result; unknown remains HANDOFF.
"""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,fcntl,subprocess,importlib.util,stat,socket
sys.dont_write_bytecode=True
ACTUAL=json.loads('{"providerNaturalTerminal": true, "providerFinishedAt": "2026-12-12T08:05:28.412517+00:00", "providerKind": "actual SSH entry transport; outer GCP provider terminal remains separate", "physicalTemplateSHA256": "1d9f2b7f2fd2e5719ee4d7358ab54f3566febe636f0b243ba9a9d49d8dcc5969", "resultSHA256": "eedd4f1475a304de0bd68f32078e0d24b410751d53da5de5dc1dc1c0b2f367f8", "actualWorkerPID": 95304, "actualWorkerPGID": 95303, "launcherChildPID": 95303, "launcherChildPGID": 95303, "workerResultRaw": "{\\n  \\"at\\": \\"2026-12-12T08:05:28.248881+00:00\\",\\n  \\"children\\": [\\n    {\\n      \\"argv\\": [\\n        \\"/bin/launchctl\\",\\n        \\"managername\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.186378+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:25.189256+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"bootstrap\\",\\n      \\"pgid\\": 95305,\\n      \\"pid\\": 95305\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/memory_pressure\\",\\n        \\"-Q\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.192227+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:25.193356+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"entry-memory\\",\\n      \\"pgid\\": 95306,\\n      \\"pid\\": 95306\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/sysctl\\",\\n        \\"-n\\",\\n        \\"hw.memsize\\",\\n        \\"kern.memorystatus_vm_pressure_level\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.195090+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:25.196153+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"entry-sysctl\\",\\n      \\"pgid\\": 95307,\\n      \\"pid\\": 95307\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/xcrun\\",\\n        \\"simctl\\",\\n        \\"list\\",\\n        \\"devices\\",\\n        \\"--json\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.198130+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:25.548969+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"before-devices\\",\\n      \\"pgid\\": 95308,\\n      \\"pid\\": 95308\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/bin/ps\\",\\n        \\"-axo\\",\\n        \\"pid=,ppid=,pgid=,rss=,comm=,args=\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.551310+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:25.664250+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"before-process-census\\",\\n      \\"pgid\\": 95317,\\n      \\"pid\\": 95317\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/sbin/lsof\\",\\n        \\"-n\\",\\n        \\"-P\\",\\n        \\"-F\\",\\n        \\"pn\\",\\n        \\"+D\\",\\n        \\"/Users/m1/Library/Developer/CoreSimulator/Devices/35DB48BE-186C-4889-A87E-44A3B8519E8B\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:25.675600+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:26.439726+00:00\\",\\n      \\"exitCode\\": 1,\\n      \\"label\\": \\"before-device-handles\\",\\n      \\"pgid\\": 95318,\\n      \\"pid\\": 95318\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/source\\",\\n        \\"rev-parse\\",\\n        \\"HEAD\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:26.624527+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:26.635470+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"source-head-6\\",\\n      \\"pgid\\": 95320,\\n      \\"pid\\": 95320\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/source\\",\\n        \\"status\\",\\n        \\"--porcelain\\",\\n        \\"--untracked-files=no\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:26.637387+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:26.657715+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"source-clean-7\\",\\n      \\"pgid\\": 95321,\\n      \\"pid\\": 95321\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/beautiful-mermaid-swift\\",\\n        \\"rev-parse\\",\\n        \\"HEAD\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.638032+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.649487+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-head-8-0\\",\\n      \\"pgid\\": 95324,\\n      \\"pid\\": 95324\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/beautiful-mermaid-swift\\",\\n        \\"status\\",\\n        \\"--porcelain\\",\\n        \\"--untracked-files=all\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.651580+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.666340+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-clean-8-0\\",\\n      \\"pgid\\": 95325,\\n      \\"pid\\": 95325\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/elk-swift\\",\\n        \\"rev-parse\\",\\n        \\"HEAD\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.668798+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.677977+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-head-10-1\\",\\n      \\"pgid\\": 95326,\\n      \\"pid\\": 95326\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/elk-swift\\",\\n        \\"status\\",\\n        \\"--porcelain\\",\\n        \\"--untracked-files=all\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.680057+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.701240+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-clean-10-1\\",\\n      \\"pgid\\": 95327,\\n      \\"pid\\": 95327\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/SwiftMath\\",\\n        \\"rev-parse\\",\\n        \\"HEAD\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.704073+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.713985+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-head-12-2\\",\\n      \\"pgid\\": 95328,\\n      \\"pid\\": 95328\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/SwiftMath\\",\\n        \\"status\\",\\n        \\"--porcelain\\",\\n        \\"--untracked-files=all\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.716162+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.729867+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-clean-12-2\\",\\n      \\"pgid\\": 95331,\\n      \\"pid\\": 95331\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/SwiftSoup\\",\\n        \\"rev-parse\\",\\n        \\"HEAD\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.732837+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.742601+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-head-14-3\\",\\n      \\"pgid\\": 95332,\\n      \\"pid\\": 95332\\n    },\\n    {\\n      \\"argv\\": [\\n        \\"/usr/bin/git\\",\\n        \\"-C\\",\\n        \\"/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750/checkouts/SwiftSoup\\",\\n        \\"status\\",\\n        \\"--porcelain\\",\\n        \\"--untracked-files=all\\"\\n      ],\\n      \\"at\\": \\"2026-12-12T08:05:27.745128+00:00\\",\\n      \\"endedAt\\": \\"2026-12-12T08:05:27.761056+00:00\\",\\n      \\"exitCode\\": 0,\\n      \\"label\\": \\"pin-clean-14-3\\",\\n      \\"pgid\\": 95333,\\n      \\"pid\\": 95333\\n    }\\n  ],\\n  \\"controllerPGID\\": 95303,\\n  \\"controllerPID\\": 95304,\\n  \\"deleteDispatched\\": false,\\n  \\"deletedDeviceCount\\": 0,\\n  \\"elapsedSeconds\\": 3.0645298750000003,\\n  \\"error\\": \\"FileNotFoundError: [Errno 2] No such file or directory: \'DCIM\'\\",\\n  \\"futureOperationFitClaimed\\": false,\\n  \\"nativePhysicalSHA256\\": \\"66cec883b68735e3f8e9ce284ac7497d40556cea69f6c29449eda54d19f8f332\\",\\n  \\"nativeResultSHA256\\": \\"1f9961ad53684231dcac5e7380aa38c9bc3f31afc6adc020b5881361e225fdda\\",\\n  \\"otherDeviceWrites\\": 0,\\n  \\"outcome\\": \\"REFUSED\\",\\n  \\"owner\\": \\"/root/asana_quality_storage\\",\\n  \\"protectedRetentionVerified\\": false,\\n  \\"protectedWrites\\": 0,\\n  \\"requiresExternalPhysicalClosure\\": true,\\n  \\"retirementCompleted\\": false,\\n  \\"schema\\": \\"NotebookCompletedDeviceRetirement.v1\\",\\n  \\"udid\\": \\"35DB48BE-186C-4889-A87E-44A3B8519E8B\\",\\n  \\"wholeDeadlineUTC\\": \\"2026-12-12T08:07:22.718348+00:00\\"\\n}\\n"}')
ROOT=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
C=ROOT/"control-native35db-device-retirement-02";E=ROOT/"evidence/native35db-device-retirement-02"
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
assert sha(pb)==A["planSHA256"] and A["authorizeExactCompletedDevice"] is True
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
 assert R["schema"]=="NotebookCompletedDeviceRetirement.v1" and R["udid"]==P["udid"] and R["owner"]==P["owner"]
 assert R["otherDeviceWrites"]==R["protectedWrites"]==0 and R["futureOperationFitClaimed"] is False
 assert R["outcome"] in ("REFUSED","HANDOFF_REQUIRED","EXACT_COMPLETED_DEVICE_RETIRED")
 assert R["nativeResultSHA256"]==P["passSHA256"] and R["nativePhysicalSHA256"]==P["closureSHA256"]
 known.add(R["controllerPID"]);groups.add(R["controllerPGID"]);records+=R["children"]
 if w is not None:assert (R["controllerPID"],R["controllerPGID"])==(w["controllerPID"],w["controllerPGID"])
 for row in starts:
  j=json.loads(raw_file(row,65536));assert any(x["pid"]==j["pid"] and x["pgid"]==j["pgid"] for x in R["children"]),"Terminal inventory omitted a durable child"
for x in records:
 assert type(x["pid"]) is int and x["pid"]>1 and type(x["pgid"]) is int and x["pgid"]>1
 known.add(x["pid"]);groups.add(x["pgid"])
SUCCESS=R is not None and R["retirementCompleted"] is True
if SUCCESS:
 assert R["outcome"]=="EXACT_COMPLETED_DEVICE_RETIRED" and R["deleteDispatched"] is True and R["deletedDeviceCount"]==1 and R["deleteExitCode"]==0
 assert R["deviceAbsent"] is True and R["deviceDirectoryAbsent"] is True and R["protectedRetentionVerified"] is True
 assert R["sourceFilesExact"]==710 and R["productEntryCounts"]==[260,260] and R["currentPinsExact"]==4
 assert R["preservationBeforeSHA256"]==R["preservationAfterSHA256"]
 assert sha(raw_file(E/"PRESERVATION-BEFORE.json",16*1024**2))==R["preservationBeforeSHA256"]
 assert sha(raw_file(E/"PRESERVATION-AFTER.json",16*1024**2))==R["preservationAfterSHA256"]
 assert R["uniqueDeviceLogsRetained"] is True and R["uniqueDeviceLogCopy"]==str(E/"retained-device-logs")
 assert (E/"retained-device-logs").is_dir() and not (E/"retained-device-logs").is_symlink()
 assert R["finishedLeaseSHA256"]==P["finishedLease"]["sha256"]
elif R is not None:
 assert R["retirementCompleted"] is False
 if R["outcome"]=="REFUSED":assert R["deleteDispatched"] is False and R["deletedDeviceCount"]==0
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
if SUCCESS:assert not observed and not os.path.lexists(P["devicePath"])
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
F={"schema":"NotebookExactCompletedDevicePhysical.v1","at":H.now(),"owner":P["owner"],"udid":P["udid"],"outcome":R["outcome"] if R is not None else "HANDOFF_REQUIRED_MISSING_WORKER_RESULT","physicalClosureConfirmed":complete,"unknownWorkerCommandInventory":unknown,"resultOrigin":result_origin,"resultSHA256":sha(result_raw) if result_raw else None,"retirementCompleted":SUCCESS and complete,"deletedDeviceCountFromWorker":R.get("deletedDeviceCount") if R else None,"protectedRetentionVerifiedFromWorker":R.get("protectedRetentionVerified",False) if R else False,"externalFullProductRehashClaimed":False,"nativeReceiptRetention":receipt_rows,"recordedPIDs":sorted(known),"recordedPGIDs":sorted(groups),"durableStartRecordCount":len(starts),"samples":samples,"finishedLeaseSHA256":P["finishedLease"]["sha256"],"ownedDeviceObserved":observed,"deviceAbsentObserved":not observed,"deviceDirectoryAbsentObserved":not os.path.lexists(P["devicePath"]),"deviceProbe":{"pid":probe.pid,"pgid":probe.pid,"exitCode":0,"stdoutBytes":len(out),"stdoutSHA256":sha(out)},"wholeDeadlineUTC":A["absoluteDeadlineUTC"],"withinOriginalWholeDeadline":time.monotonic()<=original,"elapsedSeconds":time.monotonic()-started,"freeBytes":s.f_bavail*s.f_frsize,"noAutomaticRetry":True,"noAutomaticSuccessor":True,"futureOperationFitClaimed":False,"budgetReturned":{"RAMBytes":P["ownRAMForecastBytes"],"futureNEWBytes":P["newDiskForecastBytes"]} if complete else None,"entryTransportNaturalTerminal":ACTUAL["providerNaturalTerminal"],"entryTransportFinishedAt":ACTUAL.get("providerFinishedAt"),"physicalObserverPID":os.getpid(),"physicalObserverPGID":os.getpgrp(),"physicalObserverProviderTerminalStillRequired":True}
raw=(json.dumps(F,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode();path=C/"PHYSICAL-CLOSURE.json"
with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(path,501,20);os.chmod(path,0o644)
print(json.dumps({"physicalSHA256":sha(raw),"physicalPath":str(path),"physical":F,"workerResultRaw":result_raw.decode() if result_raw is not None else None},ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if complete else 1)
