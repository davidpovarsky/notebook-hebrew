from pathlib import Path
from datetime import datetime,timezone
import os,signal,subprocess,time,json,hashlib,shutil,traceback
RUN=49152274784
JOB=151201656919
CI='639398da739d802deab13797e81cbf9f88ec76e6'
SOURCE='9a2a7bf01c66c597f3f6b7e3293199571227973b'
REPO='davidpovarsky/notebook-hebrew'
ROOT=Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49152274784')
ATTEMPT=ROOT/'DOWNLOAD01'
def now():return datetime.now(timezone.utc).isoformat()
def save(p,v):
 with p.open('x') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def identity(pid):
 try:
  s=(Path('/proc')/str(pid)/'stat').read_text()
  a=s[s.rfind(')')+2:].split()
  return {'pid':pid,'pgid':int(a[2]),'startTicks':int(a[19])}
 except FileNotFoundError:return None
def group_exists(pg):
 try:os.killpg(pg,0);return True
 except ProcessLookupError:return False
def fetch(phase,endpoint,name,budget,seconds):
 assert phase and type(budget) is int and budget>0
 dest=ATTEMPT/name;err=ATTEMPT/(phase+'.stderr')
 command=['gh','api','--allow-escape-sequences',endpoint]
 started=time.monotonic();p=None;fd=None;entry=None;error=None
 try:
  with dest.open('xb') as out,err.open('xb') as log:
   p=subprocess.Popen(command,stdout=out,stderr=log,start_new_session=True,cwd='/mnt/development/projects')
   fd=os.pidfd_open(p.pid)
   entry={'phase':phase,'startedAt':now(),'pid':p.pid,'identity':identity(p.pid),'pgid':p.pid,'command':command,'byteBudget':budget,'deadlineSeconds':seconds}
   assert entry['identity'] is None or entry['identity']['pgid']==p.pid
   save(ATTEMPT/(phase+'-ENTRY.json'),entry)
   while p.poll() is None:
    if time.monotonic()-started>seconds:raise TimeoutError(phase+' deadline')
    if dest.stat().st_size>budget:raise RuntimeError(phase+' byte budget')
    time.sleep(.1)
   rc=p.wait()
   assert dest.stat().st_size<=budget
 except BaseException as e:
  error=repr(e)
  if p is not None and p.poll() is None:
   if fd is not None:signal.pidfd_send_signal(fd,signal.SIGTERM)
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:
    if fd is not None:signal.pidfd_send_signal(fd,signal.SIGKILL)
    p.wait(timeout=10)
  rc=None if p is None else p.returncode
 finally:
  if fd is not None:os.close(fd)
 observations=[]
 if p is not None:
  for _ in range(2):
   observations.append({'at':now(),'pid':identity(p.pid),'groupExists':group_exists(p.pid)})
   time.sleep(.25)
 row={'phase':phase,'exitCode':rc,'error':error,'path':str(dest),'bytes':dest.stat().st_size if dest.exists() else 0,'sha256':digest(dest) if dest.exists() else None,'stderrSHA256':digest(err) if err.exists() else None,'observations':observations,'elapsedSeconds':time.monotonic()-started}
 save(ATTEMPT/(phase+'-RESULT.json'),row)
 result['rows'].append(row)
 assert rc==0 and error is None,row
 assert len(observations)==2 and all(x['pid'] is None and not x['groupExists'] for x in observations),row
 return dest
result={'schema':1,'status':'NOT_STARTED','run':RUN,'job':JOB,'ciCommit':CI,'sourceSHA':SOURCE,'startedAt':now(),'rows':[],'nativeAcceptance':'Not assessed by this transport collector'}
try:
 assert not ROOT.exists(),'Exclusive run evidence path already exists'
 mem={}
 for line in Path('/proc/meminfo').read_text().splitlines():
  k,v=line.split(':',1)
  if k=='MemAvailable':mem[k]=int(v.split()[0])*1024
 free=shutil.disk_usage('/mnt/development/projects').free
 assert mem['MemAvailable']>=int(2.75*1024**3),'GCP resource gate RAM'
 assert free>=3*1024**3,'GCP resource gate disk'
 ROOT.mkdir();ATTEMPT.mkdir()
 shutil.copyfile(__file__,ATTEMPT/'collect.py')
 result['admission']={'at':now(),'availableRAMBytes':mem['MemAvailable'],'diskFreeBytes':free,'ownRAMGiB':.25,'ownNewGiB':.5,'OSReserveGiB':2,'peerTransitionRAMGiB':.5,'peerTransitionNewGiB':.5,'onlyReadSource':'GitHub completed run and artifact','MacAllocation':0}
 save(ATTEMPT/'ADMISSION.json',result['admission'])
 base='repos/'+REPO+'/actions/'
 run=json.loads(fetch('run',base+'runs/'+str(RUN),'FINAL-RUN.json',4*1024**2,20).read_text())
 assert run['id']==RUN and run['head_sha']==CI and run['status']=='completed' and run['run_attempt']==1,run
 assert run['head_branch']=='feat/notebook-miniapps-component-sets2-yoav-20261213-3ebed39c'
 jobs=json.loads(fetch('jobs',base+'runs/'+str(RUN)+'/jobs','FINAL-JOBS.json',4*1024**2,20).read_text())
 assert len(jobs['jobs'])==1 and jobs['jobs'][0]['id']==JOB and jobs['jobs'][0]['status']=='completed',jobs
 artifacts=json.loads(fetch('artifacts',base+'runs/'+str(RUN)+'/artifacts','FINAL-ARTIFACTS.json',4*1024**2,20).read_text())
 raw=fetch('job-log',base+'jobs/'+str(JOB)+'/logs','job'+str(JOB)+'.log',32*1024**2,90)
 matching=[a for a in artifacts['artifacts'] if a['name']=='notebook-component-sets2-'+str(RUN)+'-1']
 assert len(matching)==1 and not matching[0]['expired'],matching
 a=matching[0];assert a['size_in_bytes']<=256*1024**2
 assert a['workflow_run']['id']==RUN and a['workflow_run']['head_sha']==CI
 archive=fetch('artifact',base+'artifacts/'+str(a['id'])+'/zip','artifact'+str(a['id'])+'.zip',256*1024**2,90)
 assert archive.stat().st_size==a['size_in_bytes']
 assert a.get('digest')=='sha256:'+digest(archive)
 result['artifact']=a
 result['status']='RAW_LOG_AND_ARTIFACT_RETAINED'
except BaseException as e:
 result['status']='COLLECTION_FAILED'
 result['error']=repr(e);result['traceback']=traceback.format_exc()
finally:
 result['endedAt']=now()
 result['allKnownTransportScopesClosed']=bool(result['rows']) and all(len(r['observations'])==2 and all(x['pid'] is None and not x['groupExists'] for x in r['observations']) for r in result['rows'])
 result['ownFutureRAMGiB']=0 if result['allKnownTransportScopesClosed'] else None
 result['ownFutureNewGiB']=0 if result['allKnownTransportScopesClosed'] else None
 if ATTEMPT.is_dir():save(ATTEMPT/'RESULT.json',result)
 print(json.dumps(result,ensure_ascii=False),flush=True)
raise SystemExit(0 if result['status']=='RAW_LOG_AND_ARTIFACT_RETAINED' else 1)
