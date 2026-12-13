import pathlib,json,hashlib,datetime,time,subprocess,os,signal,plistlib,collections,fcntl,uuid
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-s07-outbound-dc2c86-run01'
A=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
NAME='Notebook-QA-edd324e7-S07-DC2C-outbound-v1'
HISTORICAL_NAME='Notebook QA edd324e7 scoped manual v2'
UUID='241817C7-606E-405A-A9FE-6C273E9E14FB'
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
r=json.loads((E/'RUN-PROCESS.json').read_text())
deadline=datetime.datetime.fromisoformat(r['nativeDeadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def save(n,data):
 p=E/n
 with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
assert left()>10 and not (E/'RUN-RESULT.json').exists()
assert json.loads((E/'ONE-RUN-INTENT.json').read_text())['nativeUUID']==UUID
fresh=json.loads((E/'FRESH-ADMISSION-SCOPE.json').read_text())
assert fresh['nativeShortcut']==[{'id':UUID,'name':NAME,'actionCount':86}]
admission=fresh['admission']
assert admission['phase']=='qa-s07-outbound-dc2c86-run01' and admission['exclusiveNativeRunCustody'] is True
assert admission['appSourceSHA']=='f0b1de974750e5430bdfc747a3568e60aaba4f57'
graph=B/'notes-evidence/qa-s07-outbound-dc2c86-import01/CURRENT-NATIVE-GRAPH.json'
assert hashlib.sha256(graph.read_bytes()).hexdigest()=='651b00e4a7222870f5f0748d371499f0e019a6faaee632add72e3d11e9c60267'
assert admission['currentNativeGraphSHA256']=='651b00e4a7222870f5f0748d371499f0e019a6faaee632add72e3d11e9c60267'
assert fresh['configuration']['direction']=='both' and fresh['configuration']['batchSize']==1
assert fresh['sourceScope']['wholeFolderCount']==3 and fresh['sourceScope']['candidateCount']==0 and fresh['sourceScope']['candidates']==[]
os.kill(r['cliPID'],0)
children=[]
def run(argv,limit=3):
 seconds=min(limit,left()-2);assert seconds>0
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=seconds)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise
 assert p.returncode==0,(p.returncode,e)
 return o
pinfo=run(['/bin/ps','-p',str(r['appPID']),'-o','uid=,comm=']).strip().split(None,1)
assert pinfo==['501',str(A/'Contents/MacOS/Notebook')],pinfo
info=plistlib.loads((A/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']=='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0' and info['CFBundleVersion']=='2026121001'
baseline=json.loads((E/'PRE-NATIVE-PRIVACY-BASELINE.json').read_text())
assert baseline['phase']=='qa-s07-outbound-dc2c86-run01' and baseline['nativeUUID']==UUID
assert baseline['controllerPID']==r['controllerPID'] and baseline['controllerPGID']==r['controllerPGID']
assert baseline['admissionSHA256']==hashlib.sha256((E/'PHASE-ADMISSION.json').read_bytes()).hexdigest()
assert baseline['privacyWindows']==[] and baseline['noPreexistingPrivacy'] is True
assert datetime.datetime.fromisoformat(baseline['atUTC'])<=datetime.datetime.fromisoformat(r['atUTC'])
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0||Number(w.kCGWindowOwnerPID)==="+str(r['appPID'])+";}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
candidates=[w for w in state['windows'] if 'Shortcut' in w['owner'] and w['name']=='Privacy']
assert len(candidates)<=1,candidates
helper=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-2,local_end-time.monotonic())
def text_if(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None
def scan(ax,node,level=0,rows=None):
 if rows is None:rows=[]
 assert len(rows)<120 and level<=7
 role=ax.text(node,'AXRole')
 row={'role':role,'title':text_if(ax,node,'AXTitle'),'description':text_if(ax,node,'AXDescription')}
 if role in ('AXStaticText','AXTextField','AXTextArea','AXButton'):row['value']=text_if(ax,node,'AXValue')
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row)
 if level<7:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError:xs=[]
  for child in xs:scan(ax,child,level+1,rows)
 return rows

run_sha=hashlib.sha256((E/'RUN-PROCESS.json').read_bytes()).hexdigest()
state_path=E/'CONSENT-STATE.json'
if state_path.exists():
 custody=json.loads(state_path.read_text())
 assert custody['nativeRunSHA256']==run_sha and custody['nativeUUID']==UUID
else:
 custody={'nativeUUID':UUID,'nativeRunSHA256':run_sha,'invocations':0,'observations':0,'allowCount':0,'clearEpoch':0,'lastPresent':False,'actedKeys':[],'pending':None,'uncertainAction':False}
assert not custody['uncertainAction'],'A prior input intent has no reconciled action result'
custody['invocations']+=1
def checkpoint():
 p=E/'CONSENT-STATE.tmp'
 with p.open('w') as f:json.dump(custody,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);os.replace(p,state_path)
def finish(status,detail=None):
 custody['status']=status;custody['atUTC']=now();checkpoint()
 receipt=save('CONSENT-DRIVER-RESULT-%02d.json'%custody['invocations'],{'atUTC':now(),'status':status,'detail':detail,'remainingNativeSeconds':left(),'nativeRunProcess':r,'allowCount':custody['allowCount'],'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'noWorkflowInvocationByObserver':True})
 print(json.dumps({'receipt':receipt,'status':status,'detail':detail,'remainingNativeSeconds':left(),'allowCount':custody['allowCount']},ensure_ascii=False))
def tree_for(ax,w):
 app=ax.application(w['pid']);wins=[];observed=[]
 for win in ax.array(app,'AXWindows'):
  row={'role':text_if(ax,win,'AXRole'),'title':text_if(ax,win,'AXTitle')}
  try:
   row['bounds']=ax.geometry(win)
   if row['bounds']==w['bounds']:wins.append(win)
  except AssertionError:row['bounds']=None
  observed.append(row)
 assert len(wins)<=1 and sum(x['title']=='Privacy' for x in observed)<=1,{'window':w,'matchingAXWindows':len(wins),'observed':observed}
 if not wins:return None,observed
 assert ax.text(wins[0],'AXRole')=='AXWindow' and text_if(ax,wins[0],'AXTitle')=='Privacy'
 return wins[0],observed
def identity_for(w):
 ident=run(['/bin/ps','-p',str(w['pid']),'-o','uid=,comm=']).strip().split(None,1)
 assert ident==['501','/System/Library/PrivateFrameworks/WorkflowKit.framework/XPCServices/ShortcutsViewService.xpc/Contents/MacOS/ShortcutsViewService'],ident
 return ident
def capture(w,ident,rows,texts,key):
 custody['observations']+=1;assert custody['observations']<=32
 n=custody['observations'];image_path=E/('CONSENT-PROMPT-%02d.png'%n)
 assert not image_path.exists()
 run(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(image_path)],3)
 assert image_path.stat().st_size<=1024*1024
 shot={'path':str(image_path),'sha256':hashlib.sha256(image_path.read_bytes()).hexdigest(),'bytes':image_path.stat().st_size}
 observation={'atUTC':now(),'sequence':n,'key':key,'CG':w,'ownerIdentity':ident,'AX':rows,'text':texts,'screenshot':shot,'nativeRunProcess':r,'nativeRunSHA256':run_sha,'clearEpoch':custody['clearEpoch'],'normalPermissionNotYetGrantedByThisObservation':True}
 receipt=save('CONSENT-PROMPT-%02d.json'%n,observation)
 custody['pending']={'sequence':n,'key':key,'receipt':receipt,'observation':observation};checkpoint()
 return custody['pending']
def act(ax,root,w,texts,pending,label,basis):
 assert left()>5 and not (E/'RUN-RESULT.json').exists()
 assert custody['allowCount']<11 and pending['key'] not in custody['actedKeys']
 current_outbox=read_locked_current()
 assert run(['/bin/ps','-p',str(r['appPID']),'-o','uid=,comm=']).strip().split(None,1)==['501',str(A/'Contents/MacOS/Notebook')]
 os.kill(r['cliPID'],0)
 nodes=[]
 def visit(node,depth=0):
  assert len(nodes)<120 and depth<=7
  nodes.append(node)
  if depth<7:
   try:xs=ax.array(node,'AXChildren')
   except AssertionError:xs=[]
   for x in xs:visit(x,depth+1)
 visit(root)
 buttons=[node for node in nodes if ax.text(node,'AXRole')=='AXButton' and text_if(ax,node,'AXDescription')==label]
 assert label in ('Allow','Allow Once') and len(buttons)==1 and ax.boolean(buttons[0],'AXEnabled')
 n=pending['sequence']
 intent=save('CONSENT-ALLOW-%02d-INTENT.json'%n,{'atUTC':now(),'sequence':n,'key':pending['key'],'window':w,'actualPromptText':texts,'buttonAttribute':'AXDescription','buttonLabel':label,'basis':basis,'nativeRunSHA256':run_sha,'remainingNativeSeconds':left(),'maximumTotalAllowActions':11,'currentOutboxState':current_outbox,'noGlobalPermissionOrTCCChange':True})
 custody['uncertainAction']=True;custody['actedKeys'].append(pending['key']);checkpoint()
 ax.limit(buttons[0]);error=ax.a.AXUIElementPerformAction(buttons[0],ax.string('AXPress'))
 result=save('CONSENT-ALLOW-%02d-RESULT.json'%n,{'atUTC':now(),'AXError':error,'intent':intent,'nativeRunSHA256':run_sha,'noRetryEvenIfUnclear':True,'remainingNativeSeconds':left()})
 custody['allowCount']+=1;custody['lastActionResult']=result;custody['uncertainAction']=False;custody['pending']=None;checkpoint()
 assert error==0,{'AXError':error,'receipt':result}
# Reuse the two actual standard run-actions grammars; bind only exact workflow name.
known='Allow “'+HISTORICAL_NAME+'” to run actions from “Notebook”?'
allow_proof=B/'notes-evidence/qa-manual175-recoveredbatch-01/CONSENT-PROMPT-01.json'
once_proof=B/'notes-evidence/qa-manual175-recoveredbatch-02/CONSENT-PROMPT-02.json'
assert hashlib.sha256(allow_proof.read_bytes()).hexdigest()=='6e4615842e8ba80ae9a6de31ebfddd4ef475a6ac18ca79026924a6687131a36d'
assert hashlib.sha256(once_proof.read_bytes()).hexdigest()=='4fef46f73f67fea4755813f65f51743be3878f175d6d38cbc3212304edf0eef2'
known_allow=json.loads(allow_proof.read_text());known_once=json.loads(once_proof.read_text())
assert known_once['screenshot']['sha256']=='26d4ff2d208f0c078d8165c062642f1450302484220f81a349265bce034b70e3'
assert all(p['nativeRunProcess']['argv'][9]==HISTORICAL_NAME for p in [known_allow,known_once])
assert collections.Counter(known_allow['text'])==collections.Counter(['Privacy',known,known,'Don’t Allow','Allow'])
assert collections.Counter(known_once['text'])==collections.Counter(['Privacy',known,known,'Don’t Allow','Allow Once','Always Allow'])
def live_prompt_label(text):
 old='Allow “'+HISTORICAL_NAME+'”'
 if old not in text:
  assert HISTORICAL_NAME not in text
  return text
 assert text.startswith(old+' ') and text.count(old)==1
 return 'Allow “'+NAME+'”'+text[len(old):]
live_allow=collections.Counter(live_prompt_label(t) for t in known_allow['text'])
live_once=collections.Counter(live_prompt_label(t) for t in known_once['text'])
# Declared Notes-recipient binding of the same standard run-actions grammar;
# it does not claim this new workflow already displayed a Notes permission prompt.
notes_prompt='Allow “'+NAME+'” to run actions from “Notes”?'
notes_allow=collections.Counter(['Privacy',notes_prompt,notes_prompt,'Don’t Allow','Allow'])
notes_once=collections.Counter(['Privacy',notes_prompt,notes_prompt,'Don’t Allow','Allow Once','Always Allow'])
sealed=fresh['sealedPriorState']
OPERATION_ID='DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5'
assert sealed['sha256']==admission['priorSessionSHA256']=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
assert sealed['stateSHA256']==admission['priorStateSHA256']=='e9a7b5276efdaa8f57b5c6b3c27df5c74584368b73247ff86634313dd06ef302'
assert sealed['operationID']==admission['operationID']==OPERATION_ID
assert sealed['operation']['kind']=='create' and sealed['state']['outbox']==[sealed['operation']]
assert sealed['state']['acknowledged']==[] and sealed['state']['unclaimedOutboxIDs']==[OPERATION_ID]
assert hashlib.sha256(sealed['operation']['markdown'].encode()).hexdigest()=='3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2'
assert len(sealed['operation']['markdown'].encode())==97
assert hashlib.sha256(sealed['expectedPendingReturn'].encode()).hexdigest()=='e80f7afa99e3985e55823437190dc76c839a8db6da4530fe91833ad0ecb7d9ee'

def inventory(root):
 assert root.is_dir() and not root.is_symlink() and all(not p.is_symlink() for p in root.parents)
 result=[]
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink()
  if p.is_file():
   assert p.stat().st_size<=1024*1024
   result.append({'name':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
   assert len(result)<=10000
 return result

def read_locked_current():
 ledger=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
 destination=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes')
 assert ledger.is_dir() and not ledger.is_symlink() and all(not p.is_symlink() for p in ledger.parents)
 pref=plistlib.loads(run(PRE+['/usr/bin/defaults','export',info['CFBundleIdentifier'],'-'],4).encode())
 assert type(pref['AppleNotesSync.configuration.v1']) is bytes
 cfg={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
 assert cfg==sealed['configuration']
 fd=os.open(str(ledger/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  st=os.fstat(fd);assert [st.st_dev,st.st_ino]==sealed['existingLockDevInode']
  assert sorted(p.name for p in ledger.iterdir())==['session-v2.json','state.json','sync.lock']
  for n in ['session-v2.json','state.json']:
   assert not (ledger/n).is_symlink() and (ledger/n).stat().st_size<=65536
  assert hashlib.sha256((ledger/'session-v2.json').read_bytes()).hexdigest()==sealed['sha256']
  raw=(ledger/'state.json').read_bytes();current=json.loads(raw);prior=sealed['state']
  assert inventory(destination)==sealed['preservedFiles'] and inventory(B/'library')==sealed['privateFiles']
  if current==prior:
   phase='UNCLAIMED';generation=None
  elif isinstance(current.get('outboxClaimGeneration'),str):
   generation=current['outboxClaimGeneration'];assert str(uuid.UUID(generation)).upper()==generation
   expected={**prior,'unclaimedOutboxIDs':[],'outboxLeaseIDs':[OPERATION_ID],'outboxClaimGeneration':generation}
   assert current==expected
   phase='CLAIMED'
  else:
   generation=None
   expected={**prior,'outbox':[],'unclaimedOutboxIDs':[],'outboxLeaseIDs':[],'acknowledged':[OPERATION_ID]}
   assert current==expected
   phase='ACKNOWLEDGED'
  return {'atUTC':now(),'phase':phase,'operationID':OPERATION_ID,'stateSHA256':hashlib.sha256(raw).hexdigest(),
          'claimGeneration':generation,'sessionAndEightManagedAnd97BUnchanged':True,'sameQAConfiguration':True,'existingLockOnly':True}
 finally:os.close(fd)

def json_dictionary(text):
 variants=[text]
 if text.startswith('{'+chr(92)+'"'):variants.append(text.replace(chr(92)+'"','"'))
 for candidate in variants:
  try:value=json.loads(candidate)
  except (ValueError,TypeError):continue
  if isinstance(value,dict):return value
 return None

output_proof=B/'notes-evidence/qa-manual175-recoveredbatch-05/CONSENT-PROMPT-09.json'
assert hashlib.sha256(output_proof.read_bytes()).hexdigest()=='5858120c797d3776096859cb94e6e9cb510a25f3ddc06eacbf936979f752c356'
known_output=json.loads(output_proof.read_text())
assert known_output['screenshot']['sha256']=='47dd71d0795dd15f83404ea36f5c162de290fff28a6b1e9b91bdfd9f6575620e'
assert sum(json_dictionary(t) is not None for t in known_output['text'])==1
output_static=collections.Counter(live_prompt_label(t) for t in known_output['text'] if json_dictionary(t) is None)
assert output_static['Allow “'+NAME+'” to output 1 text item?']==2

def exact_output_ack(texts):
 objects=[json_dictionary(t) for t in texts if json_dictionary(t) is not None]
 if objects!=[{'acknowledged':1}] or collections.Counter(t for t in texts if json_dictionary(t) is None)!=output_static:return False
 assert r['argv']==PRE+['/usr/bin/shortcuts','run',NAME,'--output-path',str(E/'CLI-OUTPUT.txt'),'--output-type','public.plain-text']
 current=read_locked_current()
 assert current['phase']=='ACKNOWLEDGED'
 custody['actualOutgoingACKOutputValidation']=current
 return True


checkpoint()
try:
 while left()>2:
  if (E/'RUN-RESULT.json').exists():finish('NATIVE_CONTROLLER_COMPLETED');break
  try:os.kill(r['cliPID'],0)
  except ProcessLookupError:finish('NATIVE_CLI_EXITED_CONTROLLER_FINALIZING');break
  state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
  current=[w for w in state['windows'] if w['owner']=='Shortcuts' and w['name']=='Privacy']
  if len(current)>1:finish('AMBIGUOUS_MULTIPLE_PRIVACY_WINDOWS',{'CG':current});break
  if not current:
   if custody['lastPresent']:custody['clearEpoch']+=1
   custody['lastPresent']=False;custody['lastCG']=state;checkpoint();time.sleep(min(.2,max(0,left()-2)));continue
  w=current[0];ident=identity_for(w);local_end=time.monotonic()+8
  with NativeAX(axleft) as ax:
   root,ax_windows=tree_for(ax,w)
   if root is None:
    custody['transientAXObservations']=custody.get('transientAXObservations',0)+1
    assert custody['transientAXObservations']<=12,'Transient geometry observation budget exhausted'
    save('CONSENT-AX-TRANSITION-%02d.json'%custody['transientAXObservations'],{'atUTC':now(),'CG':w,'actualAXWindows':ax_windows,'remainingNativeSeconds':left(),'nativeRunSHA256':run_sha,'noInputOrPromptDisappearanceInferred':True})
    checkpoint();time.sleep(min(.15,max(0,left()-2)));continue
   rows=scan(ax,root)
   texts=[row[k] for row in rows for k in ('title','description','value') if row.get(k)]
   fingerprint=hashlib.sha256(json.dumps({'pid':w['pid'],'windowNumber':w['number'],'text':texts},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
   key=str(custody['clearEpoch'])+':'+fingerprint
   custody['lastPresent']=True;custody['lastCG']=state
   if key in custody['actedKeys']:
    checkpoint();time.sleep(min(.2,max(0,left()-2)));continue
   pending=custody['pending']
   if pending is None or pending['key']!=key:
    pending=capture(w,ident,rows,texts,key)
   if collections.Counter(texts)==live_once:
    act(ax,root,w,texts,pending,'Allow Once','Original standard run-actions grammar bound to actual QA86 four QA routes, exact operation and live signed app')
    continue
   if collections.Counter(texts)==live_allow:
    act(ax,root,w,texts,pending,'Allow','Original standard run-actions grammar bound to actual QA86 four QA routes, exact operation and live signed app')
    continue
   if collections.Counter(texts) in (notes_once,notes_allow):
    assert read_locked_current()['phase']=='CLAIMED'
    act(ax,root,w,texts,pending,'Allow Once' if collections.Counter(texts)==notes_once else 'Allow',
        'Same exact standard run-actions grammar with declared native Notes recipient; actual86 graph, sole claimed DC2C Create/full97B/marker, current workflow/window and native app bound')
    continue
   if exact_output_ack(texts):
    act(ax,root,w,texts,pending,'Allow Once','Actual observed one-text output grammar, exact original ACK reply and locked soleDC2C acknowledgement to this owned CLI output path')
    continue
   review_path=E/('CONSENT-REVIEW-%02d.json'%pending['sequence'])
   if not review_path.exists():
    finish('ACTUAL_UNKNOWN_PROMPT_REQUIRES_SEMANTIC_REVIEW',pending);break
   review=json.loads(review_path.read_text())
   assert review['observationSHA256']==pending['receipt']['sha256'] and review['reviewedScreenshotSHA256']==pending['observation']['screenshot']['sha256']
   assert review['nativeRunSHA256']==run_sha and review['nativeUUID']==UUID
   assert review['reviewedActualImageAndFullText'] is True and review['ordinaryPermissionForExactOperationAndDeclaredApps'] is True
   assert review['operationID']==OPERATION_ID and review['sourceMarkdownSHA256']=='3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2'
   assert review['reason'] and review['buttonLabel'] in ('Allow','Allow Once')
   assert w==pending['observation']['CG'] and texts==pending['observation']['text']
   body='\n'.join(texts).replace(NAME,'')
   assert NAME in '\n'.join(texts)
   declared_recipient=any(('“'+x+'”') in body for x in ['Notebook','Notes',info.get('CFBundleDisplayName'),info.get('CFBundleName')] if x)
   owned_output=('Allow “'+NAME+'” to output 1 text item?') in texts and review.get('ownedCLIOutputOnly') is True
   assert declared_recipient or owned_output
   assert review['validatedExactVisiblePayloadAndRecipient'] is True
   assert r['argv']==PRE+['/usr/bin/shortcuts','run',NAME,'--output-path',str(E/'CLI-OUTPUT.txt'),'--output-type','public.plain-text']
   assert not any(x in body.lower() for x in ['full disk','accessibility','system settings','password','administrator'])
   act(ax,root,w,texts,pending,review['buttonLabel'],'Actual image/text semantic review: '+review['reason'])
 else:finish('ORIGINAL_NATIVE_DEADLINE_REACHED_NO_FURTHER_INPUT')
except BaseException as ex:
 finish('OBSERVER_STOPPED_WITHOUT_RETRY',{'exception':repr(ex),'pending':custody.get('pending'),'uncertainAction':custody['uncertainAction']})
 raise
