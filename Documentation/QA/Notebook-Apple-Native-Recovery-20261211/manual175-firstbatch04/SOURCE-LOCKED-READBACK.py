import pathlib,json,hashlib,os,fcntl,datetime,time,stat,subprocess,signal
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-04')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
M=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'PHYSICAL-CLOSURE.json')=='94480a8b59e911e6028c5c1d1da7c9752d77f991c1400a24338e0c1a993c7e80'
assert L.is_dir() and not L.is_symlink()
lock=L/'sync.lock';assert lock.is_file() and not lock.is_symlink()
fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);observations=[]
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 identity=os.fstat(fd)
 for _ in range(2):
  assert (lock.stat().st_dev,lock.stat().st_ino)==(identity.st_dev,identity.st_ino)
  entries=[]
  for p in sorted(L.iterdir()):
   assert not p.is_symlink() and p.is_file() and p.stat().st_size<=512*1024
   row={'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}
   if p.suffix=='.json':row['json']=json.loads(p.read_text())
   entries.append(row)
  managed=[]
  try:
   for root,dirs,files in os.walk(M,followlinks=False):
    q=pathlib.Path(root);s=q.lstat();managed.append({'relative':str(q.relative_to(M)),'type':'directory','uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode))})
    for n in files:
     p=q/n;assert not p.is_symlink() and p.stat().st_size<=512*1024
     managed.append({'relative':str(p.relative_to(M)),'type':'file','bytes':p.stat().st_size,'sha256':sha(p)})
    assert len(managed)<=100
  except OSError as ex:managed.append({'readError':repr(ex),'path':str(M)})
  observations.append({'atUTC':now(),'ledger':entries,'managed':managed})
  if len(observations)==1:time.sleep(.2)
 assert observations[0]['ledger']==observations[1]['ledger'] and observations[0]['managed']==observations[1]['managed']
 data={'atUTC':now(),'physicalSHA256':sha(E/'PHYSICAL-CLOSURE.json'),'runResultSHA256':sha(E/'RUN-RESULT.json'),'existingLockOpenedReadOnly':True,'noO_CREAT':True,'lockExclusiveNonblockingAcquired':True,'lockDevice':identity.st_dev,'lockInode':identity.st_ino,'observations':observations,'unchangedWhileLocked':True,'noLedgerDestinationOrNotesWritesByVerifier':True,'noResumeResetReplayOrWorkflowInvocation':True}
finally:
 fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
p=E/'LOCKED-DURABLE-READBACK.json'
with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
q=subprocess.run(pre+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],capture_output=True,timeout=4,check=True)
import plistlib
prefs=plistlib.loads(q.stdout);cfg=json.loads(prefs['AppleNotesSync.configuration.v1'])
c={'configuration':cfg,'direction':prefs['AppleNotesSync.direction.v2'],'batchSize':prefs['AppleNotesSync.batchSize.v2']}
t=E/'POST-PARTIAL-CONFIGURATION.json';t.write_text(json.dumps(c,indent=2,ensure_ascii=False)+'\n');os.chown(t,501,20)
print(json.dumps({'receiptSHA256':sha(p),'existingLockStable':True,'configurationSHA256':sha(t),'configuration':c,'lastObservation':observations[-1]},ensure_ascii=False))
