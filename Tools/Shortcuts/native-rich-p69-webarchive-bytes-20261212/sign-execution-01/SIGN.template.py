"""NEW bounded GCP exact-file HUBSIGN binding; one sign command, no compile.
The authenticated original sign CLI and manifest are reused with new declared bounds.
Five finite persistence/deadline/stop helpers remain exact from original40151.
No Notes, Mac, native import/run, automatic retry, or successor is invoked.
"""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,signal,shutil,stat,base64,plistlib,resource
AD=ROOT_FILL_AD
PLAN=ROOT_FILL_PLAN
CONTRACT=ROOT_FILL_CONTRACT
PHYSICAL=ROOT_FILL_PHYSICAL
COMPILE=ROOT_FILL_COMPILE
ACTUAL_SOURCE=globals().get("ACTUAL_SOURCE")
assert isinstance(ACTUAL_SOURCE,bytes)
ad=AD;ev=Path(PLAN["evidenceRoot"]);CAP=PLAN["aggregateNewBytes"];RESERVE=64*1024
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
created=datetime.datetime.fromisoformat(ad["createdAtUTC"]).timestamp()
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]==PLAN["phase"] and ad["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
assert ad["rootAdmissionReference"] and ad["peerJoinReference"] and ad["compilerOwnerAcceptanceReference"]
assert ad["compilerSourceSHA"]==PLAN["compilerSourceSHA"] and ad["compilerBinarySHA256"]==PLAN["compilerBinarySHA256"]
assert end-created==60 and datetime.datetime.fromisoformat(ad["startByUTC"]).timestamp()-created==30
assert created<=time.time()<=datetime.datetime.fromisoformat(ad["startByUTC"]).timestamp() and active-time.time()>32
assert type(ad["peerAdditionalBudgetBytes"]) is int and ad["peerAdditionalBudgetBytes"]>=0
assert type(ad["peerAdditionalRAMBytes"]) is int and ad["peerAdditionalRAMBytes"]>=536870912
assert isinstance(ad["peerScopes"],list) and os.geteuid()==999 and os.getegid()==991 and 1003 in os.getgroups()
assert isinstance(COMPILE,dict) and set(COMPILE)=={"resultRaw","physicalRaw","providerRaw","resultSHA256","physicalSHA256","providerSHA256","sourcePath","unsignedPath"}
assert ad["compileResultSHA256"]==COMPILE["resultSHA256"] and ad["compilePhysicalSHA256"]==COMPILE["physicalSHA256"] and ad["compileProviderSHA256"]==COMPILE["providerSHA256"]
assert str(ev.parent)==PLAN["bootstrapParent"] and not os.path.lexists(ev) and ev.parent.is_dir() and not ev.parent.is_symlink()
parent=os.lstat(ev.parent)
assert (parent.st_uid,parent.st_gid,stat.S_IMODE(parent.st_mode))==(999,1003,0o2700) and not any(ev.parent.iterdir())
assert hashlib.sha256(CONTRACT.encode()).hexdigest()==PLAN["contractSHA256"]
assert hashlib.sha256(PHYSICAL.encode()).hexdigest()==PLAN["physicalSHA256"]
assert shutil.disk_usage(ev.parent).free>=PLAN["operatingDiskReserveBytes"]+CAP+ad["peerAdditionalBudgetBytes"]
def memavailable():
 rows=dict(line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())
 return int(rows["MemAvailable"].split()[0])*1024
assert memavailable()>=PLAN["operatingRAMReserveBytes"]+PLAN["ownRAMBytes"]+ad["peerAdditionalRAMBytes"]
def leaf(path,expected=None,maximum=None):
 p=Path(path);s=os.lstat(p)
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 if maximum is not None:assert s.st_size<=maximum
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  first=os.fstat(fd);assert (first.st_dev,first.st_ino,first.st_size,first.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
  h=hashlib.sha256()
  while True:
   b=os.read(fd,65536)
   if not b:break
   h.update(b)
  last=os.fstat(fd);cur=os.lstat(p)
  assert (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(cur.st_dev,cur.st_ino,cur.st_size,cur.st_mtime_ns)
 finally:os.close(fd)
 row={"path":str(p),"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns,"sha256":h.hexdigest()}
 if expected is not None:assert row["sha256"]==expected
 return row
compiler=Path(PLAN["compilerPath"]);compiler_before=leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"])
assert compiler_before["bytes"]==PLAN["compilerBytes"] and os.access(compiler,os.X_OK)
# Validate completed compile custody before creating any sign output or dispatching.
def compile_custody():
 assert all(COMPILE[k+"SHA256"]==PLAN["actualCompileCustody"][k+"SHA256"] for k in ("result","physical","provider"))
 assert COMPILE["sourcePath"]==PLAN["actualSourcePath"] and COMPILE["unsignedPath"]==PLAN["actualUnsigned"]["path"]
 raw={}
 for kind,limit in (("result",16384),("physical",32768),("provider",65536)):
  s=COMPILE[kind+"Raw"];assert isinstance(s,str) and 0<len(s.encode())<=limit
  assert hashlib.sha256(s.encode()).hexdigest()==COMPILE[kind+"SHA256"]
  raw[kind]=json.loads(s)
 r=raw["result"];ph=raw["physical"];outer=raw["provider"]
 assert r["schema"]=="NotebookP69CompileResult.v1" and r["outcome"]=="COMPILE_GRAPH_VALIDATED"
 assert r["compileDispatched"] is True and r["compilerExitCode"]==0 and "error" not in r and "persistenceError" not in r
 assert r["sourceSHA256"]==PLAN["sourceSHA256"] and r["compilerSourceSHA"]==PLAN["compilerSourceSHA"] and r["compilerBinarySHA256"]==PLAN["compilerBinarySHA256"]
 assert r["signCalls"]==r["MacCalls"]==r["NotesCalls"]==0 and r["automaticRetry"] is False and r["automaticSuccessor"] is False
 assert ph["outcome"]=="FULL_RECORDED_CHILD_RETURN" and ph["withinWholeDeadline"] is True and "persistenceError" not in ph
 independent=ph["independent"];checks=ph["outerChecks"]
 assert independent["outcome"]=="FULL_COMPILER_GROUP_RETURN" and independent["observerExitCode"]==0
 assert len(independent["checks"])==2 and all(x["remaining"]==[] for x in independent["checks"])
 assert len(checks)==2 and all("error" not in x and x["remaining"]==[] for x in checks)
 assert outer["ok"] is True
 job=outer["job"]
 assert job["host"]==PLAN["hostID"] and job["source"]=="exec@"+PLAN["hostID"] and job["id"].startswith("job_")
 assert job["status"]=="succeeded" and job["exit_code"]==0 and job["error"] is None and job["output_truncated"] is False and job["timeout_s"]==60
 terminal=[]
 for line in job["output"].splitlines():
  if line.startswith("{"):
   item=json.loads(line)
   if item.get("phase")=="P69_COMPILE_TERMINAL":terminal.append(item)
 assert len(terminal)==1
 term=terminal[0]
 assert term["outcome"]=="PASS" and term["result"]==r and term["physical"]==ph and term["physicalSHA256"]==COMPILE["physicalSHA256"] and term["noAutomaticSuccessor"] is True
 finished=datetime.datetime.fromisoformat(job["finished_at"]).timestamp()
 assert datetime.datetime.fromisoformat(job["started_at"]).timestamp()<=finished<=independent["deadlineEpoch"]+2
 root=Path(PLAN["expectedCompileEvidenceRoot"])
 assert term["evidence"]==str(root) and Path(COMPILE["sourcePath"])==root/PLAN["sourceFilename"] and Path(COMPILE["unsignedPath"])==root/PLAN["unsignedFilename"]
 for directory in (root,*root.parents):assert directory.is_dir() and not directory.is_symlink()
 for filename,kind,limit in (("RESULT.json","result",16384),("PHYSICAL-CLOSURE.json","physical",32768)):
  row=leaf(root/filename,COMPILE[kind+"SHA256"],limit)
  assert row["uid"]==999 and row["gid"]==1003 and row["bytes"]==len(COMPILE[kind+"Raw"].encode())
 source=leaf(COMPILE["sourcePath"],PLAN["sourceSHA256"],PLAN["sourceBytes"])
 unsigned=leaf(COMPILE["unsignedPath"],r["unsigned"]["sha256"],PLAN["unsignedMaximumBytes"])
 assert source["uid"]==unsigned["uid"]==999 and source["gid"]==unsigned["gid"]==1003 and source["bytes"]==PLAN["sourceBytes"]
 assert unsigned==r["unsigned"]==r["graph"]["unsigned"] and unsigned["sha256"]==PLAN["actualUnsigned"]["sha256"] and unsigned["bytes"]==PLAN["actualUnsigned"]["bytes"] and r["graph"]["wholeGraphEqual"] is True and r["graph"]["actionCount"]==41
 assert str(unsigned["mtimeNS"])==PLAN["actualUnsigned"]["mtimeNS"]
 assert r["graph"]["sourceUnchanged"] is True and r["graph"]["compilerUnchanged"] is True
 assert r["graph"]["currentCompilerOwnerAcceptanceReference"] and r["graph"]["nativeRun"] is False
 return source,unsigned,r["graph"],job["id"]
source_before,unsigned_before,compile_graph,compile_job=compile_custody()
source_path=Path(COMPILE["sourcePath"]);unsigned_path=Path(COMPILE["unsignedPath"])
# Reuse the exact completed compile source; do not duplicate it in the transport.
source_identity=tuple(source_before[k] for k in ("device","inode","bytes","mode","uid","gid","nlink","mtimeNS"))
source_fd=os.open(source_path,os.O_RDONLY|os.O_NOFOLLOW)
try:
 source_stat=os.fstat(source_fd)
 assert (source_stat.st_dev,source_stat.st_ino,source_stat.st_size,stat.S_IMODE(source_stat.st_mode),source_stat.st_uid,source_stat.st_gid,source_stat.st_nlink,source_stat.st_mtime_ns)==source_identity
 source_raw=b""
 while len(source_raw)<PLAN["sourceBytes"]+1:
  chunk=os.read(source_fd,min(65536,PLAN["sourceBytes"]+1-len(source_raw)))
  if not chunk:break
  source_raw+=chunk
 source_stat=os.fstat(source_fd)
 assert (source_stat.st_dev,source_stat.st_ino,source_stat.st_size,stat.S_IMODE(source_stat.st_mode),source_stat.st_uid,source_stat.st_gid,source_stat.st_nlink,source_stat.st_mtime_ns)==source_identity
finally:os.close(source_fd)
assert len(source_raw)==PLAN["sourceBytes"]==35865 and hashlib.sha256(source_raw).hexdigest()==PLAN["sourceSHA256"]
assert leaf(source_path,PLAN["sourceSHA256"],PLAN["sourceBytes"])==source_before
SOURCE=source_raw.decode("utf-8","strict")
ev.mkdir(mode=0o700);procs=[];handles=[]
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original GCP metadata cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)
def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass

def footprint():
 parent=os.lstat(ev.parent)
 assert stat.S_ISDIR(parent.st_mode) and not ev.parent.is_symlink() and (parent.st_uid,parent.st_gid,stat.S_IMODE(parent.st_mode))==(999,1003,0o2700)
 assert list(ev.parent.iterdir())==[ev]
 total=parent.st_blocks*512+ev.stat().st_blocks*512
 for p in ev.iterdir():
  s=os.lstat(p)
  assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and s.st_uid==999 and s.st_gid==1003
  total+=s.st_blocks*512
 return total
def census(pids,groups):
 rows=[]
 for name in os.listdir("/proc"):
  if not name.isdigit():continue
  try:
   s=Path("/proc",name,"stat").read_text();tail=s.rsplit(")",1)[1].split();pid=int(name);pg=int(tail[2])
   if pid in pids or pg in groups:
    rss=int(Path("/proc",name,"statm").read_text().split()[1])*os.sysconf("SC_PAGE_SIZE")
    rows.append({"pid":pid,"ppid":int(tail[1]),"pgid":pg,"birthTicks":int(tail[19]),"rssBytes":rss})
  except (FileNotFoundError,ProcessLookupError):continue
 return rows
def limit_child():
 resource.setrlimit(resource.RLIMIT_FSIZE,(PLAN["signedMaximumBytes"],PLAN["signedMaximumBytes"]))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def graph_from_source(text):
 lines=text.splitlines();prefix="native.workflow(native.plist(";suffix="), exact: true)"
 assert lines[0].startswith(prefix) and lines[0].endswith(suffix)
 header=plistlib.loads(json.loads(lines[0][len(prefix):-len(suffix)]).encode())
 actions=[];dec=json.JSONDecoder()
 for line in lines[1:]:
  assert line.startswith("native.action(")
  item=line[len("native.action("):];identifier,n=dec.raw_decode(item)
  rest=item[n:];prefix2=", parameters: native.plist(";suffix2="))"
  assert rest.startswith(prefix2) and rest.endswith(suffix2)
  parameters=plistlib.loads(json.loads(rest[len(prefix2):-len(suffix2)]).encode())
  actions.append({"WFWorkflowActionIdentifier":identifier,"WFWorkflowActionParameters":parameters})
 assert len(actions)==41 and "WFWorkflowActions" not in header
 header["WFWorkflowActions"]=actions;return header
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
save("ADMISSION.actual.json",(json.dumps(ad,sort_keys=True,indent=2)+"\n").encode())
save("EXECUTED.py",ACTUAL_SOURCE)
save("SOURCE-CONTRACT.json",CONTRACT.encode())
save("PHYSICAL.py",PHYSICAL.encode())
for kind in ("result","physical","provider"):save("COMPILE-"+kind.upper()+".raw.json",COMPILE[kind+"Raw"].encode())
persist("COMPILER-BEFORE.json",compiler_before)
persist("SOURCE-BEFORE.json",source_before)
persist("UNSIGNED-BEFORE.json",unsigned_before)
# Read the original unsigned bytes without modifying/recompiling them.
unsigned_raw=unsigned_path.read_bytes()
assert len(unsigned_raw)==unsigned_before["bytes"] and hashlib.sha256(unsigned_raw).hexdigest()==unsigned_before["sha256"]
expected_graph=graph_from_source(SOURCE);actual_graph=plistlib.loads(unsigned_raw)
assert actual_graph==expected_graph and hashlib.sha256(canonical(actual_graph)).hexdigest()==compile_graph["compiledGraphSHA256"]
assert len(actual_graph["WFWorkflowActions"])==41 and actual_graph["WFWorkflowName"]==PLAN["shortcutName"]
assert leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])==unsigned_before
assert footprint()<CAP-PLAN["signedMaximumBytes"]-PLAN["manifestMaximumBytes"]-PLAN["logMaximumBytes"]-512*1024
result={"schema":"NotebookP69SignResult.v1","outcome":"FAILED","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceSHA256":PLAN["sourceSHA256"],"compilerSourceSHA":PLAN["compilerSourceSHA"],"compilerBinarySHA256":PLAN["compilerBinarySHA256"],"signDispatched":False,"automaticRetry":False,"automaticSuccessor":False,"signCalls":0,"compileCalls":0,"MacCalls":0,"NotesCalls":0,"compilePredecessor":{"resultSHA256":COMPILE["resultSHA256"],"physicalSHA256":COMPILE["physicalSHA256"],"providerSHA256":COMPILE["providerSHA256"],"providerJobID":compile_job},"inputsPreserved":False,"logCaptureComplete":False}
p=None;checks=[];physical={};physical_sha=None;output=ev/PLAN["signedFilename"];manifest_path=ev/PLAN["manifestFilename"];maxrss=0;logged=0
print(json.dumps({"phase":"P69_SIGN_PROVIDER_ENTRY","at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"deadlineUTC":ad["absoluteDeadlineUTC"],"evidence":str(ev)}),flush=True)
try:
 argv=[str(compiler),"sign",str(unsigned_path),"--output="+str(output),"--source-file="+str(source_path),"--compiler-sha="+PLAN["compilerSourceSHA"],"--manifest-out="+str(manifest_path),"--hubsign","--share=anyone","--no-ansi"]
 assert all(len(a.encode("utf-8"))<131072 for a in argv),"Signer argument exceeds Linux single-argument bound"
 assert not os.path.lexists(output) and not os.path.lexists(manifest_path) and active-time.time()>32
 assert leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])==unsigned_before and leaf(source_path,PLAN["sourceSHA256"])==source_before and leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"])==compiler_before
 persist("SIGN-INTENT.json",{"at":now(),"argv":argv,"oneInvocation":True,"sourceBefore":source_before,"unsignedBefore":unsigned_before,"compilerBefore":compiler_before,"compilePredecessor":result["compilePredecessor"]})
 remaining(work=True)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit_child)
 procs.append(p);result.update(signDispatched=True,signCalls=1)
 persist("SIGN-PROCESS.json",{"at":now(),"pid":p.pid,"pgid":p.pid,"identity":census({p.pid},{p.pid})})
 print(json.dumps({"phase":"P69_SIGN_CHILD_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid}),flush=True)
 for name in ("SIGN-STDOUT.log","SIGN-STDERR.log"):handles.append((ev/name).open("xb",buffering=0))
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():handles[0],p.stderr.fileno():handles[1]};logged=0;command_end=min(active-2,time.time()+PLAN["commandMaximumSeconds"])
 while streams or p.poll() is None:
  allowance=min(remaining(.1,work=True),command_end-time.time());assert allowance>0,"Sign deadline exhausted"
  assert shutil.disk_usage(ev.parent).free>=PLAN["operatingDiskReserveBytes"]+ad["peerAdditionalBudgetBytes"]
  assert memavailable()>=PLAN["operatingRAMReserveBytes"]+ad["peerAdditionalRAMBytes"]
  owned=census({os.getpid(),p.pid},{p.pid});rss=sum(x["rssBytes"] for x in owned);maxrss=max(maxrss,rss)
  assert rss<=PLAN["ownRAMBytes"],"Own RSS cap"
  assert footprint()<=CAP-RESERVE,"Aggregate NEW cap"
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,16384)
   if b:
    logged+=len(b);assert logged<=PLAN["logMaximumBytes"],"Complete log cap"
    streams[fd].write(b)
   else:del streams[fd]
 result["logCaptureComplete"]=True
 assert p.returncode==0,"Signer did not return natural zero"
 for h in handles:h.flush();os.fsync(h.fileno());h.close()
 handles=[]
 signed=leaf(output,maximum=PLAN["signedMaximumBytes"]);manifest_row=leaf(manifest_path,maximum=PLAN["manifestMaximumBytes"])
 assert signed["uid"]==manifest_row["uid"]==999 and signed["gid"]==manifest_row["gid"]==1003 and signed["bytes"]>4
 raw=output.read_bytes();manifest_raw=manifest_path.read_bytes()
 assert len(raw)==signed["bytes"] and hashlib.sha256(raw).hexdigest()==signed["sha256"] and raw[:4]==b"AEA1"
 assert len(manifest_raw)==manifest_row["bytes"] and hashlib.sha256(manifest_raw).hexdigest()==manifest_row["sha256"]
 manifest=json.loads(manifest_raw)
 expected_fields={"schemaVersion":"1.4","compilerCommitSha":PLAN["compilerSourceSHA"],"signingMethod":"HUBSIGN_REMOTE_SERVICE","serviceName":"Shortcuty Sign","shortcutName":PLAN["shortcutName"],"sourceFile":source_path.name,"sourceSha256":PLAN["sourceSHA256"],"unsignedFile":unsigned_path.name,"unsignedPlistSha256":unsigned_before["sha256"],"unsignedByteSize":unsigned_before["bytes"],"nativeActionCount":41,"signedFile":output.name,"signedArtifactSha256":signed["sha256"],"signedByteSize":signed["bytes"],"headerMagic":"AEA1","verificationTier":"AEA1_HEADER_PASS"}
 assert manifest==expected_fields,"Exact signing manifest differs"
 source_after=leaf(source_path,PLAN["sourceSHA256"]);compiler_after=leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"]);unsigned_after=leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])
 assert source_after==source_before and compiler_after==compiler_before and unsigned_after==unsigned_before
 persist("SOURCE-AFTER.json",source_after);persist("COMPILER-AFTER.json",compiler_after);persist("UNSIGNED-AFTER.json",unsigned_after)
 save("SIGNED.base64.json",(json.dumps({"bytes":len(raw),"sha256":signed["sha256"],"base64":base64.b64encode(raw).decode()},sort_keys=True)+"\n").encode())
 logs=[leaf(ev/name,maximum=PLAN["logMaximumBytes"]) for name in ("SIGN-STDOUT.log","SIGN-STDERR.log")]
 assert sum(x["bytes"] for x in logs)==logged<=PLAN["logMaximumBytes"]
 remaining(work=True)
 assert leaf(output,signed["sha256"],PLAN["signedMaximumBytes"])==signed and leaf(manifest_path,manifest_row["sha256"],PLAN["manifestMaximumBytes"])==manifest_row
 result.update(outcome="SIGNED_EXACT_UNSIGNED_AND_MANIFEST_VALIDATED",signed=signed,manifestFile=manifest_row,signingManifest=manifest,sourceBefore=source_before,sourceAfter=source_after,unsignedBefore=unsigned_before,unsignedAfter=unsigned_after,compilerBefore=compiler_before,compilerAfter=compiler_after,inputsPreserved=True,logs=logs,verificationTier="AEA1_HEADER_PASS",nativeImportAccepted=False,nativeRunAccepted=False,notebookAcceptance=False)
except BaseException as exc:
 result["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for h in handles:
  try:h.flush();os.fsync(h.fileno())
  except BaseException as exc:result["logPersistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
  finally:h.close()
 result.update(at=now(),signerExitCode=p.poll() if p is not None else None,maximumObservedOwnRSSBytes=maxrss,observedLogBytes=logged)
 try:persist("RESULT.json",result,terminal=True)
 except BaseException as exc:result["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
# Actual failed signing still reaches the retained independent physical pattern.
cp=None
try:
 assert p is None or p.poll() is not None
 req={"knownPIDs":[p.pid] if p else [],"knownPGIDs":[p.pid] if p else [],"deadlineEpoch":end-2}
 allowance=end-time.time()-3;assert allowance>2
 cp=subprocess.Popen(["/usr/bin/python3",str(ev/"PHYSICAL.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=16384 and len(b)<=4096 and cp.returncode==0
 physical=json.loads(a);assert physical["outcome"]=="FULL_SIGNER_GROUP_RETURN"
 physical["observerPID"]=cp.pid;physical["observerPGID"]=cp.pid;physical["observerExitCode"]=cp.returncode
except BaseException as exc:physical.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
 for i in range(2):
  assert remaining(1)>.6
  checks.append({"at":now(),"remaining":census(known,known)})
  if i==0:time.sleep(.5)
except BaseException as exc:checks.append({"error":type(exc).__name__+": "+str(exc)[:1000]})
full=physical.get("outcome")=="FULL_SIGNER_GROUP_RETURN" and cp is not None and cp.returncode==0 and len(checks)==2 and all("error" not in x and not x["remaining"] for x in checks) and time.time()<=end
aggregate={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","independent":physical,"outerChecks":checks,"providerNaturalTerminalRequired":True,"futureAllocationReturnedOnlyAfterProvider":True,"retainedBytesNotFreed":True,"withinWholeDeadline":time.time()<=end}
try:
 aggregate["allocatedBytes"]=footprint();assert aggregate["allocatedBytes"]+32768<=CAP
 physical_sha=persist("PHYSICAL-CLOSURE.json",aggregate,physical=True)
 assert footprint()<=CAP
except BaseException as exc:full=False;physical_sha=None;aggregate.update(outcome="HANDOFF_REQUIRED",persistenceError=type(exc).__name__+": "+str(exc)[:1000])
success=full and result["outcome"]=="SIGNED_EXACT_UNSIGNED_AND_MANIFEST_VALIDATED" and "persistenceError" not in result and p is not None and p.returncode==0
print(json.dumps({"phase":"P69_SIGN_TERMINAL","outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","evidence":str(ev),"result":result,"physical":aggregate,"physicalSHA256":physical_sha,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
