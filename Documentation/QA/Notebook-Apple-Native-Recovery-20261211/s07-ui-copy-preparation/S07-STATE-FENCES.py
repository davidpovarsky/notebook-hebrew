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
   assert not any(pathlib.PurePosixPath(x['name']).stem==plan['newNote']['title']for x in local)
   put('BEFORE-STATE.json',current);put('BEFORE-LOCAL-LIBRARY.json',local)
  else:
   previous=json.loads(existing_file(E/'BEFORE-STATE.json'));baseline=json.loads(existing_file(E/'BEFORE-LOCAL-LIBRARY.json'))
   allowed={'outbox','unclaimedOutboxIDs'}
   assert {k:v for k,v in current.items()if k not in allowed}=={k:v for k,v in previous.items()if k not in allowed},'Only one queue item and its never-claimed ID may change'
   assert set(current)<=set(previous)|allowed
   by={x['name']:x for x in local};assert all(by.get(x['name'])==x for x in baseline),'Existing private-library file changed'
  baseline=local if initial else baseline
  added=[x for x in local if x['name']not in {z['name']for z in baseline}]
  assert len(added)<=1
  if added:
   item=added[0];p=library/item['name']
   assert p.suffix.lower()=='.md' and item['bytes']<=4096 and p.is_relative_to(library)
   text=existing_file(p).decode('utf-8');assert text in ('',plan['newNote']['markdown']),'New note text differs from the exact UI payload'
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
  assert config['direction']in('importOnly','both')
  if initial:assert config==plan['configuration']
  elif config['direction']=='both':
   intents=[p for p in E.glob('UI-INPUT-*-INTENT.json')if json.loads(p.read_text())['request']['action']=='chooseBoth']
   assert len(intents)==1,'Direction changes only through this phase ordinary Picker'
  return {'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sessionSHA256':sha(session),'stateSHA256':sha(raw),'state':current,'managedFiles':files,'localFiles':local,'newLocalFiles':added,'configuration':config,'queueOperation':ops[0]if ops else None,'marker':'[notebook-sync:'+ops[0]['id']+']'if ops else None,'existingLockReadOnly':True,'allOriginalReceiptsAndEightManagedFilesPreserved':True}
 finally:os.close(fd)
