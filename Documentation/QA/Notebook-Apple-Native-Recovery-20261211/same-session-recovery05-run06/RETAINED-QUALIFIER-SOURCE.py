import pathlib,json,hashlib,datetime,os
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-06')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(n):return {'path':str(E/n),'sha256':sha(E/n),'bytes':(E/n).stat().st_size}
def save(n,o):
 with (E/n).open('x') as f:json.dump(o,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(E/n,501,20);return ref(n)
plan=json.loads((E/'PLAN-02.json').read_text());before=plan['currentBefore']['session']
locked=json.loads((E/'LOCKED-DURABLE-RECONCILIATION.json').read_text());latest=locked['samples'][-1]
current=json.loads((E/'POST-RECOVERY-session-v2.json').read_text());state=json.loads((E/'POST-RECOVERY-state.json').read_text())
assert sha(E/'POST-RECOVERY-session-v2.json')==latest['sessionSHA256'] and current==latest['session']
actual=latest['managedFiles'];configuration=latest['configuration'];absence=latest['absence']
physical=json.loads((E/'PHYSICAL-CLOSURE-FULL.json').read_text());driver=json.loads((E/'CONSENT-DRIVER-RESULT-01.json').read_text());run=json.loads((E/'RUN-RESULT.json').read_text())
cli=(E/'CLI-OUTPUT-RETAINED.txt').read_bytes();returned=json.loads(cli);custody=json.loads((E/'OUTPUT-CUSTODY.json').read_text())
changed=[k for k in sorted(set(before)|set(current)) if before.get(k)!=current.get(k)]
expected={'batchNumber':7,'canResume':True,'committedCount':2,'deferredCount':0,'leaseEpoch':12,'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D','status':'waitingNext','totalCount':3,'updatedAt':datetime.datetime.fromtimestamp(current['updatedAt']+978307200,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
old=E.parent/'qa-manual175-nextbatch-03/POST-BATCH-session-v2.json'
checks={
'oneDispatchExitZero':run['dispatchCount']==1 and run['exitCode']==0 and run['reason'] is None and run['error'] is None,
'observedNonemptyExactProgressCLI':bool(cli) and returned==expected and all(type(returned[k]) is type(v) for k,v in expected.items()),
'originalOutputRetainedBeforeClosureByteExact':custody['exists'] is True and custody['retained'] is True and len(cli)==custody['bytes']==211 and sha(E/'CLI-OUTPUT-RETAINED.txt')==custody['sha256']==custody['retainedSHA256']==run['custody']['sha256'],
'exactPriorPartialSessionSource':sha(old)==plan['beforeSessionSHA256']=='3a215e53707865353061631706abb1e9583c6223e0af0cf40ac59925e0bc00e3' and json.loads(old.read_text())==before,
'sameSession':current['sessionID']==before['sessionID'],
'exactEpoch11To12':before['leaseEpoch']==11 and current['leaseEpoch']==12,
'waitingNextSameBatch7':current['status']=='waitingNext' and current['batchNumber']==before['batchNumber']==7,
'onlyPriorExactClaimRetired':bool(before.get('claim')) and 'claim' not in current,
'exactManifestPreserved':current['manifest']==before['manifest'] and current['manifestRevision']==before['manifestRevision']=='6ed9f85a4d08d2f493430f4c70fbb46072a897b66b5d9443313fd790f17a4c38',
'exactTwoCommittedIdentities':len(current['committed'])==len(set(current['committed']))==len(before['committed'])==2 and set(current['committed'])==set(before['committed']),
'exactTwoReceiptsAndLastID':current['receipts']==before['receipts'] and len(current['receipts'])==2 and current['lastReceiptID']==before['lastReceiptID']=='5F0CDA06-19AE-4DCD-982E-28183647877F',
'exactStateBytesNoOutboxChange':sha(E/'POST-RECOVERY-state.json')==plan['beforeStateSHA256'] and state['outbox']==[],
'exactFiveManagedFiles':actual==plan['currentBefore']['files'] and len(actual)==5,
'exactConfiguration':configuration==plan['currentBefore']['configuration'],
'noPendingOrEntryWindow':all(absence.values()),
'noOtherSessionFieldChanges':set(changed)<=set(['claim','leaseEpoch','status','updatedAt','committed']),
'sourceIDsTitlesFolderUnchanged':run['sourceIDsTitlesFolderUnchanged'],
'normalAppClosure':run['appClosure']['appAbsent'] is True and not run['remainingNativeRunProcesses'],
'originalBoundsAndSingleOrdinaryInput':run['elapsedWholeSeconds']<=120 and driver['allowCount']==1 and driver['remainingNativeSeconds']>0,
'independentFullPhysicalAndStableLock':physical['physicalClosed'] and locked['stableAcrossTwoExistingLockReads'] and locked['samples'][0]['sessionSHA256']==latest['sessionSHA256']}
assert all(checks.values()),{k:v for k,v in checks.items() if not v}
q={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_SAME_SESSION_FENCED_RECOVERY_AND_OBSERVED_JSON_TRANSPORT','checks':checks,'physicalClosure':ref('PHYSICAL-CLOSURE-FULL.json'),'lockedReadback':ref('LOCKED-DURABLE-RECONCILIATION.json'),'sessionCopy':ref('POST-RECOVERY-session-v2.json'),'stateCopy':ref('POST-RECOVERY-state.json'),'resultSHA256':sha(E/'RUN-RESULT.json'),'planSHA256':sha(E/'PLAN-02.json'),'cli':{'originalPath':str(E/'CLI-OUTPUT.txt'),'originalPathPresentAtLaterReadback':os.path.lexists(E/'CLI-OUTPUT.txt'),'retained':ref('CLI-OUTPUT-RETAINED.txt'),'custody':ref('OUTPUT-CUSTODY.json'),'progress':returned,'laterOriginalPathAbsence':ref('READBACK-ORIGINAL-OUTPUT-PATH-ABSENCE.json'),'laterPathAbsenceCause':'UNKNOWN; actual original read and durable byte-identical retained custody prove this run delivered211B, without claiming the original transport path persists.'},'changedSessionFields':changed,'retiredClaim':before['claim'],'actualConsent':'One ordinary run-actions Allow. No final-output Privacy prompt appeared, so the new output-prompt predicate was not exercised in this run.','noNewImportOrACK':True,'noAutomaticSuccessor':True,'currentSessionSHA256':sha(E/'POST-RECOVERY-session-v2.json'),'preservedStateSHA256':sha(E/'POST-RECOVERY-state.json'),'readOnlyQualifierOriginalAttemptFailurePreserved':'FileNotFoundError on later CLI-OUTPUT.txt read; final qualifier uses the original deliberate retained output/custody and preserves disappearance separately.'}
receipt=save('RECOVERY-QUALIFIED.json',q)
print(json.dumps({'qualification':receipt,'physical':q['physicalClosure'],'locked':q['lockedReadback'],'session':q['sessionCopy'],'state':q['stateCopy'],'output':q['cli']['retained'],'progress':returned,'checks':checks,'changedSessionFields':changed,'retiredClaim':before['claim']}))
