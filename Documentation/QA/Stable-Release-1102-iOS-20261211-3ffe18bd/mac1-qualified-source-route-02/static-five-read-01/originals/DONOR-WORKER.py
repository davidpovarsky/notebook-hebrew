from pathlib import Path
import os,sys,socket,stat,json,datetime,time,hashlib,fcntl,subprocess,ast,re,resource,traceback
sys.dont_write_bytecode=True
begin=time.monotonic();work_end=begin+90
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
base=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
prior=base/"evidence/callback-bft-mac1-01";ev=base/"evidence/callback-donor-diagnosis-01"
stage=base/"control-callback-mac1-01/callback-build"
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and os.getgid()==20 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
for p,d in [(prior/"RESULT.json","5052dd83f1deddf380325289993f1c8b7db317f307aa9942a0cf24b4bb18abf7"),(prior/"PHYSICAL-CLOSURE.json","8b86c7c28491b9dabe37c943396244f8743266910649c875f4ef087af75edd26"),(stage/"PLAN.callbacks.prepared.json","aa4bd906750aa456c73fb62d882923acfaa091191888339cf206f9a31c8422b5"),(stage/"callback_recovery.py","12c9cea2fa5f318192a934d2df479a7e797c18ee726f300ee4da784a97e07d26"),(stage/"finite_observer.py","e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5")]:
 assert sha(p)==d
assert not os.path.lexists(ev)
ev.mkdir(mode=0o755)
records=[];held=[]
entry={"at":now(),"owner":"/root/asana_quality_storage","host":"Mac1","pid":os.getpid(),"pgid":os.getpgrp(),"scope":"Exact failed7395 donor and same four qualified a91/e4c pin witnesses","workSeconds":90,"wholeSeconds":120,"closureReserveSeconds":30,"readOnlyInputs":True}
def write(name,x):
 b=(json.dumps(x,indent=2)+"\n").encode();assert len(b)<256*1024
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
write("ENTRY.json",entry);print(json.dumps({"state":"ENTRY",**entry}),flush=True)
env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
def run(name,argv,allowed=(0,),cap=6):
 left=work_end-time.monotonic();assert left>.1
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
 row={"name":name,"pid":p.pid,"pgid":p.pid,"argv":argv,"at":now()};records.append(row)
 try:out,err=p.communicate(timeout=min(cap,left))
 except subprocess.TimeoutExpired:
  p.terminate()
  try:out,err=p.communicate(timeout=2)
  except subprocess.TimeoutExpired:p.kill();out,err=p.communicate(timeout=2)
  row.update(exitCode=p.returncode,timeout=True);raise
 assert len(out)+len(err)<65536
 row.update(exitCode=p.returncode,stdout=out.decode("utf-8","replace"),stderr=err.decode("utf-8","replace"),endedAt=now())
 assert p.returncode in allowed,(name,row)
 return row["stdout"].strip()
def meta(p):
 assert time.monotonic()<work_end
 p=Path(p)
 try:s=p.lstat()
 except FileNotFoundError:return {"path":str(p),"exists":False}
 assert not stat.S_ISLNK(s.st_mode)
 assert s.st_uid==501 and s.st_gid==20
 return {"path":str(p),"exists":True,"kind":"directory" if stat.S_ISDIR(s.st_mode) else "regular" if stat.S_ISREG(s.st_mode) else "other","device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"nlink":s.st_nlink,"bytes":s.st_size}
out={"entry":entry,"outcome":"INCOMPLETE","repoWrites":False,"sourceWrites":False,"cacheCopies":0,"networkCalls":0,"probes":records}
try:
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
 requiredDisk=4*1024**3+512*1024**2+16*1024**2;requiredRAM=int(3.25*1024**3)
 assert free>requiredDisk and 17179869184*memory["freePercent"]/100>=requiredRAM
 out["entryResources"]={"freeBytes":free,"memory":memory,"requiredDiskBytes":requiredDisk,"requiredRAMBytes":requiredRAM,"producerCensus":census}
 for p in ["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock","/Users/m1/.local/state/mac-storage/locks/0dd3a18084e38571f15567f7.workspace.lock"]:
  m=meta(p);assert m["kind"]=="regular"
  f=Path(p).open("rb");fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);held.append(f)
 plan=json.loads((stage/"PLAN.callbacks.prepared.json").read_text())
 tree=ast.parse((stage/"callback_recovery.py").read_text())
 mapping=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="PIN_DIRECTORIES" for t in n.targets))
 a91=Path(plan["cache"]["originalOwnedSources"]);pkg=Path(plan["cache"]["originalOwnedPackages"]);shared=Path(plan["cache"]["reconciledSharedPackage"]["path"])
 assert str(a91)=="/Users/m1/caches/managed/sources/a91c58bffefd76a0164b27c3"
 assert str(pkg)=="/Users/m1/caches/managed/packages/7395facf8adaf75d2e6598e8"
 assert str(shared)=="/Users/m1/caches/managed/packages/e4c21eb7ee12213e52f381db"
 out["donorRoots"]=[meta(p) for p in [pkg,pkg/"repositories",a91,a91/"repositories",a91/"checkouts",shared,shared/"repositories"]]
 pins=[]
 for i,pin in enumerate(plan["pins"]):
  name,repo=mapping[pin["identity"]];rev=pin["revision"]
  item={"identity":pin["identity"],"revision":rev,"repository":repo,"packageDonor":meta(pkg/"repositories"/repo),"sourceRepo":meta(a91/"repositories"/repo),"sourceCheckout":meta(a91/"checkouts"/name),"sharedRepo":meta(shared/"repositories"/repo)}
  item["repositoryMarkers"]={}
  for label,p in [("source",a91/"repositories"/repo),("shared",shared/"repositories"/repo)]:
   assert meta(p)["kind"]=="directory"
   marks={n:meta(p/n) for n in ["HEAD","config","objects","refs","objects/info/alternates"]}
   assert not marks["objects/info/alternates"]["exists"]
   head=(p/"HEAD").read_bytes();assert len(head)<1024
   assert re.fullmatch(rb"(?:ref: refs/[A-Za-z0-9_./-]+|[0-9a-f]{40})\n?",head)
   marks["HEADSafeValue"]=head.decode().strip()
   marks["bareConfig"]=run(label+"-bare-"+str(i),["/usr/bin/git","--git-dir",str(p),"config","--local","--get","core.bare"],(0,1))
   run(label+"-commit-"+str(i),["/usr/bin/git","--git-dir",str(p),"cat-file","-e",rev+"^{commit}"])
   item[label+"PinTree"]=run(label+"-tree-"+str(i),["/usr/bin/git","--git-dir",str(p),"rev-parse",rev+"^{tree}"])
   item["repositoryMarkers"][label]=marks
  checkout=a91/"checkouts"/name
  item["checkoutHEAD"]=run("checkout-head-"+str(i),["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"])
  item["checkoutTrackedStatus"]=run("checkout-clean-"+str(i),["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"])
  alt=checkout/".git/objects/info/alternates";item["checkoutAlternateMetadata"]=meta(alt)
  if alt.exists():
   v=alt.read_text();assert len(v)<4096;assert v.strip()==str(a91/"repositories"/repo/"objects");item["checkoutAlternate"]=v.strip()
  assert item["checkoutHEAD"]==rev and not item["checkoutTrackedStatus"]
  assert re.fullmatch("[0-9a-f]{40}",item["sourcePinTree"]) and item["sourcePinTree"]==item["sharedPinTree"]
  pins.append(item)
 out["pins"]=pins
 out["priorGitError"]={"path":str(prior/"owned-pin-tree-0.stderr"),"sha256":sha(prior/"owned-pin-tree-0.stderr"),"text":(prior/"owned-pin-tree-0.stderr").read_text()}
 out["newTargetAbsences"]={p:not os.path.lexists(p) for p in ["/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750","/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750"]}
 out["outcome"]="READ_ONLY_DIAGNOSIS_COMPLETE"
except BaseException as e:out.update(error=str(e),traceback=traceback.format_exc())
finally:
 for f in held:fcntl.flock(f,fcntl.LOCK_UN);f.close()
 out.update(endedAt=now(),elapsedSeconds=time.monotonic()-begin,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,requiresExternalPhysicalClosure=True)
 write("RESULT.json",out);write("OWNERSHIP.json",{"workerPID":os.getpid(),"workerPGID":os.getpgrp(),"commandPIDs":[x["pid"] for x in records],"commandPGIDs":[x["pgid"] for x in records],"at":now()})
 print(json.dumps({"state":out["outcome"],"pid":os.getpid(),"pgid":os.getpgrp(),"resultSHA256":sha(ev/"RESULT.json"),"pinCount":len(out.get("pins",[])),"error":out.get("error"),"endedAt":out["endedAt"]}),flush=True)
sys.exit(0 if out["outcome"]=="READ_ONLY_DIAGNOSIS_COMPLETE" else 1)
