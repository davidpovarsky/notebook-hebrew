#!/usr/bin/env python3
"""Bound the unchanged application-v1 producer/check at this private Mac path."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,shutil,signal,subprocess,time,sys
ROOT=Path('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c')
SOURCE=ROOT/'source-e16-02'
SDK=SOURCE/'Dependencies/Hanlin'
GIB=1024**3
EXPECTED={
 'Tools/Hanlin/prepare_sdk.py':'61de77144b53886136569d916395f61a9fa6a5c9facb5e780f24c97e8c36ff25',
 'Tools/Hanlin/application_source.py':'f014ab627b7cd96036032d82394c14abcfd1dbbb794650e7e0d3c921b61502d7',
 'Tools/Hanlin/application-source.json':'1f82db26ad279ca24f4ae99c09f4ab939ae829f520e41c8b50deadb2c707dbc6',
 'Dependencies/Hanlin/Scripts/SDK/install.py':'783e10837e4203056b0505104fae75d2debb77fc793ae4a538a419bb6a321076',
 'Dependencies/Hanlin/Scripts/SDK/native_artifacts.py':'3be7bccbde64f269d837713740a4edbca9a2868118755fd78393b51f0a614a66'}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def save(p,v):
 with p.open('x') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def git(root,*a):
 return subprocess.run(['git','--no-replace-objects','-C',str(root),*a],capture_output=True,text=True,check=True,timeout=15).stdout.strip()
def processes(group):
 # Darwin -g selects this owned process group; verified on this Mac with
 # live own PIDs and two returned groups. Never enumerate global processes.
 result=subprocess.run(['/bin/ps','-g',str(group),'-o','pid=,ppid=,pgid=,rss=,lstart='],capture_output=True,text=True,timeout=15)
 if result.returncode==1 and not result.stdout.strip() and not result.stderr.strip():return []
 if result.returncode!=0:raise RuntimeError('owned process-group observation failed: '+repr((result.returncode,result.stderr)))
 rows=[]
 for line in result.stdout.splitlines():
  c=line.split()
  if len(c)!=9:raise RuntimeError('unexpected owned process-group row: '+repr(line))
  if int(c[2])!=group:raise RuntimeError('observer returned a foreign process group')
  rows.append({'pid':int(c[0]),'ppid':int(c[1]),'pgid':int(c[2]),'rssBytes':int(c[3])*1024,'birth':' '.join(c[4:9])})
 return rows
def stop_owned(p):
 # Popen still owns an unreaped direct child here; its PID cannot be a reused
 # unrelated process. No signal is sent after a natural direct-child return.
 if p.poll() is not None:return
 if os.getpgid(p.pid)!=p.pid:raise RuntimeError('owned direct-child process group changed')
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 try:p.wait(timeout=8)
 except subprocess.TimeoutExpired:
  if os.getpgid(p.pid)!=p.pid:raise RuntimeError('owned direct-child process group changed before final stop')
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  p.wait(timeout=5)
def available_memory():
 # Bounded system-memory metadata only; no process enumeration.
 raw=subprocess.run(['/usr/bin/vm_stat'],capture_output=True,text=True,check=True,timeout=5).stdout
 page=int(re.search(r'page size of (\d+) bytes',raw).group(1))
 return sum(int(re.search(re.escape(k)+r':\s*(\d+)',raw).group(1)) for k in ('Pages free','Pages inactive','Pages speculative'))*page
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('phase',choices=['install','check'])
 parser.add_argument('--attempt',required=True)
 parser.add_argument('--admission',type=Path,required=True)
 args=parser.parse_args();assert re.fullmatch(r'[0-9]{2}',args.attempt)
 assert os.getuid()==501 and ROOT.is_dir() and SOURCE.is_dir()
 assert sys.version_info>=(3,11), 'The original native helper requires hashlib.file_digest'
 ev=ROOT/('mac-'+args.phase+'-attempt'+args.attempt);assert not ev.exists()
 admission=json.loads(args.admission.read_text())
 assert admission['kind']=='NOTEBOOK_NATIVE73FF_SOURCE_ONLY'
 assert 0<=time.time()-admission['createdAtUnix']<=120
 assert admission['operator']=='agent-c46aa53883d943cba57c7588e09e625b'
 assert admission['ownRAMBytes']==2*GIB
 assert admission['ownNewBytes']==(3*GIB if args.phase=='install' else GIB)
 assert admission['originalProducerFlagsUnchanged'] is True
 for x in admission['peerFiles']:
  assert sha(Path(x['path']))==x['sha256'],x['path']
 for name,expected in EXPECTED.items():assert sha(SOURCE/name)==expected,name
 assert git(SOURCE,'rev-parse','HEAD')=='e16c4ddffa7b6e594e50a2296b36556398c902c3'
 assert git(SOURCE,'status','--porcelain')==''
 assert git(SDK,'rev-parse','HEAD')=='73ff7415a09fa4884ac7dc7447e9a76a6b5c8548'
 assert not(SDK/'.git/objects/info/alternates').exists()
 marker=SDK/'.hanlin-sdk/pinkha-application-source.json'
 before_marker=sha(marker) if marker.exists() else None
 if args.phase=='install':
  assert before_marker is None
  assembled=json.loads((ROOT/'source-assembly05/RESULT.json').read_text())
  assert assembled['status']=='PRIVATE_SOURCE_CANDIDATE_ASSEMBLED' and assembled['applicationMarkerAbsent']
  assert json.loads((ROOT/'source-assembly05/CLOSURE.json').read_text())['forecastFutureRAMBytes']==0
 else:
  assert before_marker is not None
  prior=json.loads((ROOT/'mac-install-attempt03/RESULT.json').read_text())
  assert prior['originalExit']==0 and prior['applicationMarkerSHA256']==before_marker
  assert json.loads((ROOT/'mac-install-attempt03/CLOSURE.json').read_text())['forecastFutureRAMBytes']==0
 vm=subprocess.run(['vm_stat'],capture_output=True,text=True,check=True,timeout=5).stdout
 pagesize=int(re.search(r'page size of (\d+) bytes',vm).group(1))
 pages={k:int(re.search(re.escape(k)+r':\s*(\d+)',vm).group(1)) for k in ('Pages free','Pages inactive','Pages speculative')}
 available=sum(pages.values())*pagesize;free=shutil.disk_usage(ROOT).free
 assert available>=admission['ownRAMBytes']+admission['peerRAMBytes']+admission['osRAMBytes'],available
 assert free>=admission['ownNewBytes']+admission['peerNewBytes']+admission['osNewBytes'],free
 ev.mkdir();start=time.monotonic()
 for name in ('mac-tmp','mac-cache','mac-module-cache','mac-clang-cache'):
  p=ROOT/name;p.mkdir(exist_ok=True);assert p.is_dir() and not p.is_symlink()
 environment=dict(os.environ)
 environment.update({'DEVELOPER_DIR':'/Applications/Xcode.app/Contents/Developer','PYTHONDONTWRITEBYTECODE':'1','GIT_TERMINAL_PROMPT':'0','TMPDIR':str(ROOT/'mac-tmp'),'XDG_CACHE_HOME':str(ROOT/'mac-cache'),'SWIFTPM_MODULECACHE_OVERRIDE':str(ROOT/'mac-module-cache'),'CLANG_MODULE_CACHE_PATH':str(ROOT/'mac-clang-cache')})
 command=[sys.executable,str(SOURCE/'Tools/Hanlin/prepare_sdk.py'),'--mode','application-v1','--source',str(SDK),'--application-cache',str(ROOT/'native-cache')]
 if args.phase=='check':command.append('--check')
 seconds=720 if args.phase=='install' else 120
 entry={'utc':now(),'pid':os.getpid(),'pgid':os.getpgrp(),'originalCommand':command,'pythonRuntime':sys.version,'pythonExecutable':sys.executable,'sourceRevision':git(SOURCE,'rev-parse','HEAD'),'sdkRevision':git(SDK,'rev-parse','HEAD'),'originalInputSHA256':EXPECTED,'admission':admission,'availableEstimateBytes':available,'diskFreeBytes':free,'memoryMetric':'vm_stat free+inactive+speculative','runtimeSeconds':seconds,'nativeOrBuild':False,'applicationMarkerBeforeSHA256':before_marker}
 save(ev/'ENTRY.json',entry)
 observations=[];reason=None;p=None;known={};controller_error=None;stop_error=None
 try:
  with (ev/'stdout.log').open('xb') as stdout,(ev/'stderr.log').open('xb') as stderr:
   p=subprocess.Popen(command,cwd=SOURCE,env=environment,stdout=stdout,stderr=stderr,start_new_session=True)
   save(ev/'command-01-entry.json',{'utc':now(),'pid':p.pid,'pgid':p.pid,'argv':command})
   while p.poll() is None:
    rows=processes(p.pid);rss=sum(x['rssBytes'] for x in rows)
    for row in rows:known[(row['pid'],row['birth'])]=row
    observation={'utc':now(),'rssBytes':rss,'processes':rows}
    if len(observations)%10==0:
     observation['availableRAMBytes']=available_memory()
     observation['osRAMReserveBytes']=admission['osRAMBytes']
     if observation['availableRAMBytes']<admission['osRAMBytes']:
      reason='AMBIENT_MEMORY_RESERVE'
    observations.append(observation)
    if reason is not None:break
    if rss>admission['ownRAMBytes']:reason='OWN_RSS_LIMIT';break
    if time.monotonic()-start>seconds:reason='ORIGINAL_COMMAND_DEADLINE';break
    time.sleep(.5)
   if reason is not None:stop_owned(p)
   p.wait()
 except Exception as error:
  controller_error={'type':type(error).__name__,'message':str(error)}
  if reason is None:reason='CONTROLLER_OBSERVER_OR_EXECUTION_ERROR'
  if p is not None:
   try:stop_owned(p)
   except Exception as error:stop_error={'type':type(error).__name__,'message':str(error)}
 finally:
  save(ev/'RESOURCE-OBSERVATIONS.json',observations)
 if p is None:
  save(ev/'RESULT.json',{'utc':now(),'status':'CONTROLLER_DID_NOT_START_ORIGINAL_COMMAND','originalExit':None,'controllerError':controller_error,'stopError':stop_error,'nativeOrBuild':False})
  raise RuntimeError('original command was not started')
 p.poll()
 save(ev/'command-01-result.json',{'utc':now(),'exit':p.returncode,'timedOut':reason=='ORIGINAL_COMMAND_DEADLINE','stopReason':reason,'controllerError':controller_error,'stopError':stop_error})
 groups=[];groups_complete=True
 for i in range(2):
  try:
   rows=processes(p.pid);groups.append({'utc':now(),'ownedGroup':rows,'observed':True})
   for row in rows:known[(row['pid'],row['birth'])]=row
   if rows:groups_complete=False
  except Exception as error:
   groups_complete=False
   groups.append({'utc':now(),'observed':False,'errorType':type(error).__name__,'message':str(error)})
  if i==0:time.sleep(.4)
 result={'utc':now(),'status':'ORIGINAL_SOURCE_'+args.phase.upper()+'_RETURNED','phase':args.phase,'originalExit':p.returncode,'stopReason':reason,'controllerError':controller_error,'stopError':stop_error,'ownedGroupReturnComplete':groups_complete,'elapsedSeconds':time.monotonic()-start,'peakObservedOwnedRSSBytes':max([x['rssBytes'] for x in observations] or [0]),'knownOwnedProcesses':list(known.values()),'ownedGroupObservations':groups,'applicationMarkerSHA256':sha(marker) if marker.exists() else None,'applicationMarkerBytes':marker.stat().st_size if marker.exists() else None,'sourceHEADUnchanged':git(SOURCE,'rev-parse','HEAD')==entry['sourceRevision'],'sourceTrackedClean':git(SOURCE,'status','--porcelain')=='','nativeOrBuild':False,'diskFreeBytesAfter':shutil.disk_usage(ROOT).free}
 for name,expected in EXPECTED.items():assert sha(SOURCE/name)==expected,name
 if p.returncode==0:
  assert marker.exists()
  data=json.loads(marker.read_text());assert data['acceptance']=='ORIGINAL_INSTALLATION_AND_PHYSICAL_SOURCE_INVENTORY_ONLY'
  result.update(inventoryEntries=len(data['inventory']),products=data['products'],acceptance=data['acceptance'])
  if args.phase=='check':assert result['applicationMarkerSHA256']==before_marker
 save(ev/'RESULT.json',result);print(json.dumps(result));assert p.returncode==0 and reason is None and controller_error is None and stop_error is None and groups_complete,result
if __name__=='__main__':main()
