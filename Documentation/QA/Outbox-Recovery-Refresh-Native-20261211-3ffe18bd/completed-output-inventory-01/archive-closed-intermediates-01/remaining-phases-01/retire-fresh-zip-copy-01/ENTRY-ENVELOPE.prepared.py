"""C846 exact one-copy entry; same finite identity/resource/namespace/launcher gates as current inventory."""
import os,sys,json,hashlib,datetime as dt,time,socket,subprocess,types,pathlib,shutil,stat,base64
sys.dont_write_bytecode=True
BOUND=json.loads("__BOUND_INPUTS_JSON__")
AUTH=json.loads("__ROOT_ADMISSION_JSON__")
START=dt.datetime.now(dt.timezone.utc);END=min(START+dt.timedelta(seconds=60),dt.datetime.fromisoformat(AUTH["hardDeadlineUTC"]));DEADLINE=time.monotonic()+(END-START).total_seconds()
assert 20<(END-START).total_seconds()<=60
sha=lambda b:hashlib.sha256(b).hexdigest()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert AUTH["rootAllocationConfirmed"] is True and AUTH["rootAdmissionReference"]
assert AUTH["authorizedByRoot"] is True and AUTH["authorizeExactC846FreshZipDuplicateRetirement"] is True
assert AUTH["authorizeRetirement"] is True and AUTH["authorizeArchive"] is False
assert AUTH["rootConfirmsNoC846ArchiveWriter"] is True and AUTH["rootConfirmsNoSelectedZipCopyConsumer"] is True and AUTH["currentConsumerEvidence"]
assert AUTH["owner"]=="/root/native_quality" and AUTH["currentPeerEvidence"]
assert START<=dt.datetime.fromisoformat(AUTH["startByUTC"])
FILES={n:base64.b64decode(v["base64"],validate=True) for n,v in BOUND["files"].items()}
for n,b in FILES.items():
 assert pathlib.PurePosixPath(n).name==n and n not in (".","..")
 assert sha(b)==BOUND["files"][n]["sha256"] and len(b)==BOUND["files"][n]["bytes"]
P=json.loads(FILES["PLAN.prepared.json"])
assert sha(FILES["PLAN.prepared.json"])==AUTH["planSHA256"]
assert set(FILES)=={"PLAN.prepared.json","retire_fresh_zip_copy.py","INPUTS.json","finite_observer.py","small_phase_launcher.py"}
assert P["controllerSHA256"]==P["helperSHA256"]==sha(FILES[P["controllerFile"]])
assert sha(FILES["INPUTS.json"])==P["inputsSHA256"] and len(FILES["INPUTS.json"])==P["inputsBytes"]
assert sum(map(len,FILES.values()))==BOUND["totalBytes"]<P["newDiskForecastBytes"]
assert P["observerSHA256"]==sha(FILES["finite_observer.py"])=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
assert P["launcherSHA256"]==sha(FILES["small_phase_launcher.py"])
assert P["sourceSHA"]==AUTH["sourceSHA"]=="c84682089f25ce6381a93765da13bb0c55dea557"
assert P["hostname"]==socket.gethostname() and P["wallSeconds"]==60 and P["closureReserveSeconds"]==20
ROOT=pathlib.Path(P["root"]);BASE=ROOT/"control-c846-fresh-zip-duplicate-retirement-01"
assert ROOT.is_dir() and not ROOT.is_symlink() and ROOT.stat().st_uid==501
assert not os.path.lexists(BASE),"C846 one-copy control namespace must be absent"
assert not os.path.lexists(P["evidenceRoot"]),"C846 one-copy evidence namespace must be absent"
s=ROOT.parent.lstat();assert stat.S_ISDIR(s.st_mode) and s.st_uid==501 and not ROOT.parent.is_symlink()
for p in ROOT.parent.parents:assert not p.is_symlink(),str(p)
H=types.ModuleType("original_finite_observer");exec(compile(FILES["finite_observer.py"],"finite_observer.py","exec"),H.__dict__)
guard_commands=[]
def read(args,cap):
 remaining=H.bounded_timeout(DEADLINE-20,cap)
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 row={"pid":p.pid,"pgid":p.pid,"argv":args};guard_commands.append(row)
 try:out,err=p.communicate(timeout=remaining)
 except BaseException:row["termination"]=H.terminate_owned(p,p.pid,DEADLINE);raise
 assert len(out)+len(err)<=4*1024**2
 row["exitCode"]=p.returncode
 assert p.returncode==0,(args[0],p.returncode)
 return out.decode()
AQUA=read(["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/bin/launchctl","managername"],3).strip()
UID=read(["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/id","-u"],3).strip()
assert AQUA=="Aqua" and UID=="501"
MEM=H.memory_observation(time.monotonic()+6)
TOTAL=int(read(["/usr/sbin/sysctl","-n","hw.memsize"],3))
FREE=shutil.disk_usage(ROOT.parent).free
assert isinstance(AUTH["peerAdditionalBudgetBytes"],int) and AUTH["peerAdditionalBudgetBytes"]>=536870912
assert isinstance(AUTH["peerAdditionalRAMBytes"],int) and AUTH["peerAdditionalRAMBytes"]>=536870912
REQUIRED_DISK=P["operatingMarginBytes"]+P["newDiskForecastBytes"]+AUTH["peerAdditionalBudgetBytes"]
REQUIRED_RAM=P["operatingRAMBytes"]+P["ownRAMForecastBytes"]+AUTH["peerAdditionalRAMBytes"]
ROWS=read(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm=,args="],3)
heavy=[];references=[]
for line in ROWS.splitlines():
 v=line.split(None,5)
 if len(v)!=6:continue
 pid,ppid,pgid,rss,comm,args=v;name=pathlib.Path(comm).name
 if int(pid)==os.getpid() or int(pgid)==os.getpgrp():continue
 if name in ("xcodebuild","swift-frontend","swift-build","swift-package","clang","clang++","ld","XCBBuildService"):
  heavy.append({"pid":int(pid),"ppid":int(ppid),"pgid":int(pgid),"rssBytes":int(rss)*1024,"name":name})
 hits=[x for x in (P["sourcePath"],P["scratch"],P["packages"],str(ROOT)) if x in args]
 if hits and name not in ("ps","sshd"):references.append({"pid":int(pid),"pgid":int(pgid),"name":name,"paths":hits})
assert not references,"Exact source/target has a current process reference"
assert all(x["pid"] in AUTH["joinedProducerPIDs"] for x in heavy),"New producer is not joined"
def matched(value):
 if isinstance(value,str):return any(value==x or value.startswith(x+"/") for x in (P["sourcePath"],P["scratch"],P["packages"],str(ROOT)))
 if isinstance(value,list):return any(matched(v) for v in value)
 if isinstance(value,dict):return any(matched(v) for v in value.values())
 return False
leases=[];total=0;paths=list(pathlib.Path("/Users/m1/.local/state/mac-storage/leases").glob("*.json"));assert len(paths)<=2048
for p in paths:
 H.bounded_timeout(DEADLINE-20,1)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=262144
 total+=s.st_size;assert total<=8*1024**2
 raw=p.read_bytes();j=json.loads(raw)
 if matched(j):
  assert j.get("state")=="finished" and j.get("finished"),"Source/target managed lease remains live"
  leases.append({"path":str(p),"sha256":sha(raw),"state":j.get("state"),"finished":j.get("finished")})
assert sorted(leases,key=lambda x:x["path"])==P["expectedFinishedMatchingLeases"],"Current source/shared-package leases differ from actual finished bindings"
FACT={"at":START.isoformat(),"outerPID":os.getpid(),"outerPGID":os.getpgrp(),"host":socket.gethostname(),"absoluteDeadlineUTC":END.isoformat(),"bootstrap":AQUA,"uid":int(UID),"freeBytes":FREE,"requiredDiskBytes":REQUIRED_DISK,"memory":MEM,"requiredRAMBytes":REQUIRED_RAM,"heavyRows":heavy,"currentTargetReferences":references,"matchingLeases":leases,"knownForeignScopes":AUTH["knownForeignScopes"],"authenticatedReturnedScopes":AUTH["authenticatedReturnedScopes"],"guardCommands":guard_commands,"filesWritten":0}
assert MEM["available"] and MEM["pressure"]<4,FACT
assert FREE>=REQUIRED_DISK and TOTAL*MEM["freePercent"]/100>=REQUIRED_RAM,FACT
assert H.bounded_timeout(DEADLINE-20,1)>0
for name,item in P["immutableReceipts"].items():
 H.bounded_timeout(DEADLINE-20,1)
 p=pathlib.Path(item["path"]);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=1024**2
 assert sha(p.read_bytes())==item["sha256"],name
BASE.mkdir(mode=0o755);os.chown(BASE,501,20)
for n,b in FILES.items():
 H.bounded_timeout(DEADLINE-20,1)
 p=BASE/n
 with p.open("xb") as f:f.write(b)
 os.chmod(p,0o644);os.chown(p,501,20)
 assert sha(p.read_bytes())==BOUND["files"][n]["sha256"] and p.stat().st_uid==501
AD=dict(AUTH,at=START.isoformat(),atUTC=START.isoformat(),absoluteDeadlineUTC=END.isoformat(),hardDeadlineUTC=END.isoformat(),phase=P["phase"],owner=P["owner"],ownRAMForecastBytes=P["ownRAMForecastBytes"],newDiskForecastBytes=P["newDiskForecastBytes"],operatingRAMBytes=P["operatingRAMBytes"],operatingMarginBytes=P["operatingMarginBytes"],osDiskReserveBytes=P["operatingMarginBytes"],osRAMReserveBytes=P["operatingRAMBytes"],peerNewDiskBytes=AUTH["peerAdditionalBudgetBytes"],peerRAMBytes=AUTH["peerAdditionalRAMBytes"])
for n,value in [("ENTRY.json",FACT),("ADMISSION.actual.json",AD)]:
 p=BASE/n
 with p.open("x") as f:f.write(json.dumps(value,indent=2)+"\n")
 os.chown(p,501,20);os.chmod(p,0o644)
print(json.dumps({"state":"ENTERED_C846_FRESH_ZIP_DUPLICATE_RETIREMENT","root":str(ROOT),"entry":FACT,"controllerSHA256":P["controllerSHA256"],"planSHA256":AD["planSHA256"]}),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3",str(BASE/"small_phase_launcher.py"),str(BASE/"PLAN.prepared.json"),str(BASE/"ADMISSION.actual.json")])
