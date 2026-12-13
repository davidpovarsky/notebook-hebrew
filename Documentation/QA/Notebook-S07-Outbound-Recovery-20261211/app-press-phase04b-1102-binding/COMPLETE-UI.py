# Existing UI-DONE completion pattern, with positive original-outbox qualification.
import pathlib,json,hashlib,datetime,os,subprocess,signal,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-04b')
P=json.loads((E/'UI-PLAN.json').read_text());A=json.loads((E/'PHASE-ADMISSION.json').read_text());R=json.loads((E/'LAUNCH-PROCESS.json').read_text())
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()==A['planSHA256']
deadline=datetime.datetime.fromisoformat(R['deadlineUTC'])
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
assert left()>8 and not (E/'PHASE-RESULT.json').exists() and not (E/'UI-DONE.json').exists() and not (E/'ACTION-SEQUENCE-FROZEN.json').exists()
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
 assert state['outgoingLeaseState']=='RELEASED' and state['queueOperation']==P['queueOperation']
 assert state['state']['unclaimedOutboxIDs']==[] and state['state']['acknowledged']==[]
 assert 'outboxLeaseIDs'not in state['state'] and 'outboxClaimGeneration'not in state['state']
 intents=[]
 for p in sorted(E.glob('UI-INPUT-*-INTENT.json')):
  x=json.loads(p.read_text());r=p.with_name(p.name.replace('-INTENT.json','-RESULT.json'));assert r.is_file()
  y=json.loads(r.read_text());assert y['AXError']==0 and y['qualified']is True and y['intent']['path']==str(p) and y['intent']['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
  intents.append({'action':x['request']['action'],'atUTC':x['atUTC'],'intent':str(p),'intentSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'resultSHA256':hashlib.sha256(r.read_bytes()).hexdigest()})
 assert len(intents)<=16
 assert all(x['action']in ['openApplicationMenu','settings','selectNotesSyncTab','positionSettingsWindow','resumeInterruptedSend','confirmResumeInterruptedSend']for x in intents)
 assert len({x['action']for x in intents})==len(intents),'No repeated native action'
 for name in ['openApplicationMenu','settings','resumeInterruptedSend','confirmResumeInterruptedSend']:
  assert len([x for x in intents if x['action']==name])==1
 request=next(x for x in intents if x['action']=='resumeInterruptedSend');confirm=next(x for x in intents if x['action']=='confirmResumeInterruptedSend')
 assert datetime.datetime.fromisoformat(request['atUTC'])<datetime.datetime.fromisoformat(confirm['atUTC'])
 checkpoint=E/'SAVED-BYTES-CHECKPOINT.json';saved=json.loads(checkpoint.read_text())
 assert saved['phase']==E.name and saved['appPID']==R['appPID'] and saved['launchProcessSHA256']==hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest()
 assert saved['samples'][0]==saved['samples'][1]==state['newLocalFiles'][0] and saved['elapsedBetweenReadsSeconds']>=.6
 assert saved['stateSHA256']==P['protectedState']['state.json'] and saved['actualOperationID']==P['queueOperation']['id'] and saved['claimGeneration']==P['recovery']['expectedClaim']['generation']
 after=[];observations=[]
 for p in sorted(E.glob('UI-OBSERVATION-*.json')):
  v=json.loads(p.read_text());assert v['phase']==E.name and v['appPID']==R['appPID']
  observations.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  if datetime.datetime.fromisoformat(v['atUTC'])<=datetime.datetime.fromisoformat(confirm['atUTC']):continue
  for w in v['windows']:
   labels=[t for n in w['AX']for k,t in n.items()if k in('title','description','value')and isinstance(t,str)]
   if any(n.get('identifier')=='notesSync.settings'for n in w['AX'])and P['recovery']['buttonLabel']not in labels:
    after.append({'observation':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'window':w['CG'],'screenshots':v['screenshots']})
 assert after and len(observations)<=24,'Require actual Settings refresh after the confirmed claim release'
 result={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ORIGINAL_SETTINGS_OUTGOING_CLAIM_RELEASED','queueOperation':state['queueOperation'],'marker':state['marker'],'newLocalFile':state['newLocalFiles'][0],'lockedPreservation':state,'savedByteCheckpointSHA256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'releasedClaim':P['recovery']['expectedClaim'],'unclaimedIDsRemainEmpty':True,'noNewNoteOrTextReplay':True,'inputCount':len(intents),'inputs':intents,'observations':observations,'actualSettingsRefresh':after,'noNativeAppleNotesWrite':True,'noShortcutOrAppIntentInvocation':True,'noNewOutgoingClaimOrACK':True,'noAutomaticSuccessor':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children,'remainingOriginalObservationSeconds':left(),'physicalClosureStillRequired':True}
 p=E/'UI-DONE.json'
 with p.open('x')as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':result['status'],'actualOperationID':state['queueOperation']['id'],'currentStateSHA256':state['stateSHA256'],'remainingSeconds':left()}))
 ok=True
finally:
 custody('UI-COMPLETION-RETURN.json')
