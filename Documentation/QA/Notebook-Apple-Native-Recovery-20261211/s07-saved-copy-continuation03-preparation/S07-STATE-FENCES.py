# Read-only original Notes state and private-library qualification for one ordinary UI enqueue.
def inspect_s07(E, plan, checked, initial=False):
 import pathlib,json,hashlib,os,fcntl,plistlib,uuid,datetime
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
 fd=os.open(str(ledger/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  session=existing_file(ledger/'session-v2.json')
  assert sha(session)==plan['protectedState']['session-v2.json']
  raw=existing_file(ledger/'state.json');current=json.loads(raw)
  assert all(not os.path.lexists(ledger/n)for n in ['pending.json','entry-window.json'])
  files=inventory(managed);assert files==plan['managedFiles'],'Existing imported files changed'
  local=inventory(library)
  if initial:
   assert sha(raw)==plan['protectedState']['state.json']
   assert current['outbox']==[] and not current.get('outboxLeaseIDs') and not current.get('outboxClaimGeneration')
   assert not current.get('unclaimedOutboxIDs')
   continuation=plan['continuation'];priorRoot=pathlib.Path(continuation['previousEvidenceRoot'])
   for name,h in continuation['requiredPreviousReceipts'].items():
    assert sha(existing_file(priorRoot/name))==h,(name,'Previous owned evidence changed')
   prior=json.loads(existing_file(priorRoot/'LOCKED-QUEUE-RECONCILIATION.json'))
   assert prior['stableAcrossTwoReads'] and not prior['exactOneOriginalUIQueuedCopy']
   before=prior['samples'][0]['value'];assert before['queueOperation']is None
   assert before['sessionSHA256']==plan['protectedState']['session-v2.json'] and before['stateSHA256']==plan['protectedState']['state.json']
   assert local==before['localFiles']==continuation['immutablePrivateFiles'],'Only the already-created exact note may be continued'
   originalCreated=continuation['existingUIFile'];assert originalCreated in local
   assert existing_file(library/originalCreated['name']).decode('utf-8')==plan['newNote']['markdown']
   # Prior creation/typing is historical evidence, never input repeated by this continuation.
   for action,number in [('newNote','01'),('typeTitle','03'),('typeBody','04')]:
    ip=priorRoot/('UI-INPUT-'+number+'-INTENT.json');rp=priorRoot/('UI-INPUT-'+number+'-RESULT.json')
    intent=json.loads(existing_file(ip));receipt=json.loads(existing_file(rp))
    assert intent['request']['action']==action and receipt['AXError']==0
    assert receipt['intent']['path']==str(ip) and receipt['intent']['sha256']==sha(existing_file(ip))
   latest=plan['latestPriorPhase'];latestRoot=pathlib.Path(latest['evidenceRoot'])
   for name,h in latest['receipts'].items():assert sha(existing_file(latestRoot/name))==h,(name,'Latest actual continuation evidence changed')
   latestReceipt=json.loads(existing_file(latestRoot/'LOCKED-QUEUE-RECONCILIATION.json'))
   assert latestReceipt['stableAcrossTwoReads'] and not latestReceipt['exactOneOriginalUIQueuedCopy']
   latestBefore=latestReceipt['samples'][0]['value']
   assert latestBefore['queueOperation']is None and latestBefore['configuration']==plan['configuration'] and latestBefore['configuration']['direction']=='both'
   assert latestBefore['sessionSHA256']==sha(session) and latestBefore['stateSHA256']==sha(raw) and latestBefore['localFiles']==local and latestBefore['managedFiles']==files
   directionIntent=latestRoot/'UI-INPUT-06-INTENT.json';directionResult=latestRoot/'UI-INPUT-06-RESULT.json'
   di=json.loads(existing_file(directionIntent));dr=json.loads(existing_file(directionResult))
   assert di['request']['action']=='chooseBoth' and dr['AXError']==0
   assert dr['intent']=={'path':str(directionIntent),'sha256':sha(existing_file(directionIntent))}
   put('BEFORE-STATE.json',current);put('BEFORE-LOCAL-LIBRARY.json',local)
  else:
   previous=json.loads(existing_file(E/'BEFORE-STATE.json'));baseline=json.loads(existing_file(E/'BEFORE-LOCAL-LIBRARY.json'))
   allowed={'outbox','unclaimedOutboxIDs'}
   assert {k:v for k,v in current.items()if k not in allowed}=={k:v for k,v in previous.items()if k not in allowed},'Only one queue item and its never-claimed ID may change'
   assert set(current)<=set(previous)|allowed
   assert local==baseline==plan['continuation']['immutablePrivateFiles'],'No private-library creation, rename or text change in this continuation'
  # Keep the helper field name for the one historically UI-created copy; it is not new in this phase.
  added=[x for x in local if x['name']==plan['continuation']['existingUIFile']['name']]
  assert added==[plan['continuation']['existingUIFile']]
  item=added[0];p=library/item['name']
  assert p.suffix.lower()=='.md' and item['bytes']==97 and p.is_relative_to(library)
  assert existing_file(p).decode('utf-8')==plan['newNote']['markdown'],'Saved UI copy must remain byte-exact'
  ops=current['outbox'];assert len(ops)<=1
  if ops:
   op=ops[0]
   assert set(op)=={'id','kind','title','markdown'} and str(uuid.UUID(op['id'])).upper()==op['id'].upper()
   assert op['kind']=='create' and op['title']==plan['newNote']['title'] and op['markdown']==plan['newNote']['markdown']
   assert current['unclaimedOutboxIDs']==[op['id']] and not current.get('outboxLeaseIDs') and not current.get('outboxClaimGeneration')
   assert len(added)==1 and pathlib.PurePosixPath(added[0]['name']).stem==op['title']
   assert (library/added[0]['name']).read_text()==op['markdown']
   intents=[p for p in E.glob('UI-INPUT-*-INTENT.json')if json.loads(p.read_text())['request']['action']=='queueCopy']
   assert len(intents)==1,'A new outbox item requires this phase one actual queue intent'
  else:
   assert sha(raw)==plan['protectedState']['state.json'],'No queue means the original complete state bytes remain exact'
  pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
  pref=plistlib.loads(checked(pre+['/usr/bin/defaults','export',plan['bundleID'],'-'],4).encode())
  config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert config['configuration']==plan['configuration']['configuration'] and config['batchSize']==1
  assert config==plan['configuration'] and config['direction']=='both','Direction was already persisted by the prior actual Picker; no Settings change in this continuation'
  if initial:assert config==latestBefore['configuration']
  return {'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sessionSHA256':sha(session),'stateSHA256':sha(raw),'state':current,'managedFiles':files,'localFiles':local,'newLocalFiles':added,'configuration':config,'queueOperation':ops[0]if ops else None,'marker':'[notebook-sync:'+ops[0]['id']+']'if ops else None,'existingLockReadOnly':True,'allOriginalReceiptsAndEightManagedFilesPreserved':True}
 finally:os.close(fd)
