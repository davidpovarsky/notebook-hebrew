import pathlib,json,subprocess,os,signal,time,hashlib,datetime,traceback
B=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49171836256');B.mkdir();E=B/'WATCH01';E.mkdir();(E/'observer.py').write_bytes(pathlib.Path(__file__).read_bytes())
RUN=49171836256;HEAD='8f14cb43fa32be30a8ff8db5f88c3b431d7bd356';REPO='davidpovarsky/notebook-hebrew';now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat();sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,v):(E/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def identity(pid):
 try:
  p=pathlib.Path('/proc')/str(pid);raw=(p/'stat').read_text().rsplit(')',1)[1].split();return {'pid':pid,'ppid':int(raw[1]),'pgid':int(raw[2]),'session':int(raw[3]),'birthTicks':int(raw[19]),'uid':p.stat().st_uid}
 except FileNotFoundError:return None
def same(a,b):return b is not None and all(a[k]==b[k] for k in ('pid','pgid','session','birthTicks','uid'))
def group(pid):
 found=[]
 for p in pathlib.Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   r=identity(int(p.name))
   if r and r['pgid']==pid:found.append(r)
  except (ProcessLookupError,PermissionError):continue
 return found
pre=json.loads(subprocess.check_output(['/usr/bin/gh','api','--allow-escape-sequences','repos/'+REPO+'/actions/runs/'+str(RUN)],text=True,timeout=20));assert pre['head_sha']==HEAD and pre['run_attempt']==1
command=['/usr/bin/gh','run','watch',str(RUN),'--repo',REPO,'--interval','30','--exit-status']
result={'at':now(),'runID':RUN,'headSHA':HEAD,'command':command,'scope':'Observe existing single CI run only; no dispatch or rerun','timeoutSeconds':2400,'signals':[],'forecastRAMBytes':134217728,'forecastNewBytes':16777216}
try:
 with (E/'watch.log').open('wb') as log:
  child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  ident=identity(child.pid);assert ident and ident['pgid']==ident['session']==child.pid
  result.update(pid=child.pid,pgid=child.pid,identity=ident);save('ENTRY.json',result)
  try:code=child.wait(timeout=2400)
  except subprocess.TimeoutExpired:
   assert same(ident,identity(child.pid)), 'Watcher changed identity; no signal'
   os.killpg(child.pid,signal.SIGTERM);result['signals'].append({'at':now(),'signal':'SIGTERM','identity':ident})
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:
    assert same(ident,identity(child.pid)), 'Watcher changed identity; no signal'
    os.killpg(child.pid,signal.SIGKILL);result['signals'].append({'at':now(),'signal':'SIGKILL','identity':ident});code=child.wait(timeout=5)
   result['error']='Watch deadline expired; CI not cancelled or rerun'
 result['watchExitCode']=code;result['watchReaped']=True
 samples=[]
 for i in range(2):
  samples.append({'at':now(),'sample':i+1,'groupIdentities':group(child.pid)})
  if i==0:time.sleep(.2)
 result['watchGroupObservations']=samples;result['watchGroupClosed']=all(not x['groupIdentities'] for x in samples);assert result['watchGroupClosed']
 actual=json.loads(subprocess.check_output(['/usr/bin/gh','api','--allow-escape-sequences','repos/'+REPO+'/actions/runs/'+str(RUN)],text=True,timeout=20));assert actual['head_sha']==HEAD
 save('RUN-TERMINAL-OR-ACTUAL.json',actual);result['actualRun']={k:actual[k] for k in ['id','head_sha','status','conclusion','run_attempt','updated_at','html_url']}
except BaseException as error:result.update(observerError=repr(error),traceback=traceback.format_exc())
finally:
 result.update(finishedAt=now(),watchLogSHA256=sha(E/'watch.log') if (E/'watch.log').exists() else None);save('RESULT.json',result);print(json.dumps(result,ensure_ascii=False))
