"""NEW PACK root entry; derived from the reviewed root-to-Aqua finite file envelope."""
import os,sys,pathlib,json,hashlib,base64,socket,datetime as dt,time,stat,subprocess,signal,shutil,fcntl
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_FILES
if os.getpgrp()!=os.getpid():os.setsid()
entry={'phase':'PACK_ROOT_ENTRY','pid':os.getpid(),'pgid':os.getpgrp(),'at':dt.datetime.now(dt.timezone.utc).isoformat(),'commands':[],'lockPaths':[],'controlCreated':False}
print(json.dumps(entry),file=sys.stderr,flush=True)
ctrl=None
def probe(argv,cap=3):
 timeout=min(cap,end-time.time()-30);assert timeout>0,'Original active deadline expired before probe'
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 row={'pid':p.pid,'pgid':p.pid,'tool':argv[0]};entry['commands'].append(row)
 try:o,e=p.communicate(timeout=timeout)
 except BaseException:
  for sig,t in [(signal.SIGTERM,1),(signal.SIGKILL,1)]:
   if p.poll() is not None:break
   try:os.killpg(p.pid,sig)
   except ProcessLookupError:pass
   try:p.wait(timeout=t)
   except subprocess.TimeoutExpired:pass
  raise
 row['exit']=p.returncode
 assert p.returncode==0 and len(o.encode())<=1048576 and len(e.encode())<=65536
 return o
def ordinary(p,directory=False):
 p=pathlib.Path(p)
 for q in [p,*p.parents]:
  s=q.lstat();assert not stat.S_ISLNK(s.st_mode)
  if q!=p:assert stat.S_ISDIR(s.st_mode)
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)
 assert (s.st_uid,s.st_gid)==(501,20)
 return s
try:
 name='PACK-SUPERVISOR-PLAN.json'
 raw=base64.b64decode(FILES[name]['base64'],validate=True)
 assert hashlib.sha256(raw).hexdigest()==AD['planSHA256']
 plan=json.loads(raw);cfg=plan['hosts']['pack'];base=pathlib.Path(cfg['root'])
 assert os.getuid()==0 and socket.gethostname()==cfg['hostname']
 assert AD['rootAllocationConfirmed'] is True and AD['owner']=='/root/apple_notes_sync'
 assert AD['sourceSHA']==plan['sourceSHA'] and AD['rootAdmissionReference'] and AD['role']=='pack'
 end=dt.datetime.fromisoformat(AD['absoluteDeadlineUTC']).timestamp()
 assert 30<end-time.time()<=180 and dt.datetime.now(dt.timezone.utc)<=dt.datetime.fromisoformat(AD['startByUTC'])
 ordinary(base,True);ctrl=pathlib.Path(plan['controlRoot'])
 assert ctrl.parent==base and not os.path.lexists(ctrl) and not os.path.lexists(plan['packetRoot'])
 assert AD['operatingDiskMarginBytes']>=plan['operatingDiskMarginBytes'] and AD['operatingRAMMarginBytes']>=plan['operatingRAMMarginBytes']
 assert AD['currentPeerEvidenceReference'] and isinstance(AD['joinedProducerPIDs'],list)
 free=shutil.disk_usage(base).free
 assert free>=AD['operatingDiskMarginBytes']+AD['peerAdditionalBudgetBytes']+134217728
 pressure=int(probe(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 mem=probe(['/usr/bin/memory_pressure','-Q']);import re
 percent=int(re.search(r'free percentage:\s*(\d+)%',mem).group(1))
 hw=int(probe(['/usr/sbin/sysctl','-n','hw.memsize']).strip())
 assert pressure==1 and hw*percent//100>=AD['operatingRAMMarginBytes']+AD['peerAdditionalRAMBytes']+268435456
 rows=probe(['/bin/ps','-axo','pid=,comm=']).splitlines()
 names={'xcodebuild','swift-frontend','swiftc','clang','xctest'}
 producers=[int(x.split(None,1)[0]) for x in rows if len(x.split(None,1))==2 and pathlib.Path(x.split(None,1)[1]).name in names]
 assert all(x in AD['joinedProducerPIDs'] for x in producers)
 lease=plan['finishedArchiveLease'];lp=pathlib.Path(lease['path']);ordinary(lp)
 assert hashlib.sha256(lp.read_bytes()).hexdigest()==lease['sha256']
 lj=json.loads(lp.read_bytes());assert lj['state']=='finished' and lj['exit_code']==0 and lj['job_key']==plan['archiveJobKey'] and lj['workspace']==plan['sourcePath']
 assert isinstance(plan['archiveLocks'],list) and len(plan['archiveLocks'])>=2
 for p in plan['archiveLocks']:
  ordinary(p)
  with pathlib.Path(p).open('rb') as f:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN)
  entry['lockPaths'].append(p)
 expected={plan['controllerFile']:plan['controllerSHA256'],'finite_observer.py':plan['observerSHA256'],
 'PACK-LAUNCHER.py':plan['launcherSHA256'],name:AD['planSHA256'],
 'PACK-UNSIGNED-ARCHIVE.py':plan['workerSHA256'],'PACK-PLAN.json':plan['workerPlanSHA256']}
 assert set(FILES)==set(expected)
 data={}
 for n,row in FILES.items():
  b=base64.b64decode(row['base64'],validate=True)
  assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==expected[n];data[n]=b
 assert sum(map(len,data.values()))<131072 and end-time.time()>30
 ctrl.mkdir(mode=0o700);os.chown(ctrl,501,20);entry['controlCreated']=True
 for n,b in data.items():
  p=ctrl/n
  with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  os.chmod(p,0o644);os.chown(p,501,20)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==expected[n]
 for n,v in [('ADMISSION.actual.json',AD),('ROOT-ENTRY.json',entry)]:
  with (ctrl/n).open('x') as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
  os.chown(ctrl/n,501,20)
 assert end-time.time()>30
 os.execv('/usr/bin/python3',['/usr/bin/python3',str(ctrl/'PACK-LAUNCHER.py'),str(ctrl/name),str(ctrl/'ADMISSION.actual.json')])
except BaseException as exc:
 entry.update(phase='PACK_PRELAUNCH_REFUSAL',endedAt=dt.datetime.now(dt.timezone.utc).isoformat(),error=type(exc).__name__+': '+str(exc),appLaunches=0,workerDispatched=False)
 print(json.dumps(entry),file=sys.stderr,flush=True)
 raise
