"""NEW small direct Sentinel supervisor; original cc0d31 run_owned is imported unchanged."""
from pathlib import Path
import os,sys,time,json,hashlib,stat,socket,subprocess,re,base64,datetime,importlib.util,traceback
sys.dont_write_bytecode=True
PLAN=ROOT_FILL_PLAN
FILES=ROOT_FILL_OPAQUE_FILES
GRANT=ROOT_FILL_FRESH_GRANT
R=Path(PLAN['runRoot']);C=R/'control';W=R/'work';D=R/'fresh-restore'
START=time.monotonic();END=datetime.datetime.fromisoformat(GRANT['absoluteDeadlineUTC']).timestamp();ACTIVE=END-30
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def left(cap=5,work=True):
 r=(ACTIVE if work else END)-time.time();assert r>0,'Original deadline exhausted';return min(cap,r)
def md(args,t=4,work=True):
 timeout=left(t,work);q=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 stdout=q.stdout.encode();stderr=q.stderr.encode()
 limit=PLAN['metadataCapBytes'] if args==['/bin/ps','-axo','pid=,ppid=,pgid=,comm='] else 262144
 diagnostic={'command':args[0],'returncode':q.returncode,'stdoutBytes':len(stdout),'stderrBytes':len(stderr),'stdoutRowCount':len(q.stdout.splitlines()),'stdoutSHA256':hashlib.sha256(stdout).hexdigest(),'stderrSHA256':hashlib.sha256(stderr).hexdigest(),'limitBytes':limit}
 assert q.returncode==0 and len(stdout)+len(stderr)<=limit,diagnostic
 return q.stdout
def write(path,b):
 if not isinstance(b,bytes):b=(json.dumps(b,indent=2,sort_keys=True)+'\n').encode()
 assert len(b)<131072
 with path.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(path,501,20);os.chmod(path,0o600)
 return hashlib.sha256(b).hexdigest()
def sync():
 for p in [*C.iterdir(),*W.iterdir()]:
  if p.is_file() and not p.is_symlink():
   with p.open('rb') as f:os.fsync(f.fileno())
 for p in (R,C,W,D):
  fd=os.open(p,os.O_RDONLY)
  try:os.fsync(fd)
  finally:os.close(fd)
def parse_terminal(path,phase):
 values=[]
 for line in path.read_bytes().splitlines():
  try:x=json.loads(line)
  except ValueError:continue
  if isinstance(x,dict) and x.get('phase')==phase:values.append(x)
 assert len(values)==1
 return values[0]
assert os.getuid()==0 and sys.platform=='darwin' and socket.gethostname()==PLAN['host']
assert GRANT['rootAuthority']==PLAN['rootAuthority'] and GRANT['owner']==PLAN['owner']=='/root/apple_notes_sync'
assert GRANT['sourceReviewReference'] and GRANT['peerJoinReference'] and GRANT['rootAllocationConfirmed'] is True
assert GRANT['directProvider'] is True and GRANT['GCPWrites'] is False
assert 30<END-time.time()<=240 and time.time()<=datetime.datetime.fromisoformat(GRANT['startByUTC']).timestamp()
for k in ('peerAdditionalDiskBytes','peerAdditionalRAMBytes'):assert type(GRANT[k]) is int and GRANT[k]>=0
assert sha(PLAN['modulePath'])==PLAN['moduleSHA256'] and sha(PLAN['helperPath'])==PLAN['helperSHA256']
spec=importlib.util.spec_from_file_location('original_owned_core',PLAN['modulePath'])
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider['pid']==provider['pgid']
print(json.dumps({'phase':'DIRECT_PROVIDER_ENTRY','at':utc(),'identity':provider,'wholeDeadlineUTC':GRANT['absoluteDeadlineUTC'],'ownRAMBytes':PLAN['ownRAMBytes'],'ownNEWBytes':PLAN['ownNEWBytes']}),flush=True)
created=False;worker_rc=None;physical_rc=None;mac=None;error=None;records=[];natural_metadata=True
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-H','-u','m1']
try:
 assert not os.path.lexists(R) and R.parent.is_dir()
 for p in [R.parent,*R.parent.parents]:assert not stat.S_ISLNK(p.lstat().st_mode)
 assert R.parent.stat().st_uid==501
 assert md(pre+['/bin/launchctl','managername']).strip()=='Aqua'
 total=int(md(['/usr/sbin/sysctl','-n','hw.memsize']));pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
 report=md(['/usr/bin/memory_pressure','-Q'])
 match=re.search(r'System-wide memory free percentage:\s*(\d+)%',report);assert match
 available=total*int(match.group(1))//100
 v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 disk_need=PLAN['osDiskBytes']+PLAN['ordinaryDiskBytes']+PLAN['ownNEWBytes']+GRANT['peerAdditionalDiskBytes']
 ram_need=PLAN['osRAMBytes']+PLAN['ordinaryRAMBytes']+PLAN['ownRAMBytes']+GRANT['peerAdditionalRAMBytes']
 assert pressure<4 and free>=disk_need and available>=ram_need,('fresh capacity',free,disk_need,available,ram_need,pressure)
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines()
 heavy=[x for x in rows if Path(x.split(None,3)[-1]).name in ('xcodebuild','swift-frontend','swift-build','swift-package','xctest','clang','XCBBuildService','git-pack-objects','git-index-pack','git-repack')]
 assert not heavy,('Unjoined actual producer',heavy)
 assert time.time()<=datetime.datetime.fromisoformat(GRANT['startByUTC']).timestamp() and ACTIVE-time.time()>60
 for p in (R,C,W,D):p.mkdir(mode=0o700);os.chown(p,501,20)
 created=True
 decoded={}
 for name,row in FILES.items():
  assert name in ('WORKER.py','PHYSICAL.py')
  b=base64.b64decode(row['base64'],validate=True)
  assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
  write(C/name,b);decoded[name]=row['sha256']
 plan_sha=write(C/'PLAN.json',PLAN)
 write(R/'operation.lock',b'')
 s=(R/'operation.lock').lstat()
 ad=dict(GRANT,providerIdentity=provider,controlHashes=decoded,planSHA256=plan_sha,operationLockIdentity={'device':s.st_dev,'inode':s.st_ino},capacity={'at':utc(),'freeBytes':free,'requiredDiskBytes':disk_need,'availableRAMBytes':available,'requiredRAMBytes':ram_need,'pressure':pressure,'heavy':heavy})
 ad_sha=write(C/'ADMISSION.json',ad)
 assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
 write(C/'DIRECT-SUPERVISOR.actual.py',ACTUAL_SOURCE)
 m.EV=C
 sync()
 print(json.dumps({'phase':'ACTUAL_ADMISSION','at':utc(),'providerIdentity':provider,'runRoot':str(R),'admissionSHA256':ad_sha,'freeBytes':free,'availableRAMBytes':available,'wholeDeadlineUTC':GRANT['absoluteDeadlineUTC']}),flush=True)
 wait=ACTIVE-time.time()-20;assert wait>0
 try:
  worker_rc,closed=m.run_owned(pre+['/usr/bin/env','PYTHONDONTWRITEBYTECODE=1','/usr/bin/python3',str(C/'WORKER.py'),str(R)],R,dict(os.environ,PYTHONDONTWRITEBYTECODE='1',LC_ALL='C',TZ='UTC'),timeout=wait,phase='offload-worker')
 except BaseException as e:error=type(e).__name__+': '+str(e)[:1500]
 try:
  sync()
  write(C/'WORKER-TRANSPORT-RESULT.json',{'at':utc(),'workerNaturalExit':worker_rc,'error':error,'physicalPending':True})
 except BaseException as e:error=(error or '')+'; transport persistence: '+type(e).__name__+': '+str(e)[:700]
 # This independent closure is in the persisted provider script, never awaiting a model turn.
 remaining=END-time.time();assert remaining>25
 physical_wait=min(15,remaining-24);assert physical_wait>0
 try:
  physical_rc,closed=m.run_owned(pre+['/usr/bin/env','PYTHONDONTWRITEBYTECODE=1','/usr/bin/python3',str(C/'PHYSICAL.py'),str(R),plan_sha,ad_sha],R,dict(os.environ,PYTHONDONTWRITEBYTECODE='1',LC_ALL='C',TZ='UTC'),timeout=physical_wait,phase='independent-physical')
 except BaseException as e:error=(error or '')+'; physical: '+type(e).__name__+': '+str(e)[:1000]
 try:sync()
 except BaseException as e:error=(error or '')+'; physical sync: '+type(e).__name__+': '+str(e)[:700]
 if (C/'PHYSICAL.mac.json').is_file():mac=json.loads((C/'PHYSICAL.mac.json').read_bytes())
 # Confirm the independent physical helper itself has also actually returned.
 known=set();groups=set()
 for name in ('offload-worker','independent-physical'):
  p=C/('PROCESS-'+name+'.json');z=C/('OWNED-PHASE-EXIT-'+name+'.json')
  if p.is_file() and z.is_file():
   a=json.loads(p.read_bytes());b=json.loads(z.read_bytes());x=a['identity']
   assert x==b['identity'] and b['childReaped'] and b['ownedGroupClosed']
   known.add(x['pid']);groups.add(x['pgid'])
  else:raise RuntimeError('Incomplete owned controller inventory: '+name)
 if mac:
  known.update(mac.get('recordedPIDs',[]));groups.update(mac.get('recordedPGIDs',[]))
 for i in range(2):
  rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],t=left(3,False),work=False).splitlines()
  matched=[]
  for line in rows:
   f=line.split(None,3)
   if len(f)==4 and (int(f[0]) in known or int(f[2]) in groups):matched.append(line)
  records.append({'at':utc(),'remainingOwnedRows':matched});assert not matched
  if i==0:assert left(1,False)>.6;time.sleep(.6)
except BaseException as e:
 error=(error+'; ' if error else '')+type(e).__name__+': '+str(e)[:1500]
 if isinstance(e,subprocess.TimeoutExpired):natural_metadata=False
full=created and physical_rc==0 and mac and mac.get('outcome')=='FULL_RECORDED_WORKER_RETURN' and len(records)==2 and all(not x['remainingOwnedRows'] for x in records) and natural_metadata and time.time()<=END
result={'at':utc(),'outcome':'FULL_RECORDED_CHILD_RETURN_PENDING_PROVIDER' if full else 'HANDOFF_REQUIRED','providerIdentity':provider,'providerNaturalTerminalRequired':True,'workerNaturalExit':worker_rc,'independentPhysicalNaturalExit':physical_rc,'macPhysicalSHA256':sha(C/'PHYSICAL.mac.json') if created and (C/'PHYSICAL.mac.json').is_file() else None,'independentAndWorkerObservations':records,'withinOriginalWholeDeadline':time.time()<=END,'elapsedSeconds':time.monotonic()-START,'error':error,'sourceDeleted':False,'GCPWrites':False,'automaticRetry':False,'automaticSuccessor':False}
if created:
 try:full_sha=write(C/'PHYSICAL-CLOSURE.json',result);sync()
 except BaseException as e:full=False;full_sha=None;result['persistenceError']=repr(e)
else:full_sha=None
success=bool(full and worker_rc==0 and mac.get('payloadAcceptance') is True and not error)
print(json.dumps({'phase':'DIRECT_PROVIDER_TERMINAL','at':utc(),'status':'PASS' if success else 'FAILED_OR_HANDOFF_REQUIRED','physical':result,'physicalSHA256':full_sha,'runRoot':str(R),'workerResultPath':str(W/'RESULT.json') if created else None}),flush=True)
sys.exit(0 if success else 1)
