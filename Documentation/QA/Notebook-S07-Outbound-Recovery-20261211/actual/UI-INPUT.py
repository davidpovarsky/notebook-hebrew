# One normal UI action, using the existing trusted NativeAX observation recipe.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='1e86a0d3db0a64ca45ff0b7b52e9c9eaa6ed8feecef15c78db565a80d588f5fb'
# Only definitions plus fresh app/CG/trust checks; no observation capture or other action.
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
req=UI_REQUEST
ACTIONS=('expandInbox','selectExistingNote','settings','scrollSettings','resumeInterruptedSend','confirmResumeInterruptedSend','closeSettings')
assert req['action']in ACTIONS
assert not any(json.loads(p.read_text())['request']['action']==req['action']for p in E.glob('UI-INPUT-*-INTENT.json')),'No repeated action in this finite new-note phase'
stateSource=E/'S07-STATE-FENCES.py'
assert hashlib.sha256(stateSource.read_bytes()).hexdigest()==P['stateFencesSHA256']
stateNS={};exec(compile(stateSource.read_text(),str(stateSource),'exec'),stateNS,stateNS)
notes=stateNS['inspect_s07'](E,P,run)

proof=E/req['observationName'];assert proof.parent==E and proof.name.startswith('UI-OBSERVATION-') and proof.suffix=='.json'
assert hashlib.sha256(proof.read_bytes()).hexdigest()==req['observationSHA256']
seen=json.loads(proof.read_text());assert seen['phase']==E.name and seen['appPID']==PID and seen['launchProcessSHA256']==hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest()
assert 0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(seen['atUTC'])).total_seconds()<=120
assert state['frontmostPID']==seen['frontmostPID']==PID and left()>5
w=next(w for w in own if w['number']==req['windowNumber'])
previous=[z for z in seen['windows']if z['CG']['number']==w['number']];assert len(previous)==1
assert previous[0]['CG']==w,'Observe the settled current own window before input'
scope=req.get('scope','window');assert scope=='window','Only the current own document/Settings/confirmation window'
recorded=previous[0]['AX']
reviewed=[z for z in recorded if z.get('path')==req.get('path',[])];assert len(reviewed)==1
sequence=len(list(E.glob('UI-INPUT-*-INTENT.json')))+1;assert sequence<=16
def save(n,v):
 p=E/n
 with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
with NativeAX(axleft)as ax:
 app=ax.application(PID);wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds']:wins.append(win)
  except AssertionError:pass
 assert len(wins)==1 and ax.text(wins[0],'AXRole')=='AXWindow'
 root=wins[0];node=root
 ancestry=[(list(),root)]
 for i in req.get('path',[]):
  node=ax.array(node,'AXChildren')[i];ancestry.append((ancestry[-1][0]+[i],node))
 current=scan(ax,node)[0]
 for key in ['role','subrole','title','description','identifier','value','bounds']:
  assert current.get(key)==reviewed[0].get(key),(key,current,reviewed[0])
 targets=scan(ax,node)
 textValues=[v for x in targets for k,v in x.items()if k in ('title','description','value')and isinstance(v,str)]
 # Every content action is tied to the sole newly created private note, never an imported row.
 def exact_new_note(require_saved=False, require_front_document=True):
  assert len(notes['newLocalFiles'])==1
  item=notes['newLocalFiles'][0];p=pathlib.Path(P['privateLibrary'])/item['name']
  assert p.stem==P['newNote']['title']
  if require_front_document:assert w['name']==P['newNote']['title'],'Exact new document window identity'
  if require_saved:assert p.read_text()==P['newNote']['markdown']
  return p
 def current_claimed():
  assert notes['outgoingLeaseState']=='CLAIMED' and notes['originalExpectedClaim']==P['recovery']['expectedClaim']
  assert notes['queueOperation']==P['queueOperation'] and notes['configuration']==P['configuration']
 def exact_label(row,label):return any(row.get(k)==label for k in ('title','description','value'))
 if req['action']=='expandInbox':
  current_claimed()
  assert current['role']=='AXRow' and 'Inbox'in textValues and boolean(ax,node,'AXDisclosing')is False
 elif req['action']=='selectExistingNote':
  current_claimed()
  assert current['role']=='AXRow' and P['newNote']['title']in textValues
  assert notes['newLocalFiles']==[P['continuation']['existingUIFile']] and boolean(ax,node,'AXSelected')is not None
 elif req['action']=='settings':
  current_claimed();exact_new_note(True)
  assert req.get('path',[])==[] and current['role']=='AXWindow'
  assert not (E/'SAVED-BYTES-CHECKPOINT.json').exists() and axleft()>2 and left()>6
  firstTime=datetime.datetime.now(datetime.timezone.utc).isoformat();startSaved=time.monotonic()
  first=dict(notes['newLocalFiles'][0]);time.sleep(.65)
  again=stateNS['inspect_s07'](E,P,run)
  assert time.monotonic()-startSaved>=.6 and again['newLocalFiles']==notes['newLocalFiles']
  assert again['stateSHA256']==notes['stateSHA256']==P['protectedState']['state.json']
  assert again['sessionSHA256']==notes['sessionSHA256']==P['protectedState']['session-v2.json'] and again['configuration']==notes['configuration']
  assert ax.boolean(app,'AXFrontmost')
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root)
  save('SAVED-BYTES-CHECKPOINT.json',{'atUTC':now(),'phase':E.name,'appPID':PID,'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'firstReadAtUTC':firstTime,'secondReadAtUTC':again['atUTC'],'elapsedBetweenReadsSeconds':time.monotonic()-startSaved,'minimumOriginalAutosaveIntervalSeconds':.6,'samples':[first,dict(again['newLocalFiles'][0])],'stateSHA256':again['stateSHA256'],'sessionSHA256':again['sessionSHA256'],'direction':'both','actualOperationID':P['queueOperation']['id'],'claimGeneration':P['recovery']['expectedClaim']['generation'],'sameExactSavedBytes':True,'readOnlyNoUIInputInCheckpoint':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children})
 elif req['action']=='scrollSettings':
  current_claimed()
  assert current['role']=='AXScrollArea' and current['identifier']=='notesSync.settings' and w['name']=='Apple Notes Sync'
  buttons=[z for z in previous[0]['AX']if z['role']=='AXButton'and exact_label(z,P['recovery']['buttonLabel'])]
  assert len(buttons)==1 and buttons[0]['bounds']['Y']>=current['bounds']['Y']+current['bounds']['Height']
  assert req['verticalPixels']==-500,'Only one finite downward gesture toward the actual offscreen recovery control'
 elif req['action']=='resumeInterruptedSend':
  current_claimed()
  assert w['name']=='Apple Notes Sync' and current['role']=='AXButton' and exact_label(current,P['recovery']['buttonLabel']) and ax.boolean(node,'AXEnabled')
  assert len([z for z in previous[0]['AX']if z['role']=='AXButton'and exact_label(z,P['recovery']['buttonLabel'])])==1
  assert any(z.get('identifier')=='notesSync.settings'for z in previous[0]['AX'])
 elif req['action']=='confirmResumeInterruptedSend':
  current_claimed()
  assert current['role']in('AXButton','AXMenuItem') and exact_label(current,P['recovery']['confirmationLabel']) and ax.boolean(node,'AXEnabled')
  labels=[v for z in previous[0]['AX']for k,v in z.items()if k in('title','description','value')and isinstance(v,str)]
  assert P['recovery']['buttonLabel']in labels and P['recovery']['confirmationMessage']in labels
  assert len([z for z in previous[0]['AX']if z['role']in('AXButton','AXMenuItem')and exact_label(z,P['recovery']['confirmationLabel'])])==1
  previousIntents=[p for p in E.glob('UI-INPUT-*-INTENT.json')if json.loads(p.read_text())['request']['action']=='resumeInterruptedSend']
  assert len(previousIntents)==1
  priorResult=json.loads(previousIntents[0].with_name(previousIntents[0].name.replace('-INTENT.json','-RESULT.json')).read_text())
  assert priorResult['AXError']==0 and priorResult['intent']['sha256']==hashlib.sha256(previousIntents[0].read_bytes()).hexdigest()
 elif req['action']=='closeSettings':
  assert current['role']=='AXButton' and current['subrole']=='AXCloseButton' and ax.boolean(node,'AXEnabled') and notes['outgoingLeaseState']=='RELEASED'
  assert any(z.get('identifier')=='notesSync.settings'for z in previous[0]['AX'])
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(node,ax.copy(root,'AXCloseButton'))
 # Check the target against all higher visible windows, including an own Settings window; unrelated disjoint windows remain untouched.
 target=current.get('bounds',w['bounds'])
 def intersects(a,b):return a['X']<b['X']+b['Width'] and b['X']<a['X']+a['Width'] and a['Y']<b['Y']+b['Height'] and b['Y']<a['Y']+a['Height']
 # A source-defined confirmation may be a current observed AXSheet with its own CG window.
 # Only the exact recovery confirmation can use that positively bound ancestor.
 visibleBounds=w['bounds'];owningSheetCG=None;owningSheetPath=None
 if req['action']=='confirmResumeInterruptedSend':
  sheetAncestors=[(path,n)for path,n in ancestry if ax.text(n,'AXRole')=='AXSheet']
  if sheetAncestors:
   assert scope=='window' and w['name']=='Apple Notes Sync' and len(sheetAncestors)==1
   owningSheetPath,sheet=sheetAncestors[0]
   witnessed=[z for z in previous[0]['AX']if z.get('path')==owningSheetPath]
   assert len(witnessed)==1 and witnessed[0]['role']=='AXSheet'
   sheetBounds=ax.geometry(sheet);assert sheetBounds==witnessed[0]['bounds']
   ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
   assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),sheet),'The actual own attached sheet must hold current focus'
   sheetWindows=[z for z in own if z['number']!=w['number'] and z['pid']==PID and z['bounds']==sheetBounds]
   assert len(sheetWindows)==1,'Unique live same-PID CG owner of the actual AXSheet ancestor'
   owningSheetCG=sheetWindows[0];visibleBounds=sheetBounds
 visibleBefore=[]
 for z in state['windows']:
  if z['number']==w['number']:break
  if owningSheetCG is not None and z==owningSheetCG:continue
  if intersects(target,z['bounds']):visibleBefore.append(z)
 assert not visibleBefore,{'targetObscuredBy':visibleBefore}
 if True:
  assert target['X']>=visibleBounds['X'] and target['Y']>=visibleBounds['Y'] and target['X']+target['Width']<=visibleBounds['X']+visibleBounds['Width'] and target['Y']+target['Height']<=visibleBounds['Y']+visibleBounds['Height'],'Target must actually be visible inside its proven own window or attached sheet'
 if req['action']in('expandInbox','selectExistingNote'):
  attr='AXDisclosing' if req['action']=='expandInbox'else'AXSelected'
  ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
  can=C.c_bool();assert ax.a.AXUIElementIsAttributeSettable(node,ax.string(attr),C.byref(can))==0 and can.value

 intent=save('UI-INPUT-%02d-INTENT.json'%sequence,{'atUTC':now(),'request':req,'reviewedObservation':str(proof),'freshCG':w,'freshTarget':current,'owningAttachedSheetCG':owningSheetCG,'owningAttachedSheetAXPath':owningSheetPath,'appPID':PID,'controllerPID':R['controllerPID'],'remainingSeconds':left(),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'ordinaryS07UIOnly':True,'expectedOutboundClaim':P['recovery']['expectedClaim'],'noDirectModelOrLedgerWrite':True,'noNativeAppleNotesWrite':True,'noAutomaticRetry':True})
 if req['action']=='settings':ax.keyboard(43,1048576);code=0
 elif req['action']in('expandInbox','selectExistingNote'):
  attr='AXDisclosing' if req['action']=='expandInbox'else'AXSelected'
  ax.limit(node);code=ax.a.AXUIElementSetAttributeValue(node,ax.string(attr),C.c_void_p.in_dll(ax.f,'kCFBooleanTrue'))
 elif req['action']=='scrollSettings':
  # Public pixel scroll is aimed only at the freshly observed unobscured own Settings area.
  ax.g.CGEventCreateScrollWheelEvent.argtypes=[C.c_void_p,C.c_uint,C.c_uint,C.c_int];ax.g.CGEventCreateScrollWheelEvent.restype=C.c_void_p
  ax.g.CGEventSetLocation.argtypes=[C.c_void_p,ax.Point];ax.g.CGEventSetLocation.restype=None
  event=ax.hold(ax.g.CGEventCreateScrollWheelEvent(None,0,1,req['verticalPixels']))
  ax.g.CGEventSetLocation(event,ax.Point(target['X']+target['Width']/2,target['Y']+target['Height']/2))
  assert axleft()>.1,'Original helper and phase deadlines must remain positive at actual scroll dispatch'
  ax.g.CGEventPost(0,event);code=0
 else:
  ax.limit(node);code=ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))

 result=save('UI-INPUT-%02d-RESULT.json'%sequence,{'atUTC':now(),'AXError':code,'intent':intent,'finishedHelperPIDs':children,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noAutomaticRetry':True,'requiresFreshActualUIObservation':True})
 assert code==0,result
 print(json.dumps({'result':result,'action':req['action'],'ordinaryS07UIOnly':True,'noNativeAppleNotesWrite':True}))
