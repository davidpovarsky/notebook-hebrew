"""One newly bounded GCP compile binding of the authenticated original Cherri argv.
This does not sign, contact Notes, import/run Shortcuts, or invoke any Mac.
Five finite persistence/deadline/stop helpers are retained from original40151.
"""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,signal,shutil,stat,base64,plistlib,resource
AD=ROOT_FILL_AD
PLAN=ROOT_FILL_PLAN
SOURCE=ROOT_FILL_SOURCE
CONTRACT=ROOT_FILL_CONTRACT
PHYSICAL=ROOT_FILL_PHYSICAL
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
assert str(ev.parent)==PLAN["bootstrapParent"] and not os.path.lexists(ev) and ev.parent.is_dir() and not ev.parent.is_symlink()
parent=os.lstat(ev.parent)
assert (parent.st_uid,parent.st_gid,stat.S_IMODE(parent.st_mode))==(999,1003,0o2700) and not any(ev.parent.iterdir())
assert hashlib.sha256(SOURCE.encode()).hexdigest()==PLAN["sourceSHA256"] and len(SOURCE.encode())==35865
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
 resource.setrlimit(resource.RLIMIT_FSIZE,(PLAN["unsignedMaximumBytes"],PLAN["unsignedMaximumBytes"]))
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
save(PLAN["sourceFilename"],SOURCE.encode())
persist("COMPILER-BEFORE.json",compiler_before)
source_before=leaf(ev/PLAN["sourceFilename"],PLAN["sourceSHA256"])
assert footprint()<CAP-PLAN["unsignedMaximumBytes"]-64*1024
result={"schema":"NotebookP69CompileResult.v1","outcome":"FAILED","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceSHA256":PLAN["sourceSHA256"],"compilerSourceSHA":PLAN["compilerSourceSHA"],"compilerBinarySHA256":PLAN["compilerBinarySHA256"],"compileDispatched":False,"automaticRetry":False,"automaticSuccessor":False,"signCalls":0,"MacCalls":0,"NotesCalls":0}
p=None;checks=[];physical={};physical_sha=None;output=ev/PLAN["unsignedFilename"];maxrss=0
print(json.dumps({"phase":"P69_COMPILE_PROVIDER_ENTRY","at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"deadlineUTC":ad["absoluteDeadlineUTC"],"evidence":str(ev)}),flush=True)
try:
 argv=[str(compiler),"compile",str(ev/PLAN["sourceFilename"]),"--skip-sign","--output="+str(output),"--no-ansi"]
 assert not os.path.lexists(output) and active-time.time()>32
 persist("COMPILE-INTENT.json",{"at":now(),"argv":argv,"oneInvocation":True,"sourceSHA256":PLAN["sourceSHA256"],"compilerBefore":compiler_before})
 remaining(work=True)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit_child)
 procs.append(p);result["compileDispatched"]=True
 persist("COMPILE-PROCESS.json",{"at":now(),"pid":p.pid,"pgid":p.pid,"identity":census({p.pid},{p.pid})})
 print(json.dumps({"phase":"P69_COMPILE_CHILD_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid}),flush=True)
 for name in ("COMPILE-STDOUT.log","COMPILE-STDERR.log"):handles.append((ev/name).open("xb",buffering=0))
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():handles[0],p.stderr.fileno():handles[1]};logged=0;command_end=min(active-2,time.time()+PLAN["commandMaximumSeconds"])
 while streams or p.poll() is None:
  allowance=min(remaining(.1,work=True),command_end-time.time());assert allowance>0,"Compile deadline exhausted"
  assert shutil.disk_usage(ev.parent).free>=PLAN["operatingDiskReserveBytes"]+ad["peerAdditionalBudgetBytes"]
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
 assert p.returncode==0,"Compiler did not return natural zero"
 for h in handles:h.close()
 handles=[]
 unsigned=leaf(output,maximum=PLAN["unsignedMaximumBytes"]);raw=output.read_bytes()
 assert len(raw)==unsigned["bytes"] and hashlib.sha256(raw).hexdigest()==unsigned["sha256"]
 actual=plistlib.loads(raw);expected=graph_from_source(SOURCE);assert actual==expected,"Compiled whole graph differs from authored graph"
 contract=json.loads(CONTRACT);actions=actual["WFWorkflowActions"]
 converter=[a for a in actions if a["WFWorkflowActionIdentifier"]=="is.workflow.actions.gettypeaction"]
 encoder=[a for a in actions if a["WFWorkflowActionIdentifier"]=="is.workflow.actions.base64encode"]
 assert len(converter)==len(encoder)==1
 assert hashlib.sha256(canonical(converter[0])).hexdigest()==contract["converterSHA256"]
 assert hashlib.sha256(canonical(encoder[0])).hexdigest()==contract["encoderSHA256"]
 source_after=leaf(ev/PLAN["sourceFilename"],PLAN["sourceSHA256"]);compiler_after=leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"])
 assert source_after==source_before and compiler_after==compiler_before
 proof={"wholeGraphEqual":True,"actionCount":len(actions),"compiledGraphSHA256":hashlib.sha256(canonical(actual)).hexdigest(),"unsigned":unsigned,"sourceUnchanged":True,"compilerUnchanged":True,"currentCompilerOwnerAcceptanceReference":ad["compilerOwnerAcceptanceReference"],"nativeRun":False}
 persist("COMPILED-GRAPH-VALIDATION.json",proof)
 save("UNSIGNED.base64.json",(json.dumps({"bytes":len(raw),"sha256":unsigned["sha256"],"base64":base64.b64encode(raw).decode()},sort_keys=True)+"\n").encode())
 persist("COMPILER-AFTER.json",compiler_after)
 remaining(work=True)
 assert leaf(output,unsigned["sha256"],PLAN["unsignedMaximumBytes"])==unsigned
 result.update(outcome="COMPILE_GRAPH_VALIDATED",unsigned=unsigned,graph=proof)
except BaseException as exc:
 result["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for h in handles:h.close()
 result.update(at=now(),compilerExitCode=p.poll() if p is not None else None,maximumObservedOwnRSSBytes=maxrss)
 try:persist("RESULT.json",result,terminal=True)
 except BaseException as exc:result["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
# Actual failed compilation still reaches an independent physical check.
cp=None
try:
 assert p is None or p.poll() is not None
 req={"knownPIDs":[p.pid] if p else [],"knownPGIDs":[p.pid] if p else [],"deadlineEpoch":end-2}
 allowance=end-time.time()-3;assert allowance>2
 cp=subprocess.Popen(["/usr/bin/python3",str(ev/"PHYSICAL.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=16384 and len(b)<=4096 and cp.returncode==0
 physical=json.loads(a);assert physical["outcome"]=="FULL_COMPILER_GROUP_RETURN"
 physical["observerPID"]=cp.pid;physical["observerPGID"]=cp.pid;physical["observerExitCode"]=cp.returncode
except BaseException as exc:physical.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
 for i in range(2):
  assert remaining(1)>.6
  checks.append({"at":now(),"remaining":census(known,known)})
  if i==0:time.sleep(.5)
except BaseException as exc:checks.append({"error":type(exc).__name__+": "+str(exc)[:1000]})
full=physical.get("outcome")=="FULL_COMPILER_GROUP_RETURN" and cp is not None and cp.returncode==0 and len(checks)==2 and all("error" not in x and not x["remaining"] for x in checks) and time.time()<=end
aggregate={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","independent":physical,"outerChecks":checks,"providerNaturalTerminalRequired":True,"futureAllocationReturnedOnlyAfterProvider":True,"retainedBytesNotFreed":True,"withinWholeDeadline":time.time()<=end}
try:
 aggregate["allocatedBytes"]=footprint();assert aggregate["allocatedBytes"]+32768<=CAP
 physical_sha=persist("PHYSICAL-CLOSURE.json",aggregate,physical=True)
 assert footprint()<=CAP
except BaseException as exc:full=False;physical_sha=None;aggregate.update(outcome="HANDOFF_REQUIRED",persistenceError=type(exc).__name__+": "+str(exc)[:1000])
success=full and result["outcome"]=="COMPILE_GRAPH_VALIDATED" and "persistenceError" not in result and p is not None and p.returncode==0
print(json.dumps({"phase":"P69_COMPILE_TERMINAL","outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","evidence":str(ev),"result":result,"physical":aggregate,"physicalSHA256":physical_sha,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
