"""NEW exact two-container binding; original cc0d31 ownership core and archive helper remain unchanged."""
from pathlib import Path
import os,sys,time,json,hashlib,stat,fcntl,subprocess,select,resource,importlib.util,datetime,traceback
sys.dont_write_bytecode=True
R=Path(sys.argv[1]);C=R/'control';W=R/'work';D=R/'fresh-restore'
P=json.loads((C/'PLAN.json').read_bytes());A=json.loads((C/'ADMISSION.json').read_bytes())
END=datetime.datetime.fromisoformat(A['absoluteDeadlineUTC']).timestamp()
ACTIVE=END-30
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def parents(p):
 for q in [p,*p.parents]:
  s=q.lstat();assert not stat.S_ISLNK(s.st_mode),str(q)
def ident(p):
 parents(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501
 return {'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'uid':s.st_uid,'gid':s.st_gid,'mode':stat.S_IMODE(s.st_mode),'nlink':s.st_nlink,'mtimeNS':s.st_mtime_ns,'ctimeNS':s.st_ctime_ns}
def source(row):
 p=Path(row['source']);a=ident(p);assert p.name==row['name'] and a['bytes']==row['bytes']
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd);assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(a['device'],a['inode'],a['bytes'],a['mtimeNS'],a['ctimeNS'])
  h=hashlib.sha256()
  while True:
   b=os.read(fd,1024*1024)
   if not b:break
   h.update(b)
  z=os.fstat(fd);assert (z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 finally:os.close(fd)
 assert h.hexdigest()==row['sha256'] and ident(p)==a
 return dict(a,path=str(p),sha256=h.hexdigest())
def footprint():
 seen=set();allocated=0;metadata=0
 for folder,dirs,files in os.walk(R,followlinks=False):
  for n in dirs+files:
   p=Path(folder)/n;s=p.lstat();assert not stat.S_ISLNK(s.st_mode)
   if stat.S_ISREG(s.st_mode):
    key=(s.st_dev,s.st_ino)
    if key not in seen:seen.add(key);allocated+=s.st_blocks*512
    if p.parent!=D:metadata+=s.st_size
 assert allocated<=P['ownNEWBytes'] and metadata<=P['metadataCapBytes']
 return {'allocatedBytes':allocated,'metadataLogicalBytes':metadata}
def save(name,value):
 b=(json.dumps(value,indent=2,sort_keys=True)+'\n').encode()
 assert footprint()['metadataLogicalBytes']+len(b)<=P['metadataCapBytes']
 with (W/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def sync():
 for p in [*C.iterdir(),*W.iterdir()]:
  if p.is_file() and not p.is_symlink():
   with p.open('rb') as f:os.fsync(f.fileno())
 for p in (R,C,W,D):
  fd=os.open(p,os.O_RDONLY)
  try:os.fsync(fd)
  finally:os.close(fd)
def last_json(path,status):
 b=path.read_bytes();assert len(b)<=P['helperOutputCapBytes']
 t=b.decode('utf-8');decoder=json.JSONDecoder();found=[]
 for i,c in enumerate(t):
  if c!='{':continue
  try:v,n=decoder.raw_decode(t[i:])
  except ValueError:continue
  if isinstance(v,dict) and v.get('status')==status and not t[i+n:].strip():found.append(v)
 assert len(found)==1,('Missing or ambiguous complete terminal result',status)
 return found[0]
assert sys.platform=='darwin' and os.getuid()==501 and str(Path.home())=='/Users/m1'
assert sha(P['modulePath'])==P['moduleSHA256'] and sha(P['helperPath'])==P['helperSHA256']
# Small output adapter only: no detached children, no altered archive helper, no payload copy.
if len(sys.argv)>2 and sys.argv[2]=='--bounded-helper':
 command=json.loads(sys.argv[3])
 assert command[:2]==['/usr/bin/python3',P['helperPath']] and command[2] in ('status','put','get')
 resource.setrlimit(resource.RLIMIT_FSIZE,(P['helperFileLimitBytes'],P['helperFileLimitBytes']))
 q=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 used=0;overflow=False
 while True:
  b=q.stdout.read(8192)
  if not b:break
  room=max(0,P['helperOutputCapBytes']-512-used)
  if len(b)>room:overflow=True
  if room:
   chunk=b[:room];sys.stdout.buffer.write(chunk);sys.stdout.buffer.flush();used+=len(chunk)
 rc=q.wait()
 if overflow:print('\nBOUNDED_HELPER_OUTPUT_EXCEEDED; result not accepted',flush=True)
 sys.exit(rc if rc else (2 if overflow else 0))
spec=importlib.util.spec_from_file_location('unchanged_owned_core',P['modulePath'])
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=W
identity=m.process_identity(os.getpid());assert identity and identity['pgid']==os.getpgrp()
phases=[];objects=[];before=None;lock=None
result={'status':'FAILED_NO_AUTOMATIC_RETRY','at':utc(),'identity':identity,'phaseIntents':phases,'archiveObjects':objects,'sourceObjectsDeleted':False,'GCPSourceDeleted':False,'nextPhaseAllocation':0,'independentPhysicalRequired':True}
def owned(args,phase,cap=55):
 assert phase not in phases
 remaining=ACTIVE-time.time()-45
 assert remaining>1,'No remaining original work and cleanup allowance'
 footprint()
 v=os.statvfs('/System/Volumes/Data')
 assert v.f_bavail*v.f_frsize>=P['osDiskBytes']+P['ordinaryDiskBytes']+A['peerAdditionalDiskBytes']+max(0,P['ownNEWBytes']-footprint()['allocatedBytes'])
 save('INTENT-'+phase+'.json',{'at':utc(),'phase':phase,'args':args,'oneInvocation':True,'unknownOutcomeStops':True})
 phases.append(phase)
 timeout=min(cap,remaining)
 # Recheck the existing allowance immediately before the original Popen path.
 assert ACTIVE-time.time()-45>0
 rc,closed=m.run_owned(['/usr/bin/python3',str(C/'WORKER.py'),str(R),'--bounded-helper',json.dumps(args)],R,dict(os.environ,PYTHONDONTWRITEBYTECODE='1',LC_ALL='C',TZ='UTC'),timeout=timeout,phase=phase)
 sync();footprint()
 assert rc==0 and closed['ownedGroupClosed'],(phase,rc)
 return closed
try:
 lock=(R/'operation.lock').open('rb');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert not any(D.iterdir())
 before=[source(x) for x in P['objects']];save('SOURCE-BEFORE.json',before)
 save('WORKER-ENTRY.json',{'at':utc(),'identity':identity,'wholeDeadlineUTC':A['absoluteDeadlineUTC'],'workEndsEpoch':ACTIVE,'sources':before})
 owned(['/usr/bin/python3',P['helperPath'],'status'],'archive-status',40)
 status=last_json(W/'archive-status.log','READY')
 assert status['remote']=='dev_archive_crypt:' and set(x+'/' for x in ('builds','archives','backups','IPA','evidence'))<=set(status['categories'])
 save('ARCHIVE-STATUS.json',status)
 for i,row in enumerate(P['objects']):
  assert source(row)==before[i]
  dest=D/row['name'];assert not os.path.lexists(dest)
  remote='evidence/'+P['subpath']+'/'+row['name']
  owned(['/usr/bin/python3',P['helperPath'],'put','--category','evidence','--subpath',P['subpath'],'--source',row['source']],'put-'+str(i+1))
  put=last_json(W/('put-'+str(i+1)+'.log'),'VERIFIED_OFFLOAD_OK')
  assert put['source']==row['source'] and put['remote']=='dev_archive_crypt:'+remote and put['sha256']==row['sha256'] and put['bytes']==row['bytes'] and put['local_deleted'] is False
  save('PUT-'+str(i+1)+'.json',put)
  assert source(row)==before[i]
  owned(['/usr/bin/python3',P['helperPath'],'get','--remote',remote,'--sha256',row['sha256'],'--dest',str(dest)],'get-'+str(i+1))
  get=last_json(W/('get-'+str(i+1)+'.log'),'VERIFIED_RESTORE_OK')
  assert get['remote']=='dev_archive_crypt:'+remote and get['destination']==str(dest) and get['bytes']==row['bytes'] and get['sha256']==row['sha256']
  restored=ident(dest);assert restored['bytes']==row['bytes'] and restored['nlink']==1 and sha(dest)==row['sha256']
  with dest.open('rb') as f:os.fsync(f.fileno())
  assert source(row)==before[i]
  item={'source':before[i],'put':put,'get':get,'restored':dict(restored,path=str(dest),sha256=row['sha256']),'freshDistinctRestoreVerified':True}
  objects.append(item);save('OBJECT-'+str(i+1)+'-VERIFIED.json',item)
 after=[source(x) for x in P['objects']];assert after==before;save('SOURCE-AFTER.json',after)
 assert {p.name for p in D.iterdir()}=={x['name'] for x in P['objects']}
 result.update(status='VERIFIED_TWO_ORIGINAL_CONTAINERS_AND_FRESH_RESTORES',sourcesUnchanged=True,footprint=footprint())
except BaseException as e:
 result.update(error=type(e).__name__+': '+str(e)[:1500])
finally:
 try:
  after=[source(x) for x in P['objects']]
  result['sourceAfter']=after;result['sourcesUnchanged']=before is not None and after==before
 except BaseException as e:result['sourceAfterError']=type(e).__name__+': '+str(e)[:1000]
 if lock is not None:fcntl.flock(lock.fileno(),fcntl.LOCK_UN);lock.close()
 result.update(finishedAt=utc(),operationLockReleased=True,withinOriginalWork=time.time()<=ACTIVE)
 try:result['footprint']=footprint()
 except BaseException as e:result['footprintError']=str(e)[:1000]
 save('RESULT.json',result);sync()
 print(json.dumps({'phase':'WORKER_TERMINAL','status':result['status'],'resultSHA256':sha(W/'RESULT.json'),'at':utc()}),flush=True)
sys.exit(0 if result['status']=='VERIFIED_TWO_ORIGINAL_CONTAINERS_AND_FRESH_RESTORES' and result.get('sourcesUnchanged') and result['withinOriginalWork'] else 1)
