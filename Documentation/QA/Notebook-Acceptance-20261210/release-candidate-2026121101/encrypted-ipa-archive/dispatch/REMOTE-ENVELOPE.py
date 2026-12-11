from pathlib import Path
import datetime as dt,hashlib,importlib.util,json,os,resource,shutil,socket,stat,subprocess,time
start=time.monotonic();end=start+540
base=Path("/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd")
ev=base/"ipa-encrypted-archive-01";source=Path("/Users/m1/builds/notebook-hebrew-release-20261127/export/6f7646b1b3cd/Notebook.ipa")
helper=Path.home()/".local/bin/archive-object.py";observer=base/"archive-source-01/finite_observer.py"
target="dev_archive_crypt:IPA/Notebook/6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9/Notebook.ipa"
assert os.getuid()==501 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert hashlib.sha256(helper.read_bytes()).hexdigest()=="349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe"
assert hashlib.sha256(observer.read_bytes()).hexdigest()=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("archive_owned_observer",observer);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def digest(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def identity(p):
 s=Path(p).lstat();assert stat.S_ISREG(s.st_mode)
 return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
assert not source.is_symlink() and identity(source)[2]==38558004
before=identity(source);expected="e5bbf058427080f2a2d3dc261e082b36f22ebf879ca79169381c779c96a3d616"
assert digest(source)==expected
assert not os.path.lexists(ev)
fresh=m.memory_observation(time.monotonic()+6);free=shutil.disk_usage(base).free
required_disk=int(4.25*1024**3);required_ram=int(3.5*1024**3)
assert fresh["available"] and fresh["pressure"]!=4 and free>required_disk and fresh["freePercent"]/100*16*1024**3>=required_ram,"Fresh archive phase does not fit"
ev.mkdir(mode=0o700)
def write(name,value):
 data=(json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
 with (ev/name).open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 (ev/name).chmod(0o600);return hashlib.sha256(data).hexdigest()
r={"schema":"NotebookEncryptedIPAArchive.v1","startedAt":m.now(),"sourceSHA":"6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"source":str(source),"sourceIdentityBefore":before,"sourceSHA256":expected,"bytes":38558004,"target":target,"putInvocations":0,"getInvocations":0,"originalRetained":True,"publicationInvoked":False,"outcome":"RUNNING","budgetsReleased":False}
write("FRESH-ADMISSION.json",{"at":m.now(),"authority":"Root delegated one existing encrypted IPA archival/restore verification; max128MiB NEW/.5GiB RSS; no GUI or publication","memory":fresh,"freeBytes":free,"requiredDiskBytes":required_disk,"requiredRAMBytes":required_ram,"ownDiskBytes":134217728,"ownRAMBytes":536870912,"peerDiskBytes":134217728,"peerRAMBytes":1073741824,"peerScope":"Conservative future Apple128MiB/1GiB; BFT07 returned physical819e4a8b; no other native allocation","rootDispatcher":"agent-e6f2288e8ca740e481a2369c4de28709","archiveObjectOwner":"/root/native_quality","previousTargetStat":"Read-only lsjson20s timeout; target absence is NOT claimed; original put uses --immutable and remote hash readback"})
write("ONE-RUN-INTENT.json",r)
groups=set();pids={os.getpid()};samples=[];proc=None
def run(label,args,cap):
 global proc
 log=ev/(label+".log")
 with log.open("xb") as f:
  proc=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  groups.add(proc.pid);pids.add(proc.pid);limit=min(end-30,time.monotonic()+cap)
  write(label+"-RUN.json",{"at":m.now(),"argv":args,"pid":proc.pid,"pgid":proc.pid})
  while proc.poll() is None:
   obs=m.observe_groups([proc.pid],deadline=min(limit,time.monotonic()+6));assert obs["available"],"Own group unobservable"
   for row in obs["rows"]:pids.add(row["pid"])
   mem=m.memory_observation(deadline=min(limit,time.monotonic()+6));assert mem["available"]
   rss=obs["rssBytes"]+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
   q=subprocess.run(["/usr/bin/du","-sk",str(ev)],capture_output=True,text=True,timeout=m.bounded_timeout(limit,3));assert q.returncode==0
   disk=int(q.stdout.split()[0])*1024;free=shutil.disk_usage(base).free
   samples.append({"at":m.now(),"step":label,"process":obs,"memory":mem,"ownedRSSBytesIncludingControllerPeak":rss,"ownedDiskBytes":disk,"freeBytes":free})
   assert rss<=536870912 and disk<=134217728,"Archive metadata allocation exceeded"
   assert mem["pressure"]!=4 and mem["freePercent"]/100*16*1024**3>=2*1024**3 and free>int(4.125*1024**3)
   if proc.poll() is None:time.sleep(m.bounded_timeout(limit,2))
  proc.wait(timeout=m.bounded_timeout(end,3))
 record={"at":m.now(),"exitCode":proc.returncode,"logSHA256":digest(log)}
 write(label+"-RESULT.json",record);assert proc.returncode==0,label+" failed; original retained and remote state must be reconciled"
 closed=m.observe_groups([proc.pid],deadline=min(end,time.monotonic()+6));assert closed["available"] and not closed["rows"]
 data=[json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
 assert data,label+" produced no receipt"
 return data[-1]
print(json.dumps({"enteredAt":m.now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"target":target,"evidence":str(ev)}),flush=True)
try:
 status=run("01-status",["/usr/bin/python3",str(helper),"status"],45);assert status["status"]=="READY"
 write("ARCHIVE-STATUS.json",status)
 r["putInvocations"]=1
 put=run("02-put",["/usr/bin/python3",str(helper),"put","--category","IPA","--subpath","Notebook/6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9","--source",str(source)],300)
 assert put["status"]=="VERIFIED_OFFLOAD_OK" and put["remote"]==target and put["sha256"]==expected and put["bytes"]==38558004 and put["local_deleted"] is False
 write("VERIFIED-OFFLOAD.json",put);r["remoteVerified"]=True
 restore=ev/"restore/Notebook.ipa";assert not os.path.lexists(restore)
 r["getInvocations"]=1
 get=run("03-get",["/usr/bin/python3",str(helper),"get","--remote",target,"--sha256",expected,"--dest",str(restore)],120)
 assert get["status"]=="VERIFIED_RESTORE_OK" and get["sha256"]==expected and get["bytes"]==38558004
 assert digest(restore)==expected and identity(source)==before and digest(source)==expected
 assert source.stat().st_ino!=restore.stat().st_ino
 write("VERIFIED-RESTORE.json",get)
 r.update(outcome="PASS_ENCRYPTED_OFFLOAD_AND_RESTORE",restorePath=str(restore),sourceIdentityAfter=identity(source),sourceAndRestoreSHA256=expected,remoteVerified=True,restoredVerified=True,old0702Untouched=True)
except BaseException as exc:
 r.update(outcome="FAILED_PRESERVED",error=type(exc).__name__+": "+str(exc),remoteStateRequiresReconciliation=bool(r["putInvocations"]))
 if proc is not None and proc.poll() is None:r["termination"]=m.terminate_owned(proc,proc.pid,min(end,time.monotonic()+25))
finally:
 closures=[]
 try:
  for i in range(2):
   closures.append(m.observe_groups(groups,deadline=min(end,time.monotonic()+6)))
   if i==0:time.sleep(m.bounded_timeout(end,5))
  if not all(x["available"] and not x["rows"] for x in closures):r["outcome"]="HANDOFF_OPEN_GROUP"
 except BaseException as exc:r["outcome"]="HANDOFF_CLOSURE_UNAVAILABLE";r["closureError"]=str(exc)
 r.update(endedAt=m.now(),observedPIDs=sorted(pids),commandGroups=sorted(groups),childClosure=closures,externalControllerClosureRequired=True,resourceSamplesSHA256=write("RESOURCE-SAMPLES.json",samples),peakOwnedRSSBytes=max([x["ownedRSSBytesIncludingControllerPeak"] for x in samples]or[0]),maxOwnedDiskBytes=max([x["ownedDiskBytes"] for x in samples]or[0]),sourceStillExists=source.exists(),helperSHA256=hashlib.sha256(helper.read_bytes()).hexdigest())
 result_sha=write("RESULT.json",r)
 print(json.dumps({"outcome":r["outcome"],"error":r.get("error"),"resultSHA256":result_sha,"resultPath":str(ev/"RESULT.json"),"putInvocations":r["putInvocations"],"getInvocations":r["getInvocations"],"peakOwnedRSSBytes":r["peakOwnedRSSBytes"],"maxOwnedDiskBytes":r["maxOwnedDiskBytes"]}),flush=True)
raise SystemExit(0 if r["outcome"]=="PASS_ENCRYPTED_OFFLOAD_AND_RESTORE" else 1)
