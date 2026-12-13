from pathlib import Path
import os,sys,json,base64,hashlib,subprocess,datetime,time,shutil,signal
R=Path("/mnt/development/projects/notebook-ios1102-release-3ffe18bd")
P=R/"Documentation/QA/Stable-Release-1102-iOS-20261211-3ffe18bd/mac1-qualified-source-route-02"
E=Path("/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-mac1-qualifier-control-stage-01")
assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=R,text=True).strip()=="afe80cbafb3bd4a28891235ba13a4da794be1336"
assert not subprocess.check_output(["git","status","--porcelain"],cwd=R,text=True)
assert not E.exists()
assert shutil.disk_usage(R).free>=128*1024*1024
H=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc)
started=now();absolute=started+datetime.timedelta(seconds=60)
files=[]
for f in sorted((P/"callback-qualification").rglob("*")):
 if not f.is_file():continue
 assert not f.is_symlink()
 b=f.read_bytes();files.append({"path":str(f.relative_to(P)),"bytes":len(b),"sha256":H(b),"data":base64.b64encode(b).decode()})
assert len(files)==8 and sum(x["bytes"] for x in files)==75555
payload={"files":files,"absoluteDeadlineUTC":absolute.isoformat(),"owner":"/root/asana_quality_storage","sourceCommit":"afe80cbafb3bd4a28891235ba13a4da794be1336","rootGrant":"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-mac1-qualifier-entry-preparation/STAGE-ACTUAL-ROOT-GRANT.json#sha256=8b45b3a5f9c25029e455b1a19641b467105d9247de19c9cd26f7fb040ad5f8ef","target":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/control-callback-qualification-mac1-02"}
assert payload["rootGrant"] != "ROOT_FILL_FRESH_STAGE_GRANT", "Fresh root stage admission is unbound"
payload["priorReceipts"]=[{'path': '/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-bft-mac1-02/RESULT.json', 'sha256': 'b0f5583fa9ea222c6c359a533f1dabc892969efa719245eedeaea5d82df2eb1b'}, {'path': '/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-bft-mac1-02/PHYSICAL-CLOSURE.json', 'sha256': '07b464b96245bf3af418aa284b1f564183e8bb78941b526e62830c33b0c987ca'}, {'path': '/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-static-five-read-01/RESULT.json', 'sha256': 'f2c4e7dfcb61858ae3070afe947a6bdb19c68a40de8411fa2faa8d9fb61bb06d'}, {'path': '/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-static-five-read-01/PHYSICAL-CLOSURE.json', 'sha256': 'b0d3c7066a095a6c3cf7e68286d206bde81e3b8f6720865dff338162460b0612'}, {'path': '/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-static-five-read-01/STATIC-LINK-READONLY.json', 'sha256': '38734df36aa99923828eb241c052a6721e19cadb5a4b405bd9cb3e1cecaa534b'}]
worker=r'''
from pathlib import Path
import os,sys,json,time,datetime,hashlib,base64,stat,subprocess,socket,fcntl,types,traceback
sys.dont_write_bytecode=True
P=PAYLOAD
H=lambda b:hashlib.sha256(b).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc)
absolute=datetime.datetime.fromisoformat(P["absoluteDeadlineUTC"])
deadline=time.monotonic()+(absolute-now()).total_seconds()
active=deadline-20
root=Path(P["target"]);base=root.parent
result={"at":now().isoformat(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"owner":P["owner"],"sourceCommit":P["sourceCommit"],"outcome":"NOT_RUN","controlFilesOnly":True,"sourceCacheBuildNativeInvoked":False}
locks=[];created=False
def remaining(cap=5):
 left=active-time.monotonic()
 assert left>0,"Control-stage active deadline"
 return min(cap,left)
def run(argv,cap=5):
 p=subprocess.run(argv,capture_output=True,text=True,timeout=remaining(cap))
 assert p.returncode==0,(argv[0],p.returncode,p.stderr[-200:])
 return p.stdout
def safe_directory(path,owner=False):
 s=path.lstat()
 assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode),str(path)
 if owner:assert (s.st_uid,s.st_gid)==(501,20) and not(stat.S_IMODE(s.st_mode)&0o022),str(path)
 return s
def write_exclusive(path,data,mode=0o644):
 remaining()
 fd=os.open(str(path),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:
  with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 except BaseException:raise
 s=path.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and (s.st_uid,s.st_gid)==(501,20)
 assert stat.S_IMODE(s.st_mode)==mode and path.read_bytes()==data
 return {"path":str(path.relative_to(root)),"bytes":len(data),"sha256":H(data),"mode":oct(mode),"uid":s.st_uid,"gid":s.st_gid,"device":s.st_dev,"inode":s.st_ino,"nlink":s.st_nlink}
try:
 assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==501 and os.getgid()==20
 assert run(["/bin/launchctl","managername"]).strip()=="Aqua"
 current=Path("/")
 for part in base.parts[1:]:
  current=current/part;safe_directory(current,owner=str(current).startswith("/Users/m1/"))
 assert not os.path.lexists(root),"Stage namespace already exists"
 for item in P["priorReceipts"]:
  remaining();q=Path(item["path"]);s=q.lstat()
  assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and s.st_nlink==1
  assert H(q.read_bytes())==item["sha256"],"Prior failed invocation/physical/diagnosis receipt changed"
 obs=next(x for x in P["files"] if x["path"]=="callback-qualification/finite_observer.py")
 raw=base64.b64decode(obs["data"]);assert H(raw)=="e1212ea95125d8538085ada29aecbc775a4f58bb1c2fc6e4b65e6a4e19aa88f5"
 m=types.ModuleType("existing_finite_observer");exec(compile(raw,"existing_finite_observer","exec"),m.__dict__)
 memory=m.memory_observation(deadline=min(active,time.monotonic()+6))
 v=os.statvfs("/System/Volumes/Data");free=v.f_bavail*v.f_frsize
 fit=m.require_resource_fit({"ownRAMForecastBytes":268435456,"newDiskEstimateBytes":16777216,"operatingMarginBytes":4294967296},{"peerAdditionalRAMBytes":2147483648,"peerAdditionalBudgetBytes":536870912},memory,free)
 result.update(memory=memory,freeBytesBefore=free,resourceFit=fit)
 census={}
 for name in ["xcodebuild","swift-build","swiftc","swift-frontend","clang"]:
  p=subprocess.run(["/usr/bin/pgrep","-x",name],capture_output=True,text=True,timeout=remaining())
  assert p.returncode in (0,1) and not p.stderr,"Producer census unavailable"
  ids=[int(x) for x in p.stdout.split()]
  assert (p.returncode==0)==bool(ids)
  census[name]=ids
 assert not any(census.values()),"Unjoined producer present"
 result["producerCensus"]=census
 for lock in ["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock"]:
  q=Path(lock);s=q.lstat()
  assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_uid==501
  f=q.open("rb");fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);locks.append(f)
 remaining();os.mkdir(root,0o700);created=True
 for name in ["callback-qualification"]:os.mkdir(root/name,0o700)
 entries=[]
 for item in P["files"]:
  rel=Path(item["path"]);assert not rel.is_absolute() and ".." not in rel.parts and len(rel.parts)<=2
  data=base64.b64decode(item["data"]);assert len(data)==item["bytes"] and H(data)==item["sha256"]
  entries.append(write_exclusive(root/rel,data))
 assert sum(x["bytes"] for x in entries)==75555
 for row in entries:assert H((root/row["path"]).read_bytes())==row["sha256"]
 result.update(outcome="PASS",files=entries,logicalBytes=75555,allocatedBytes=sum((root/x["path"]).stat().st_blocks*512 for x in entries),callbackInvocations=0)
except BaseException as e:
 result.update(outcome="FAILED",error=str(e),traceback=traceback.format_exc())
finally:
 for f in locks:fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result.update(endedAt=now().isoformat(),ownPeakRSSBytes=__import__("resource").getrusage(__import__("resource").RUSAGE_SELF).ru_maxrss)
 if created:
  b=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
  remaining();write_exclusive(root/"STAGE-RESULT.json",b)
 print(json.dumps(result,sort_keys=True),flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
'''.replace("PAYLOAD",repr(payload),1)
outer=r'''
import os,sys,json,time,datetime,subprocess,signal,fcntl,stat,hashlib
from pathlib import Path
WORKER=WORKER_LITERAL
TARGET=TARGET_LITERAL
ABS=ABS_LITERAL
absolute=datetime.datetime.fromisoformat(ABS)
now=lambda:datetime.datetime.now(datetime.timezone.utc)
assert os.getuid()==0
command=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/python3","-B","-"]
p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
print(json.dumps({"state":"CONTROL_STAGE_ENTERED","at":now().isoformat(),"supervisorPID":os.getpid(),"supervisorPGID":os.getpgrp(),"childPID":p.pid,"childPGID":p.pid,"absoluteDeadlineUTC":ABS}),flush=True)
try:
 out,err=p.communicate(WORKER,timeout=max(1,(absolute-now()).total_seconds()-12))
except subprocess.TimeoutExpired:
 os.killpg(p.pid,signal.SIGTERM)
 try:out,err=p.communicate(timeout=min(3,max(.1,(absolute-now()).total_seconds()-8)))
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=2)
print(json.dumps({"state":"CONTROL_STAGE_TERMINAL","at":now().isoformat(),"exitCode":p.returncode,"stdout":out,"stderr":err}),flush=True)
result=None
try:result=json.loads(out.strip().splitlines()[-1])
except BaseException:pass
pids={p.pid};groups={p.pid}
if result:
 pids.add(result["controllerPID"]);groups.add(result["controllerPGID"])
def absent(pid,group=False):
 try:
  (os.killpg if group else os.kill)(pid,0);return False
 except ProcessLookupError:return True
samples=[]
for i in range(2):
 assert now()<absolute
 samples.append({"at":now().isoformat(),"pids":[{"pid":x,"absent":absent(x)} for x in sorted(pids)],"groups":[{"pgid":x,"absent":absent(x,True)} for x in sorted(groups)]})
 if i==0:time.sleep(.5)
free_locks=[]
for name in ["/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock"]:
 with open(name,"rb") as f:
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN)
 free_locks.append(name)
full=all(row["absent"] for s in samples for key in ["pids","groups"] for row in s[key])
v=os.statvfs("/System/Volumes/Data")
receipt={"state":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","at":now().isoformat(),"samples":samples,"existingLocksFree":free_locks,"workerExitCode":p.returncode,"controlStageResultSHA256":None,"sourceCacheBuildNativeInvoked":False,"freeBytes":v.f_bavail*v.f_frsize,"supervisorPID":os.getpid(),"supervisorPGID":os.getpgrp(),"requiresSSHAndProviderTerminal":True}
target=Path(TARGET)
if (target/"STAGE-RESULT.json").is_file():
 receipt["controlStageResultSHA256"]=hashlib.sha256((target/"STAGE-RESULT.json").read_bytes()).hexdigest()
 b=(json.dumps(receipt,indent=2,sort_keys=True)+"\n").encode()
 fd=os.open(str(target/"STAGE-PHYSICAL-CLOSURE.json"),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(target/"STAGE-PHYSICAL-CLOSURE.json",501,20)
 receipt["physicalFileSHA256"]=hashlib.sha256(b).hexdigest()
print(json.dumps({"state":"CONTROL_STAGE_PHYSICAL","receipt":receipt}),flush=True)
sys.exit(0 if full and p.returncode==0 else 1)
'''.replace("WORKER_LITERAL",repr(worker),1).replace("TARGET_LITERAL",repr(payload["target"]),1).replace("ABS_LITERAL",repr(absolute.isoformat()),1)
E.mkdir()
def write(name,obj):
 b=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
 with (E/name).open("xb") as f:f.write(b)
 return H(b)
entry={"at":started.isoformat(),"gcpPID":os.getpid(),"gcpPGID":os.getpgrp(),"sourceCommit":payload["sourceCommit"],"absoluteDeadlineUTC":absolute.isoformat(),"target":payload["target"],"wholeSeconds":60,"activeSeconds":40,"closureSeconds":20,"ownRAMBytes":268435456,"ownDiskBytes":16777216,"rootGrant":payload["rootGrant"]}
write("ENTRY.json",entry)
ssh=["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8","scaleway-mac","sudo -n /usr/bin/python3 -B -"]
p=subprocess.Popen(ssh,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
write("SSH-ENTRY.json",{"at":now().isoformat(),"pid":p.pid,"pgid":p.pid})
print(json.dumps({"entry":entry,"sshPID":p.pid,"sshPGID":p.pid}),flush=True)
try:out,err=p.communicate(outer,timeout=max(1,(absolute-now()).total_seconds()-2))
except subprocess.TimeoutExpired:
 os.killpg(p.pid,signal.SIGTERM)
 try:out,err=p.communicate(timeout=1)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=1)
(E/"SSH-STDOUT.jsonl").write_text(out);(E/"SSH-STDERR.log").write_text(err)
records=[]
for line in out.splitlines():
 try:records.append(json.loads(line))
 except ValueError:pass
stage=next((x for x in records if x.get("state")=="CONTROL_STAGE_TERMINAL"),None)
physical=next((x for x in records if x.get("state")=="CONTROL_STAGE_PHYSICAL"),None)
if stage:
 child=json.loads(stage["stdout"].strip().splitlines()[-1])
 write("MAC-STAGE-RESULT.json",child)
if physical:write("MAC-STAGE-PHYSICAL.json",physical["receipt"])
def absent(pid,group=False):
 try:(os.killpg if group else os.kill)(pid,0);return False
 except ProcessLookupError:return True
samples=[]
for i in range(2):
 samples.append({"at":now().isoformat(),"sshPIDAbsent":absent(p.pid),"sshPGIDAbsent":absent(p.pid,True)})
 if i==0:time.sleep(.5)
success=p.returncode==0 and physical and physical["receipt"]["state"]=="FULL_RECORDED_CHILD_RETURN" and all(x["sshPIDAbsent"] and x["sshPGIDAbsent"] for x in samples)
r={"outcome":"PASS_WITH_RECORDED_RETURN" if success else "FAILED_OR_HANDOFF_REQUIRED","at":now().isoformat(),"sshExit":p.returncode,"samples":samples,"macRecords":records,"requiresProviderNaturalTerminal":True,"actualCallbackOrBuildInvocations":0}
h=write("RESULT.json",r)
print(json.dumps({"evidence":str(E),"outcome":r["outcome"],"resultSHA256":h,"macResult":physical["receipt"]["controlStageResultSHA256"] if physical else None,"macFull":physical["receipt"].get("physicalFileSHA256") if physical else None,"freeGCP":shutil.disk_usage(R).free}),flush=True)
sys.exit(0 if success else 1)
