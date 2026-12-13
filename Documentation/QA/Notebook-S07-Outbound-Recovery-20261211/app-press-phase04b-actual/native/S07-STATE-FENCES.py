# Original read-only locked state predicate, narrowed to one supported outgoing-claim release.
def inspect_s07(E, plan, checked, initial=False):
 import pathlib,json,hashlib,os,fcntl,plistlib,datetime
 ledger=pathlib.Path(plan['ledgerPath']);library=pathlib.Path(plan['privateLibrary']);managed=pathlib.Path(plan['managedRoot'])
 def sha(b):return hashlib.sha256(b).hexdigest()
 def existing_file(p):
  assert not p.is_symlink() and p.is_file(),str(p)
  return p.read_bytes()
 def inventory(root):
  xs=sorted(root.rglob('*'));assert len(xs)<=1024 and all(not p.is_symlink()for p in xs)
  out=[];total=0
  for p in xs:
   if p.is_file():
    b=p.read_bytes();total+=len(b);assert total<=8388608
    out.append({'name':str(p.relative_to(root)),'bytes':len(b),'sha256':sha(b)})
  return out
 def put(name,value):
  p=E/name
  with p.open('x')as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
  os.chown(p,501,20)
 prior=plan['priorConsumer'];priorRoot=pathlib.Path(prior['evidenceRoot'])
 if initial:
  for name,h in prior['receipts'].items():assert sha(existing_file(priorRoot/name))==h,(name,'Actual terminated consumer custody changed')
 original=json.loads(existing_file(priorRoot/'LOCKED-OUTBOX-RECONCILIATION.json'))
 assert original['stableAcrossTwoReads'] and original['actualOutgoingState']=='CLAIMED_NO_ACK'
 before=original['samples'][0];expected=before['state']
 claim=plan['recovery']['expectedClaim']
 assert expected['outboxLeaseIDs']==claim['operationIDs'] and expected['outboxClaimGeneration']==claim['generation']
 assert expected['unclaimedOutboxIDs']==[] and expected['acknowledged']==[] and expected['outbox']==[plan['queueOperation']]
 released=dict(expected);released.pop('outboxLeaseIDs');released.pop('outboxClaimGeneration')
 fd=os.open(str(ledger/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  session=existing_file(ledger/'session-v2.json');assert sha(session)==plan['protectedState']['session-v2.json']==before['sessionSHA256']
  raw=existing_file(ledger/'state.json');current=json.loads(raw)
  assert sorted(p.name for p in ledger.iterdir())==['session-v2.json','state.json','sync.lock']
  assert all(not os.path.lexists(ledger/n)for n in ['pending.json','entry-window.json'])
  files=inventory(managed);assert files==plan['managedFiles']==before['managedFiles'],'All eight imported files remain exact'
  local=inventory(library);assert local==plan['continuation']['immutablePrivateFiles']==before['privateFiles'],'No new file, rename or text input'
  item=plan['continuation']['existingUIFile'];assert local==[item]
  p=library/item['name'];assert item['bytes']==97 and sha(existing_file(p))==item['sha256']
  assert existing_file(p).decode('utf-8')==plan['newNote']['markdown']==plan['queueOperation']['markdown']
  if current==expected:
   leaseState='CLAIMED'
   assert sha(raw)==plan['protectedState']['state.json']==before['stateSHA256']
  else:
   assert current==released,'Only the exact original supported recovery may remove lease IDs and generation'
   leaseState='RELEASED'
   assert not initial and 'outboxLeaseIDs'not in current and 'outboxClaimGeneration'not in current
   intents=[p for p in E.glob('UI-INPUT-*-INTENT.json')if json.loads(p.read_text())['request']['action']=='confirmResumeInterruptedSend']
   assert len(intents)==1,'A released claim requires the sole current original confirmation intent'
   assert json.loads(intents[0].read_text())['expectedOutboundClaim']==claim
  assert current['outbox']==[plan['queueOperation']] and current['unclaimedOutboxIDs']==[] and current['acknowledged']==[]
  pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
  pref=plistlib.loads(checked(pre+['/usr/bin/defaults','export',plan['bundleID'],'-'],4).encode())
  config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert config==plan['configuration']==before['configuration'] and config['direction']=='both'
  if initial:
   assert leaseState=='CLAIMED'
   put('BEFORE-STATE.json',current);put('BEFORE-LOCAL-LIBRARY.json',local)
  else:
   assert json.loads(existing_file(E/'BEFORE-STATE.json'))==expected and json.loads(existing_file(E/'BEFORE-LOCAL-LIBRARY.json'))==local
  return {'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sessionSHA256':sha(session),'stateSHA256':sha(raw),'state':current,'managedFiles':files,'localFiles':local,'newLocalFiles':[item],'configuration':config,'queueOperation':plan['queueOperation'],'marker':plan['marker'],'outgoingLeaseState':leaseState,'originalExpectedClaim':claim,'unclaimedIDsRemainEmpty':True,'noAcknowledgement':True,'existingLockReadOnly':True,'allOriginalReceiptsAndEightManagedFilesPreserved':True}
 finally:os.close(fd)
