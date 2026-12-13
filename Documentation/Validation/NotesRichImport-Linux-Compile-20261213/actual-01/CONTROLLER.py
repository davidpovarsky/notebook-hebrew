import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,hashlib,time,datetime,subprocess,select,signal,shutil,stat,resource,socket,traceback
AD={"createdAtUTC":"2026-12-13T06:30:48.487Z","deadlineEpoch":1797144048.487,"activeEpoch":1797143988.487,"rootAuthority":"Root actual compile-only authorization after Maya msg4d5fc64c92864cdc8476062f3b737d94","peerNotice":"msg-af005f4b0bb94a63810f432ac07e8e0d","ownRAMBytes":2147483648,"newBytesCap":1073741824,"OSRAMBytes":1073741824,"OSDiskBytes":100663296,"ordinaryRAMBytes":536870912,"peerAdditionalRAMBytes":1342177280,"peerAdditionalDiskBytes":285212672,"peerScopes":[{"scope":"ordinary","ram":536870912,"newBytes":0},{"scope":"old902 unknown","ram":268435456,"newBytes":16777216},{"scope":"Shortcuts e57b","ram":536870912,"newBytes":268435456}]}
PHYSICAL="\"\"\"New GCP-only independent closure binding; no compiler or Mac action.\"\"\"\nimport os,sys,json,time,datetime\nREQ=json.loads(sys.argv[1])\nend=REQ[\"deadlineEpoch\"]\nknown=set(REQ[\"knownPIDs\"]);groups=set(REQ[\"knownPGIDs\"])\nassert len(known)<=4096 and len(groups)<=32\ndef census():\n rows=[]\n for name in os.listdir(\"/proc\"):\n  if not name.isdigit():continue\n  try:\n   s=open(\"/proc/\"+name+\"/stat\").read()\n   tail=s.rsplit(\")\",1)[1].split()\n   pid=int(name);pg=int(tail[2])\n   if pid in known or pg in groups:rows.append({\"pid\":pid,\"ppid\":int(tail[1]),\"pgid\":pg,\"state\":tail[0]})\n  except FileNotFoundError:continue\n  except ProcessLookupError:continue\n  except BaseException:raise\n return rows\nchecks=[]\nfor i in range(2):\n assert time.time()+.6<end\n checks.append({\"at\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\"remaining\":census()})\n if i==0:time.sleep(.5)\nfull=all(not x[\"remaining\"] for x in checks) and time.time()<end\nrecord={\"schema\":\"NotebookRichImportLinuxCompilePhysical.v1\",\"outcome\":\"FULL_COMPILER_GROUP_RETURN\" if full else \"HANDOFF_REQUIRED\",\"checks\":checks,\"knownPIDs\":sorted(known),\"knownPGIDs\":sorted(groups),\"providerNaturalTerminalRequired\":True,\"deadlineEpoch\":end}\nprint(json.dumps(record,sort_keys=True),flush=True)\nsys.exit(0 if full else 1)\n"
ev=Path("/mnt/development/projects/evidence/notebook-rich-import-linux-compile43-3ffe18bd")
work=Path("/mnt/development/projects/notebook-rich-import-layout-fidelity-20261213-3ffe18bd")
runtime=Path("/mnt/development/projects/otz-maya-v2-6302672b/swift633-runtime02")
swift=runtime/"expanded/swift-6.3.3-RELEASE-ubuntu24.04/usr/bin/swift"
base="43d15a35ad0ccd773c73b8f75cd3dba18da3c852"
pin="8397a860c6955924b584c50c5265c6aac0970015"
CAP=AD["newBytesCap"];RESERVE=128*1024
end=AD["deadlineEpoch"];active=AD["activeEpoch"]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
procs=[];known=set();groups=set();inventory={};maxrss=0;maxbytes=0;records=[]
result={"schema":"NotebookRichImportCompileOnly.v1","outcome":"FAILED","sourceCommit":base,"tests":"NOT_RUN","testAssertionsExecuted":False,"target":"NotesRichImportTests","jobs":2,"buildDispatched":False,"MacCalls":0,"runtimeInstalled":False,"sourceEdited":False,"owner":"/root/asana_quality_storage","startedAt":now()}
print(json.dumps({"event":"ENTRY","pid":os.getpid(),"pgid":os.getpgrp(),"uid":os.getuid(),"at":now(),"deadline":end,"evidence":str(ev)}),flush=True)
assert socket.gethostname()=="development-server" and os.getuid()==999
assert time.time()<active and not os.path.lexists(ev)
def memavailable():
 rows=dict(line.split(":",1)for line in Path("/proc/meminfo").read_text().splitlines())
 return int(rows["MemAvailable"].split()[0])*1024
assert memavailable()>=AD["OSRAMBytes"]+AD["ownRAMBytes"]+AD["peerAdditionalRAMBytes"]
assert shutil.disk_usage(ev.parent).free>=AD["OSDiskBytes"]+CAP+AD["peerAdditionalDiskBytes"]
# Same exclusive root-bootstrap pattern as the accepted GCP compile route.
bootstrap="import os; p="+repr(str(ev))+"; os.mkdir(p,0o2700); os.chown(p,999,1003); os.chmod(p,0o2700)"
bp=subprocess.Popen(["sudo","-n","/usr/bin/python3","-c",bootstrap],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
procs.append(bp);known.add(bp.pid);groups.add(bp.pid)
print(json.dumps({"event":"CHILD_ENTRY","name":"exclusive-owned-bootstrap","pid":bp.pid,"pgid":bp.pid}),flush=True)
try:bo,be=bp.communicate(timeout=min(5,active-time.time()))
except BaseException:
 try:os.killpg(bp.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 bp.wait(timeout=2);raise
assert bp.returncode==0 and not bo and not be
def leaf(path,expected=None,maximum=None):
 p=Path(path);s=os.lstat(p)
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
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
 row={"path":str(p),"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":str(s.st_mtime_ns),"sha256":h.hexdigest()}
 if expected is not None:assert row["sha256"]==expected
 return row
def footprint():
 total=0
 for root,dirs,files in os.walk(ev,followlinks=False):
  total+=os.lstat(root).st_blocks*512
  for name in files+dirs:
   s=os.lstat(Path(root)/name)
   if not stat.S_ISDIR(s.st_mode):total+=s.st_blocks*512
 return total
def save(name,b):
 assert len(b)<=16*1024*1024 and footprint()+len(b)<CAP-RESERVE
 with (ev/name).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def persist(name,obj):return save(name,(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode())
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Fixed phase deadline exhausted";return min(cap,r)
def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll()is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass
def census(pids,pgs):
 rows=[]
 for name in os.listdir("/proc"):
  if not name.isdigit():continue
  try:
   s=Path("/proc",name,"stat").read_text();tail=s.rsplit(")",1)[1].split();pid=int(name);pg=int(tail[2])
   if pid in pids or pg in pgs:
    rss=int(Path("/proc",name,"statm").read_text().split()[1])*os.sysconf("SC_PAGE_SIZE")
    rows.append({"pid":pid,"ppid":int(tail[1]),"pgid":pg,"birthTicks":int(tail[19]),"rssBytes":rss})
  except(FileNotFoundError,ProcessLookupError):continue
 return rows
persist("ADMISSION.json",AD);save("CONTROLLER.py",Path(__file__).read_bytes());save("PHYSICAL.py",PHYSICAL.encode())
persist("ENTRY.json",{"at":now(),"controller":census({os.getpid()},set()),"bootstrapPID":bp.pid,"bootstrapExit":bp.returncode,"availableRAMBytes":memavailable(),"freeDiskBytes":shutil.disk_usage(ev).free})
for d in ["tmp","module-cache","spm-cache","config","security","source"]: (ev/d).mkdir(mode=0o700)
env=os.environ.copy()
env.update({"TMPDIR":str(ev/"tmp"),"XDG_CACHE_HOME":str(ev/"spm-cache"),"CLANG_MODULE_CACHE_PATH":str(ev/"module-cache"),"SWIFTPM_MODULECACHE_OVERRIDE":str(ev/"module-cache"),"GIT_OPTIONAL_LOCKS":"0","PYTHONDONTWRITEBYTECODE":"1"})
def run(name,argv,seconds=30):
 global maxrss,maxbytes
 remaining(work=True);command_end=min(active,time.time()+seconds)
 rec={"name":name,"argv":argv,"at":now(),"natural":False};records.append(rec)
 persist(name+"-INTENT.json",rec)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=env,cwd=ev)
 procs.append(p);known.add(p.pid);groups.add(p.pid)
 rec.update(pid=p.pid,pgid=p.pid,identity=census({p.pid},{p.pid}))
 print(json.dumps({"event":"CHILD_ENTRY","name":name,"pid":p.pid,"pgid":p.pid,"at":now()}),flush=True)
 logs=[(ev/(name+"-stdout.log")).open("xb",buffering=0),(ev/(name+"-stderr.log")).open("xb",buffering=0)]
 streams={p.stdout.fileno():(logs[0],bytearray()),p.stderr.fileno():(logs[1],bytearray())}
 out=streams[p.stdout.fileno()][1];err=streams[p.stderr.fileno()][1]
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 try:
  nextdisk=0
  while streams or p.poll()is None:
   allowance=min(remaining(.1,work=True),command_end-time.time());assert allowance>0,name+" deadline exhausted"
   owned=census(known|{os.getpid()},groups)
   for row in owned:
    if row["pid"]!=os.getpid():inventory[row["pid"]]=row;known.add(row["pid"])
   rss=sum(x["rssBytes"]for x in owned);maxrss=max(maxrss,rss);assert rss<=AD["ownRAMBytes"],"Own RSS cap"
   if time.monotonic()>=nextdisk:
    size=footprint();maxbytes=max(maxbytes,size);assert size<CAP-RESERVE,"Combined NEW cap"
    assert memavailable()>=AD["OSRAMBytes"]+AD["peerAdditionalRAMBytes"],"Original OS/peer RAM reserve"
    assert shutil.disk_usage(ev).free>=AD["OSDiskBytes"]+AD["peerAdditionalDiskBytes"],"Original OS/peer disk reserve"
    nextdisk=time.monotonic()+.5
   rd,_,_=select.select(list(streams),[],[],allowance)
   for fd in rd:
    b=os.read(fd,16384)
    if b:
     f,buf=streams[fd];assert len(out)+len(err)+len(b)<=16*1024*1024,"Complete log bound"
     f.write(b);buf.extend(b)
    else:del streams[fd]
  rec.update(exitCode=p.returncode,natural=True,endedAt=now(),stdoutBytes=len(out),stderrBytes=len(err),stdoutSHA256=hashlib.sha256(out).hexdigest(),stderrSHA256=hashlib.sha256(err).hexdigest())
 finally:
  if p.poll()is None:stop_local(p)
  for f in logs:f.close()
  rec.setdefault("exitCode",p.poll());rec.setdefault("endedAt",now())
  persist(name+"-RESULT.json",rec)
  print(json.dumps({"event":"CHILD_RETURN","name":name,"pid":p.pid,"exit":p.poll(),"natural":rec["natural"],"at":now()}),flush=True)
 assert p.returncode==0,name+" failed: "+err.decode(errors="replace")[-3000:]
 return bytes(out),bytes(err)
owner={}
sourceRows=[]
try:
 for name,size,sha in [("RESULT.json",9581,"4fdd1329c224b4c340d0b67d7d88a3365a05447a216b540badaf2bfe7edb7f3b"),("ROOT-CLOSURE.json",861,"9b130cb6af48736da0db67b15e06c96b16c3589a12cca7c13e14e9c553b41a06")]:
  row=leaf(runtime/name,sha,size);assert row["bytes"]==size;owner[name]=row;save("OWNER-"+name,(runtime/name).read_bytes())
 rr=json.loads((runtime/"RESULT.json").read_bytes());rc=json.loads((runtime/"ROOT-CLOSURE.json").read_bytes())
 assert rr["status"]=="ACQUIRED_VERIFIED_EXTRACTED" and rr["verified_signature"]["primary_fingerprint"]=="52BB7E3DE28A71BE22EC05FFEF80A866B47A981F"
 assert rc["result_sha256"]==owner["RESULT.json"]["sha256"] and rc["future_new_bytes"]==rc["future_ram_bytes"]==0 and rc["controller_identity_absent"]and rc["owned_process_groups_absent"]
 realSwift=swift.resolve(strict=True)
 assert str(realSwift).startswith(str(runtime/"expanded")+"/") and realSwift.name=="swift-driver"
 runtimeBefore=leaf(realSwift,maximum=256*1024*1024);persist("RUNTIME-BEFORE.json",runtimeBefore)
 version,_=run("001-swift-version",[str(swift),"--version"],15)
 assert b"Swift version 6.3.3" in version and b"x86_64-unknown-linux-gnu" in version
 buildHelp,_=run("002-build-help",[str(swift),"build","--help"],15)
 packageHelp,_=run("003-package-help",[str(swift),"package","--help"],15)
 for option in [b"--scratch-path",b"--cache-path",b"--config-path",b"--security-path",b"--manifest-cache",b"--force-resolved-versions"]:
  assert option in buildHelp and option in packageHelp,"Expected normal SPM option unavailable: "+option.decode()
 git=["git","--no-optional-locks","-c","gc.auto=0","-C",str(work)]
 got,_=run("004-source-head",git+["rev-parse","HEAD"],5);assert got.decode().strip()==base
 clean,_=run("005-source-clean",git+["status","--porcelain=v1","--untracked-files=all"],5);assert clean==b""
 raw,_=run("006-source-files",git+["ls-files","-s","-z","--","Packages/NotesSyncKit"],5)
 package=ev/"source"/"NotesSyncKit";package.mkdir()
 for item in raw.split(b"\0"):
  if not item:continue
  meta,path=item.decode().split("\t",1);mode,blob,stage=meta.split();assert stage=="0"and mode in("100644","100755")
  rel=Path(path).relative_to("Packages/NotesSyncKit");src=work/path
  row=leaf(src,maximum=1024*1024);data=src.read_bytes()
  assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==blob
  dst=package/rel;dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
  os.chmod(dst,0o755 if mode=="100755"else 0o644)
  sourceRows.append({"path":path,"relative":str(rel),"blob":blob,"mode":mode,"sha256":row["sha256"],"bytes":len(data)})
 persist("SOURCE-INPUTS.json",sourceRows)
 assert leaf(package/"Package.resolved")["sha256"]=="521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77"
 opts=["--package-path",str(package),"--scratch-path",str(ev/"build"),"--cache-path",str(ev/"spm-cache"),"--config-path",str(ev/"config"),"--security-path",str(ev/"security"),"--manifest-cache","local","--force-resolved-versions"]
 run("007-resolve",[str(swift),"package"]+opts+["resolve"],120)
 checkouts=list((ev/"build"/"checkouts").iterdir());assert len(checkouts)==1 and checkouts[0].name.lower()=="swiftsoup"
 dep=checkouts[0];dg=["git","--no-optional-locks","-c","gc.auto=0","-C",str(dep)]
 got,_=run("008-dependency-head",dg+["rev-parse","HEAD"],5);assert got.decode().strip()==pin
 clean,_=run("009-dependency-clean",dg+["status","--porcelain=v1","--untracked-files=all"],5);assert clean==b""
 depManifest=leaf(dep/"Package.swift","4490fa0b80195045fbea15b1d903b37deb622e179a3b0025fb04e6c99b7cff29",761)
 assert leaf(package/"Package.resolved")["sha256"]=="521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77"
 persist("DEPENDENCY-BEFORE.json",{"revision":pin,"version":"2.14.4","path":str(dep),"manifest":depManifest,"clean":True})
 result["buildDispatched"]=True
 buildOut,buildErr=run("010-target-build",[str(swift),"build"]+opts+["--target","NotesRichImportTests","--jobs","2"],max(1,active-time.time()-15))
 result["buildExitCode"]=0
 artifacts=[]
 wanted={"NotesRichImport.swiftmodule","NotesRichImportTests.swiftmodule","SwiftSoup.swiftmodule","NotesRichArchiveTests.swift.o","NotesRichArchiveTableTests.swift.o"}
 for root,dirs,names in os.walk(ev/"build",followlinks=False):
  for name in names:
   if name in wanted:artifacts.append(leaf(Path(root)/name))
 assert wanted.issubset({Path(a["path"]).name for a in artifacts}),"Expected compiled module/object evidence missing"
 persist("COMPILED-ARTIFACTS.json",artifacts)
 for row in sourceRows:
  assert leaf(work/row["path"],row["sha256"])["bytes"]==row["bytes"]
  assert leaf(package/row["relative"],row["sha256"])["bytes"]==row["bytes"]
 got,_=run("011-dependency-head-after",dg+["rev-parse","HEAD"],5);assert got.decode().strip()==pin
 clean,_=run("012-dependency-clean-after",dg+["status","--porcelain=v1","--untracked-files=all"],5);assert clean==b""
 clean,_=run("013-source-clean-after",git+["status","--porcelain=v1","--untracked-files=all"],5);assert clean==b""
 assert leaf(realSwift)==runtimeBefore
 for name,row in owner.items():assert leaf(runtime/name,row["sha256"],row["bytes"])==row
 persist("RUNTIME-AFTER.json",leaf(realSwift))
 result.update(outcome="COMPILE_ONLY_PASS",sourceUnchanged=True,toolchainUnchanged=True,dependencyRevision=pin,dependencyClean=True,artifacts=artifacts,sourceFiles=len(sourceRows),compilerVersion=version.decode().strip())
except BaseException as exc:
 result.update(error=type(exc).__name__+": "+str(exc)[:4000],traceback=traceback.format_exc(limit=6)[-6000:])
finally:
 for p in procs:
  if p.poll()is None:stop_local(p)
 result.update(endedAt=now(),maxObservedOwnRSSBytes=maxrss,maxObservedAllocatedBytes=maxbytes,commands=records,knownPIDs=sorted(known),knownPGIDs=sorted(groups),recordedInventory=sorted(inventory.values(),key=lambda x:x["pid"]))
 resultSHA=persist("RESULT.json",result)
cp=None;physical={};outer=[]
try:
 req={"knownPIDs":sorted(known),"knownPGIDs":sorted(groups),"deadlineEpoch":end-4}
 cp=subprocess.Popen(["/usr/bin/python3","-B",str(ev/"PHYSICAL.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 print(json.dumps({"event":"PHYSICAL_ENTRY","pid":cp.pid,"pgid":cp.pid,"at":now()}),flush=True)
 try:a,b=cp.communicate(timeout=max(.1,min(10,end-time.time()-3)))
 except BaseException:stop_local(cp);raise
 assert cp.returncode==0 and len(a)<=1024*1024 and len(b)<=4096
 save("PHYSICAL.raw.json",a);save("PHYSICAL.stderr.log",b)
 physical=json.loads(a);assert physical["outcome"]=="FULL_COMPILER_GROUP_RETURN"
 physical.update(observerPID=cp.pid,observerPGID=cp.pid,observerExitCode=cp.returncode)
 for i in range(2):
  assert remaining(1)>.6
  outer.append({"at":now(),"remaining":census(known|{cp.pid},groups|{cp.pid})})
  if i==0:time.sleep(.5)
except BaseException as exc:
 physical.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
full=physical.get("outcome")=="FULL_COMPILER_GROUP_RETURN"and cp is not None and cp.returncode==0 and len(outer)==2 and all(not x["remaining"]for x in outer)and time.time()<end
allocation=footprint()
aggregate={"schema":"NotebookRichImportCompileClosure.v1","outcome":"FULL_RECORDED_CHILD_RETURN"if full else"HANDOFF_REQUIRED","independent":physical,"outerChecks":outer,"resultSHA256":resultSHA,"controllerPID":os.getpid(),"knownScopeOnly":True,"providerNaturalTerminalRequired":True,"futureAllocationReturnedOnlyAfterProvider":True,"retainedBytesNotFreed":True,"allocatedBytesBeforeClosure":allocation,"deadlineEpoch":end,"at":now()}
closureSHA=persist("PHYSICAL-CLOSURE.json",aggregate)
finalBytes=footprint();assert finalBytes<CAP
success=full and result["outcome"]=="COMPILE_ONLY_PASS"
print(json.dumps({"event":"TERMINAL","outcome":"PASS"if success else"FAILED","compileOutcome":result["outcome"],"resultSHA256":resultSHA,"closureSHA256":closureSHA,"physical":aggregate["outcome"],"retainedAllocatedBytes":finalBytes,"maxObservedOwnRSSBytes":maxrss,"tests":"NOT_RUN","evidence":str(ev),"at":now(),"error":result.get("error")}),flush=True)
sys.exit(0 if success else 1)
