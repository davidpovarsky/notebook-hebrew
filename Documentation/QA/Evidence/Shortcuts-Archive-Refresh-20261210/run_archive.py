#!/usr/bin/env python3
"""Bounded, file-only use of the original authorized encrypted-archive helper."""
import datetime, fcntl, hashlib, json, os, pathlib, re, shutil, signal, socket, stat, subprocess, sys, tarfile, time
P=pathlib.Path
BASE=P(__file__).resolve().parent
HELPER=P('/Users/m1/.local/bin/archive-object.py')
HELPER_SHA='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
GIB=1024**3
MIB=1024**2
BOUND=600
RSS_CAP=int(.25*GIB)
DISK_CAP=64*MIB
started=time.monotonic()
admission=json.loads((BASE/'ADMISSION.json').read_text())
assert admission['state']=='ROOT_ADMITTED'
assert admission['hostname']=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
assert admission['runnerSHA256']==hashlib.sha256(P(__file__).read_bytes()).hexdigest()
assert admission['planSHA256']==hashlib.sha256((BASE/'PLAN.json').read_bytes()).hexdigest()
original_start=datetime.datetime.fromisoformat(admission['phaseStartUTC'])
hard_end=datetime.datetime.fromisoformat(admission['hardDeadlineUTC'])
actual_now=datetime.datetime.now(datetime.timezone.utc)
assert original_start.tzinfo and hard_end.tzinfo
assert 0 < (hard_end-original_start).total_seconds() <= BOUND
assert -5 <= (actual_now-original_start).total_seconds() < BOUND
assert hard_end > actual_now
hard_deadline=started+(hard_end-actual_now).total_seconds()
# Reserve15seconds inside the same absolute600second phase for owned closure.
deadline=hard_deadline-15
assert time.monotonic()<deadline
assert isinstance(admission['latestOwnerJoin'],dict) and admission['latestOwnerJoin']

max_rss=0
max_workspace=0
observed_pids={}
groups=[]
phases=[]
verified=[]
result={'schemaVersion':1,'owner':'shortcuts_live','conversation':'conv-d2f85ca0a5224cbe89f6598b3ced21cc','startedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'runnerPID':os.getpid(),'runnerPGID':os.getpgrp(),'host':socket.gethostname(),'status':'RUNNING','scope':'file-only archive; no GUI, compiler, app or Shortcut execution'}
def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(MIB),b''):h.update(b)
 return h.hexdigest()
def write(n,value):
 f=BASE/n;f.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');return str(f)
def disk_bytes():
 return sum(f.stat().st_size for f in BASE.rglob('*') if f.is_file() and not f.is_symlink())
def snapshot():
 text=subprocess.check_output(['ps','-axo','pid=,ppid=,pgid=,rss=,comm='],text=True,timeout=5)
 out=[]
 for line in text.splitlines():
  x=line.strip().split(None,4)
  if len(x)==5:
   try:out.append({'pid':int(x[0]),'ppid':int(x[1]),'pgid':int(x[2]),'rssBytes':int(x[3])*1024,'comm':x[4]})
   except ValueError:pass
 return out
def end_group(proc,pgid,why):
 if proc.poll() is None or any(x['pgid']==pgid for x in snapshot()):
  try:os.killpg(pgid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:proc.wait(timeout=4)
  except subprocess.TimeoutExpired:
   try:os.killpg(pgid,signal.SIGKILL)
   except ProcessLookupError:pass
   proc.wait(timeout=4)
 raise RuntimeError(why)
def run_phase(label,args):
 global max_rss,max_workspace
 if time.monotonic()>=deadline:raise TimeoutError('Global 600-second bound before '+label)
 log=BASE/(label+'.stdout.log');err=BASE/(label+'.stderr.log')
 before=time.monotonic();trace=[];phase={'label':label,'command':args,'startUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with log.open('wb') as so,err.open('wb') as se:
  env=os.environ.copy();env['RCLONE_BUFFER_SIZE']='1M';env['RCLONE_CONTIMEOUT']='15s';env['RCLONE_TIMEOUT']='45s'
  proc=subprocess.Popen(args,stdout=so,stderr=se,start_new_session=True,env=env)
  pgid=os.getpgid(proc.pid);groups.append(pgid);phase.update({'pid':proc.pid,'pgid':pgid})
  try:
   while True:
    allp=snapshot();mine=[x for x in allp if x['pgid']==pgid or x['pid']==os.getpid()]
    for x in mine:observed_pids[x['pid']]={'pgid':x['pgid'],'comm':x['comm']}
    rss=sum(x['rssBytes'] for x in mine);used=disk_bytes();max_rss=max(max_rss,rss);max_workspace=max(max_workspace,used)
    trace.append({'elapsed':round(time.monotonic()-before,3),'rssBytes':rss,'workspaceBytes':used,'pids':[x['pid'] for x in mine]})
    if time.monotonic()>=deadline:end_group(proc,pgid,'Global 600-second bound during '+label)
    if rss>RSS_CAP:end_group(proc,pgid,'Owned process RSS exceeded 0.25 GiB during '+label)
    if used>DISK_CAP:end_group(proc,pgid,'Owned workspace exceeded 64 MiB during '+label)
    if proc.poll() is not None:break
    time.sleep(.5)
   code=proc.wait()
   lingering=[x for x in snapshot() if x['pgid']==pgid]
   if lingering:end_group(proc,pgid,'Owned helper process group retained children after '+label)
   phase.update({'exitCode':code,'durationSeconds':round(time.monotonic()-before,3),'processGroupClosed':True,'stdoutSHA256':digest(log),'stderrSHA256':digest(err)})
   phases.append(phase);write(label+'.samples.json',trace)
   if code!=0:raise RuntimeError(label+' exited '+str(code))
  except BaseException:
   if proc.poll() is None:
    try:os.killpg(pgid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
     try:os.killpg(pgid,signal.SIGKILL)
     except ProcessLookupError:pass
     proc.wait(timeout=4)
   phase.update({'exitCode':proc.poll(),'durationSeconds':round(time.monotonic()-before,3),'stdoutSHA256':digest(log),'stderrSHA256':digest(err)})
   if phase not in phases:phases.append(phase)
   write(label+'.samples.json',trace)
   raise
 text=log.read_text();lines=[x for x in text.splitlines() if x.strip()]
 if not lines:raise RuntimeError('No helper result for '+label)
 return json.loads(lines[-1])
def verify_members(source,restored,outdir):
 assert not outdir.exists();outdir.mkdir(parents=True)
 rows=[]
 with tarfile.open(source,'r:gz') as a,tarfile.open(restored,'r:gz') as b:
  aa=a.getmembers();bb=b.getmembers()
  assert len(aa)==len(bb)
  assert len({x.name for x in aa})==len(aa)
  for x,y in zip(aa,bb):
   if time.monotonic()>=deadline:raise TimeoutError('Absolute phase bound during member verification')
   assert x.isfile() and y.isfile(),'Only regular evidence members allowed'
   keys=['name','size','mode','mtime','uid','gid','uname','gname','type','linkname','pax_headers']
   assert all(getattr(x,k)==getattr(y,k) for k in keys),'Container metadata mismatch'
   rel=P(x.name);assert not rel.is_absolute() and '..' not in rel.parts
   assert x.mode&0o7000==0
   sb=a.extractfile(x).read();rb=b.extractfile(y).read();assert sb==rb and len(rb)==x.size
   dest=outdir/rel;dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists();dest.write_bytes(rb);os.chmod(dest,x.mode&0o777);os.utime(dest,(x.mtime,x.mtime))
   assert digest(dest)==hashlib.sha256(sb).hexdigest()
   actual=dest.stat();assert stat.S_IMODE(actual.st_mode)==x.mode&0o777
   assert abs(actual.st_mtime-x.mtime)<.001
   rows.append({'member':x.name,'bytes':x.size,'sha256':hashlib.sha256(rb).hexdigest(),'mode':x.mode,'mtime':x.mtime,'uidInContainer':x.uid,'gidInContainer':x.gid,'containerMetadataEqual':True,'freshExtractHashModeMtimeVerified':True})
 return rows
lock=(BASE/'operation.lock').open('a+')
exit_code=1
try:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert socket.gethostname()=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
 assert digest(HELPER)==HELPER_SHA
 assert os.getuid()==501,'Must use the existing m1 account'
 plan=json.loads((BASE/'PLAN.json').read_text())
 assert plan['preparedRunnerSHA256']==digest(P(__file__))
 assert len(plan['capsules'])==2 and plan['ownNewDiskBytes']==DISK_CAP and plan['ownRSSBytes']==RSS_CAP
 assert BASE==P(plan['macNamespace'])
 assert not (BASE/'RESULT.json').exists(),'Never replay a closed or failed phase'
 free=shutil.disk_usage(BASE).free
 mem=subprocess.check_output(['memory_pressure','-Q'],text=True,timeout=10)
 percent=int(re.search(r'free percentage:\s*(\d+)%',mem).group(1))
 physical=int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True,timeout=10).strip())
 pressure=int(subprocess.check_output(['sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=10).strip())
 swap=subprocess.check_output(['sysctl','vm.swapusage'],text=True,timeout=10).strip()
 peer_disk=int(admission['peerNewDiskReservationBytes'])
 peer_ram=int(admission['peerRAMReservationBytes'])
 floor=int(admission['retainedFreeDiskBytes'])
 os_ram=int(admission['OSRAMAllowanceBytes'])
 assert peer_disk>=0 and peer_ram>=0 and floor>=4*GIB and os_ram>=2*GIB
 required_disk=peer_disk+floor+DISK_CAP
 planned_ram=peer_ram+RSS_CAP
 fit={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'freeDiskBytes':free,'memoryFreePercent':percent,'physicalRAMBytes':physical,'pressureLevel':pressure,'swap':swap,'peerNewDiskReservationBytes':peer_disk,'retainedFreeDiskBytes':floor,'ownNewDiskLimitBytes':DISK_CAP,'requiredDiskBytes':required_disk,'peerRAMReservationBytes':peer_ram,'ownRAMLimitBytes':RSS_CAP,'OSRAMAllowanceBytes':os_ram,'plannedAdditionalRAMBytes':planned_ram,'latestOwnerJoin':admission['latestOwnerJoin'],'admissionSHA256':digest(BASE/'ADMISSION.json'),'rootAdmissionIsSeparateFromObservedMetrics':True}
 assert free>required_disk and pressure==1
 assert physical*percent/100>planned_ram
 assert physical>planned_ram+os_ram
 assert re.search(r'used\s*=\s*0\.00M',swap)
 write('FRESH-FIT.json',fit)
 result['freshFit']=fit
 for i,item in enumerate(plan['capsules'],1):
  source=P(item['source']);assert source.is_file() and not source.is_symlink()
  assert source.stat().st_size==item['bytes'] and digest(source)==item['sha256']
  before_identity=(source.stat().st_ino,source.stat().st_size,source.stat().st_mtime_ns)
  assert source.parent==BASE/'staged'
  put=run_phase('capsule-'+str(i)+'-put',['python3',str(HELPER),'put','--category','evidence','--subpath',item['subpath'],'--source',str(source)])
  assert put['status']=='VERIFIED_OFFLOAD_OK' and put['sha256']==item['sha256'] and put['bytes']==item['bytes'] and put['remote']==item['remote']
  dest=BASE/'fresh-restores'/source.name;assert not dest.exists()
  dest.parent.mkdir(parents=True,exist_ok=True)
  get=run_phase('capsule-'+str(i)+'-get',['python3',str(HELPER),'get','--remote',item['remote'],'--sha256',item['sha256'],'--dest',str(dest)])
  assert get['status']=='VERIFIED_RESTORE_OK' and digest(dest)==item['sha256'] and dest.stat().st_size==item['bytes']
  members=verify_members(source,dest,BASE/'fresh-extracted'/str(i))
  assert before_identity==(source.stat().st_ino,source.stat().st_size,source.stat().st_mtime_ns) and digest(source)==item['sha256']
  row={**item,'put':put,'freshGet':get,'restoredPath':str(dest),'memberCount':len(members),'memberMetadataAndHashes':members,'sourceUnchanged':True}
  write('capsule-'+str(i)+'-verified.json',row);verified.append(row)
  write('PROGRESS.json',{'verifiedCapsules':len(verified),'plannedCapsules':len(plan['capsules']),'elapsedSeconds':round(time.monotonic()-started,3)})
 assert time.monotonic()<deadline,'Absolute phase bound before final verification'
 result['status']='VERIFIED_ALL_CAPSULES';exit_code=0
except BaseException as ex:
 result['status']='FAILED_RETAINED';result['errorType']=type(ex).__name__;result['error']=str(ex)
finally:
 remaining=[x for x in snapshot() if x['pgid'] in groups]
 if remaining:
  exit_code=1;result['status']='HANDOFF_REQUIRED_OWNED_PROCESS_REMAINS';result['remainingOwnedProcesses']=remaining
  write('HANDOFF-REQUIRED.json',{'remainingOwnedProcesses':remaining,'successorBlocked':True,'budgetsRetainedUntilPhysicalClosure':True,'OSLockDoesNotSurviveRunnerExit':True})
 result.update({'endedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsedSeconds':round(time.monotonic()-started,3),'originalPhaseStartUTC':original_start.isoformat(),'totalPhaseWallSeconds':round((datetime.datetime.now(datetime.timezone.utc)-original_start).total_seconds(),3),'exitCode':exit_code,'peakOwnedRSSBytesSampled':max_rss,'peakWorkspaceBytesSampled':max_workspace,'finalWorkspaceBytes':disk_bytes(),'freeDiskBytesAfter':shutil.disk_usage(BASE).free,'processGroups':groups,'observedPIDs':observed_pids,'phases':phases,'verifiedCapsules':verified,'sourceDeleted':False,'hostGUIOrCompilerActions':False,'runnerPhysicalClosureRequiresExternalReadback':True})
 write('RESULT.json',result)
 try:fcntl.flock(lock,fcntl.LOCK_UN)
 except OSError:pass
 lock.close()
 print(json.dumps({'status':result['status'],'exitCode':exit_code,'elapsedSeconds':result['elapsedSeconds'],'verifiedCapsules':len(verified),'result':str(BASE/'RESULT.json'),'resultSHA256':digest(BASE/'RESULT.json'),'peakOwnedRSSBytesSampled':max_rss,'peakWorkspaceBytesSampled':max_workspace}),flush=True)
sys.exit(exit_code)
