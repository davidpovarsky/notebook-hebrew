import pathlib,json,hashlib,os,subprocess,time,datetime,fcntl,plistlib
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-04b')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 p=E/n;b=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':len(b)}
r=json.loads((E/'PHASE-RESULT.json').read_text());launch=json.loads((E/'LAUNCH-PROCESS.json').read_text());plan=json.loads((E/'UI-PLAN.json').read_text())
assert r['appAbsent'] and r['closureError']is None,'Physical return is independent of functional acceptance'
pids={launch['appPID'],launch['controllerPID']};groups={launch['controllerPGID']};custody=[]
for pattern in ['UI-CALL-*-ENTRY.json','UI-CALL-*-RETURN.json','UI-OBSERVATION-*.json','UI-INPUT-*-INTENT.json','UI-INPUT-*-RESULT.json','NORMAL-OPEN-RESULT.json','NORMAL-TERMINATE.json','UI-DONE.json','UI-COMPLETION-ENTRY.json','UI-COMPLETION-RETURN.json','AFTER-ACTION-ERROR-RECONCILIATION.json']:
 for p in sorted(E.glob(pattern)):
  x=json.loads(p.read_text());custody.append({'name':p.name,'sha256':sha(p)})
  for k in ['PID','observerPID','operatorPID']:
   if isinstance(x.get(k),int):pids.add(x[k])
  for k in ['PGID','observerPGID','operatorPGID']:
   if isinstance(x.get(k),int):groups.add(x[k])
  for z in x.get('finishedHelperPIDs',[]):
   assert isinstance(z,int);pids.add(z);groups.add(z)
  if p.name.startswith('NORMAL-') and isinstance(x.get('pid'),int):pids.add(x['pid']);groups.add(x['pid'])
samples=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 live=[]
 for line in raw.splitlines():
  z=line.split(None,3)
  if len(z)==4 and(int(z[0])in pids or int(z[2])in groups):live.append({'pid':int(z[0]),'ppid':int(z[1]),'pgid':int(z[2]),'comm':z[3]})
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedOwnedRows':live})
 if i==0:time.sleep(5)
physical={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED'if all(not x['remainingRecordedOwnedRows']for x in samples)else'NOT_CLOSED','phaseResultSHA256':sha(E/'PHASE-RESULT.json'),'launchSHA256':sha(E/'LAUNCH-PROCESS.json'),'recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'custodySources':custody,'signals':0,'normalAppAbsentReported':r['appAbsent'],'noAssumedAppProcessGroup':True,'helperGroupInference':'Only helpers whose reviewed run() or call() used start_new_session=True are treated as PGID=PID. Other processes use explicit recorded PGID.','noNativeOrGUIHoldAfterSuccessfulClosure':all(not x['remainingRecordedOwnedRows']for x in samples),'futureResourceReturn':{'newDiskBytes':134217728,'RAMBytes':1073741824}}
pr=save('PHYSICAL-CLOSURE.json',physical);print(json.dumps({'physical':pr,'status':physical['status'],'PIDCount':len(pids),'PGCount':len(groups),'samples':samples}),flush=True)
assert physical['status']=='PHYSICALLY_CLOSED'
# Exact outgoing recovery reconciliation uses the reviewed read-only predicate after physical return.
source=E/'S07-STATE-FENCES.py';assert sha(source)==plan['stateFencesSHA256']
ns={};exec(compile(source.read_text(),str(source),'exec'),ns,ns)
def checked(argv,timeout):return subprocess.run(argv,capture_output=True,text=True,timeout=timeout,check=True).stdout
samples=[]
for i in range(2):
 try:
  value=ns['inspect_s07'](E,plan,checked)
  samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'value':value,'guardError':None})
 except Exception as ex:
  samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'value':None,'guardError':repr(ex)})
 if i==0:time.sleep(5)
def without_time(value):
 if isinstance(value,dict):return {k:without_time(v)for k,v in value.items()if k!='atUTC'}
 if isinstance(value,list):return [without_time(x)for x in value]
 return value
stable=without_time(samples[0])==without_time(samples[1])
positive=stable and all(x['guardError']is None and x['value']['outgoingLeaseState']=='RELEASED' and x['value']['queueOperation']==plan['queueOperation'] and x['value']['state']['unclaimedOutboxIDs']==[] and x['value']['state']['acknowledged']==[]for x in samples)
done=E/'UI-DONE.json'
lr=save('LOCKED-OUTGOING-RECOVERY.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical':pr,'stableAcrossTwoReads':stable,'exactOriginalCapturedClaimReleased':positive,'samples':samples,'uiDoneSHA256':sha(done)if done.exists()else None,'noNativeAppleNotesWriteOrACKYet':True,'noAutomaticSuccessor':True})
print(json.dumps({'locked':lr,'exactOriginalCapturedClaimReleased':positive,'stable':stable,'phaseResultSHA256':sha(E/'PHASE-RESULT.json'),'physical':pr,'originalSessionSHA256':plan['protectedState']['session-v2.json']}))
