"""NEW PACK supervisor, using the reviewed finite observer and owned-process closure mechanics."""
from pathlib import Path
import os,sys,json,time,datetime as dt,hashlib,stat,socket,subprocess,signal,fcntl,resource,shutil
from finite_observer import bounded_timeout,memory_observation,observe_groups
planpath,adpath=map(Path,sys.argv[1:3])
plan=json.loads(planpath.read_bytes());ad=json.loads(adpath.read_bytes());ctrl=planpath.parent
now=lambda:dt.datetime.now(dt.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
end=dt.datetime.fromisoformat(ad['absoluteDeadlineUTC']).timestamp()
active=end-30
assert plan['schema']=='NotebookUnsignedArchivePackSupervisor.v1'
assert plan['owner']==ad['owner']=='/root/apple_notes_sync'
assert ad['rootAllocationConfirmed'] is True and ad['rootAdmissionReference']
assert ad['role']=='pack' and ad['planSHA256']==sha(planpath)
assert plan['controllerSHA256']==sha(__file__)
assert plan['observerSHA256']==sha(ctrl/'finite_observer.py')
assert plan['workerSHA256']==sha(ctrl/'PACK-UNSIGNED-ARCHIVE.py')
assert plan['workerPlanSHA256']==sha(ctrl/'PACK-PLAN.json')
assert os.getuid()==501 and os.environ.get('HOME')=='/Users/m1'
assert socket.gethostname()==plan['hostname']
assert dt.datetime.now(dt.timezone.utc)<=dt.datetime.fromisoformat(ad['startByUTC'])
assert 30<end-time.time()<=180 and plan['wholeSeconds']==180 and plan['workSeconds']==150
assert plan['ownNewDiskBytes']==134217728 and plan['ownRAMBytes']==268435456
assert ad['receiverBudgetBytes']==plan['receiverBudgetBytes']==268435456
packetroot=Path(plan['packetRoot']);locks=[];commands=[];proc=None;worker=None;workerraw=None
result={'outcome':'FAILED_OR_UNCERTAIN','sourceSHA':plan['sourceSHA'],'owner':plan['owner'],
 'startedAt':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),
 'commands':commands,'lockPaths':[],'workerDispatched':False,'automaticRetry':False,
 'appLaunches':0,'signingOrExport':False,'physicalClosureRequired':True}
def left(cap=3,closing=False):
 n=min(cap,(end-20 if closing else active)-time.time())
 assert n>0,'Original PACK supervisor deadline exhausted'
 return n
def save(name,j):
 b=(json.dumps(j,indent=2)+'\n').encode();assert len(b)<=2097152
 with (ctrl/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def ordinary(p,directory=False):
 p=Path(p)
 for q in [p,*p.parents]:
  s=q.lstat();assert not stat.S_ISLNK(s.st_mode)
  if q!=p:assert stat.S_ISDIR(s.st_mode)
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)
 assert (s.st_uid,s.st_gid)==(501,20)
 return s
def stop(p):
 actions=[]
 for sig,cap in [(signal.SIGTERM,3),(signal.SIGKILL,2)]:
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig);actions.append(sig.name)
  except ProcessLookupError:pass
  try:p.wait(timeout=left(cap,True))
  except (subprocess.TimeoutExpired,AssertionError):pass
 return {'pid':p.pid,'pgid':p.pid,'exit':p.poll(),'signals':actions}
def command(argv,cap=3):
 timeout=left(cap)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 rec={'pid':p.pid,'pgid':p.pid,'tool':argv[0]};commands.append(rec)
 try:o,e=p.communicate(timeout=timeout)
 except BaseException:
  rec['termination']=stop(p);raise
 rec['exit']=p.returncode
 assert p.returncode==0 and len(o.encode())<=1048576 and len(e.encode())<=65536
 return o
def allocated():
 total=0
 for base in (ctrl,packetroot):
  if not os.path.lexists(base):continue
  for p in [base,*base.rglob('*')]:
   left(1);total+=p.lstat().st_blocks*512
 return total
def collect_worker():
 global worker,workerraw
 if proc is None:return
 rp=packetroot/'RESULT.json'
 if os.path.lexists(rp):
  ordinary(rp);assert rp.stat().st_size<=2097152
  workerraw=rp.read_bytes();w=json.loads(workerraw)
  assert w['controllerPID']==proc.pid and w['controllerPGID']==proc.pid
  worker=w;result['workerResultPath']=str(rp);result['workerResultSHA256']=hashlib.sha256(workerraw).hexdigest()
 else:
  raw=(ctrl/'PACK-STDOUT.log').read_bytes()
  assert len(raw)<=1048576
  rows=[]
  for line in raw.splitlines():
   try:r=json.loads(line)
   except (UnicodeDecodeError,json.JSONDecodeError):continue
   if r.get('controllerPID')==proc.pid:rows.append(r)
  if len(rows)==1:worker=rows[0]
 if worker is not None:result['worker']=worker
try:
 assert command(['/bin/launchctl','managername']).strip()=='Aqua'
 assert not os.path.lexists(packetroot) and not os.path.lexists(ctrl/'PACK-ADMISSION.json')
 for key in ('peerAdditionalBudgetBytes','peerAdditionalRAMBytes','operatingDiskMarginBytes','operatingRAMMarginBytes'):
  assert type(ad[key]) is int and ad[key]>=0
 assert ad['operatingDiskMarginBytes']>=plan['operatingDiskMarginBytes']
 assert ad['operatingRAMMarginBytes']>=plan['operatingRAMMarginBytes']
 assert isinstance(ad['joinedProducerPIDs'],list) and ad['currentPeerEvidenceReference']
 fresh=memory_observation(deadline=time.monotonic()+left(6))
 hw=int(command(['/usr/sbin/sysctl','-n','hw.memsize']))
 disk=shutil.disk_usage(packetroot.parent).free
 needdisk=ad['operatingDiskMarginBytes']+ad['peerAdditionalBudgetBytes']+plan['ownNewDiskBytes']
 needram=ad['operatingRAMMarginBytes']+ad['peerAdditionalRAMBytes']+plan['ownRAMBytes']
 assert fresh['available'] and fresh['pressure']==1 and disk>=needdisk
 assert hw*fresh['freePercent']//100>=needram
 rows=command(['/bin/ps','-axo','pid=,comm=']).splitlines()
 names={'xcodebuild','swift-frontend','swiftc','clang','xctest'}
 producers=[{'pid':int(x.split(None,1)[0]),'executable':x.split(None,1)[1]} for x in rows if len(x.split(None,1))==2 and Path(x.split(None,1)[1]).name in names]
 assert all(x['pid'] in ad['joinedProducerPIDs'] for x in producers),('Unjoined producer',producers)
 assert isinstance(plan['archiveLocks'],list) and len(plan['archiveLocks'])>=2
 for path in plan['archiveLocks']:
  p=Path(path);ordinary(p)
  f=p.open('rb');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f);result['lockPaths'].append(path)
 lease=plan['finishedArchiveLease'];lp=Path(lease['path']);ordinary(lp)
 assert sha(lp)==lease['sha256']
 lj=json.loads(lp.read_bytes());assert lj['state']=='finished' and lj['exit_code']==0
 assert lj['workspace']==plan['sourcePath'] and lj['job_key']==plan['archiveJobKey']
 result['leasePath']=str(lp);result['leaseSHA256']=lease['sha256']
 save('FRESH-ADMISSION.json',{'at':now(),'freeBytes':disk,'memory':fresh,'requiredDiskBytes':needdisk,'requiredRAMBytes':needram,'producers':producers,'lockPaths':result['lockPaths'],'finishedLeaseSHA256':lease['sha256'],'peerReference':ad['currentPeerEvidenceReference']})
 worker_stop=min(active-8,time.time()+150)
 assert worker_stop-time.time()>5
 wa={'rootGranted':True,'owner':plan['owner'],'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a',
 'rootAdmissionReference':ad['rootAdmissionReference'],'planSHA256':plan['workerPlanSHA256'],
 'controllerSHA256':plan['workerSHA256'],'issuedAtUTC':ad['at'],'startByUTC':ad['startByUTC'],
 'latestWholeStopUTC':dt.datetime.fromtimestamp(worker_stop+30,dt.timezone.utc).isoformat(),
 'wholeSeconds':180,'workSeconds':150,'ownNewDiskBytes':134217728,'ownRAMBytes':268435456,
 'receiverBudgetBytes':plan['receiverBudgetBytes'],
 'osDiskBytes':ad['operatingDiskMarginBytes'],'osRAMBytes':ad['operatingRAMMarginBytes'],
 'peerDiskBytes':ad['peerAdditionalBudgetBytes'],'peerRAMBytes':ad['peerAdditionalRAMBytes'],
 'noUnreconciledWriter':True}
 save('PACK-ADMISSION.json',wa)
 code="import sys,signal,time,runpy,subprocess\np=sys.argv[1];deadline=float(sys.argv[2])\ndef expired(*a):raise subprocess.TimeoutExpired('Original PACK active deadline',150)\nsignal.signal(signal.SIGALRM,expired);signal.signal(signal.SIGTERM,expired)\nsignal.setitimer(signal.ITIMER_REAL,max(.01,deadline-time.time()))\nsys.argv=[p]\nrunpy.run_path(p,run_name='__main__')\n"
 argv=['/usr/bin/python3','-c',code,str(ctrl/'PACK-UNSIGNED-ARCHIVE.py'),str(worker_stop)]
 save('ONE-PACK-INTENT.json',{'at':now(),'workerSHA256':plan['workerSHA256'],'argv':argv,'rootReference':ad['rootAdmissionReference'],'workDeadlineUTC':dt.datetime.fromtimestamp(worker_stop,dt.timezone.utc).isoformat(),'automaticRetry':False})
 with (ctrl/'PACK-STDOUT.log').open('xb') as so,(ctrl/'PACK-STDERR.log').open('xb') as se:
  left(1);assert time.time()<worker_stop,'Original worker active deadline expired before dispatch'
  proc=subprocess.Popen(argv,stdout=so,stderr=se,start_new_session=True)
  result.update(workerDispatched=True,workerPID=proc.pid,workerPGID=proc.pid)
  save('PACK-PROCESS.json',{'pid':proc.pid,'pgid':proc.pid,'at':now(),'workerSHA256':plan['workerSHA256']})
  print(json.dumps({'phase':'PACK_ENTERED','pid':proc.pid,'pgid':proc.pid,'at':now(),'deadlineUTC':wa['latestWholeStopUTC']}),file=sys.stderr,flush=True)
  while proc.poll() is None:
   left(1);assert time.time()<worker_stop+4,'Worker did not close after its original active deadline'
   root_entry=json.loads((ctrl/'ROOT-ENTRY.json').read_bytes())
   assert root_entry['pgid']>1 and os.getpgrp()>1
   groups={proc.pid,os.getpgrp(),root_entry['pgid']}
   tp=packetroot/'TAR-PROCESS.json'
   if tp.exists():
    ordinary(tp);t=json.loads(tp.read_bytes())
    expected_tar=['/usr/bin/tar','-czpf',str(packetroot/'notebook-unsigned-2026121102-57f8ff69.tar.gz'),'-C',str(Path(plan['archivePath']).parent),'NotebookUnsigned.xcarchive','-C',str(packetroot),'ARCHIVE-RESULT.json','ARCHIVE-PHYSICAL-CLOSURE.json','ARCHIVE-FILES.json','ACTUAL-FIVE-PRODUCTS.json']
    assert t['argv']==expected_tar and t['pid']==t['pgid'] and t['pid']>1
    result['tarProcess']=t;groups.add(t['pgid'])
   obs=observe_groups(groups,deadline=time.monotonic()+left(3))
   assert obs['available']
   assert obs['rssBytes']+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=plan['ownRAMBytes']
   assert allocated()<=plan['ownNewDiskBytes']
   assert shutil.disk_usage(packetroot.parent).free>=ad['operatingDiskMarginBytes']+ad['peerAdditionalBudgetBytes']
   assert (ctrl/'PACK-STDOUT.log').stat().st_size<=1048576 and (ctrl/'PACK-STDERR.log').stat().st_size<=65536
   if proc.poll() is None:time.sleep(left(.25))
  proc.wait(timeout=left(2,True))
 collect_worker()
 assert proc.returncode==0 and worker and worker['outcome']=='PASS'
 assert workerraw is not None and worker['sourceInventoryBeforeAfterExact'] and worker['allUnsignedArchiveBytesSymlinksModesExact']
 assert sha(lp)==lease['sha256']
 result.update(outcome='PASS',workerNaturalExit=proc.returncode)
except BaseException as exc:
 result.update(error=type(exc).__name__+': '+str(exc))
 if proc is not None and proc.poll() is None:result['termination']=stop(proc)
 try:collect_worker()
 except BaseException as ce:result['workerCustodyError']=type(ce).__name__+': '+str(ce)
finally:
 for f in reversed(locks):
  try:fcntl.flock(f,fcntl.LOCK_UN)
  finally:f.close()
 result.update(endedAt=now(),workerExit=None if proc is None else proc.poll(),scopeRequiresIndependentPhysical=True)
 rh=save('SUPERVISOR-RESULT.json',result)
 print(json.dumps({'phase':'TRANSIT_TERMINAL','outcome':result['outcome'],'sha256':rh,'path':str(ctrl/'SUPERVISOR-RESULT.json'),'wireBytes':0,'physicalClosureRequired':True}),file=sys.stderr,flush=True)
sys.exit(0 if result['outcome']=='PASS' else 1)
