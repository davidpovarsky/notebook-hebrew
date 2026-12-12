import pathlib,json,hashlib,datetime,time,subprocess,os,signal,plistlib,collections,fcntl,uuid
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-manual177-hebrew-batch-01'
A=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
NAME='Notebook-QA-edd324e7-scoped-materialized-v3'
HISTORICAL_NAME='Notebook QA edd324e7 scoped manual v2'
UUID='8C8FACEA-CBDF-4294-BB16-3742FEF2212A'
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
assert fresh['nativeShortcut']==[{'id':UUID,'name':NAME,'actionCount':177}]
admission=fresh['admission']
assert admission['phase']=='qa-manual177-hebrew-batch-01' and admission['exclusiveNativeRunCustody'] is True
assert admission['appSourceSHA']=='f0b1de974750e5430bdfc747a3568e60aaba4f57'
graph=B/'notes-evidence/qa-manual177-materialized-import01/CURRENT-NATIVE-GRAPH.json'
assert hashlib.sha256(graph.read_bytes()).hexdigest()=='bd06903dde6ea1f35510cf52d5054391bffdd668c3d6009a43203a5ea0dfe2bc'
assert admission['currentNativeGraphSHA256']=='bd06903dde6ea1f35510cf52d5054391bffdd668c3d6009a43203a5ea0dfe2bc'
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
assert baseline['phase']=='qa-manual177-hebrew-batch-01' and baseline['nativeUUID']==UUID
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
 intent=save('CONSENT-ALLOW-%02d-INTENT.json'%n,{'atUTC':now(),'sequence':n,'key':pending['key'],'window':w,'actualPromptText':texts,'buttonAttribute':'AXDescription','buttonLabel':label,'basis':basis,'nativeRunSHA256':run_sha,'remainingNativeSeconds':left(),'maximumTotalAllowActions':11,'noGlobalPermissionOrTCCChange':True})
 custody['uncertainAction']=True;custody['actedKeys'].append(pending['key']);checkpoint()
 ax.limit(buttons[0]);error=ax.a.AXUIElementPerformAction(buttons[0],ax.string('AXPress'))
 result=save('CONSENT-ALLOW-%02d-RESULT.json'%n,{'atUTC':now(),'AXError':error,'intent':intent,'nativeRunSHA256':run_sha,'noRetryEvenIfUnclear':True,'remainingNativeSeconds':left()})
 custody['allowCount']+=1;custody['lastActionResult']=result;custody['uncertainAction']=False;custody['pending']=None;checkpoint()
 assert error==0,{'AXError':error,'receipt':result}
known='Allow “'+HISTORICAL_NAME+'” to run actions from “Notebook”?'
allow_proof=B/'notes-evidence/qa-manual175-recoveredbatch-01/CONSENT-PROMPT-01.json'
once_proof=B/'notes-evidence/qa-manual175-recoveredbatch-02/CONSENT-PROMPT-02.json'
share_proof=B/'notes-evidence/qa-manual175-recoveredbatch-01/CONSENT-PROMPT-02.json'
assert hashlib.sha256(allow_proof.read_bytes()).hexdigest()=='6e4615842e8ba80ae9a6de31ebfddd4ef475a6ac18ca79026924a6687131a36d'
assert hashlib.sha256(once_proof.read_bytes()).hexdigest()=='4fef46f73f67fea4755813f65f51743be3878f175d6d38cbc3212304edf0eef2'
assert hashlib.sha256(share_proof.read_bytes()).hexdigest()=='7e92a743fb68b1df901e800b3da036654febdf272455eac96f81871d25bc1e38'
known_allow=json.loads(allow_proof.read_text())
known_once=json.loads(once_proof.read_text())
known_share=json.loads(share_proof.read_text())
assert known_once['screenshot']['sha256']=='26d4ff2d208f0c078d8165c062642f1450302484220f81a349265bce034b70e3'
assert known_share['screenshot']['sha256']=='e46a23148007fd2681c9b8daf52a65b834c14dd284f0d07f61f95894a0b85c36'
assert all(p['nativeRunProcess']['argv'][9]==HISTORICAL_NAME for p in [known_allow,known_once,known_share])
assert collections.Counter(known_allow['text'])==collections.Counter(['Privacy',known,known,'Don’t Allow','Allow'])
assert collections.Counter(known_once['text'])==collections.Counter(['Privacy',known,known,'Don’t Allow','Allow Once','Always Allow'])
def checkpoint_value(text):
 variants=[text]
 if text.startswith('{'+chr(92)+'"'):variants.append(text.replace(chr(92)+'"','"'))
 for value in variants:
  try:obj=json.loads(value)
  except (ValueError,TypeError):continue
  if not isinstance(obj,dict):continue
  fields={'schemaVersion':int,'sessionID':str,'leaseEpoch':int,'manifestRevision':str,'cursor':int}
  if set(obj) in (set(fields),set(fields)|{'receiptID'}) and all(type(obj[k]) is t for k,t in fields.items()) and ('receiptID' not in obj or type(obj['receiptID']) is str):return obj
 return None
proof_checkpoints=[(i,checkpoint_value(t)) for i,t in enumerate(known_share['text']) if checkpoint_value(t) is not None]
assert len(proof_checkpoints)==1
index,old_checkpoint=proof_checkpoints[0]
assert old_checkpoint=={'schemaVersion':2,'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D','leaseEpoch':2,'manifestRevision':'6ed9f85a4d08d2f493430f4c70fbb46072a897b66b5d9443313fd790f17a4c38','cursor':0}
share_static=collections.Counter(known_share['text'][:index]+known_share['text'][index+1:])
expected_titles=['NBQ edd324e7 03 PDF','⁨NBQ edd324e7 02 עברית ותמונה⁩','NBQ edd324e7 01 English table']
assert all(share_static[x]==2 for x in expected_titles)
sealed=fresh['sealedPriorState']
assert sealed['sha256']==admission['priorSessionSHA256']
prior=sealed['session']
assert len(prior['committed'])==len(prior['receipts'])==2 and prior['lastReceiptID']=='5F0CDA06-19AE-4DCD-982E-28183647877F'
assert sealed['nextManifestItem']['title']=='NBQ edd324e7 02 עברית ותמונה' and sealed['nextSourceID'] not in prior['committed']
expected_checkpoint=sealed['checkpoint']
assert checkpoint_value(json.dumps(expected_checkpoint))==expected_checkpoint
assert expected_checkpoint['schemaVersion']==2 and expected_checkpoint['sessionID']==sealed['sessionID']=='6D04AF39-6A25-4729-A2F5-E22210403E3D'
assert expected_checkpoint['leaseEpoch']==sealed['leaseEpoch'] and expected_checkpoint['cursor']==len(prior['committed'])==2
assert expected_checkpoint['receiptID']==prior['lastReceiptID']
assert expected_checkpoint['manifestRevision']=='6ed9f85a4d08d2f493430f4c70fbb46072a897b66b5d9443313fd790f17a4c38'
assert fresh['sourceScope']['wholeFolderCount']==3
assert set(x['title'] for x in fresh['sourceScope']['notes'])=={'NBQ edd324e7 03 PDF','NBQ edd324e7 02 עברית ותמונה','NBQ edd324e7 01 English table'}
def exact_checkpoint_share(texts):
 found=[(i,checkpoint_value(t)) for i,t in enumerate(texts) if checkpoint_value(t) is not None]
 if len(found)!=1:return False
 index,value=found[0]
 return value==expected_checkpoint and collections.Counter(texts[:index]+texts[index+1:])==share_static

# This grammar was actually observed at two distinct, successive native Privacy windows.
prepared_proof=B/'notes-evidence/qa-manual175-recoveredbatch-04/CONSENT-PROMPT-04.json'
assert hashlib.sha256(prepared_proof.read_bytes()).hexdigest()=='ab916c6d45780f34a3983cab6262f846a18ba55e5142fbf6dae4ff95818b7a44'
known_prepared=json.loads(prepared_proof.read_text())
assert known_prepared['screenshot']['sha256']=='9ef88b57fcaeba1d6a2daec13b9a1e417a3081ace14bfe7a5fbea622af5c7bad'
def json_dictionary(text):
 variants=[text]
 if text.startswith('{'+chr(92)+'"'):variants.append(text.replace(chr(92)+'"','"'))
 for candidate in variants:
  try:value=json.loads(candidate)
  except (ValueError,TypeError):continue
  if isinstance(value,dict):return value
 return None
proof_objects=[(i,json_dictionary(t)) for i,t in enumerate(known_prepared['text']) if json_dictionary(t) is not None]
assert len(proof_objects)==2
prepared_static=collections.Counter(t for i,t in enumerate(known_prepared['text']) if i not in {x[0] for x in proof_objects})
assert prepared_static['Allow \u201c'+HISTORICAL_NAME+'\u201d to share 3 note and 2 text items with \u201cNotebook\u201d?']==2
assert all(prepared_static[t]==2 for t in expected_titles)
prepared_order_proof=B/'notes-evidence/qa-manual175-nextbatch-02/CONSENT-PROMPT-04.json'
assert hashlib.sha256(prepared_order_proof.read_bytes()).hexdigest()=='0e82083aa65267e9b2adfd1a2465cd7829159cec2bcf4b0e1eff38aed6161e22'
known_prepared_order=json.loads(prepared_order_proof.read_text())
assert known_prepared_order['screenshot']['sha256']=='5fdd1315bea3e82b993f15c28c363f3c6b4c00a23df9c1f23c97d7ade37579c5'
observed_prepared_static=prepared_static.copy()
observed_prepared_static['Allow “'+HISTORICAL_NAME+'” to share 2 text items and 3 note with “Notebook”?']=observed_prepared_static.pop('Allow “'+HISTORICAL_NAME+'” to share 3 note and 2 text items with “Notebook”?')
assert observed_prepared_static==collections.Counter(t for t in known_prepared_order['text'] if json_dictionary(t) is None)
def read_locked_current():
 ledger=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
 destination=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes')
 assert ledger.is_dir() and not ledger.is_symlink() and all(not p.is_symlink() for p in ledger.parents)
 fd=os.open(str(ledger/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  st=os.fstat(fd);assert [st.st_dev,st.st_ino]==sealed['existingLockDevInode']
  p=ledger/'session-v2.json';assert not p.is_symlink() and p.stat().st_size<=65536
  raw=p.read_bytes();current=json.loads(raw)
  q=ledger/'state.json';assert not q.is_symlink() and q.stat().st_size<=65536
  state=json.loads(q.read_text())
  for row in sealed['preservedFiles']:
   q=destination/row['name'];assert not q.is_symlink() and all(not x.is_symlink() for x in q.parents)
   assert q.stat().st_size==row['bytes'] and hashlib.sha256(q.read_bytes()).hexdigest()==row['sha256']
 finally:os.close(fd)
 return raw,current,state

def exact_prepared_share(texts):
 objects=[(i,json_dictionary(t)) for i,t in enumerate(texts) if json_dictionary(t) is not None]
 if len(objects)!=2:return False
 if collections.Counter(t for i,t in enumerate(texts) if i not in {x[0] for x in objects}) not in (prepared_static,observed_prepared_static):return False
 checkpoints=[v for i,v in objects if checkpoint_value(json.dumps(v)) is not None]
 prepared=[v for i,v in objects if 'selectedEntries' in v]
 if checkpoints!=[expected_checkpoint] or len(prepared)!=1:return False
 raw,current,state=read_locked_current()
 assert current['sessionID']==sealed['sessionID'] and current['manifestRevision']==expected_checkpoint['manifestRevision']
 assert current['leaseEpoch']==sealed['leaseEpoch']+1 and current['batchNumber']==sealed['batchNumber']+1
 assert current['status']=='exporting' and len(current['committed'])==len(set(current['committed']))==len(prior['committed'])==len(set(prior['committed'])) and set(current['committed'])==set(prior['committed']) and current['receipts']==prior['receipts'] and current['deferred']==prior['deferred']=={}
 assert current['lastReceiptID']==prior['lastReceiptID'] and state==sealed['state']
 assert current['captureFormat']=='webarchive-v1' and not current.get('cancelRequested') and not current['pauseRequested']
 assert hashlib.sha256(json.dumps(current['manifest'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==expected_checkpoint['manifestRevision']
 claim=current['claim'];selection=claim['selection']
 assert claim['leaseEpoch']==current['leaseEpoch'] and claim['captureFormat']=='webarchive-v1'
 assert current['manifest']==prior['manifest']
 assert len(claim['items'])==len(selection)==1 and type(selection[0]['index']) is int and 1<=selection[0]['index']<=len(prior['manifest'])
 assert claim['items']==[sealed['nextManifestItem']] and selection[0]['exportBasename']==sealed['nextExportBasename']
 # The original SDK binds this ephemeral request-array index to the exact item identity;
 # the materialized177 preserves175 and uses that same Find Notes array for metadata and native export.
 assert str(uuid.UUID(claim['batchID'])).upper()==claim['batchID']
 created=datetime.datetime(2001,1,1,tzinfo=datetime.timezone.utc)+datetime.timedelta(seconds=claim['createdAt'])
 assert datetime.datetime.fromisoformat(r['atUTC'])<=created<=datetime.datetime.now(datetime.timezone.utc)
 cp={**expected_checkpoint,'leaseEpoch':current['leaseEpoch']}
 progress={'batchID':claim['batchID'],'batchNumber':current['batchNumber'],'canResume':False,'committedCount':len(prior['committed']),
  'deferredCount':0,'leaseEpoch':current['leaseEpoch'],'sessionID':current['sessionID'],'status':'exporting',
  'totalCount':3,'updatedAt':created.strftime('%Y-%m-%dT%H:%M:%SZ')}
 expected={'schemaVersion':2,'sessionID':current['sessionID'],'batchID':claim['batchID'],'leaseEpoch':current['leaseEpoch'],
  'manifestRevision':current['manifestRevision'],'selectedEntries':selection,'selectedIndices':[selection[0]['index']],
  'status':'exporting','nextAction':'export','checkpoint':cp,'progress':progress,'captureFormat':'webarchive-v1'}
 canonical=lambda value:json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)
 if canonical(prepared[0])!=canonical(expected):return False
 custody['lastPreparedShareValidation']={'atUTC':now(),'currentSessionSHA256':hashlib.sha256(raw).hexdigest(),
  'claimBatchID':claim['batchID'],'leaseEpoch':current['leaseEpoch'],'incomingCheckpoint':expected_checkpoint,
  'preparedEnvelope':expected,'existingLockOnlyNoCreate':True,'noProductMutation':True}
 return True

# These two final permission grammars were captured from the actual completed batch05.
committed_proof=B/'notes-evidence/qa-manual175-recoveredbatch-05/CONSENT-PROMPT-08.json'
output_proof=B/'notes-evidence/qa-manual175-recoveredbatch-05/CONSENT-PROMPT-09.json'
assert hashlib.sha256(committed_proof.read_bytes()).hexdigest()=='2d58ad51875d76bcdd97108444a275251d3ddd1580e28edf54dc4c72e3158079'
assert hashlib.sha256(output_proof.read_bytes()).hexdigest()=='5858120c797d3776096859cb94e6e9cb510a25f3ddc06eacbf936979f752c356'
known_committed=json.loads(committed_proof.read_text());known_output=json.loads(output_proof.read_text())
assert known_committed['screenshot']['sha256']=='a1a2beff259b6440182fb2387109ee9b55a6f1d5380a0b7347e6683f7d4623c1'
assert known_output['screenshot']['sha256']=='47dd71d0795dd15f83404ea36f5c162de290fff28a6b1e9b91bdfd9f6575620e'
committed_static=collections.Counter(t for t in known_committed['text'] if json_dictionary(t) is None)
output_static=collections.Counter(t for t in known_output['text'] if json_dictionary(t) is None)
assert sum(json_dictionary(t) is not None for t in known_committed['text'])==3
assert sum(json_dictionary(t) is not None for t in known_output['text'])==1
assert committed_static['Allow “'+HISTORICAL_NAME+'” to share 3 note and 3 text items with “Notebook”?']==2
assert all(committed_static[t]==2 for t in expected_titles)
assert output_static['Allow “'+HISTORICAL_NAME+'” to output 1 text item?']==2

# Historical files/hashes and their raw labels above remain unchanged. Bind only the
# exact quoted workflow-name prefix to the separately qualified live177 identity.
def live_prompt_label(text):
 old='Allow “'+HISTORICAL_NAME+'”'
 if old not in text:
  assert HISTORICAL_NAME not in text
  return text
 assert text.startswith(old+' ') and text.count(old)==1
 return 'Allow “'+NAME+'”'+text[len(old):]
def live_static(counter):
 result=collections.Counter({live_prompt_label(k):v for k,v in counter.items()})
 assert len(result)==len(counter) and sum(result.values())==sum(counter.values())
 return result
live_allow=collections.Counter(live_prompt_label(t) for t in known_allow['text'])
live_once=collections.Counter(live_prompt_label(t) for t in known_once['text'])
share_static=live_static(share_static)
prepared_static=live_static(prepared_static)
observed_prepared_static=live_static(observed_prepared_static)
committed_static=live_static(committed_static)
output_static=live_static(output_static)

def api_dates(value,key=''):
 if isinstance(value,dict):return {k:api_dates(v,k) for k,v in value.items()}
 if isinstance(value,list):return [api_dates(v) for v in value]
 if key in ('updatedAt','completedAt') and type(value) in (int,float):
  return (datetime.datetime(2001,1,1,tzinfo=datetime.timezone.utc)+datetime.timedelta(seconds=value)).strftime('%Y-%m-%dT%H:%M:%SZ')
 return value

def exact_current_ack(candidate):
 prepared=custody.get('lastPreparedShareValidation')
 assert prepared and prepared['incomingCheckpoint']==expected_checkpoint
 raw,current,state=read_locked_current()
 bid=prepared['claimBatchID'];next_id=sealed['nextSourceID']
 assert current['sessionID']==prior['sessionID'] and current['manifest']==prior['manifest']
 assert current['manifestRevision']==expected_checkpoint['manifestRevision'] and current['captureFormat']=='webarchive-v1'
 assert current['leaseEpoch']==prior['leaseEpoch']+1 and current['batchNumber']==prior['batchNumber']+1
 assert current['status']=='completed' and current.get('claim') is None and current['lastReceiptID']==bid
 assert len(current['committed'])==len(prior['committed'])+1 and set(current['committed'])==set(prior['committed'])|{next_id}
 assert set(current['receipts'])==set(prior['receipts'])|{bid} and bid not in prior['receipts']
 assert all(current['receipts'][k]==v for k,v in prior['receipts'].items())
 assert current['deferred']==prior['deferred']=={} and not current.get('cancelRequested') and not current['pauseRequested']
 stored=current['receipts'][bid];ack=stored['envelope']
 assert stored['items']==[sealed['nextManifestItem']] and stored['selection']==prepared['preparedEnvelope']['selectedEntries']
 assert ack['batchID']==bid and ack['sessionID']==prior['sessionID'] and ack['leaseEpoch']==current['leaseEpoch']
 assert ack['checkpoint']=={**expected_checkpoint,'cursor':len(current['committed']),'leaseEpoch':current['leaseEpoch'],'receiptID':bid}
 assert ack['schemaVersion']==2 and ack['captureFormat']=='webarchive-v1' and ack['manifestRevision']==current['manifestRevision']
 assert ack['selectedEntries']==[] and ack['selectedIndices']==[] and ack['status']=='completed' and ack['nextAction']=='finish'
 receipt=ack['receipt']
 assert receipt['runID']==bid and receipt['created']==1 and receipt['replayed'] is False
 assert all(receipt[k]==0 for k in ['updated','unchanged','renamed','conflicts','missingFromSource','missingLocally'])
 finished=datetime.datetime(2001,1,1,tzinfo=datetime.timezone.utc)+datetime.timedelta(seconds=receipt['completedAt'])
 assert datetime.datetime.fromisoformat(r['atUTC'])<=finished<=datetime.datetime.now(datetime.timezone.utc)
 assert ack['progress']['committedCount']==len(current['committed']) and ack['progress']['batchNumber']==current['batchNumber']
 assert ack['progress']['sessionID']==current['sessionID'] and ack['progress']['leaseEpoch']==current['leaseEpoch']
 assert ack['progress']['status']=='completed' and ack['progress']['totalCount']==len(prior['manifest']) and ack['progress']['canResume'] is False
 old=sealed['state']
 for key in ['completedRuns','completedReceipts','entries']:
  assert all(state[key][k]==v for k,v in old[key].items())
 assert set(state['completedRuns'])==set(old['completedRuns'])|{bid} and set(state['completedReceipts'])==set(old['completedReceipts'])|{bid}
 assert set(state['entries'])==set(old['entries'])|{next_id} and state['outbox']==old['outbox']==[]
 assert state['completedRuns'][bid]==stored['contentHash'] and state['completedReceipts'][bid]==receipt
 assert state['entries'][next_id]['sourceTitle']==sealed['nextManifestItem']['title']
 assert state['entries'][next_id]['sourceFolder']==sealed['nextManifestItem']['folder']
 assert state['entries'][next_id]['legacyCreatedAt']==sealed['nextManifestItem']['createdAt']
 if candidate!=api_dates(ack):return False
 custody['lastCommittedACKValidation']={'atUTC':now(),'sessionSHA256':hashlib.sha256(raw).hexdigest(),'batchID':bid,
  'leaseEpoch':current['leaseEpoch'],'committedCount':len(current['committed']),'actualAPIACK':candidate,
  'priorReceiptsAndFilesUnchanged':True,'existingLockOnlyNoCreate':True,'noProductMutation':True}
 return True

def exact_committed_share(texts):
 objects=[json_dictionary(t) for t in texts if json_dictionary(t) is not None]
 if len(objects)!=3 or collections.Counter(t for t in texts if json_dictionary(t) is None)!=committed_static:return False
 checkpoints=[v for v in objects if checkpoint_value(json.dumps(v)) is not None]
 prepared=[v for v in objects if v.get('nextAction')=='export' and 'selectedEntries' in v]
 ack=[v for v in objects if 'receipt' in v]
 if checkpoints!=[expected_checkpoint] or len(prepared)!=1 or len(ack)!=1:return False
 if prepared[0]!=custody.get('lastPreparedShareValidation',{}).get('preparedEnvelope'):return False
 return exact_current_ack(ack[0])

def exact_output_ack(texts):
 objects=[json_dictionary(t) for t in texts if json_dictionary(t) is not None]
 if len(objects)!=1 or collections.Counter(t for t in texts if json_dictionary(t) is None)!=output_static:return False
 assert r['argv']==PRE+['/usr/bin/shortcuts','run',NAME,'--output-path',str(E/'CLI-OUTPUT.txt'),'--output-type','public.plain-text']
 return exact_current_ack(objects[0])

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
    act(ax,root,w,texts,pending,'Allow Once','Actually observed standard run-actions Allow Once variant, full text and current 8C8FACEA/177/11QA routes/live signed app bound')
    continue
   if collections.Counter(texts)==live_allow:
    act(ax,root,w,texts,pending,'Allow','Actually observed standard run-actions Allow variant, full text and current 8C8FACEA/177/11QA routes/live signed app bound')
    continue
   if exact_checkpoint_share(texts):
    act(ax,root,w,texts,pending,'Allow Once','Exact 3-fixture preview multiset and parsed checkpoint equal sealed current session/lease/manifest/cursor; current 8C8FACEA/177/QA identity and full screenshot captured')
    continue
   if exact_prepared_share(texts):
    act(ax,root,w,texts,pending,'Allow Once','Actually observed 3-note/2-text grammar; incoming checkpoint and complete SDK prepare envelope match the current locked one-note claim, original manifest, run timestamp, and live QA workflow; distinct-window anti-repeat unchanged')
    continue
   if exact_committed_share(texts):
    act(ax,root,w,texts,pending,'Allow Once','Observed3-note/3-text grammar: sealed incoming checkpoint and prepared claim plus current stored ACK; exact prior PDF receipt/files retained and original Date serialization only')
    continue
   if exact_output_ack(texts):
    act(ax,root,w,texts,pending,'Allow Once','Observed final one-text output grammar: exact current stored ACK to this original owned CLI output-path, current workflow/app/window and prior receipt/file preservation proved')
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
