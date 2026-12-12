"""NEW direct-provider binding of the retained d1a607 two-observation physical pattern."""
from pathlib import Path
import os,sys,time,json,hashlib,stat,fcntl,subprocess,datetime
sys.dont_write_bytecode=True
R=Path(sys.argv[1]);C=R/'control';W=R/'work';D=R/'fresh-restore'
A=json.loads((C/'ADMISSION.json').read_bytes());P=json.loads((C/'PLAN.json').read_bytes())
END=datetime.datetime.fromisoformat(A['absoluteDeadlineUTC']).timestamp()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def left(cap=4):
 r=END-time.time()-3;assert r>0,'Original whole deadline exhausted';return min(cap,r)
def load(p):return json.loads(p.read_bytes())
def identity(p):
 for x in [p,*p.parents]:assert not stat.S_ISLNK(x.lstat().st_mode)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501
 return {'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'uid':s.st_uid,'gid':s.st_gid,'mode':stat.S_IMODE(s.st_mode),'nlink':s.st_nlink,'mtimeNS':s.st_mtime_ns,'ctimeNS':s.st_ctime_ns}
result={'at':utc(),'outcome':'HANDOFF_REQUIRED','providerNaturalTerminalStillRequired':True,'providerPID':A['providerIdentity']['pid'],'providerPGID':A['providerIdentity']['pgid'],'payloadAcceptance':False}
try:
 assert os.getuid()==501 and sys.platform=='darwin'
 assert sha(C/'PLAN.json')==sys.argv[2] and sha(C/'ADMISSION.json')==sys.argv[3]
 assert sha(P['modulePath'])==P['moduleSHA256'] and sha(P['helperPath'])==P['helperSHA256']
 for name,digest in A['controlHashes'].items():assert sha(C/name)==digest
 entry=load(C/'PROCESS-offload-worker.json');closed=load(C/'OWNED-PHASE-EXIT-offload-worker.json')
 x=entry['identity'];assert x==closed['identity'] and x['pid']==x['pgid'] and closed['childReaped'] and closed['ownedGroupClosed']
 worker=load(W/'RESULT.json');wi=worker['identity']
 assert wi['pgid']==x['pgid'] and wi['pid']>1
 pids={x['pid'],wi['pid']};groups={x['pgid']};intents=worker['phaseIntents']
 actual=sorted(p.stem.removeprefix('INTENT-') for p in W.glob('INTENT-*.json'))
 assert actual==sorted(intents) and len(set(intents))==len(intents)
 assert sorted(p.stem.removeprefix('PROCESS-') for p in W.glob('PROCESS-*.json'))==actual
 for phase in intents:
  p=load(W/('PROCESS-'+phase+'.json'));e=load(W/('OWNED-PHASE-EXIT-'+phase+'.json'))
  y=p['identity'];assert p['runnerPID']==wi['pid'] and y==e['identity'] and y['pid']==y['pgid'] and e['childReaped'] and e['ownedGroupClosed']
  pids.add(y['pid']);groups.add(y['pgid'])
 observations=[]
 for i in range(2):
  q=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=left())
  stdout=q.stdout.encode();stderr=q.stderr.encode();limit=P['metadataCapBytes']
  diagnostic={'command':'/bin/ps','returncode':q.returncode,'stdoutBytes':len(stdout),'stderrBytes':len(stderr),'stdoutRowCount':len(q.stdout.splitlines()),'stdoutSHA256':hashlib.sha256(stdout).hexdigest(),'stderrSHA256':hashlib.sha256(stderr).hexdigest(),'limitBytes':limit}
  assert q.returncode==0 and len(stdout)+len(stderr)<=limit,diagnostic
  matches=[]
  for line in q.stdout.splitlines():
   f=line.split(None,3)
   if len(f)==4 and (int(f[0]) in pids or int(f[2]) in groups):matches.append(line)
  observations.append({'at':utc(),'remainingRecordedOwnedRows':matches});assert not matches
  if i==0:assert left(1)>.6;time.sleep(.6)
 lock=R/'operation.lock';s=lock.lstat()
 assert stat.S_ISREG(s.st_mode) and not lock.is_symlink() and s.st_uid==501 and s.st_ino==A['operationLockIdentity']['inode'] and s.st_dev==A['operationLockIdentity']['device']
 with lock.open('rb') as f:fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(f.fileno(),fcntl.LOCK_UN)
 source_rows=[];restores=[]
 for i,row in enumerate(P['objects']):
  left()
  p=Path(row['source'])
  try:
   z=identity(p);z.update(path=str(p),sha256=sha(p));assert z['bytes']==row['bytes'] and z['sha256']==row['sha256'];assert identity(p)=={k:v for k,v in z.items() if k not in ('path','sha256')}
   source_rows.append(z)
  except BaseException as exc:source_rows.append({'path':str(p),'qualificationError':type(exc).__name__+': '+str(exc)[:500]})
  dest=D/row['name']
  if os.path.lexists(dest):
   z=identity(dest);h=sha(dest);assert identity(dest)==z;z.update(path=str(dest),sha256=h);restores.append(z)
 before=load(W/'SOURCE-BEFORE.json') if (W/'SOURCE-BEFORE.json').is_file() else None
 success=worker['status']=='VERIFIED_TWO_ORIGINAL_CONTAINERS_AND_FRESH_RESTORES'
 if success:
  assert before==source_rows==worker['sourceAfter'] and worker['sourcesUnchanged']
  assert intents==['archive-status','put-1','get-1','put-2','get-2'] and len(restores)==2
  assert {p.name for p in D.iterdir()}=={x['name'] for x in P['objects']}
  for row,z,item in zip(P['objects'],restores,worker['archiveObjects']):
   assert z['bytes']==row['bytes'] and z['sha256']==row['sha256'] and z['nlink']==1 and z==item['restored']
 result.update(outcome='FULL_RECORDED_WORKER_RETURN',payloadAcceptance=success,workerResultSHA256=sha(W/'RESULT.json'),sourceObservations=source_rows,restores=restores,recordedPIDs=sorted(pids),recordedPGIDs=sorted(groups),observations=observations,operationLockFree=True,phaseIntents=intents)
except BaseException as e:result['error']=type(e).__name__+': '+str(e)[:1500]
result.update(finishedAt=utc(),withinOriginalWholeDeadline=time.time()<=END)
if not result['withinOriginalWholeDeadline']:result['outcome']='HANDOFF_REQUIRED'
b=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode();assert len(b)<32768
with (C/'PHYSICAL.mac.json').open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
print(json.dumps({'phase':'PHYSICAL_TERMINAL','outcome':result['outcome'],'sha256':hashlib.sha256(b).hexdigest(),'payloadAcceptance':result['payloadAcceptance']}),flush=True)
sys.exit(0 if result['outcome']=='FULL_RECORDED_WORKER_RETURN' else 1)
