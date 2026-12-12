# One original selected-note action or one explicitly advertised PDF link AXPress.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='9bffb4649fd994b93a95a24013a7daeeedbba4d3ebdd34289ffb499f8e3276c4'
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
req=UI_REQUEST
assert req['action'] in ('expandFolder','selectNote','openPDFLink')
assert not (E/'PDF-OPEN-INTENT.json').exists(),'One PDF action only; no subsequent input or retry'
for oldPath in E.glob('UI-INPUT-*-INTENT.json'):
 resultPath=oldPath.with_name(oldPath.name.replace('-INTENT.json','-RESULT.json'))
 assert resultPath.is_file(),'Uncertain previous input; observe/reconcile only'
 oldResult=json.loads(resultPath.read_text())
 assert oldResult['AXError']==0 and oldResult['intent']['sha256']==hashlib.sha256(oldPath.read_bytes()).hexdigest(),'Nonzero/uncertain previous input freezes action sequence'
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
 pdf_bind(ax);app=ax.application(PID);assert ax.boolean(app,'AXFrontmost')
 wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds']:wins.append(win)
  except AssertionError:pass
 assert len(wins)==1 and ax.text(wins[0],'AXRole')=='AXWindow'
 root=wins[0];assert ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root)
 node,ownedPath=pdf_owned_node(ax,root,req.get('path',[]),allowExactNote=req['action']=='openPDFLink')
 current=scan(ax,node)[0]
 for key in ['role','subrole','title','description','identifier','value','bounds']:
  assert current.get(key)==reviewed[0].get(key),(key,current,reviewed[0])
 textValues=[v for x in scan(ax,node) for k,v in x.items()if k in ('title','description','value')and isinstance(v,str)]
 link=None;linkMetadata=None
 if req['action']=='selectNote':
  assert current['role']=='AXRow' and req['noteTitle']==P['pdfTarget']['noteTitle'] and req['noteTitle']in textValues
  assert boolean(ax,node,'AXSelected')is False,'Already selected; no repeat selection is needed'
 elif req['action']=='expandFolder':
  permitted=['Apple Notes','Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7']
  assert current['role']=='AXRow' and req['folderTitle']in permitted and req['folderTitle']in textValues
  assert req['attribute']in('AXExpanded','AXDisclosing') and boolean(ax,node,req['attribute'])is False
 else:
  retained=previous[0].get('PDFInspection');assert retained and retained['status']=='OBSERVED' and not retained['queryErrors']
  fresh,refs=pdf_inspect(ax,root,w,node,req['path'])
  assert fresh==retained,'PDF link metadata changed; no action from a stale observation'
  index=req['candidateIndex'];assert type(index)is int and 0<=index<len(refs)
  linkMetadata=fresh['candidates'][index];assert linkMetadata['readyForPress']
  link=refs[index];assert pdf_pid(ax,link)==PID and ax.boolean(link,'AXEnabled')
 # Original target containment strengthened to include every visible CG layer.
 # The actual PDF action additionally requires the entire owning window unobscured.
 target=w['bounds'] if req['action']=='openPDFLink' else current.get('bounds',w['bounds'])
 assert pdf_contains(w['bounds'],target),'Target is outside the actual own window'
 blockers=[];found=False
 for z in state['windows']:
  if z['number']==w['number']:found=True;break
  if pdf_intersects(target,z['bounds']):blockers.append(z)
 assert found and not blockers,{'targetObscuredBy':blockers}
 if link is None:
  attr='AXSelected' if req['action']=='selectNote' else req['attribute']
  ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
  settable=C.c_bool();ax.limit(node);assert ax.a.AXUIElementIsAttributeSettable(node,ax.string(attr),C.byref(settable))==0 and settable.value
 assert axleft()>0.1 and left()>5
 intent=save('UI-INPUT-%02d-INTENT.json'%sequence,{'atUTC':now(),'request':req,'reviewedObservation':str(proof),'freshCG':w,'freshTarget':current,'ownedPath':ownedPath,'PDFLink':linkMetadata,'appPID':PID,'controllerPID':R['controllerPID'],'remainingSeconds':left(),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noContentEditOrSDKAction':True,'noAutomaticRetry':True})
 if link is not None:
  save('PDF-OPEN-INTENT.json',{'atUTC':now(),'inputIntent':intent,'actualAdvertisedAction':'AXPress','target':linkMetadata,'maximumPDFPresses':1,'uncertainOrNonzeroResultStopsAllInput':True})
  assert ax.boolean(app,'AXFrontmost') and ax.f.CFEqual(ax.copy(app,'AXFocusedWindow'),root)
  ax.limit(link);assert pdf_pid(ax,link)==PID
  code=ax.a.AXUIElementPerformAction(link,ax.string('AXPress'))
 else:
  ax.limit(node);code=ax.a.AXUIElementSetAttributeValue(node,ax.string(attr),C.c_void_p.in_dll(ax.f,'kCFBooleanTrue'))
 result=save('UI-INPUT-%02d-RESULT.json'%sequence,{'atUTC':now(),'AXError':code,'intent':intent,'finishedHelperPIDs':children,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'noAutomaticRetry':True,'requiresFreshActualUIObservation':True})
 if link is not None:save('PDF-OPEN-RESULT.json',{'atUTC':now(),'result':result,'AXError':code,'PDFRenderedOrOpenableNotInferredFromReturnCode':True})
 assert code==0,result
 print(json.dumps({'result':result,'action':req['action'],'noContentEditOrSDKAction':True,'requiresActualPDFUIReadback':link is not None}))
