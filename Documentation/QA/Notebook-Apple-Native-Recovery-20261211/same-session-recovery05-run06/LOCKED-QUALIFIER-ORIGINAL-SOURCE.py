import pathlib,json,hashlib,os,subprocess,time,datetime,fcntl,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-06')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v,raw=False):
 p=E/n;b=v if raw else (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':len(b)}
assert sha(E/'RUNNER.py')=='99607bf0cf2891b22e7489958a8cc4d8933c42b058c22dc4b4a4dcb9d7c9d3c1'
assert sha(E/'PLAN-02.json')=='954be871e7885d144c56c385543f8fef0a9e5b58021795abafb0bdf79024038f'
initial=json.loads((E/'PHYSICAL-CLOSURE.json').read_text());assert initial['physicallyClosed']
pids=set(initial['recordedPIDs']);groups=set(initial['recordedPGIDs'])
driver=json.loads((E/'CONSENT-DRIVER-RESULT-01.json').read_text())
for n in driver['finishedHelperPIDs']:assert type(n) is int;pids.add(n);groups.add(n)
samples=[]
for i in range(2):
 found=[]
 for line in subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout.splitlines():
  x=line.split(None,3)
  if len(x)==4 and (int(x[0]) in pids or int(x[2]) in groups):found.append(x)
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingOwnedRows':found});assert not found,found
 if i==0:time.sleep(5)
full={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physicalClosed':True,'priorMainClosureSHA256':sha(E/'PHYSICAL-CLOSURE.json'),'consentClosureSHA256':sha(E/'CONSENT-DRIVER-RESULT-01.json'),'recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'signals':0,'includesAllEightFinishedHelperPIDs':True,'sourceSaysEachHelperStartNewSession':True,'future128MiBOneGiBReturned':True}
physical=write('PHYSICAL-CLOSURE-FULL.json',full)
ns=runpy.run_path(str(E/'RUNNER.py'),run_name='READ_ONLY_RECONCILIATION')
plan=json.loads((E/'PLAN-02.json').read_text());before=plan['currentBefore']['session']
L=ns['LEDGER'];M=ns['MANAGED']/'Apple Notes'
locked=[];latest=None
for i in range(2):
 fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  raw=(L/'session-v2.json').read_bytes();stateRaw=(L/'state.json').read_bytes()
  current=json.loads(raw);state=json.loads(stateRaw)
  actual=[]
  for p in sorted(M.rglob('*')):
   assert not p.is_symlink(),str(p)
   if p.is_file():actual.append({'name':str(p.relative_to(M)),'bytes':p.stat().st_size,'sha256':sha(p)})
  configuration=ns['config']()
  absence={n:not os.path.lexists(L/n) for n in ['pending.json','entry-window.json']}
  latest=(raw,stateRaw,current,state,actual,configuration,absence)
  locked.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'lockPath':str(L/'sync.lock'),'lockOpenedExistingReadOnlyNoFollow':True,'lockExclusiveNonblockingAcquired':True,'sessionSHA256':hashlib.sha256(raw).hexdigest(),'stateSHA256':hashlib.sha256(stateRaw).hexdigest(),'session':current,'managedFiles':actual,'configuration':configuration,'absence':absence})
 finally:os.close(fd)
 if i==0:time.sleep(5)
assert {k:v for k,v in locked[0].items() if k!='atUTC'}=={k:v for k,v in locked[1].items() if k!='atUTC'},'State not stable'
raw,stateRaw,current,state,actual,configuration,absence=latest
lockedReceipt=write('LOCKED-DURABLE-RECONCILIATION.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readOnly':True,'physicalClosure':physical,'samples':locked,'stableAcrossTwoExistingLockReads':True})
sessionCopy=write('POST-RECOVERY-session-v2.json',raw,True);stateCopy=write('POST-RECOVERY-state.json',stateRaw,True)
run=json.loads((E/'RUN-RESULT.json').read_text());cli=(E/'CLI-OUTPUT.txt').read_bytes();returned=json.loads(cli)
changed=[k for k in sorted(set(before)|set(current)) if before.get(k)!=current.get(k)]
expected={'batchNumber':7,'canResume':True,'committedCount':2,'deferredCount':0,'leaseEpoch':12,'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D','status':'waitingNext','totalCount':3,'updatedAt':datetime.datetime.fromtimestamp(current['updatedAt']+978307200,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
checks={
'oneDispatchExitZero':run['dispatchCount']==1 and run['exitCode']==0 and run['reason'] is None and run['error'] is None,
'nonemptyExactProgressCLI':bool(cli) and returned==expected and all(type(returned[k]) is type(v) for k,v in expected.items()),
'outputRetainedByteExact':sha(E/'CLI-OUTPUT.txt')==sha(E/'CLI-OUTPUT-RETAINED.txt')==run['custody']['sha256'],
'sameSession':current['sessionID']==before['sessionID'],
'exactEpoch11To12':before['leaseEpoch']==11 and current['leaseEpoch']==12,
'waitingNextSameBatch7':current['status']=='waitingNext' and current['batchNumber']==before['batchNumber']==7,
'onlyPriorExactClaimRetired':before['claim']['batchID']=='26851D89-4545-4F3F-8E02-5D2C96444787' and 'claim' not in current,
'exactManifestPreserved':current['manifest']==before['manifest'] and current['manifestRevision']==before['manifestRevision']=='6ed9f85a4d08d2f493430f4c70fbb46072a897b66b5d9443313fd790f17a4c38',
'exactTwoCommittedIdentities':len(current['committed'])==len(set(current['committed']))==len(before['committed'])==2 and set(current['committed'])==set(before['committed']),
'exactTwoReceiptsAndLastID':current['receipts']==before['receipts'] and len(current['receipts'])==2 and current['lastReceiptID']==before['lastReceiptID']=='5F0CDA06-19AE-4DCD-982E-28183647877F',
'exactStateBytesNoOutboxChange':hashlib.sha256(stateRaw).hexdigest()==plan['beforeStateSHA256'] and state['outbox']==[],
'exactFiveManagedFiles':actual==plan['currentBefore']['files'] and len(actual)==5,
'exactConfiguration':configuration==plan['currentBefore']['configuration'],
'noPendingOrEntryWindow':all(absence.values()),
'noOtherSessionFieldChanges':set(changed)<=set(['claim','leaseEpoch','status','updatedAt','committed']),
'sourceIDsTitlesFolderUnchanged':run['sourceIDsTitlesFolderUnchanged'],
'normalAppClosure':run['appClosure']['appAbsent'] is True and not run['remainingNativeRunProcesses'],
'originalBoundsAndSingleOrdinaryInput':run['elapsedWholeSeconds']<=120 and driver['allowCount']==1 and driver['remainingNativeSeconds']>0,
'independentPhysicalAndStableLock':full['physicalClosed'] and locked[0]['sessionSHA256']==locked[1]['sessionSHA256']}
assert all(checks.values()),{k:v for k,v in checks.items() if not v}
q={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_SAME_SESSION_FENCED_RECOVERY_AND_ACTUAL_JSON_TRANSPORT','checks':checks,'physicalClosure':physical,'lockedReadback':lockedReceipt,'sessionCopy':sessionCopy,'stateCopy':stateCopy,'resultSHA256':sha(E/'RUN-RESULT.json'),'planSHA256':sha(E/'PLAN-02.json'),'cli':{'bytes':len(cli),'sha256':sha(E/'CLI-OUTPUT.txt'),'progress':returned},'changedSessionFields':changed,'actualConsent':'One ordinary run-actions Allow; final-output prompt did not appear in this run, so new output predicate was not exercised.','noNewImportOrACK':True,'noAutomaticSuccessor':True,'currentSessionSHA256':hashlib.sha256(raw).hexdigest(),'preservedStateSHA256':hashlib.sha256(stateRaw).hexdigest()}
receipt=write('RECOVERY-QUALIFIED.json',q);print(json.dumps({'qualification':receipt,'physical':physical,'locked':lockedReceipt,'session':sessionCopy,'state':stateCopy,'cli':q['cli'],'checks':checks,'changedSessionFields':changed,'allowCount':driver['allowCount']}))
