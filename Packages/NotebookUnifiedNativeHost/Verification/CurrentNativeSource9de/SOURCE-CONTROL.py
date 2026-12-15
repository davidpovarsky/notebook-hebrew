from pathlib import Path
import os, subprocess, json, hashlib, stat, time, datetime, resource, signal, traceback
GIB=1024**3
BASE=Path('/mnt/development/projects/notebook-native-current9de-daniel-3ebed39c')
SOURCE=Path('/mnt/development/projects/notebook-native-ud73ff-daniel-3ebed39c-recovery02/source')
DEST=BASE/'source-e16'
REV='e16c4ddffa7b6e594e50a2296b36556398c902c3'
OWNER='agent-c46aa53883d943cba57c7588e09e625b'
ENV=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0',PYTHONDONTWRITEBYTECODE='1')
started=time.monotonic()
events=[]
active=None
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(x):return hashlib.sha256(x).hexdigest()
def birth(pid):
 try:
  s=Path('/proc/'+str(pid)+'/stat').read_text()
  return {'pid':pid,'startTicks':int(s[s.rfind(')')+2:].split()[19])}
 except FileNotFoundError:return None
def group_present(pgid):
 try:os.killpg(pgid,0);return True
 except ProcessLookupError:return False
def save(name,v):
 data=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 with (BASE/name).open('xb') as f:f.write(data)
 return {'path':str(BASE/name),'bytes':len(data),'sha256':sha(data)}
def run(args,cwd=SOURCE,limit=15):
 global active
 record={'args':list(map(str,args)),'cwd':str(cwd),'startedAt':utc()}
 p=subprocess.Popen(list(map(str,args)),cwd=cwd,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 active=p
 record.update(pid=p.pid,pgid=p.pid,birth=birth(p.pid))
 try:
  out,err=p.communicate(timeout=min(limit,max(0.1,55-(time.monotonic()-started))))
 except subprocess.TimeoutExpired:
  record['timeout']=True
  if p.poll() is None:
   os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=3)
  except subprocess.TimeoutExpired:
   if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
   out,err=p.communicate(timeout=3)
  record.update(returncode=p.returncode,stdout=out.decode(errors='replace'),stderr=err.decode(errors='replace'),finishedAt=utc())
  events.append(record);active=None
  raise RuntimeError('OWN_COMMAND_TIMEOUT')
 active=None
 record.update(returncode=p.returncode,stdout=out.decode(errors='replace'),stderr=err.decode(errors='replace'),finishedAt=utc())
 events.append(record)
 if p.returncode:raise RuntimeError('Original Git command failed: '+str(args[1:3]))
 return out
def inventory(root):
 raw=subprocess.check_output(['git','ls-files','-z'],cwd=root,env=ENV,timeout=8)
 rows=[]
 for rel in raw.decode().split('\0'):
  if not rel:continue
  p=root/rel
  try:s=p.lstat()
  except FileNotFoundError:continue
  if stat.S_ISLNK(s.st_mode):rows.append({'path':rel,'kind':'symlink','target':os.readlink(p),'mode':stat.S_IMODE(s.st_mode)})
  elif stat.S_ISREG(s.st_mode):
   data=p.read_bytes();rows.append({'path':rel,'kind':'file','mode':stat.S_IMODE(s.st_mode),'bytes':len(data),'sha256':sha(data)})
  else:raise RuntimeError('Unexpected source kind: '+rel)
 return sorted(rows,key=lambda r:r['path'])
mem={}
for line in Path('/proc/meminfo').read_text().splitlines():
 k,v=line.split(':',1)
 if k in ('MemAvailable','MemTotal'):mem[k]=int(v.split()[0])*1024
fs=os.statvfs(SOURCE);free=fs.f_bavail*fs.f_frsize
assert mem['MemAvailable']>=6*GIB and free>=4*GIB,('NOT_ENTERED_CAPACITY',mem,free)
assert not BASE.exists(), 'Namespace already exists; no overwrite'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,env=ENV,timeout=8).decode().strip()==REV
assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=normal'],cwd=SOURCE,env=ENV,timeout=8).strip()
before=inventory(SOURCE)
assert len(before)==4409 and sum(r.get('bytes',0) for r in before)==55268420
sparse=(SOURCE/'.git/info/sparse-checkout').read_bytes()
assert sha(sparse)=='21b5d8a7d6455a0e63c57a69e5e3ca54d370a70292c19c2197355444aab79710'
BASE.mkdir(mode=0o700)
resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
entry={'schema':1,'owner':OWNER,'at':utc(),'state':'ENTERED_SOURCE_ONLY','source':str(SOURCE),'destination':str(DEST),'revision':REV,'worker':birth(os.getpid()),'workerPGID':os.getpgrp(),'budget':{'maxAddressSpaceBytes':512*1024**2,'maximumNewBytes':128*1024**2,'maximumSeconds':60},'capacity':{'memory':mem,'diskAvailableBytes':free},'installer':'NOT_RUN','Apple':'NOT_RUN','Native':'NOT_RUN'}
entryRef=save('ENTRY.json',entry)
control=Path(__file__).read_bytes()
with (BASE/'SOURCE-CONTROL.py').open('xb') as f:f.write(control)
beforeRef=save('SOURCE-BEFORE.json',{'revision':REV,'records':before})
result={'state':'FAILED','entry':entryRef,'sourceBefore':beforeRef,'sourceControlSHA256':sha(control),'installer':'NOT_RUN','Apple':'NOT_RUN','Native':'NOT_RUN'}
try:
 run(['git','clone','--no-checkout','--local','--no-hardlinks',SOURCE,DEST],cwd=BASE,limit=15)
 run(['git','config','core.sparseCheckout','true'],cwd=DEST)
 run(['git','config','core.sparseCheckoutCone','false'],cwd=DEST)
 (DEST/'.git/info/sparse-checkout').write_bytes(sparse)
 run(['git','checkout','--detach',REV],cwd=DEST,limit=20)
 assert not (DEST/'.git/objects/info/alternates').exists()
 head=run(['git','rev-parse','HEAD'],cwd=DEST).decode().strip();assert head==REV
 status=run(['git','status','--porcelain=v1','--untracked-files=normal'],cwd=DEST).decode();assert not status
 run(['git','check-ignore','--quiet','--','Dependencies/Hanlin/'],cwd=DEST)
 candidate=inventory(DEST);after=inventory(SOURCE)
 assert candidate==before,'Candidate inventory differs'
 assert after==before,'Original source inventory changed'
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=normal'],cwd=SOURCE,env=ENV,timeout=8).strip()
 afterRef=save('SOURCE-AFTER.json',{'revision':REV,'original':after,'candidate':candidate})
 newBytes=sum(p.lstat().st_size for p in BASE.rglob('*') if p.is_file() and not p.is_symlink())
 assert newBytes<128*1024**2,('OWNED_NEW_LIMIT',newBytes)
 assert time.monotonic()-started<60
 result.update(state='PREPARED_PRIVATE_ORIGINAL_SOURCE',revision=head,sourceAfter=afterRef,trackedCount=len(candidate),trackedRegularBytes=sum(r.get('bytes',0) for r in candidate),newPhysicalLogicalBytes=newBytes,originalSourceUnchanged=True,hardlinks=False,alternates=False,networkFetch=False)
except BaseException as e:
 result.update(error=repr(e),traceback=traceback.format_exc())
finally:
 observations=[]
 for i in range(2):
  observations.append({'at':utc(),'workerChildren':[{'pid':r['pid'],'originalBirth':r.get('birth'),'presentBirth':birth(r['pid']),'groupPresent':group_present(r['pgid'])} for r in events]})
  if i==0:time.sleep(.2)
 result.update(finishedAt=utc(),elapsedSeconds=time.monotonic()-started,commands=events,groupObservations=observations,allKnownChildGroupsClosed=all(not x['groupPresent'] and x['presentBirth'] is None for o in observations for x in o['workerChildren']),outerWorkerClosure='PENDING_INDEPENDENT_READBACK')
 resultRef=save('RESULT.json',result)
 print(json.dumps({'result':resultRef,'state':result['state'],'error':result.get('error'),'elapsedSeconds':result['elapsedSeconds'],'source':str(DEST),'worker':entry['worker'],'groupsClosed':result['allKnownChildGroupsClosed'],'native':'NOT_RUN'},ensure_ascii=False))
