"""NEW independent PACK closure; uses the reviewed recorded-PID/group/lock two-read method."""
from pathlib import Path
import os,sys,json,time,datetime,hashlib,subprocess,fcntl,socket,stat,base64,signal
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
end=REQUEST['deadlineEpoch'];base=Path(REQUEST['root'])
assert os.getuid()==0 and socket.gethostname()==REQUEST['hostname']
def remaining(cap=3):
 n=end-time.time();assert n>0,'Original PACK closure deadline exhausted';return min(n,cap)
def expired(*a):raise TimeoutError('Original PACK physical deadline')
signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,max(.01,end-time.time()))
def sha(p):
 h=hashlib.sha256();fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:
  while True:
   remaining();b=f.read(1048576)
   if not b:break
   h.update(b)
 return h.hexdigest()
ctrl=base/'control-unsigned-archive-transfer-01'
pre=REQUEST.get('prelaunch')
pids=set();groups=set();lockpaths=[];packraw=None;wr=None
if pre is not None:
 pids.add(pre['pid']);groups.add(pre['pgid']);lockpaths=list(pre['lockPaths'])
 for x in pre['commands']:pids.add(x['pid']);groups.add(x['pgid'])
 result={'outcome':'PRELAUNCH_REFUSED','sourceSHA':REQUEST['sourceSHA'],'commands':[],'workerDispatched':False}
elif REQUEST.get('resultSHA256') is None:
 rootentry=json.loads((ctrl/'ROOT-ENTRY.json').read_bytes())
 pids.update([rootentry['pid'],REQUEST['launcherPID'],REQUEST['childPID']])
 groups.update([rootentry['pgid'],REQUEST['launcherPGID'],REQUEST['childPGID']])
 for x in rootentry['commands']:pids.add(x['pid']);groups.add(x['pgid'])
 lockpaths=list(rootentry['lockPaths'])
 result={'outcome':'MISSING_SUPERVISOR_TERMINAL','sourceSHA':REQUEST['sourceSHA'],'workerDispatched':False}
 # Without a terminal record only an absent durable dispatch intent proves no worker.
 # Any possible worker requires explicit reconciliation; never infer it absent.
 result['unknownWorkerOwnership']=(ctrl/'ONE-PACK-INTENT.json').exists()
else:
 rp=ctrl/'SUPERVISOR-RESULT.json'
 assert rp.is_file() and not rp.is_symlink() and rp.stat().st_uid==501 and rp.stat().st_size<=2097152
 assert sha(rp)==REQUEST['resultSHA256'];result=json.loads(rp.read_bytes())
 pids.update([result['controllerPID'],REQUEST['launcherPID'],REQUEST['childPID']])
 groups.update([result['controllerPGID'],REQUEST['launcherPGID'],REQUEST['childPGID']])
 rootentry=json.loads((ctrl/'ROOT-ENTRY.json').read_bytes())
 pids.add(rootentry['pid']);groups.add(rootentry['pgid'])
 for x in rootentry['commands']+result['commands']:pids.add(x['pid']);groups.add(x['pgid'])
 lockpaths=list(result['lockPaths'])
 if result['workerDispatched']:
  pids.add(result['workerPID']);groups.add(result['workerPGID'])
  # Worker probes/tar use private groups. A missing terminal inventory cannot prove them returned.
  if not isinstance(result.get('worker'),dict):result['unknownWorkerOwnership']=True
 if result.get('tarProcess'):
  pids.add(result['tarProcess']['pid']);groups.add(result['tarProcess']['pgid'])
 if result.get('worker'):
  for x in result['worker']['commands']:pids.add(x['pid']);groups.add(x['pgid'])
 if result.get('workerResultPath'):
  wp=Path(result['workerResultPath'])
  assert wp==base/'unsigned-archive-packet-01/RESULT.json' and not wp.is_symlink()
  packraw=wp.read_bytes();assert hashlib.sha256(packraw).hexdigest()==result['workerResultSHA256']
  wr=json.loads(packraw)
assert all(type(n) is int and n>1 for n in pids|groups)
observations=[]
for iteration in range(2):
 q=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,capture_output=True,timeout=remaining())
 available=q.returncode==0;rows=[]
 if available:
  for line in q.stdout.splitlines():
   a=line.split(None,3)
   if len(a)==4:
    pid,ppid,pgid=map(int,a[:3])
    if pid in pids or pgid in groups:rows.append({'pid':pid,'ppid':ppid,'pgid':pgid,'executable':a[3]})
 item={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'pids':[{'id':n,'available':available,'absent':available and not any(x['pid']==n for x in rows)} for n in sorted(pids)],
  'groups':[{'id':n,'available':available,'absent':available and not any(x['pgid']==n for x in rows)} for n in sorted(groups)],
  'locks':[],'remainingRecordedOwnedRows':rows}
 for name in lockpaths:
  p=Path(name);s=p.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20)
  with p.open('rb') as f:
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f,fcntl.LOCK_UN);free=True
   except BlockingIOError:free=False
  item['locks'].append({'path':name,'free':free})
 observations.append(item)
 if iteration==0:
  assert remaining(3)>2;time.sleep(2)
full=not result.get('unknownWorkerOwnership',False) and all(x['available'] and x['absent'] for s in observations for k in ('pids','groups') for x in s[k]) and all(x['free'] for s in observations for x in s['locks'])
record={'schema':'NotebookUnsignedArchivePackPhysical.v1','outcome':'FULL_PACKAGING_PHYSICAL_RETURN' if full else 'HANDOFF_REQUIRED',
 'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceSHA':result['sourceSHA'],
 'supervisorResultSHA256':REQUEST.get('resultSHA256'),'resultSHA256':result.get('workerResultSHA256'),
 'supervisorOutcome':result['outcome'],'packOutcome':None if wr is None else wr['outcome'],
 'observations':observations,'appLaunches':0,'automaticTransfer':False,'noForeignSignals':True,
 'retainedPartialBytesNotDeleted':True,'unknownWorkerOwnership':result.get('unknownWorkerOwnership',False),'externalReaderNaturalExitRequired':True,'freeBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize,
 'futureRAMBytes':0 if full else None,'futureNewDiskBytes':0 if full else None}
if result.get('leasePath'):
 p=Path(result['leasePath']);assert sha(p)==result['leaseSHA256']
 record['finishedLeaseSHA256']=result['leaseSHA256']
packet=base/'unsigned-archive-packet-01/notebook-unsigned-2026121102-57f8ff69.tar.gz'
if os.path.lexists(packet):
 s=packet.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20)
 record['packetRetained']={'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode),'device':s.st_dev,'inode':s.st_ino}
 if wr and wr['outcome']=='PASS':
  remaining();assert s.st_size==wr['packetBytes'] and sha(packet)==wr['packetSHA256']
  record['packetSHA256']=wr['packetSHA256']
remaining()
raw=(json.dumps(record,indent=2)+'\n').encode()
path=None
if pre is None:
 p=ctrl/'PHYSICAL-CLOSURE.json';assert not os.path.lexists(p)
 with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);path=str(p)
files=[{'name':'PACK-PHYSICAL.mac-raw.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()}]
if packraw is not None:files.append({'name':'PACK-RESULT.mac-raw.json','bytes':len(packraw),'sha256':hashlib.sha256(packraw).hexdigest(),'base64':base64.b64encode(packraw).decode()})
print(json.dumps({'phase':'PHYSICAL_TERMINAL','outcome':'FULL_PHYSICAL_RETURN' if full else 'HANDOFF_REQUIRED','path':path,'sha256':hashlib.sha256(raw).hexdigest(),'record':record,'rawFiles':files}),flush=True)
sys.exit(0 if full else 1)
