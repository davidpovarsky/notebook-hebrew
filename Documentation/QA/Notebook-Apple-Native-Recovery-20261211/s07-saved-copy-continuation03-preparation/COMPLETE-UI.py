# Existing UI-DONE completion pattern, with positive original-outbox qualification.
import pathlib,json,hashlib,datetime,os,subprocess,signal,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-03')
P=json.loads((E/'UI-PLAN.json').read_text());A=json.loads((E/'PHASE-ADMISSION.json').read_text());R=json.loads((E/'LAUNCH-PROCESS.json').read_text())
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()==A['planSHA256']
deadline=datetime.datetime.fromisoformat(R['deadlineUTC'])
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
assert left()>8 and not (E/'PHASE-RESULT.json').exists() and not (E/'UI-DONE.json').exists()
children=[];ok=False
def custody(name):
 p=E/name
 with p.open('x')as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'completedWithoutException':ok,'finishedHelperPIDs':children,'eachHelperStartedNewSession':True},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
custody('UI-COMPLETION-ENTRY.json')
try:
 def checked(argv,timeout):
  budget=min(timeout,left()-2);assert budget>0
  p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
  try:o,e=p.communicate(timeout=budget)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
   try:o,e=p.communicate(timeout=.3)
   except subprocess.TimeoutExpired:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    o,e=p.communicate(timeout=.2)
   raise
  assert p.returncode==0,(p.returncode,e);return o
 stateSource=E/'S07-STATE-FENCES.py';assert hashlib.sha256(stateSource.read_bytes()).hexdigest()==P['stateFencesSHA256']
 ns={};exec(compile(stateSource.read_text(),str(stateSource),'exec'),ns,ns)
 state=ns['inspect_s07'](E,P,checked)
 assert state['queueOperation']is not None and len(state['state']['outbox'])==1 and len(state['newLocalFiles'])==1
 assert state['configuration']['direction']=='both' and state['marker']=='[notebook-sync:'+state['queueOperation']['id']+']'
 intents=[]
 for p in sorted(E.glob('UI-INPUT-*-INTENT.json')):
  x=json.loads(p.read_text());r=p.with_name(p.name.replace('-INTENT.json','-RESULT.json'));assert r.is_file()
  y=json.loads(r.read_text());assert y['AXError']==0 and y['intent']['path']==str(p) and y['intent']['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
  intents.append({'action':x['request']['action'],'atUTC':x['atUTC'],'intent':str(p),'intentSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'resultSHA256':hashlib.sha256(r.read_bytes()).hexdigest()})
 assert len(intents)<=16
 for name in ['selectExistingNote','fileMenu','appleNotesMenu','queueCopy']:
  assert len([x for x in intents if x['action']==name])==1
 queue=next(x for x in intents if x['action']=='queueCopy')
 menu=next(x for x in intents if x['action']=='fileMenu')
 checkpoint=E/'SAVED-BYTES-CHECKPOINT.json';saved=json.loads(checkpoint.read_text())
 assert saved['phase']==E.name and saved['appPID']==R['appPID'] and saved['launchProcessSHA256']==hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest()
 assert saved['samples'][0]==saved['samples'][1]==state['newLocalFiles'][0] and saved['elapsedBetweenReadsSeconds']>=.6
 assert saved['expectedUTF8']=={'bytes':len(P['newNote']['markdown'].encode('utf-8')),'sha256':hashlib.sha256(P['newNote']['markdown'].encode('utf-8')).hexdigest()}
 assert datetime.datetime.fromisoformat(saved['atUTC'])<=datetime.datetime.fromisoformat(menu['atUTC'])<datetime.datetime.fromisoformat(queue['atUTC'])
 assert saved['stateSHA256']==P['protectedState']['state.json'] and saved['sessionSHA256']==P['protectedState']['session-v2.json'] and saved['direction']=='both' and saved['actualOperationID']is None
 confirmations=[];observations=[]
 for p in sorted(E.glob('UI-OBSERVATION-*.json')):
  v=json.loads(p.read_text());assert v['phase']==E.name and v['appPID']==R['appPID']
  observations.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  if datetime.datetime.fromisoformat(v['atUTC'])>=datetime.datetime.fromisoformat(queue['atUTC']):
   for w in v['windows']:
    texts=[t for n in w['AX']for k,t in n.items()if k in('title','description','value')and isinstance(t,str)]
    if 'Queued for the next sync.'in texts and 'Apple Notes Sync'in texts:
     confirmations.append({'observation':str(p),'observationSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'window':w['CG'],'screenshots':v['screenshots']})
 assert confirmations and len(observations)<=24
 result={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SAME_PRIOR_UI_CREATED_NOTE_QUEUED_BY_ORIGINAL_OUTBOX','queueOperation':state['queueOperation'],'marker':state['marker'],'newLocalFile':state['newLocalFiles'][0],'lockedPreservation':state,'savedByteCheckpointSHA256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'noCmdSHandlerClaim':True,'noNewNoteOrTextReplay':True,'historicalCreation':P['continuation'],'inputCount':len(intents),'inputs':intents,'observations':observations,'actualQueuedConfirmations':confirmations,'noNativeAppleNotesWrite':True,'noShortcutOrAppIntentInvocation':True,'noOutgoingClaimOrACKYet':True,'noAutomaticSuccessor':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children,'remainingOriginalObservationSeconds':left(),'physicalClosureStillRequired':True}
 p=E/'UI-DONE.json'
 with p.open('x')as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':result['status'],'actualOperationID':state['queueOperation']['id'],'currentStateSHA256':state['stateSHA256'],'remainingSeconds':left()}))
 ok=True
finally:
 custody('UI-COMPLETION-RETURN.json')
