import pathlib,json,hashlib,subprocess,os,time,datetime,fcntl,base64
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-02')
proof=E/'PREADMISSION-AQUA-FOCUS-01.json';assert hashlib.sha256(proof.read_bytes()).hexdigest()=='436c4ee87a4fe5156c993748cf0b22d053606ca18191e8b3261f4c0c61cac439'
v=json.loads(proof.read_text());child=json.loads(v['stdout'])
pids={v['outerContext']['PID'],v['childPID'],child['PID']};groups={v['outerContext']['PGID'],v['childPGID'],child['PGID']}
oldScript='/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_ae53cd50d09b4a658d632d8255071216/script.py'
samples=[]
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
for i in range(2):
 r=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,args='],capture_output=True,text=True,timeout=4,check=True);rows=[]
 for line in r.stdout.splitlines():
  x=line.split(None,3)
  if len(x)==4 and (int(x[0])in pids or int(x[2])in groups or oldScript in x[3]):
   if int(x[0])!=os.getpid() and int(x[2])!=os.getpgrp():rows.append(x)
 fd=os.open(L/'sync.lock',os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  state=(L/'state.json').read_bytes();session=(L/'session-v2.json').read_bytes()
  assert hashlib.sha256(state).hexdigest()=='1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b'
  assert hashlib.sha256(session).hexdigest()=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
 finally:os.close(fd)
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedRows':rows,'stateSHA256':hashlib.sha256(state).hexdigest(),'sessionSHA256':hashlib.sha256(session).hexdigest(),'existingLedgerLockAcquiredReadOnly':True})
 if i==0:time.sleep(5)
assert all(not s['remainingRecordedRows']for s in samples),samples
absent={n:not os.path.lexists(E/n)for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']}
assert all(absent.values()),absent
out={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'FULLY_RETURNED_PRE_ADMISSION_REFUSAL','recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'oldFailedScriptPath':oldScript,'samples':samples,'absence':absent,'stageCompleteButNativeNotEntered':True,'QAAppLaunchCount':0,'SettingsRequestCount':0,'SettingsConfirmationCount':0,'inputCount':0,'signals':0,'stateChanged':False,'foreignAuthenticationInput':False,'metadataOnlyAXRequestSHA256':hashlib.sha256(proof.read_bytes()).hexdigest(),'nativeScopeNeverAcquired':True,'tinyReadScopeReturned':True}
p=E/'PREADMISSION-REFUSAL-PHYSICAL.json'
with p.open('x')as f:json.dump(out,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'receipt':out,'rawBase64':base64.b64encode(p.read_bytes()).decode(),'queryRawBase64':base64.b64encode(proof.read_bytes()).decode()}))
