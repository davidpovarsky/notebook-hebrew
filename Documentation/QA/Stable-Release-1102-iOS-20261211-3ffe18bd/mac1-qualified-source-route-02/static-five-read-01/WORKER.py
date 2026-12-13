from pathlib import Path
import os,sys,socket,stat,json,datetime,time,hashlib,fcntl,subprocess,ast,re,resource,traceback,plistlib,shlex
sys.dont_write_bytecode=True
begin=time.monotonic()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
grant=json.loads(sys.argv[1]);absolute=float(sys.argv[2])
assert grant["rootAllocationConfirmed"] is True and grant["templateOnly"] is False
assert grant["owner"]=="/root/asana_quality_storage" and grant["phase"]=="callback-static-five-read"
assert time.time()<datetime.datetime.fromisoformat(grant["startByUTC"].replace("Z","+00:00")).timestamp()
work_end=begin+min(90,absolute-time.time()-30);assert work_end>begin
for k in ["peerAdditionalDiskBytes","peerAdditionalRAMBytes"]:
 assert type(grant[k]) is int and grant[k]>=0
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
prior=base/"evidence/callback-bft-mac1-02";ev=base/"evidence/callback-static-five-read-01"
stage=base/"control-callback-mac1-02/callback-build"
derived=Path("/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750")
products=derived/"Build/Products"
binary=products/"Debug-iphonesimulator/NotebookKitTests.xctest/NotebookKitTests"
object_path=products/"Debug-iphonesimulator/NotebookKit.o"
lease=Path("/Users/m1/.local/state/mac-storage/leases/0721da7b4bbcb2bb428dd750.json")
assert os.getuid()==501 and os.getgid()==20 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert not os.path.lexists(ev)
ev.mkdir(mode=0o755)
records=[];held=[]
entry={"at":now(),"owner":"/root/asana_quality_storage","host":"Mac1","pid":os.getpid(),"pgid":os.getpgrp(),"scope":"NEW collector: original five static-link read commands on actual0721, fresh710/four-pin custody","workSeconds":90,"wholeSeconds":120,"closureReserveSeconds":30,"readOnlyInputs":True,"absoluteDeadlineUTC":datetime.datetime.fromtimestamp(absolute,datetime.timezone.utc).isoformat(),"rootGrant":grant}
EVIDENCE_LIMIT=16*1024**2;TERMINAL_RESERVE=1024**2
def budget(reserve=TERMINAL_RESERVE):
 size=sum(p.stat().st_blocks*512 for p in ev.iterdir() if p.is_file())
 assert size+reserve<EVIDENCE_LIMIT,"Owned evidence budget exceeded"
 return size
def write(name,x,terminal=False):
 b=(json.dumps(x,indent=2)+"\n").encode();assert len(b)<256*1024
 reserve=0 if terminal else TERMINAL_RESERVE
 assert budget(reserve)+len(b)+65536+reserve<EVIDENCE_LIMIT
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
write("ENTRY.json",entry);print(json.dumps({"state":"ENTRY",**entry}),flush=True)
env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
def stable(s):
 return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns)
def file_record(p):
 assert time.monotonic()<work_end
 p=Path(p);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20
 h=hashlib.sha256()
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  assert stable(os.fstat(fd))==stable(s)
  while True:
   assert time.monotonic()<work_end
   b=os.read(fd,1024*1024)
   if not b:break
   h.update(b)
  assert stable(os.fstat(fd))==stable(s)==stable(p.lstat())
 finally:os.close(fd)
 return {"path":str(p),"bytes":s.st_size,"sha256":h.hexdigest(),"device":s.st_dev,"inode":s.st_ino,"mode":oct(stat.S_IMODE(s.st_mode)),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns}
def sha(p):return file_record(p)["sha256"]
def run(name,argv,allowed=(0,),cap=6,static=False):
 left=work_end-time.monotonic();assert left>.1
 op=ev/(name+".stdout");ep=ev/(name+".stderr")
 limit=7*1024**2 if name=="testBinaryDefinedSymbols" else 65536
 assert budget()+2*(limit+65536)+TERMINAL_RESERVE<EVIDENCE_LIMIT,"Two complete command streams and terminal receipts must fit before spawn"
 def child_limits():resource.setrlimit(resource.RLIMIT_FSIZE,(limit,limit))
 with op.open("xb") as of,ep.open("xb") as ef:
  p=subprocess.Popen(argv,stdout=of,stderr=ef,env=env,start_new_session=True,preexec_fn=child_limits)
  row={"name":name,"pid":p.pid,"pgid":p.pid,"argv":argv,"at":now()};records.append(row)
  try:p.wait(timeout=min(cap,left))
  except subprocess.TimeoutExpired:
   p.terminate()
   try:p.wait(timeout=2)
   except subprocess.TimeoutExpired:p.kill();p.wait(timeout=2)
   row.update(exitCode=p.returncode,timeout=True);raise
  of.flush();ef.flush();os.fsync(of.fileno());os.fsync(ef.fileno())
 row.update(exitCode=p.returncode,endedAt=now(),stdoutPath=str(op),stderrPath=str(ep),stdoutSHA256=sha(op),stderrSHA256=sha(ep),stdoutBytes=op.stat().st_size,stderrBytes=ep.stat().st_size)
 budget();assert p.returncode in allowed,(name,p.returncode)
 assert row["stdoutBytes"]<limit and row["stderrBytes"]<65536,"Bounded complete output required"
 if not static:return op.read_text().strip()
 result={"label":name,"argv":argv,"returncode":p.returncode,"stdoutSHA256":row["stdoutSHA256"],"stdoutBytes":row["stdoutBytes"],"stdoutPath":str(op),"stderr":ep.read_text(),"stderrSHA256":row["stderrSHA256"]}
 if name!="testBinaryDefinedSymbols":result["stdout"]=op.read_text()
 else:
  count=0;examples=[];callbacks=[]
  with op.open() as f:
   for line in f:
    assert time.monotonic()<work_end
    line=line.rstrip("\n")
    if "$s11NotebookKit" in line and " U " not in line:
     count+=1
     if len(examples)<8:examples.append(line)
    if "NotesSyncLiveControlTests" in line and len(callbacks)<2:callbacks.append(line)
  result.update(productionNotebookKitDefinedSymbolCount=count,productionExamples=examples,callbackExamples=callbacks)
 return result
def meta(p):
 assert time.monotonic()<work_end
 p=Path(p);s=p.lstat()
 assert not stat.S_ISLNK(s.st_mode) and s.st_uid==501 and s.st_gid==20
 return {"path":str(p),"kind":"directory" if stat.S_ISDIR(s.st_mode) else "regular" if stat.S_ISREG(s.st_mode) else "other","device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"nlink":s.st_nlink,"bytes":s.st_size}
out={"entry":entry,"outcome":"INCOMPLETE","repoWrites":False,"sourceWrites":False,"cacheCopies":0,"networkCalls":0,"compilerInvocations":0,"runtimeExecuted":False,"probes":records}
try:
 bindings=[(prior/"RESULT.json","b0f5583fa9ea222c6c359a533f1dabc892969efa719245eedeaea5d82df2eb1b"),(prior/"BUILD-RESULT.json","ea272be89aee89fea2183df315bf14a4bc27adedb74690ce0dfc6c45239432c4"),(prior/"PHYSICAL-CLOSURE.json","07b464b96245bf3af418aa284b1f564183e8bb78941b526e62830c33b0c987ca"),(prior/"build.log","0a2a6e601350afe315e5d9e325ac6795cbb5f00166a1e204c206d8a5920ce5ab"),(stage/"PLAN.callbacks.prepared.json","a2c9c3b29e9b2177adb55313528ae9481e0a0613b3cacb4c622118f566c65e98"),(stage/"callback_recovery.py","6344a00419664fe430142f47f5c7d06cca9529c1b9f143a2e69dc746b7388558"),(stage/"finite_observer.py","e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5"),(lease,"765a081b8840a553e7b284cf3ebf2919dcaf8e267531c829c052f59536e87136")]
 for p,d in bindings:assert sha(p)==d,(str(p),"bound input changed")
 result=json.loads((prior/"RESULT.json").read_text());build=json.loads((prior/"BUILD-RESULT.json").read_text());physical=json.loads((prior/"PHYSICAL-CLOSURE.json").read_text())
 assert result["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91" and result["outcome"]=="FAILED"
 assert result["error"]=="Descriptor product missing: "+str(products/"Debug-iphonesimulator/NotebookKit")
 assert not result["sourceMismatchesAfter"] and not result["appProductMismatchesAfter"]
 assert build["exitCode"]==0 and build["stopReason"] is None and physical["physicalClosureConfirmed"] is True
 assert run("bootstrap",["/bin/launchctl","managername"])=="Aqua"
 census={}
 for name in ["xcodebuild","swift-build","swift-frontend","swiftc","clang"]:
  text=run("producer-"+name,["/usr/bin/pgrep","-x",name],(0,1),3);census[name]=[int(x) for x in text.split()]
 assert not any(census.values()),"Actual compiler producer"
 sys.path.insert(0,str(stage))
 from finite_observer import memory_observation
 memory=memory_observation(deadline=min(work_end,time.monotonic()+6))
 assert memory["available"] and memory["pressure"]<4
 v=os.statvfs("/System/Volumes/Data");free=v.f_bavail*v.f_frsize
 requiredDisk=4*1024**3+512*1024**2+16*1024**2+grant["peerAdditionalDiskBytes"]
 requiredRAM=int(3.25*1024**3)+grant["peerAdditionalRAMBytes"]
 assert free>requiredDisk and 17179869184*memory["freePercent"]/100>=requiredRAM
 out["entryResources"]={"freeBytes":free,"memory":memory,"requiredDiskBytes":requiredDisk,"requiredRAMBytes":requiredRAM,"producerCensus":census}
 locks=["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock","/Users/m1/.local/state/mac-storage/locks/0dd3a18084e38571f15567f7.workspace.lock"]
 for p in locks:
  m=meta(p);assert m["kind"]=="regular"
  f=Path(p).open("rb");assert (os.fstat(f.fileno()).st_dev,os.fstat(f.fileno()).st_ino)==(m["device"],m["inode"])
  fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);held.append(f)
 out["locks"]=locks
 prepared=json.loads((stage/"PLAN.callbacks.prepared.json").read_text())
 cache=result["cachePlan"]
 assert cache["job_key"]=="0721da7b4bbcb2bb428dd750" and cache["derived"]==str(derived)
 assert cache["sources"]=="/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750" and cache["packages"]=="/Users/m1/caches/managed/packages/e4c21eb7ee12213e52f381db"
 lb=file_record(lease);lv=json.loads(lease.read_text())
 assert lv["state"]=="finished" and lv["exit_code"]==0 and all(lv[k]==v for k,v in cache.items())
 manifest_path=Path(prepared["sourceManifest"]);assert sha(manifest_path)==prepared["sourceManifestSHA256"]=="731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007"
 manifest=json.loads(manifest_path.read_text());assert len(manifest["files"])==710
 src=Path(prepared["sourceRoot"]);assert src==base/"source"
 mapping=next(ast.literal_eval(n.value) for n in ast.parse((stage/"callback_recovery.py").read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="PIN_DIRECTORIES" for t in n.targets))
 def source_check(label):
  assert run(label+"-source-head",["/usr/bin/git","-C",str(src),"rev-parse","HEAD"])==prepared["sourceSHA"]
  for row in manifest["files"]:
   rel=Path(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
   record=file_record(src/rel)
   assert record["bytes"]==row["bytes"] and record["sha256"]==row["sha256"] and int(record["mode"],8)==(int(row["mode"],8)&0o777)
  return {"sourceSHA":prepared["sourceSHA"],"manifestSHA256":prepared["sourceManifestSHA256"],"matched":710}
 def pins_check(label):
  pins=[]
  for i,pin in enumerate(prepared["pins"]):
   name,repo=mapping[pin["identity"]];checkout=Path(cache["sources"])/"checkouts"/name
   meta(checkout)
   head=run(label+"-head-"+str(i),["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"])
   dirty=run(label+"-clean-"+str(i),["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"])
   assert head==pin["revision"] and not dirty
   alt=checkout/".git/objects/info/alternates"
   if alt.exists():
    file_record(alt);assert alt.read_text().strip()==str(Path(cache["sources"])/"repositories"/repo/"objects")
   for root in [Path(cache["sources"]),Path(cache["packages"])]:
    assert not os.path.lexists(root/"repositories"/repo/"objects/info/alternates")
   pins.append({"identity":pin["identity"],"revision":head,"trackedClean":True})
  assert len(pins)==4
  return pins
 out["sourceBefore"]=source_check("before");out["pinsBefore"]=pins_check("before")
 matches=[]
 for path in products.glob("*.xctestrun"):
  rec=file_record(path);assert rec["bytes"]<1024*1024
  value=plistlib.loads(path.read_bytes());cfgs=value.get("TestConfigurations",[])
  targets=[t for c in cfgs if c.get("IsEnabled",True) for t in c.get("TestTargets",[]) if t.get("IsEnabled",True)] if cfgs else [t for n,t in value.items() if n!="__xctestrun_metadata__" and isinstance(t,dict)]
  selected=[t for t in targets if t.get("BlueprintName")=="NotebookKitTests" or t.get("ProductModuleName")=="NotebookKitTests"]
  if selected:matches.append((path,rec,selected))
 assert len(matches)==1 and len(matches[0][2])==1,"Actual enabled NotebookKitTests descriptor is not unique"
 descriptor,descriptor_record,selected=matches[0];target=selected[0]
 assert target.get("BlueprintName")=="NotebookKitTests" and target.get("ProductModuleName")=="NotebookKitTests"
 assert not target.get("IsUITestBundle",False) and target["TestHostPath"].endswith("/Xcode/Agents/xctest")
 assert target["TestBundlePath"].replace("__TESTROOT__",str(products))==str(binary.parent)
 assert "__TESTROOT__/Debug-iphonesimulator/NotebookKit" in target.get("DependentProductPaths",[])
 assert not os.path.lexists(products/"Debug-iphonesimulator/NotebookKit")
 br=file_record(binary);ob=file_record(object_path);links=[]
 for arch in ["arm64","x86_64"]:
  p=derived/"Build/Intermediates.noindex/NotebookKit.build/Debug-iphonesimulator/NotebookKitTests-p.build/Objects-normal"/arch/"NotebookKitTests.LinkFileList"
  record=file_record(p);assert record["bytes"]<1024*1024
  values=shlex.split(p.read_text());assert str(object_path) in values
  links.append({**record,"count":len(values),"notebookKitEntries":[str(object_path)],"source":"Current original LinkFileList, parsed as shell words without execution"})
 commands=[("testBinaryArchitectures",["xcrun","lipo","-archs",str(binary)]),("objectArchitectures",["xcrun","lipo","-archs",str(object_path)]),("objectMachOHeader",["xcrun","otool","-hv",str(object_path)]),("testBinaryDynamicLoads",["xcrun","otool","-L",str(binary)]),("testBinaryDefinedSymbols",["xcrun","nm","-arch","arm64","-gU",str(binary)])]
 probes=[run(label,argv,cap=20,static=True) for label,argv in commands]
 assert file_record(binary)==br and file_record(object_path)==ob and file_record(descriptor)==descriptor_record
 assert all(file_record(Path(x["path"]))=={k:v for k,v in x.items() if k not in ["count","notebookKitEntries","source"]} for x in links)
 out["sourceAfter"]=source_check("after");out["pinsAfter"]=pins_check("after")
 assert out["sourceAfter"]==out["sourceBefore"] and out["pinsAfter"]==out["pinsBefore"]
 assert file_record(lease)==lb
 for p,d in bindings:assert sha(p)==d
 proof={"at":now(),"scope":"Fresh actual0721 static read only; no qualification/native result","sourceSHA":prepared["sourceSHA"],"binary":br,"object":ob,"xctestrun":descriptor_record,"probes":probes,"linkFileLists":links,"sourceBefore":out["sourceBefore"],"sourceAfter":out["sourceAfter"],"pins":out["pinsAfter"],"priorFailedResultSHA256":bindings[0][1],"priorBuildResultSHA256":bindings[1][1],"priorPhysicalClosureSHA256":bindings[2][1],"originalRecipeSHA256":"2f90ddcd754e407ce5673a41986e74beaef97431c513333dcd805c276deab851","oldProofReused":False}
 write("STATIC-LINK-READONLY.json",proof)
 out["proof"]={"path":str(ev/"STATIC-LINK-READONLY.json"),"sha256":sha(ev/"STATIC-LINK-READONLY.json"),"xctestrunPath":str(descriptor),"xctestrunSHA256":descriptor_record["sha256"],"staticReadCommands":5}
 out["outcome"]="STATIC_LINK_READ_COMPLETE"
except BaseException as e:out.update(error=str(e),traceback=traceback.format_exc())
finally:
 for f in held:fcntl.flock(f,fcntl.LOCK_UN);f.close()
 out.update(endedAt=now(),elapsedSeconds=time.monotonic()-begin,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,requiresExternalPhysicalClosure=True)
 write("RESULT.json",out,terminal=True);write("OWNERSHIP.json",{"workerPID":os.getpid(),"workerPGID":os.getpgrp(),"commandPIDs":[x["pid"] for x in records],"commandPGIDs":[x["pgid"] for x in records],"at":now()},terminal=True)
 print(json.dumps({"state":out["outcome"],"pid":os.getpid(),"pgid":os.getpgrp(),"resultSHA256":hashlib.sha256((ev/"RESULT.json").read_bytes()).hexdigest(),"proof":out.get("proof"),"error":out.get("error"),"endedAt":out["endedAt"]}),flush=True)
sys.exit(0 if out["outcome"]=="STATIC_LINK_READ_COMPLETE" else 1)
