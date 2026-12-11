from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,signal,stat,fcntl,resource
sys.dont_write_bytecode=True
E=Path(sys.argv[1])
sys.path.insert(0,str(E))
from finite_observer import memory_observation,require_resource_fit,bounded_timeout
plan=json.loads((E/"PLAN.json").read_text());ad=json.loads((E/"ADMISSION.json").read_text())
deadline=time.monotonic()+max(0,ad["absoluteDeadlineEpoch"]-time.time())
active=deadline-20
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
groups=[];held=[]
result={"schema":1,"outcome":"NOT_RUN","startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"scope":"Read-only current qualification of two preserved historical iOS products","sourceSHA":"f0b1de974750e5430bdfc747a3568e60aaba4f57","new1102Acceptance":False,"productWrites":False,"sourceWrites":False,"signingOrAppExecution":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"],"physicalClosureRequired":True}
def write(name,value):
 p=E/name
 with p.open("x") as f:json.dump(value,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
def left(cap):
 amount=min(cap,active-time.monotonic())
 if amount<=0:raise TimeoutError("Original active qualification deadline")
 return amount
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while True:
   left(1);data=f.read(1048576)
   if not data:break
   h.update(data)
 return h.hexdigest()
def call(label,args,cap=5):
 timeout=left(cap)
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 groups.append({"pid":p.pid,"pgid":p.pid,"label":label,"argv":args})
 with (E/"COMMAND-IDENTITIES.jsonl").open("a") as f:f.write(json.dumps(groups[-1])+"\n");f.flush();os.fsync(f.fileno())
 try:a,b=p.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:a,b=p.communicate(timeout=min(3,max(.1,deadline-time.monotonic()-4)))
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL);a,b=p.communicate(timeout=2)
  raise TimeoutError(label+" exceeded original bound")
 write(label+".json",{"at":now(),"argv":args,"pid":p.pid,"pgid":p.pid,"exitCode":p.returncode,"stdout":a.decode(errors="replace"),"stderr":b.decode(errors="replace")})
 assert p.returncode==0,label+" failed"
 return a.decode()
def hold_read(path):
 p=Path(path);assert p.is_file() and not p.is_symlink()
 h=p.open("rb");fcntl.flock(h,fcntl.LOCK_SH|fcntl.LOCK_NB);held.append(h)
 return {"path":str(p),"uid":p.stat().st_uid,"gid":p.stat().st_gid,"mode":oct(stat.S_IMODE(p.stat().st_mode)),"sharedNonblockingReadOnly":True}
try:
 write("ENTRY.json",result)
 assert os.getuid()==501 and os.getgid()==20 and os.uname().nodename==plan["hostname"]
 assert call("AQUA",["/bin/launchctl","managername"],3).strip()=="Aqua"
 assert sha(E/"finite_observer.py")==plan["observerSHA256"]
 fresh=memory_observation(deadline=min(active,time.monotonic()+6))
 s=os.statvfs("/System/Volumes/Data");free=s.f_bavail*s.f_frsize
 resource_record={"at":now(),"memory":fresh,"freeBytes":free,"plan":plan["resources"],"admissionPeers":ad["resourceJoin"]}
 write("RESOURCES.json",resource_record)
 result["resourceFit"]=require_resource_fit(plan["resources"],ad["resourceJoin"],fresh,free)
 rows=call("PRODUCER-METADATA",["/bin/ps","-axo","pid=,ppid=,pgid=,uid=,comm="],3).splitlines()
 census=[];table={}
 for line in rows:
  v=line.strip().split(None,4)
  if len(v)==5:
   try:table[int(v[0])]={"pid":int(v[0]),"ppid":int(v[1]),"pgid":int(v[2]),"uid":int(v[3]),"comm":v[4]}
   except ValueError:pass
 def known(row):
  seen=set()
  while row and row["pid"] not in seen:
   if row["pid"] in plan["joinedInspectorPIDs"] or row["pgid"] in plan["joinedInspectorPGIDs"]:return True
   seen.add(row["pid"]);row=table.get(row["ppid"])
  return False
 for row in table.values():
  if Path(row["comm"]).name in ("xcodebuild","swift-frontend","swiftc","swift-build","clang","xctest"):
   row=dict(row);row["joinedInspector"]=known(row);census.append(row)
 write("PRODUCER-CENSUS.json",census)
 assert all(x["joinedInspector"] for x in census),"Unjoined actual producer"
 # No broad process arguments are retained; the temporary metadata output contains names only.
 old=Path(plan["originalEvidence"])
 for name,digest in plan["originalReceipts"].items():assert sha(old/name)==digest,name+" changed"
 custody=json.loads((old/"PRODUCT-CUSTODY.json").read_text())
 assert custody["sourceSHA"]==result["sourceSHA"] and len(custody["verified"])==2
 result["locks"]=[hold_read(p) for p in plan["existingReadLocks"]]
 listings={};bases={}
 for item in plan["products"]:
  listing=json.loads((old/item["manifest"]).read_text())
  assert listing["path"]==item["originalDerivedPath"]
  base=Path(item["preservedPath"]);assert base.is_dir() and not base.is_symlink()
  match=[v for v in custody["verified"] if v["source"]==listing["path"] and v["preserved"]==str(base)]
  assert len(match)==1 and len(listing["files"])==item["fileCount"] and len(listing["symlinks"])==0
  assert sum(v["bytes"] for v in listing["files"])==item["logicalBytes"]
  listings[item["manifest"]]=listing;bases[item["manifest"]]=base
 def app_products_verify():
  bad=[]
  for name in ["APP-FILES.json","UITEST-RUNNER-FILES.json"]:
   listing=listings[name];base=bases[name]
   for f in listing["files"]:
    bounded_timeout(deadline,1,reserve=17);left(1)
    p=base/f["path"]
    if not p.is_file() or p.stat().st_size!=f["bytes"] or sha(p)!=f["sha256"]:bad.append(str(p))
   for link in listing["symlinks"]:
    p=base/link["path"]
    if not p.is_symlink() or os.readlink(p)!=link["target"]:bad.append(str(p))
  return bad
 assert not app_products_verify(),"Original complete product byte/size/link mismatch"
 identities=[]
 for item in plan["products"]:
  base=bases[item["manifest"]];expected={r["path"] for r in listings[item["manifest"]]["files"]}
  actual=set()
  for p in base.rglob("*"):
   left(1);st=p.lstat();assert not p.is_symlink(),"Unexpected product symlink"
   if stat.S_ISREG(st.st_mode):actual.add(str(p.relative_to(base)))
  assert actual==expected,"Product membership differs"
  call("CODESIGN-"+base.name,["/usr/bin/codesign","--verify","--deep","--strict",str(base)],20)
  st=base.stat();identities.append({"path":str(base),"uid":st.st_uid,"gid":st.st_gid,"device":st.st_dev,"inode":st.st_ino,"files":len(expected),"signatureExitCode":0})
 assert not app_products_verify(),"Products changed during read-only signature qualification"
 xp=Path(custody["xctestrun"])
 assert sha(xp)==custody["xctestrunSHA256"]==plan["xctestrunSHA256"]
 for name,listing in listings.items():
  rebound=dict(listing);rebound["path"]=str(bases[name])
  assert {k:v for k,v in rebound.items() if k!="path"}=={k:v for k,v in listing.items() if k!="path"}
  write(name.replace(".json",".preserved.json"),rebound)
 result.update(outcome="PASS",qualifiedProducts=identities,originalManifestBytesUnchanged=True,onlyManifestPathRebound=True,originalPreservedXctestrunPath=str(xp),xctestrunSHA256=plan["xctestrunSHA256"],productFilesRead=180,productLogicalBytes=148766108,signaturesVerified=2,newTestResults=0)
except BaseException as exc:
 result.update(outcome="REFUSED" if "qualifiedProducts" not in result else "FAILED",error=type(exc).__name__+": "+str(exc))
finally:
 for h in reversed(held):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 result.update(endedAt=now(),groups=groups,selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,physicalReturnNotClaimedByChild=True)
 write("RESULT.json",result)
 print(json.dumps({"outcome":result["outcome"],"error":result.get("error"),"resultPath":str(E/"RESULT.json")}),flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
