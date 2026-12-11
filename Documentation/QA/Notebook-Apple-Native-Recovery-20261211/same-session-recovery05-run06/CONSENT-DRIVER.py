import pathlib,json,hashlib,datetime,time,subprocess,os,signal,plistlib,collections
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-session6d04-recovery-control-run-06'
A=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
NAME='Notebook-QA-edd324e7-recover-session6D04-v5'
IMPORT_GATE=B/'notes-evidence/qa-session6d04-recovery-control-v5-import01'
UUID=json.loads((IMPORT_GATE/'IMPORT-QUALIFIED.json').read_text())['nativeShortcut']['id']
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
assert fresh['nativeShortcut']==[{'id':UUID,'name':NAME,'actionCount':3}]
admission=fresh['admission']
assert admission['phase']=='qa-session6d04-recovery-control-run-06' and admission['exclusiveNativeRunCustody'] is True
assert admission['appSourceSHA']=='f0b1de974750e5430bdfc747a3568e60aaba4f57'
graph=IMPORT_GATE/'CURRENT-NATIVE-GRAPH.json'
assert hashlib.sha256(graph.read_bytes()).hexdigest()==admission['currentNativeGraphSHA256']
assert hashlib.sha256((IMPORT_GATE/'IMPORT-QUALIFIED.json').read_bytes()).hexdigest()==admission['controlQualificationSHA256']
current_graph=json.loads(graph.read_text())
assert current_graph['nativeShortcut']=={'id':UUID,'name':NAME,'actionCount':3}
assert current_graph['actionCount']==3
assert fresh['configuration']['direction']=='importOnly' and fresh['configuration']['batchSize']==1
assert fresh['sourceScope']['wholeFolderCount']==3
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
assert baseline['phase']=='qa-session6d04-recovery-control-run-06' and baseline['nativeUUID']==UUID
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
 assert custody['allowCount']<3 and pending['key'] not in custody['actedKeys']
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
 intent=save('CONSENT-ALLOW-%02d-INTENT.json'%n,{'atUTC':now(),'sequence':n,'key':pending['key'],'window':w,'actualPromptText':texts,'buttonAttribute':'AXDescription','buttonLabel':label,'basis':basis,'nativeRunSHA256':run_sha,'remainingNativeSeconds':left(),'maximumTotalAllowActions':3,'noGlobalPermissionOrTCCChange':True})
 custody['uncertainAction']=True;custody['actedKeys'].append(pending['key']);checkpoint()
 ax.limit(buttons[0]);error=ax.a.AXUIElementPerformAction(buttons[0],ax.string('AXPress'))
 result=save('CONSENT-ALLOW-%02d-RESULT.json'%n,{'atUTC':now(),'AXError':error,'intent':intent,'nativeRunSHA256':run_sha,'noRetryEvenIfUnclear':True,'remainingNativeSeconds':left()})
 custody['allowCount']+=1;custody['lastActionResult']=result;custody['uncertainAction']=False;custody['pending']=None;checkpoint()
 assert error==0,{'AXError':error,'receipt':result}
def exact_recovery_output(texts):
 # Actual English prompt09 grammar; only the exact new v5 progress JSON is eligible.
 plan_path=E/'PLAN-02.json'
 assert hashlib.sha256(plan_path.read_bytes()).hexdigest()==admission['planSHA256']
 plan=json.loads(plan_path.read_text())
 assert plan['nativeUUID']==UUID=='2DF95A8C-4EE3-4222-A620-746DFB2350FE'
 assert plan['controlPayload']=={'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D','leaseEpoch':11,'confirmedPreviousRunEnded':True}
 assert plan['beforeSessionSHA256']=='3a215e53707865353061631706abb1e9583c6223e0af0cf40ac59925e0bc00e3'
 assert plan['expectedLeaseEpochAfterRecovery']==12 and plan['expectedBatchNumberAfterRecovery']==7
 assert r['argv']==PRE+['/usr/bin/shortcuts','run',NAME,'--output-path',str(E/'CLI-OUTPUT.txt'),'--output-type','public.plain-text']
 token=current_graph['actions'][2]['WFWorkflowActionParameters']['WFOutput']
 assert token['WFSerializationType']=='WFTextTokenString' and token['Value']['string']=='\uFFFC'
 assert set(token['Value']['attachmentsByRange'])=={'{0, 1}'}
 assert token['Value']['attachmentsByRange']['{0, 1}']['OutputUUID']==current_graph['actions'][1]['WFWorkflowActionParameters']['UUID']=='BEFA24C7-3666-55DA-BB83-95D8616490B5'
 previews=[]
 for i,t in enumerate(texts):
  try:value=json.loads(t)
  except (ValueError,TypeError):continue
  if isinstance(value,dict):previews.append((i,value))
 if len(previews)!=1:return None
 index,value=previews[0]
 prompt='Allow “'+NAME+'” to output 1 text item?'
 static=['Privacy',prompt,prompt,'Rectangle','List','Rectangle Grid, Two By Two','Show','Don’t Allow','Allow Once','Always Allow']
 if collections.Counter(t for i,t in enumerate(texts) if i!=index)!=collections.Counter(static):return None
 expected={'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D','leaseEpoch':12,'status':'waitingNext','batchNumber':7,'committedCount':2,'totalCount':3,'deferredCount':0,'canResume':True}
 if set(value)!=set(expected)|{'updatedAt'}:return None
 if not all(type(value[k]) is type(v) and value[k]==v for k,v in expected.items()):return None
 if not isinstance(value['updatedAt'],str):return None
 try:updated=datetime.datetime.strptime(value['updatedAt'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
 except ValueError:return None
 if updated.strftime('%Y-%m-%dT%H:%M:%SZ')!=value['updatedAt']:return None
 dispatch=datetime.datetime.fromisoformat(json.loads((E/'ONE-RUN-INTENT.json').read_text())['atUTC'])
 # JSONEncoder.iso8601 omits fractional seconds; compare the enclosing original run window.
 if not dispatch.replace(microsecond=0)<=updated<=min(deadline,datetime.datetime.now(datetime.timezone.utc)):return None
 return value

known='Allow “'+NAME+'” to run actions from “Notebook”?'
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
   standard_forms=[
    collections.Counter([known,known,'Privacy','Don’t Allow','Allow']),
    collections.Counter([known,known,'Privacy','Don’t Allow','Allow Once','Always Allow'])]
   if collections.Counter(texts) in standard_forms:
    label='Allow Once' if 'Allow Once' in texts else 'Allow'
    act(ax,root,w,texts,pending,label,'One of the two actually observed standard run-actions button forms + current imported3-action control/root-bound QA graph/live signedQA app identity; never Always Allow')
    continue
   recovery_output=exact_recovery_output(texts)
   if recovery_output is not None:
    save('CONSENT-OUTPUT-SCOPE-%02d.json'%pending['sequence'],{'atUTC':now(),'nativeRunSHA256':run_sha,'nativeUUID':UUID,'currentNativeGraphSHA256':admission['currentNativeGraphSHA256'],'observationSHA256':pending['receipt']['sha256'],'oneCompleteJSONPreview':recovery_output,'historicalGrammarSHA256':'1bc95869588464b746ad6cfd7d4f0fef298aacec8b978639233dad84334f5153','recipientIsExactOwnedCLIOutputPath':str(E/'CLI-OUTPUT.txt'),'noDurableAcceptanceClaim':True})
    act(ax,root,w,texts,pending,'Allow Once','Recorded one-text output Privacy grammar + exact current v5 NotesSyncProgress/session/epoch/counts/ISO8601 run window and owned CLI output; never Always Allow')
    continue
   review_path=E/('CONSENT-REVIEW-%02d.json'%pending['sequence'])
   if not review_path.exists():
    finish('ACTUAL_UNKNOWN_PROMPT_REQUIRES_SEMANTIC_REVIEW',pending);break
   review=json.loads(review_path.read_text())
   assert review['observationSHA256']==pending['receipt']['sha256'] and review['reviewedScreenshotSHA256']==pending['observation']['screenshot']['sha256']
   assert review['nativeRunSHA256']==run_sha and review['nativeUUID']==UUID
   assert review['reviewedActualImageAndFullText'] is True and review['ordinaryPermissionForExactSyntheticDataAndQAApp'] is True
   assert review['reason'] and review['buttonLabel'] in ('Allow','Allow Once')
   assert w==pending['observation']['CG'] and texts==pending['observation']['text']
   body='\n'.join(texts).replace(NAME,'')
   assert NAME in '\n'.join(texts) and any(('“'+x+'”') in body for x in ['Notebook',info.get('CFBundleDisplayName'),info.get('CFBundleName')] if x)
   assert not any(x in body.lower() for x in ['full disk','accessibility','system settings','password','administrator'])
   act(ax,root,w,texts,pending,review['buttonLabel'],'Actual image/text semantic review: '+review['reason'])
 else:finish('ORIGINAL_NATIVE_DEADLINE_REACHED_NO_FURTHER_INPUT')
except BaseException as ex:
 finish('OBSERVER_STOPPED_WITHOUT_RETRY',{'exception':repr(ex),'pending':custody.get('pending'),'uncertainAction':custody['uncertainAction']})
 raise
