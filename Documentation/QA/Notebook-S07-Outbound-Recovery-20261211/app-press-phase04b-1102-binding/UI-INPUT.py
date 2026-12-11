# Explicit app-owned accessibility actions; not a SystemWide-focus fallback.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='d05083820cb6ff3ba6e41e16a7fea21e68970cb13a30dd14c907846d00544675'
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
req=UI_REQUEST
ACTIONS=('openApplicationMenu','settings','selectNotesSyncTab','positionSettingsWindow','resumeInterruptedSend','confirmResumeInterruptedSend')
assert req['action']in ACTIONS
assert not (E/'ACTION-SEQUENCE-FROZEN.json').exists(),'A previous action is unresolved; observe/reconcile only'
prior=[]
for p in sorted(E.glob('UI-INPUT-*-INTENT.json')):
 x=json.loads(p.read_text());result=p.with_name(p.name.replace('-INTENT.json','-RESULT.json'))
 assert result.is_file(),'A durable intent without result freezes all subsequent input'
 y=json.loads(result.read_text())
 assert y['AXError']==0 and y['qualified']is True and y['intent']['sha256']==hashlib.sha256(p.read_bytes()).hexdigest(),'No action after uncertain/failed prior input'
 prior.append((x,y,p))
assert not any(x['request']['action']==req['action']for x,_,_ in prior),'One request per named action; never retry'
sequence=len(prior)+1;assert sequence<=16
stateSource=E/'S07-STATE-FENCES.py';assert hashlib.sha256(stateSource.read_bytes()).hexdigest()==P['stateFencesSHA256']
stateNS={};exec(compile(stateSource.read_text(),str(stateSource),'exec'),stateNS,stateNS)
notes=stateNS['inspect_s07'](E,P,run)
def current_claimed(v):
 assert v['outgoingLeaseState']=='CLAIMED'and v['originalExpectedClaim']==P['recovery']['expectedClaim']
 assert v['queueOperation']==P['queueOperation']and v['configuration']==P['configuration']
 assert v['newLocalFiles']==[P['continuation']['existingUIFile']]
current_claimed(notes)
proof=E/req['observationName'];assert proof.parent==E and proof.name.startswith('UI-OBSERVATION-')and proof.suffix=='.json'
assert hashlib.sha256(proof.read_bytes()).hexdigest()==req['observationSHA256']
seen=json.loads(proof.read_text())
assert seen['phase']==E.name and seen['appPID']==PID and seen['launchProcessSHA256']==hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest()
assert 0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(seen['atUTC'])).total_seconds()<=120
assert state['frontmostPID']==seen['frontmostPID']==PID and left()>5
assert seen['visibleDisplayBounds']==state['display'],'Observe the current display before choosing any rectangle'
def save(n,v):
 p=E/n
 with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def exact_label(row,label):return any(row.get(k)==label for k in ('title','description','value'))
def successful(name):
 xs=[(x,y,p)for x,y,p in prior if x['request']['action']==name];assert len(xs)==1
 return xs[0]
with NativeAX(axleft)as ax:
 configure_owned_actions(ax);app=ax.application(PID);owned_pid(ax,app)
 def nonsecure(node):
  owned_pid(ax,node);role=ax.text(node,'AXRole');subrole=txt(ax,node,'AXSubrole')
  assert role!='AXSecureTextField'and subrole!='AXSecureTextField','No secure role/subrole or value'
  return {'role':role,'subrole':subrole}
 def own_frontmost():
  assert state['frontmostPID']==PID and ax.boolean(app,'AXFrontmost')
  # This is app-scoped metadata, not a claim about global keyboard focus.
  focus=ax.copy(app,'AXFocusedUIElement');nonsecure(focus)
  return {'NSWorkspaceFrontmostPID':PID,'AXFrontmost':True,'ownFocusedElementPID':PID,'ownFocusedRole':ax.text(focus,'AXRole'),'noGlobalFocusClaim':True}
 own_frontmost()
 scope=req.get('scope','window');assert scope in ('applicationMenu','window')
 menuBar=None;menuIndex=None;w=None;sheetCG=None;layout=None
 if scope=='applicationMenu':
  assert req['action']in ('openApplicationMenu','settings')
  menuBar,root,menuIndex,overview,appNames=application_menu(ax,app)
  oldMenu=seen['applicationMenuAX'];assert 'observationError'not in oldMenu and 'menuGeometryObservationError'not in oldMenu
  assert oldMenu['applicationMenuIndex']==menuIndex and oldMenu['signedAppMenuNames']==appNames
  assert oldMenu['menuBar']['bounds']==ax.geometry(menuBar)
  assert ax.f.CFEqual(ax.copy(root,'AXParent'),menuBar)
  recorded=oldMenu['AX'];ancestry=[([],root)]
  # No unrelated own modal/sheet may be bypassed to open another menu.
  for win in ax.array(app,'AXWindows'):
   nonsecure(win)
   assert boolean(ax,win,'AXModal')is not True
   for child in ax.array(win,'AXChildren'):assert ax.text(child,'AXRole')!='AXSheet'
 else:
  assert req['action']not in ('openApplicationMenu','settings')
  w=next(x for x in own if x['number']==req['windowNumber'])
  previous=[x for x in seen['windows']if x['CG']['number']==w['number']];assert len(previous)==1 and previous[0]['CG']==w
  matches=[win for win in ax.array(app,'AXWindows')if ax.geometry(win)==w['bounds']]
  assert len(matches)==1 and ax.text(matches[0],'AXRole')=='AXWindow'
  root=matches[0];nonsecure(root);recorded=previous[0]['AX'];ancestry=[([],root)]
 node=root
 for i in req.get('path',[]):
  assert type(i)is int and i>=0
  parent=node;node=ax.array(parent,'AXChildren')[i]
  nonsecure(parent);nonsecure(node);assert ax.f.CFEqual(ax.copy(node,'AXParent'),parent),'Exact current ancestor chain required'
  ancestry.append((ancestry[-1][0]+[i],node))
 nonsecure(node)
 reviewed=[x for x in recorded if x.get('path')==req.get('path',[])];assert len(reviewed)==1
 current=shallow(ax,node)
 for k in ['role','subrole','title','description','identifier','value','bounds','commandCharacter','owningPID']:
  assert current.get(k)==reviewed[0].get(k),(k,current,reviewed[0])
 target=current.get('bounds');assert positive_bounds(target)and inside(target,state['display'])
 # Every ancestor of the target has the exact QA PID; no foreign object is acted on.
 for _,n in ancestry:nonsecure(n)
 if scope=='applicationMenu':nonsecure(menuBar);assert ax.f.CFEqual(ax.copy(menuBar,'AXParent'),app)
 if req['action']=='openApplicationMenu':
  assert req.get('path',[])==[] and current['role']=='AXMenuBarItem'and current['title']in appNames and ax.boolean(node,'AXEnabled')
  # Opening the exact signed app menu does not assume its lazy children are exposed.
  # The actual Settings item and comma command are required only after the menu opens.
  container=menu_bar_container(ax.geometry(menuBar));assert container==oldMenu['menuBarGeometryContainer']
 elif req['action']=='settings':
  successful('openApplicationMenu')
  assert current['role']=='AXMenuItem'and exact_label(current,P['appScopedMethod']['settingsMenuTitle'])and current.get('commandCharacter')==','and ax.boolean(node,'AXEnabled')
  menus=[(path,n)for path,n in ancestry if ax.text(n,'AXRole')=='AXMenu']
  assert len(menus)==1
  container=own_menu_container(ax.geometry(menus[0][1]))
  assert oldMenu['openMenuCG']==container and oldMenu['openMenuAXPath']==menus[0][0]
  assert not (E/'SAVED-BYTES-CHECKPOINT.json').exists()and axleft()>2 and left()>6
  firstTime=now();started=time.monotonic();first=dict(notes['newLocalFiles'][0]);time.sleep(.65)
  again=stateNS['inspect_s07'](E,P,run);current_claimed(again)
  assert time.monotonic()-started>=.6 and again['newLocalFiles']==notes['newLocalFiles']
  assert again['stateSHA256']==notes['stateSHA256']==P['protectedState']['state.json']
  assert again['sessionSHA256']==notes['sessionSHA256']==P['protectedState']['session-v2.json']
  save('SAVED-BYTES-CHECKPOINT.json',{'atUTC':now(),'phase':E.name,'appPID':PID,'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'firstReadAtUTC':firstTime,'secondReadAtUTC':again['atUTC'],'elapsedBetweenReadsSeconds':time.monotonic()-started,'samples':[first,dict(again['newLocalFiles'][0])],'stateSHA256':again['stateSHA256'],'sessionSHA256':again['sessionSHA256'],'actualOperationID':P['queueOperation']['id'],'claimGeneration':P['recovery']['expectedClaim']['generation'],'sameExactSavedBytes':True,'readOnlyNoUIInputInCheckpoint':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children})
 else:
  container=w
  if req['action']!='confirmResumeInterruptedSend':
   assert txt(ax,root,'AXIdentifier')=='com_apple_SwiftUI_Settings_window'
   assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root),'Only the actual focused own Settings window'
   assert boolean(ax,root,'AXModal')is not True
   assert not [n for n in ax.array(root,'AXChildren')if ax.text(n,'AXRole')=='AXSheet']
  if req['action']=='selectNotesSyncTab':
   successful('settings')
   assert current['role']=='AXButton'and exact_label(current,'Apple Notes Sync')and ax.boolean(node,'AXEnabled')
   assert not any(x.get('identifier')=='notesSync.settings'for x in recorded),'No redundant tab action'
   assert len([x for x in recorded if x['role']=='AXButton'and exact_label(x,'Apple Notes Sync')])==1
  elif req['action']=='positionSettingsWindow':
   successful('settings')
   assert req.get('path',[])==[] and current['role']=='AXWindow'
   ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
   can=C.c_bool();ax.limit(root)
   assert ax.a.AXUIElementIsAttributeSettable(root,ax.string('AXPosition'),C.byref(can))==0 and can.value,'Unsupported AXPosition: stop without input'
   higher=visible_higher(w);assert any(intersects(w['bounds'],z['bounds'])for z in higher),'No relocation without an actual obstruction'
   b=w['bounds'];d=state['display'];xs=[d['X']+20,d['X']+d['Width']-b['Width']-20];ys=[d['Y']+40,d['Y']+d['Height']-b['Height']-20]
   candidates=[(x,y)for y in ys for x in xs]
   for z in higher:
    q=z['bounds']
    candidates.extend((x,y)for x in (q['X']+q['Width']+20,q['X']-b['Width']-20)for y in ys)
    candidates.extend((x,y)for y in (q['Y']+q['Height']+20,q['Y']-b['Height']-20)for x in xs)
   assert len(candidates)<=1024,'Finite public-geometry candidate bound'
   examined=[];chosen=None
   for x,y in dict.fromkeys(candidates):
    proposal={**b,'X':x,'Y':y}
    if not inside(proposal,d):continue
    blocked=[z['number']for z in higher if intersects(proposal,z['bounds'])]
    examined.append({'bounds':proposal,'blockedBy':blocked})
    if not blocked:chosen=proposal;break
   assert chosen is not None,{'noClearDisplayRectangle':True,'examined':examined}
   layout={'attribute':'AXPosition','beforeBounds':b,'expectedBounds':chosen,'display':d,'considered':examined,'oneRequestOnly':True,'noResize':True}
  elif req['action']=='resumeInterruptedSend':
   successful('settings')
   assert w['name']=='Apple Notes Sync'and current['role']=='AXButton'and exact_label(current,P['recovery']['buttonLabel'])and ax.boolean(node,'AXEnabled')
   assert len([x for x in recorded if x['role']=='AXButton'and exact_label(x,P['recovery']['buttonLabel'])])==1
   areas=[n for _,n in ancestry if txt(ax,n,'AXIdentifier')=='notesSync.settings'];assert len(areas)==1
   assert inside(target,ax.geometry(areas[0])),'An offscreen recovery control cannot be pressed; no scroll fallback'
  elif req['action']=='confirmResumeInterruptedSend':
   successful('resumeInterruptedSend')
   assert current['role']in('AXButton','AXMenuItem')and exact_label(current,P['recovery']['confirmationLabel'])and ax.boolean(node,'AXEnabled')
   labels=[v for x in recorded for k,v in x.items()if k in('title','description','value')and isinstance(v,str)]
   assert P['recovery']['buttonLabel']in labels and P['recovery']['confirmationMessage']in labels
   assert len([x for x in recorded if x['role']in('AXButton','AXMenuItem')and exact_label(x,P['recovery']['confirmationLabel'])])==1
   sheets=[(path,n)for path,n in ancestry if ax.text(n,'AXRole')=='AXSheet']
   if sheets:
    assert len(sheets)==1 and w['name']=='Apple Notes Sync'
    path,sheet=sheets[0];nonsecure(sheet);g=ax.geometry(sheet)
    assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),sheet)
    witnesses=[x for x in recorded if x['path']==path];assert len(witnesses)==1 and witnesses[0]['bounds']==g
    matches=[z for z in own if z['number']!=w['number']and z['bounds']==g];assert len(matches)==1
    sheetCG=matches[0]
   else:
    assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root)
    assert txt(ax,root,'AXIdentifier')=='com_apple_SwiftUI_Settings_window'or exact_label(shallow(ax,root),P['recovery']['buttonLabel'])
 def check_visible():
  assert positive_bounds(container['bounds'])and inside(container['bounds'],state['display'])
  skipped=()if sheetCG is None else(sheetCG['number'],)
  higher=visible_higher(container,skipped)
  if layout is not None:
   assert inside(layout['expectedBounds'],state['display'])
   assert not [z for z in higher if intersects(layout['expectedBounds'],z['bounds'])],'New obstruction before own relocation'
   return
  bounds=[container['bounds']]
  if sheetCG is not None:
   assert sheetCG in state['windows'];bounds.append(sheetCG['bounds'])
   assert inside(target,sheetCG['bounds'])
  else:assert inside(target,container['bounds'])
  assert not [z for z in higher if any(intersects(b,z['bounds'])for b in bounds)],'Entire own window/menu/sheet must be unobscured'
  assert not [z for z in higher if intersects(target,z['bounds'])]
 check_visible()
 support=None
 if layout is None:
  support=action_names(ax,node)
  assert support['AXError']==0 and 'AXPress'in support['names']
  assert reviewed[0]['supportedActions']['AXError']==0 and 'AXPress'in reviewed[0]['supportedActions']['names'],'Actual observed action support required'
 intent=save('UI-INPUT-%02d-INTENT.json'%sequence,{'atUTC':now(),'request':req,'reviewedObservation':str(proof),'freshCGContainer':container,'freshTarget':current,'ownedAncestorRoles':[{'path':path,**nonsecure(n)}for path,n in ancestry],'supportedActions':support,'ownWindowLayout':layout,'owningAttachedSheetCG':sheetCG,'allVisibleLayerOcclusionChecked':True,'zeroAlphaOnlyExclusion':True,'appPID':PID,'controllerPID':R['controllerPID'],'remainingSeconds':left(),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'expectedOutboundClaim':P['recovery']['expectedClaim'],'method':'EXPLICIT_APP_AXPRESS_OR_SEPARATE_AXPOSITION','noGlobalKeyboardMouseScrollOrSystemWide':True,'noDirectModelOrLedgerWrite':True,'noNativeAppleNotesWrite':True,'noAutomaticRetry':True})
 code=None;attempted=False;qualified=False;error=None;readback=None;dispatchSupport=None;ownFocus=None
 try:
  current_claimed(stateNS['inspect_s07'](E,P,run))
  state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
  assert state['frontmostPID']==PID and container in state['windows'] and seen['visibleDisplayBounds']==state['display']
  ownFocus=own_frontmost();nonsecure(node)
  for index,(path,n)in enumerate(ancestry):
   nonsecure(n)
   if index:assert ax.f.CFEqual(ax.copy(n,'AXParent'),ancestry[index-1][1])
  immediate=shallow(ax,node)
  for key in ['role','subrole','title','description','identifier','value','bounds','commandCharacter','owningPID']:
   assert immediate.get(key)==current.get(key),'The exact supplied AX object changed before dispatch'
  if scope=='applicationMenu':
   assert ax.f.CFEqual(ax.copy(root,'AXParent'),menuBar)and ax.f.CFEqual(ax.copy(menuBar,'AXParent'),app)
  check_visible()
  if layout is not None:
   can=C.c_bool();ax.limit(root)
   assert ax.a.AXUIElementIsAttributeSettable(root,ax.string('AXPosition'),C.byref(can))==0 and can.value
   assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root)
   ax.a.AXValueCreate.argtypes=[C.c_int,C.c_void_p];ax.a.AXValueCreate.restype=C.c_void_p
   q=NativeAX.Point(layout['expectedBounds']['X'],layout['expectedBounds']['Y'])
   value=ax.hold(ax.a.AXValueCreate(1,C.byref(q)));ax.limit(root)
   assert axleft()>.1;attempted=True
   code=ax.a.AXUIElementSetAttributeValue(root,ax.string('AXPosition'),value)
   if code==0:
    observed=[]
    for i in range(3):
     g=ax.geometry(root);observed.append(g)
     if g==layout['expectedBounds']:break
     if i<2:
      assert axleft()>.2;time.sleep(.1)
    assert g==layout['expectedBounds'],{'positionReadbackMismatch':observed}
    state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
    matches=[z for z in state['windows']if z['number']==w['number']and z['pid']==PID and z['bounds']==g]
    assert len(matches)==1 and state['frontmostPID']==PID
    assert not [z for z in visible_higher(matches[0])if intersects(g,z['bounds'])]
    readback={'actualAXBounds':g,'actualCG':matches[0],'actualWholeWindowUnobscured':True,'readOnlyAXSamples':observed}
    qualified=True
  else:
   dispatchSupport=action_names(ax,node);assert dispatchSupport['AXError']==0 and 'AXPress'in dispatchSupport['names']
   assert ax.boolean(node,'AXEnabled');ax.limit(node);assert axleft()>.1;attempted=True
   code=ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))
   qualified=code==0
 except Exception as ex:error=repr(ex)
 result=save('UI-INPUT-%02d-RESULT.json'%sequence,{'atUTC':now(),'AXError':code,'intent':intent,'dispatchAttempted':attempted,'qualified':qualified,'error':error,'ownFocusOnlyNotGlobal':ownFocus,'supportedActionsAtDispatch':dispatchSupport,'positionReadback':readback,'finishedHelperPIDs':children,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noAutomaticRetry':True,'requiresFreshActualUIObservation':True})
 if not qualified:
  freeze=save('ACTION-SEQUENCE-FROZEN.json',{'atUTC':now(),'action':req['action'],'intent':intent,'result':result,'uncertainOutcome':attempted,'reason':'Nonzero/missing AX result or failed exact postcondition; no later input','observeAndReconcileOnly':True})
  try:reconciled={'lockedState':stateNS['inspect_s07'](E,P,run),'error':None}
  except Exception as ex:reconciled={'lockedState':None,'error':repr(ex)}
  save('AFTER-ACTION-ERROR-RECONCILIATION.json',{'atUTC':now(),'freeze':freeze,**reconciled,'noFurtherAction':True,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children,'physicalClosureStillRequired':True})
 assert qualified,result
 print(json.dumps({'result':result,'action':req['action'],'method':'EXPLICIT_APP_AXPRESS_OR_SEPARATE_AXPOSITION','noNativeAppleNotesWrite':True}))
