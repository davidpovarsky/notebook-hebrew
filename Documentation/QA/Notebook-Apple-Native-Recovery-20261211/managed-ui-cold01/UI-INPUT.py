# One normal UI action, using the existing trusted NativeAX observation recipe.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='18a64619265da5cd64e2c8246a0342cd74ddfc34844a7fe8d05a3e0d196194b0'
# Only definitions plus fresh app/CG/trust checks; no observation capture or other action.
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
req=UI_REQUEST
assert req['action'] in ('settings','tabSync','showImported','closeSettings','expandFolder','selectNote')
proof=E/req['observationName'];assert proof.parent==E and proof.name.startswith('UI-OBSERVATION-') and proof.suffix=='.json'
assert hashlib.sha256(proof.read_bytes()).hexdigest()==req['observationSHA256']
seen=json.loads(proof.read_text());assert seen['phase']==E.name and seen['appPID']==PID and seen['launchProcessSHA256']==hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest()
assert 0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(seen['atUTC'])).total_seconds()<=120
assert state['frontmostPID']==seen['frontmostPID']==PID and left()>5
w=next(w for w in own if w['number']==req['windowNumber'])
previous=[z for z in seen['windows']if z['CG']['number']==w['number']];assert len(previous)==1
assert previous[0]['CG']==w,'Observe the settled current own window before input'
reviewed=[z for z in previous[0]['AX']if z['path']==req.get('path',[])];assert len(reviewed)==1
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
 for i in req.get('path',[]):node=ax.array(node,'AXChildren')[i]
 current=scan(ax,node)[0]
 for key in ['role','subrole','title','description','identifier','value','bounds']:
  assert current.get(key)==reviewed[0].get(key),(key,current,reviewed[0])
 targets=scan(ax,node)
 textValues=[v for x in targets for k,v in x.items()if k in ('title','description','value')and isinstance(v,str)]
 if req['action']=='settings':
  assert req.get('path',[])==[] and current['role']=='AXWindow'
 elif req['action']=='tabSync':
  assert current['role']in('AXButton','AXRadioButton') and any(v in ('Apple Notes Sync','סנכרון עם Apple Notes')for v in textValues)
 elif req['action']=='showImported':
  assert current['role']=='AXButton' and current['identifier']=='notesSync.showImported' and ax.boolean(node,'AXEnabled')
 elif req['action']=='closeSettings':
  assert current['role']=='AXButton' and current['subrole']=='AXCloseButton' and ax.boolean(node,'AXEnabled')
  closeButton=ax.copy(root,'AXCloseButton')
  ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
  assert ax.f.CFEqual(node,closeButton),'Only the actual close button of this own Settings window'
  completed=[]
  for priorPath in E.glob('UI-INPUT-*-INTENT.json'):
   prior=json.loads(priorPath.read_text());priorRequest=prior['request']
   if priorRequest['action']=='showImported' and priorRequest['windowNumber']==w['number'] and prior['appPID']==PID:
    receiptPath=priorPath.with_name(priorPath.name.replace('-INTENT.json','-RESULT.json'))
    if receiptPath.is_file():
     receipt=json.loads(receiptPath.read_text())
     assert receipt['AXError']==0 and receipt['intent']['path']==str(priorPath) and receipt['intent']['sha256']==hashlib.sha256(priorPath.read_bytes()).hexdigest()
     completed.append(str(priorPath))
  assert len(completed)==1,'Close only the same Settings window after its single proven Show imported notes action'
 elif req['action']=='selectNote':
  permitted=[pathlib.PurePosixPath(x['name']).stem for x in P['managedFiles']if x['name'].endswith('.md')]
  assert current['role']=='AXRow' and req['noteTitle']in permitted and req['noteTitle']in textValues
  assert boolean(ax,node,'AXSelected')is not None
 elif req['action']=='expandFolder':
  permitted=['Apple Notes','Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7']
  assert current['role']=='AXRow' and req['folderTitle']in permitted and req['folderTitle']in textValues
  assert req['attribute']in('AXExpanded','AXDisclosing') and boolean(ax,node,req['attribute'])is False
 # Check the target against all higher visible windows, including an own Settings window; unrelated disjoint windows remain untouched.
 target=current.get('bounds',w['bounds'])
 def intersects(a,b):return a['X']<b['X']+b['Width'] and b['X']<a['X']+a['Width'] and a['Y']<b['Y']+b['Height'] and b['Y']<a['Y']+a['Height']
 visibleBefore=[]
 for z in state['windows']:
  if z['number']==w['number']:break
  if intersects(target,z['bounds']):visibleBefore.append(z)
 assert not visibleBefore,{'targetObscuredBy':visibleBefore}
 if req['action']in('selectNote','expandFolder'):
  attr='AXSelected' if req['action']=='selectNote' else req['attribute']
  ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
  settable=C.c_bool();assert ax.a.AXUIElementIsAttributeSettable(node,ax.string(attr),C.byref(settable))==0 and settable.value
 intent=save('UI-INPUT-%02d-INTENT.json'%sequence,{'atUTC':now(),'request':req,'reviewedObservation':str(proof),'freshCG':w,'freshTarget':current,'appPID':PID,'controllerPID':R['controllerPID'],'remainingSeconds':left(),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noContentEditOrSDKAction':True,'noAutomaticRetry':True})
 if req['action']=='settings':
  ax.keyboard(43,1048576);code=0
 elif req['action']in('tabSync','showImported','closeSettings'):
  ax.limit(node);code=ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))
 else:
  attr='AXSelected' if req['action']=='selectNote' else req['attribute']
  ax.limit(node);code=ax.a.AXUIElementSetAttributeValue(node,ax.string(attr),C.c_void_p.in_dll(ax.f,'kCFBooleanTrue'))
 result=save('UI-INPUT-%02d-RESULT.json'%sequence,{'atUTC':now(),'AXError':code,'intent':intent,'finishedHelperPIDs':children,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noAutomaticRetry':True,'requiresFreshActualUIObservation':True})
 assert code==0,result
 print(json.dumps({'result':result,'action':req['action'],'noNativeOrContentWrite':True}))
