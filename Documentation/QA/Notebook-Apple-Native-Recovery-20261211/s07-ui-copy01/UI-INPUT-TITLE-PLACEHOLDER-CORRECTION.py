# One normal UI action, using the existing trusted NativeAX observation recipe.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='bb02e73036a4be7b63b95b2fd85dc3aaeddb008c3e4dd8eea620a74f6268e00e'
# Only definitions plus fresh app/CG/trust checks; no observation capture or other action.
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
req=UI_REQUEST
ACTIONS=('newNote','typeTitle','typeBody','settings','scrollSettings','advanced','directionPicker','chooseBoth','advancedDone','closeSettings','fileMenu','appleNotesMenu','queueCopy','queuedOK')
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
scope=req.get('scope','window');assert scope in ('window','focused','fileMenu')
recorded=previous[0]['AX']if scope=='window'else seen['focusedAX']if scope=='focused'else seen['fileMenuAX']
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
 root=wins[0]
 if scope=='window':node=root
 elif scope=='focused':
  assert req['action']in('typeTitle','typeBody'),'Only the new editor input may use the focused-element scope'
  node=ax.copy(app,'AXFocusedUIElement')
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(ax.copy(node,'AXWindow'),root),'Focused input must belong to the exact observed own window'
 else:
  assert req['action']in('fileMenu','appleNotesMenu','queueCopy')
  candidates=[n for n in ax.array(ax.copy(app,'AXMenuBar'),'AXChildren')if txt(ax,n,'AXTitle')=='File']
  assert len(candidates)==1;node=candidates[0]
 for i in req.get('path',[]):node=ax.array(node,'AXChildren')[i]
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
 if req['action']=='newNote':
  assert scope=='window' and current['role']=='AXButton' and current['description']=='New Note' and ax.boolean(node,'AXEnabled')
  assert notes['newLocalFiles']==[] and notes['queueOperation']is None and notes['configuration']['direction']=='importOnly'
  labels=[z.get('value')for z in previous[0]['AX']if z['role']=='AXStaticText']
  assert 'No Note Open'in labels and 'Notebook Synthetic QA edd324e7'in labels and 'Apple Notes'not in labels
 elif req['action']=='typeTitle':
  assert scope=='focused' and current['role']in('AXTextField','AXTextArea') and current['description']=='Title'
  assert ax.boolean(node,'AXFocused') and len(notes['newLocalFiles'])==1 and notes['newLocalFiles'][0]['bytes']==0
  stem=pathlib.PurePosixPath(notes['newLocalFiles'][0]['name']).stem
  assert w['name']==stem and (current['value']==stem or (current['value']=='' and stem=='Untitled' and PID==14712 and w['number']==5797))
  assert notes['queueOperation']is None
 elif req['action']=='typeBody':
  exact_new_note()
  assert scope=='focused' and current['role']=='AXTextArea' and current['description']=='Note' and current['value']==''
  assert ax.boolean(node,'AXFocused') and notes['queueOperation']is None
 elif req['action']=='settings':
  exact_new_note(True)
  assert req.get('path',[])==[] and scope=='window' and current['role']=='AXWindow'
  # Read-only persistence witness: original NoteDocument autosave interval, same phase deadline.
  assert notes['configuration']['direction']=='importOnly' and notes['queueOperation']is None
  assert not (E/'SAVED-BYTES-CHECKPOINT.json').exists()
  assert axleft()>2 and left()>6
  firstTime=datetime.datetime.now(datetime.timezone.utc).isoformat();startSaved=time.monotonic()
  first=dict(notes['newLocalFiles'][0]);expected={'bytes':len(P['newNote']['markdown'].encode('utf-8')),'sha256':hashlib.sha256(P['newNote']['markdown'].encode('utf-8')).hexdigest()}
  assert all(first[k]==v for k,v in expected.items())
  time.sleep(.65)
  again=stateNS['inspect_s07'](E,P,run)
  assert time.monotonic()-startSaved>=.6 and again['newLocalFiles']==notes['newLocalFiles']
  assert again['stateSHA256']==notes['stateSHA256']==P['protectedState']['state.json']
  assert again['sessionSHA256']==notes['sessionSHA256']==P['protectedState']['session-v2.json']
  assert again['configuration']==notes['configuration'] and again['queueOperation']is None
  assert ax.boolean(app,'AXFrontmost')
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root),'Settings shortcut remains bound to the same own main window'
  save('SAVED-BYTES-CHECKPOINT.json',{'atUTC':now(),'phase':E.name,'appPID':PID,'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'firstReadAtUTC':firstTime,'secondReadAtUTC':again['atUTC'],'elapsedBetweenReadsSeconds':time.monotonic()-startSaved,'minimumOriginalAutosaveIntervalSeconds':.6,'samples':[first,dict(again['newLocalFiles'][0])],'expectedUTF8':expected,'stateSHA256':again['stateSHA256'],'sessionSHA256':again['sessionSHA256'],'direction':again['configuration']['direction'],'actualOperationID':None,'sameExactSavedBytes':True,'readOnlyNoUIInputInCheckpoint':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children})
 elif req['action']=='scrollSettings':
  assert scope=='window' and current['role']=='AXScrollBar' and txt(ax,node,'AXOrientation')=='AXVerticalOrientation'
  assert any(z.get('identifier')=='notesSync.advanced'for z in previous[0]['AX'])
  assert notes['configuration']['direction']=='importOnly'
 elif req['action']=='advanced':
  assert current['role']=='AXButton' and current['identifier']=='notesSync.advanced' and ax.boolean(node,'AXEnabled')
 elif req['action']=='directionPicker':
  assert current['role']=='AXPopUpButton' and ax.boolean(node,'AXEnabled')
  assert len([z for z in previous[0]['AX']if z['role']=='AXPopUpButton'])==1,'Only the source-defined sole direction Picker'
  assert any(z.get('value')in('Sync direction','Import only')or z.get('description')in('Sync direction','Import only')for z in previous[0]['AX'])
  assert notes['configuration']['direction']=='importOnly' and notes['queueOperation']is None
 elif req['action']=='chooseBoth':
  assert current['role']=='AXMenuItem' and current['title']=='Import and send queued changes' and ax.boolean(node,'AXEnabled')
  assert notes['configuration']['direction']=='importOnly' and notes['queueOperation']is None
 elif req['action']=='advancedDone':
  assert current['role']=='AXButton' and 'Done'in textValues and ax.boolean(node,'AXEnabled')
  assert notes['configuration']['direction']=='both' and notes['queueOperation']is None
 elif req['action']=='closeSettings':
  assert current['role']=='AXButton' and current['subrole']=='AXCloseButton' and ax.boolean(node,'AXEnabled')
  assert any(z.get('identifier')=='notesSync.advanced'for z in previous[0]['AX'])
  closeButton=ax.copy(root,'AXCloseButton')
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(node,closeButton) and notes['configuration']['direction']=='both'
 elif req['action']in('fileMenu','appleNotesMenu','queueCopy'):
  exact_new_note(True)
  assert scope=='fileMenu' and notes['configuration']['direction']=='both' and notes['queueOperation']is None
  assert current['title']=={'fileMenu':'File','appleNotesMenu':'Apple Notes','queueCopy':'Create a copy in Apple Notes'}[req['action']]
  saved=json.loads((E/'SAVED-BYTES-CHECKPOINT.json').read_text())
  assert saved['phase']==E.name and saved['appPID']==PID and saved['samples'][0]==saved['samples'][1]==notes['newLocalFiles'][0] and saved['elapsedBetweenReadsSeconds']>=.6
  assert current['role']in('AXMenuBarItem','AXMenuItem') and ax.boolean(node,'AXEnabled')
  body=[z for z in previous[0]['AX']if z['role']=='AXTextArea'and z.get('description')=='Note']
  assert len(body)==1 and body[0].get('value')==P['newNote']['markdown']
  assert w['name']==P['newNote']['title'],'The current front document must be the sole new UI note'
 elif req['action']=='queuedOK':
  exact_new_note(True,require_front_document=False)
  assert notes['queueOperation']is not None and current['role']=='AXButton' and 'OK'in textValues and ax.boolean(node,'AXEnabled')
  labels=[v for z in previous[0]['AX']for k,v in z.items()if k in('title','description','value')and isinstance(v,str)]
  assert 'Queued for the next sync.'in labels and 'Apple Notes Sync'in labels
 # Check the target against all higher visible windows, including an own Settings window; unrelated disjoint windows remain untouched.
 target=current.get('bounds',w['bounds'])
 def intersects(a,b):return a['X']<b['X']+b['Width'] and b['X']<a['X']+a['Width'] and a['Y']<b['Y']+b['Height'] and b['Y']<a['Y']+a['Height']
 visibleBefore=[]
 for z in state['windows']:
  if z['number']==w['number']:break
  if intersects(target,z['bounds']):visibleBefore.append(z)
 assert not visibleBefore,{'targetObscuredBy':visibleBefore}
 if req['action']not in('fileMenu','appleNotesMenu','queueCopy'):
  assert target['X']>=w['bounds']['X'] and target['Y']>=w['bounds']['Y'] and target['X']+target['Width']<=w['bounds']['X']+w['bounds']['Width'] and target['Y']+target['Height']<=w['bounds']['Y']+w['bounds']['Height'],'Target must actually be visible inside the own window'
 if req['action']=='scrollSettings':
  ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
  can=C.c_bool();assert ax.a.AXUIElementIsAttributeSettable(node,ax.string('AXValue'),C.byref(can))==0 and can.value

 intent=save('UI-INPUT-%02d-INTENT.json'%sequence,{'atUTC':now(),'request':req,'reviewedObservation':str(proof),'freshCG':w,'freshTarget':current,'appPID':PID,'controllerPID':R['controllerPID'],'remainingSeconds':left(),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'ordinaryS07UIOnly':True,'noDirectModelOrLedgerWrite':True,'noNativeAppleNotesWrite':True,'noAutomaticRetry':True})
 if req['action']=='settings':ax.keyboard(43,1048576);code=0
 elif req['action']=='typeTitle':
  ax.keyboard(0,1048576);ax.keyboard(0,text=P['newNote']['title']);ax.keyboard(36);code=0
 elif req['action']=='typeBody':ax.keyboard(0,text=P['newNote']['markdown']);code=0
 elif req['action']=='scrollSettings':
  ax.f.CFNumberCreate.argtypes=[C.c_void_p,C.c_int,C.c_void_p];ax.f.CFNumberCreate.restype=C.c_void_p
  value=C.c_double(1.0);ref=ax.hold(ax.f.CFNumberCreate(None,13,C.byref(value)))
  ax.limit(node);code=ax.a.AXUIElementSetAttributeValue(node,ax.string('AXValue'),ref)
 else:
  ax.limit(node);code=ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))

 result=save('UI-INPUT-%02d-RESULT.json'%sequence,{'atUTC':now(),'AXError':code,'intent':intent,'finishedHelperPIDs':children,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noAutomaticRetry':True,'requiresFreshActualUIObservation':True})
 assert code==0,result
 print(json.dumps({'result':result,'action':req['action'],'ordinaryS07UIOnly':True,'noNativeAppleNotesWrite':True}))
