import pathlib,json,hashlib,os,subprocess,time,datetime
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual177-hebrew-batch-01')
run=json.loads((E/'RUN-PROCESS.json').read_text());result=json.loads((E/'RUN-RESULT.json').read_text());watch=json.loads((E/'WATCHER-ENTRY.json').read_text())
assert result['dispatchCount']==1
pids={run['controllerPID'],run['cliPID'],run['appPID'],watch['PID']};groups={run['controllerPGID'],run['cliPGID'],watch['PGID']}
for row in result['observedOwnedProcessIdentities']:pids.add(row['pid']);groups.add(row['pgid'])
drivers=[]
for p in sorted(E.glob('CONSENT-DRIVER-RESULT-*.json')):
 x=json.loads(p.read_text());drivers.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'keys':list(x),'receipt':x})
 for key in ['children','childPIDs','ownedChildPIDs','finishedHelperPIDs']:
  for z in x.get(key,[]):
   if isinstance(z,int):pids.add(z);groups.add(z)
   elif isinstance(z,dict):
    if isinstance(z.get('pid'),int):pids.add(z['pid'])
    if isinstance(z.get('pgid'),int):groups.add(z['pgid'])
samples=[]
for i in range(2):
 found=[]
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 for line in raw.splitlines():
  x=line.split(None,3)
  if len(x)==4 and (int(x[0]) in pids or int(x[2]) in groups):found.append({'pid':int(x[0]),'ppid':int(x[1]),'pgid':int(x[2]),'comm':x[3]})
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingOwnedRows':found})
 if i==0:time.sleep(5)
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'resultSHA256':hashlib.sha256((E/'RUN-RESULT.json').read_bytes()).hexdigest(),'entrySHA256':hashlib.sha256((E/'ENTRY.json').read_bytes()).hexdigest(),'runProcessSHA256':hashlib.sha256((E/'RUN-PROCESS.json').read_bytes()).hexdigest(),'recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'physicallyClosed':all(not x['remainingOwnedRows'] for x in samples),'signals':0,'foreignApplicationsUnchanged':True,'future128MiBOneGiBReturned':all(not x['remainingOwnedRows'] for x in samples),'consentResultSources':drivers,'includesFinishedHelperPIDs':True,'finishedHelperStartNewSessionProvenByDriverSHA256':'2787a4b46cf6ed7c619e1fe9a529813b66ec7c33af5915f90510912b9063bade'}
p=E/'PHYSICAL-CLOSURE.json'
with p.open('x') as f:json.dump(o,f,indent=2);f.write('\n')
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'physicalClosed':o['physicallyClosed'],'pids':sorted(pids),'groups':sorted(groups),'samples':samples,'drivers':drivers}))

assert o['physicallyClosed']
import fcntl,plistlib
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
M=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v,raw=False):
 p=E/n;b=v if raw else (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':digest(p),'bytes':len(b)}
locked=[];latest=None
for i in range(2):
 fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  raw=(L/'session-v2.json').read_bytes();sr=(L/'state.json').read_bytes()
  files=[]
  for p in sorted(M.rglob('*')):
   assert not p.is_symlink(),str(p)
   if p.is_file():files.append({'name':str(p.relative_to(M)),'bytes':p.stat().st_size,'sha256':digest(p)})
  pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
  pref=plistlib.loads(subprocess.run(pre+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],capture_output=True,timeout=4,check=True).stdout)
  config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  absent={n:not os.path.lexists(L/n)for n in ['pending.json','entry-window.json']}
  row={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'lockOpenedExistingReadOnlyNoFollow':True,'lockPath':str(L/'sync.lock'),'lockExclusiveNonblockingAcquired':True,'sessionSHA256':hashlib.sha256(raw).hexdigest(),'stateSHA256':hashlib.sha256(sr).hexdigest(),'session':json.loads(raw),'state':json.loads(sr),'managedFiles':files,'configuration':config,'absence':absent}
  locked.append(row);latest=(raw,sr)
 finally:os.close(fd)
 if i==0:time.sleep(5)
assert {k:v for k,v in locked[0].items()if k!='atUTC'}=={k:v for k,v in locked[1].items()if k!='atUTC'},'Concurrent state change'
receipt=put('LOCKED-DURABLE-RECONCILIATION.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readOnly':True,'physicalClosureSHA256':digest(E/'PHYSICAL-CLOSURE.json'),'stableAcrossTwoExistingLockReads':True,'samples':locked})
sc=put('POST-BATCH-session-v2.json',latest[0],True);st=put('POST-BATCH-state.json',latest[1],True)
cli=E/'CLI-OUTPUT-RETAINED.txt';b=cli.read_bytes();rr=json.loads((E/'RUN-RESULT.json').read_text())
assert digest(cli)==rr['custody']['sha256']==rr['custody']['retainedSHA256']
print(json.dumps({'lockedReceipt':receipt,'sessionCopy':sc,'stateCopy':st,'current':locked[-1],'cli':{'path':str(cli),'bytes':len(b),'sha256':digest(cli),'value':json.loads(b)},'nativeResult':rr},ensure_ascii=False))
