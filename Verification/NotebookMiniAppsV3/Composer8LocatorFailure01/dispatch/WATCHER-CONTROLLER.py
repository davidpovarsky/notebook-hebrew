import pathlib,subprocess,json,datetime,os,time,signal,hashlib
out=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/COMPOSER8-DISPATCH01')
repo=pathlib.Path('/mnt/development/projects/notebook-miniapps-composer8-control-final-yoav-3ebed39c')
run=49181584052
assert not(out/'WATCHER.json').exists()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def identity(pid):
 p=pathlib.Path('/proc')/str(pid)/'stat'
 try:s=p.read_text()
 except FileNotFoundError:return None
 a=s[s.rfind(')')+2:].split()
 return {'pid':pid,'ppid':int(a[1]),'pgid':int(a[2]),'sid':int(a[3]),'startTick':int(a[19])}
def group(pgid):
 found=[]
 for p in pathlib.Path('/proc').iterdir():
  if p.name.isdigit():
   try:
    x=identity(int(p.name))
    if x and x['pgid']==pgid:found.append(x)
   except(FileNotFoundError,PermissionError,ProcessLookupError):pass
 return found
def save(name,value):(out/name).write_text(json.dumps(value,indent=2)+'\n')
selfid=identity(os.getpid())
start=time.monotonic()
source=pathlib.Path(__file__).read_bytes();(out/'WATCHER-CONTROLLER.py').write_bytes(source)
state={'at':now(),'run':run,'job':151295502853,'head':'a06897b4e85c18e017dbd97ebfc5a294c6ff7963','observer':selfid,'bootID':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'sourceSHA256':hashlib.sha256(source).hexdigest(),'watchLimitSeconds':3300,'wholeProviderSeconds':3600,'resourceForecast':{'RAMGiB':0.125,'NEWGiB':0.0625,'sharedMacRAMGiB':0,'sharedMacNEWGiB':0},'commands':[],'autoRetry':False}
save('WATCHER.json',state);print(json.dumps({'state':'WATCHER_ENTERED','observer':selfid,'run':run}),flush=True)
def owned(args,label,timeout):
 log=out/(label+'.log')
 with log.open('xb')as f:
  p=subprocess.Popen(args,cwd=repo,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  before=identity(p.pid);assert before and before['pid']==before['pgid']==before['sid']
  rec={'command':args,'phase':label,'startedAt':now(),'identity':before,'timeoutSeconds':timeout,'signals':[]}
  save(label+'-PROCESS.json',rec)
  try:p.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   rec['timeout']=True
   if p.poll()is None:
    assert identity(p.pid)==before
    os.killpg(p.pid,signal.SIGTERM);rec['signals'].append('TERM_OWN_EXACT_LIFETIME')
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:
     assert identity(p.pid)==before
     os.killpg(p.pid,signal.SIGKILL);rec['signals'].append('KILL_OWN_EXACT_LIFETIME')
     p.wait(timeout=5)
  rec.update(exit=p.returncode,reaped=p.poll()is not None,endedAt=now(),identityAfter=identity(p.pid))
 observations=[]
 for index in range(2):
  observations.append({'at':now(),'members':group(p.pid)})
  if index==0:time.sleep(.5)
 rec['groups']=observations
 rec['logSHA256']=hashlib.sha256(log.read_bytes()).hexdigest()
 rec['physicallyClosed']=rec['reaped']and rec['identityAfter']is None and not any(x['members']for x in observations)
 save(label+'-PROCESS.json',rec);state['commands'].append(rec);save('WATCHER.json',state)
 assert rec['physicallyClosed'],rec
 return rec
try:
 watch=owned(['/usr/bin/gh','run','watch',str(run),'--repo','davidpovarsky/notebook-hebrew','--exit-status','--interval','30'],'WATCH',3300)
 detail=owned(['/usr/bin/gh','api',f'repos/davidpovarsky/notebook-hebrew/actions/runs/{run}'],'FINAL-RUN',25)
 jobs=owned(['/usr/bin/gh','api',f'repos/davidpovarsky/notebook-hebrew/actions/runs/{run}/jobs'],'FINAL-JOBS',25)
 if detail['exit']==0:
  data=json.loads((out/'FINAL-RUN.log').read_text());assert data['head_sha']==state['head']and data['run_attempt']==1
  state['actualRun']={'status':data['status'],'conclusion':data['conclusion'],'attempt':data['run_attempt'],'updatedAt':data['updated_at']}
 state['state']='WATCHER_FINISHED'
except BaseException as error:
 state.update(state='WATCHER_FAILED_PRESERVED',error=repr(error))
finally:
 state.update(finishedAt=now(),elapsedSeconds=time.monotonic()-start,childrenPhysicallyClosed=all(x.get('physicallyClosed')for x in state['commands']),nativeAcceptance='NOT_DETERMINED_BY_WATCHER')
 save('WATCHER-RESULT.json',state);print(json.dumps({'state':state['state'],'run':run,'actualRun':state.get('actualRun'),'observer':selfid,'childrenClosed':state['childrenPhysicallyClosed']}),flush=True)
raise SystemExit(0 if state['state']=='WATCHER_FINISHED' else 1)
