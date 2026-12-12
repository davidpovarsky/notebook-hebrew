import os,sys,pathlib,json,subprocess,datetime,time,hashlib,fcntl,signal,re
E=pathlib.Path(sys.argv[1]);cfg=json.loads((E/"CONFIG.json").read_text());UDID=cfg["udid"];old=pathlib.Path(cfg["originalEvidence"]);deadline=time.monotonic()+max(0,(datetime.datetime.fromisoformat(cfg["deadline"])-datetime.datetime.now(datetime.timezone.utc)).total_seconds());started=time.monotonic();commands=[];locks=[]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(name,d):
 p=E/name
 with p.open("x") as f:json.dump(d,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
def run(label,argv,seconds=8):
 remaining=deadline-time.monotonic()-15
 if remaining<=0:raise RuntimeError("No operation time remains")
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 row={"label":label,"argv":argv,"pid":p.pid,"pgid":p.pid,"at":now()};commands.append(row);write(label+"-START.json",row)
 try:
  out,err=p.communicate(timeout=min(seconds,remaining));row.update(exitCode=p.returncode)
 except subprocess.TimeoutExpired:
  row["timedOut"]=True
  os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=min(2,max(.1,deadline-time.monotonic())))
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=min(2,max(.1,deadline-time.monotonic())))
  row.update(exitCode=p.returncode)
 row.update(endedAt=now(),stdout=out.decode(errors="replace"),stderr=err.decode(errors="replace"));write(label+"-RESULT.json",row)
 if row.get("timedOut"):raise RuntimeError(label+" timed out; no action retry")
 return row
def successful(label,argv,seconds=8):
 r=run(label,argv,seconds)
 if r["exitCode"]!=0:raise RuntimeError(label+" exited "+str(r["exitCode"]))
 return r["stdout"]
def retained():
 errors=[]
 for row in cfg["retainedFiles"]:
  p=old/row["path"]
  if not p.is_file() or p.stat().st_size!=row["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=row["sha256"]:errors.append(row["path"])
 if errors:raise RuntimeError("Retained Mac evidence mismatch: "+str(errors))
 return {"files":len(cfg["retainedFiles"]),"bytes":sum(x["bytes"] for x in cfg["retainedFiles"]),"mismatches":[]}
def inventory(label):
 d=json.loads(successful(label,["/usr/bin/xcrun","simctl","list","devices","--json"],12));found=[]
 for runtime,devices in d["devices"].items():
  for v in devices:
   if v["udid"]==UDID:found.append({**v,"runtime":runtime})
 return found
def resources(label):
 mem=successful(label+"-memory",["/usr/bin/memory_pressure","-Q"],5)
 sysc=successful(label+"-sysctl",["/usr/sbin/sysctl","-n","hw.memsize","kern.memorystatus_vm_pressure_level"],5).splitlines()
 pct=int(re.search(r"free percentage:\s*(\d+)%",mem).group(1));total=int(sysc[0]);pressure=int(sysc[1]);s=os.statvfs("/System/Volumes/Data")
 return {"at":now(),"availableDiskBytes":s.f_bavail*s.f_frsize,"memoryTotalBytes":total,"freePercent":pct,"estimatedAvailableRAMBytes":total*pct//100,"pressure":pressure,"RAMPercentageRounded":True}
outcome="REFUSED";deleteDispatched=False
try:
 assert os.geteuid()==501 and os.getegid()==20
 assert successful("bootstrap",["/bin/launchctl","managername"],5).strip()=="Aqua"
 assert hashlib.sha256((old/"DEVICE-OWNERSHIP.json").read_bytes()).hexdigest()==cfg["ownershipSHA256"]
 owner=json.loads((old/"DEVICE-OWNERSHIP.json").read_text());assert owner["owner"]=="/root/asana_quality_storage" and owner["udid"]==UDID
 assert hashlib.sha256((old/"RESULT.json").read_bytes()).hexdigest()==cfg["passSHA256"]
 assert json.loads((old/"RESULT.json").read_text())["outcome"]=="PASS"
 assert hashlib.sha256((old/"PHYSICAL-CLOSURE.json").read_bytes()).hexdigest()==cfg["closureSHA256"]
 physical=json.loads((old/"PHYSICAL-CLOSURE.json").read_text());assert physical["physicalClosureConfirmed"] is True
 retention=retained()
 for path in cfg["locks"]:
  f=open(path,"r+");fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 current=inventory("before-devices");assert len(current)==1
 device=current[0]
 for key in ("udid","name","runtime","deviceTypeIdentifier","lastUsedAt"):
  assert device.get(key)==physical["ownedDevice"].get(key),"Device identity or usage changed: "+key
 assert device["state"]=="Shutdown"
 devicePath=pathlib.Path("/Users/m1/Library/Developer/CoreSimulator/Devices")/UDID
 assert devicePath.is_dir() and not devicePath.is_symlink() and devicePath.stat().st_uid==501
 ps=successful("process-census",["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,args="],5)
 matches=[line for line in ps.splitlines() if UDID in line]
 assert not matches,"Existing device process use: "+str(matches)
 holders=run("exact-device-handles",["/usr/sbin/lsof","-n","-P","-F","pn","+D",str(devicePath)],15)
 assert holders["exitCode"]==1 and not holders["stdout"].strip() and not holders["stderr"].strip(),"Device handles present or handle observation unavailable"
 lease=pathlib.Path(physical["managedLease"]["path"])
 assert hashlib.sha256(lease.read_bytes()).hexdigest()==physical["managedLease"]["sha256"]
 assert json.loads(lease.read_text())["state"]=="finished"
 before=resources("entry")
 needDisk=cfg["ownNewBytes"]+cfg["peerNewBytes"]+cfg["operatingMarginBytes"];needRAM=cfg["ownRAMBytes"]+cfg["peerRAMBytes"]+cfg["operatingMarginRAMBytes"]
 producerRows=[]
 for line in ps.splitlines():
  parts=line.strip().split(None,4)
  if len(parts)==5 and (parts[0]=="76453" or any(x in parts[4] for x in ("/xcodebuild","/xctest","swift-frontend","Simulator.app"))):
   producerRows.append({"pid":int(parts[0]),"ppid":int(parts[1]),"pgid":int(parts[2]),"rssKiB":int(parts[3]),"executable":parts[4].split()[0]})
 pre={"at":now(),"device":device,"MacRetention":retention,"GCPAndGitRetention":cfg["retentionProof"],"currentDeviceProcessMatches":matches,"exactDeviceHandles":[],"knownCompetingProducerCensus":producerRows,"resources":before,"requiredDiskBytes":needDisk,"requiredRAMBytes":needRAM,"peerScope":cfg["peerScope"],"allOriginalLocksHeld":cfg["locks"]}
 write("PREFLIGHT.json",pre)
 assert before["pressure"] in (1,2) and before["availableDiskBytes"]>=needDisk and before["estimatedAvailableRAMBytes"]>=needRAM,"Fresh resource fit failed"
 write("DELETE-INTENT.json",{"at":now(),"udid":UDID,"command":["/usr/bin/xcrun","simctl","delete",UDID],"singleInvocation":True,"authority":cfg["authority"],"deviceDataBytesPreviouslyRecorded":physical["ownedDevice"]["dataPathSize"]})
 deleteDispatched=True;deleted=run("delete-exact-device",["/usr/bin/xcrun","simctl","delete",UDID],45)
 afterDevice=inventory("after-devices");after=resources("after")
 absent=not afterDevice and not devicePath.exists()
 assert deleted["exitCode"]==0 and absent,"Delete requires reconciliation; no retry"
 afterRetention=retained()
 write("RETENTION-AFTER.json",afterRetention)
 outcome="RETIRED"
 result={"outcome":outcome,"at":now(),"owner":"/root/asana_quality_storage","udid":UDID,"deleteDispatched":True,"deleteExitCode":deleted["exitCode"],"deviceAbsent":True,"deviceDirectoryAbsent":True,"before":before,"after":after,"observedDiskDeltaBytes":after["availableDiskBytes"]-before["availableDiskBytes"],"diskDeltaAttribution":"Shared-volume before/after difference; not exclusive deleted-byte attribution","retainedEvidence":afterRetention,"ownCommands":commands,"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"elapsedSeconds":time.monotonic()-started,"requiresExternalPhysicalClosure":True}
except Exception as exc:
 result={"outcome":"HANDOFF_REQUIRED" if deleteDispatched else "REFUSED","at":now(),"owner":"/root/asana_quality_storage","udid":UDID,"deleteDispatched":deleteDispatched,"error":type(exc).__name__+": "+str(exc),"ownCommands":commands,"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"elapsedSeconds":time.monotonic()-started,"requiresExternalPhysicalClosure":True}
finally:
 for f in locks:fcntl.flock(f.fileno(),fcntl.LOCK_UN);f.close()
 write("RESULT.json",result)
 print(json.dumps({k:v for k,v in result.items() if k!="ownCommands"}),flush=True)
sys.exit(0 if result["outcome"]=="RETIRED" else 1)
