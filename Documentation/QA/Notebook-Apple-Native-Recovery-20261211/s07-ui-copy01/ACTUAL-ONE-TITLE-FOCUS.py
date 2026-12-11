import pathlib,hashlib,json
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01')
p=E/'UI-CALL.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='998a0012db9ee9fb59e1782bb8d274e86aae36b688de8e4f8e77576182ff1dd8'
UI_EVIDENCE=str(E)
observer=E/'OBSERVE-OWN-UI.py'
assert hashlib.sha256(observer.read_bytes()).hexdigest()=='bb02e73036a4be7b63b95b2fd85dc3aaeddb008c3e4dd8eea620a74f6268e00e'
exec(observer.read_text().split('out=[];observed=[]')[0],globals(),globals())
assert PID==14712 and state['frontmostPID']==PID and left()>10
w=next(w for w in own if w['number']==5797);assert w['name']=='Untitled' and w['bounds']=={'X':320,'Y':101,'Width':1280,'Height':820}
source=E/'S07-STATE-FENCES.py';assert hashlib.sha256(source.read_bytes()).hexdigest()=='6ca7ab8ea242e6bf09c2dc8330eec20cefbbb2f336c0dbfd476348ed7caf1680'
ns={};exec(compile(source.read_text(),str(source),'exec'),ns,ns);notes=ns['inspect_s07'](E,P,run)
assert len(notes['newLocalFiles'])==1 and notes['newLocalFiles'][0]['bytes']==0 and notes['queueOperation']is None and notes['configuration']['direction']=='importOnly'
assert pathlib.PurePosixPath(notes['newLocalFiles'][0]['name']).stem=='Untitled'
point={'X':700,'Y':215,'Width':1,'Height':1}
def intersects(a,b):return a['X']<b['X']+b['Width'] and b['X']<a['X']+a['Width'] and a['Y']<b['Y']+b['Height'] and b['Y']<a['Y']+a['Height']
above=[]
for z in state['windows']:
 if z['number']==5797:break
 if intersects(point,z['bounds']):above.append(z)
assert not above,above
with NativeAX(axleft)as ax:
 app=ax.application(PID);assert ax.boolean(app,'AXFrontmost')
 win=ax.copy(app,'AXFocusedWindow');assert ax.geometry(win)==w['bounds'] and ax.text(win,'AXTitle')=='Untitled'
 assert not any(json.loads(x.read_text())['request']['action']=='focusTitle'for x in E.glob('UI-INPUT-*-INTENT.json'))
 seq=len(list(E.glob('UI-INPUT-*-INTENT.json')))+1;assert seq<=16
 def save(n,v):
  q=E/n
  with q.open('x')as h:json.dump(v,h,ensure_ascii=False,indent=2);h.write('\n');h.flush();os.fsync(h.fileno())
  os.chown(q,501,20);return {'path':str(q),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
 intent=save('UI-INPUT-%02d-INTENT.json'%seq,{'atUTC':now(),'request':{'action':'focusTitle','windowNumber':5797,'point':[700,215]},'appPID':PID,'controllerPID':R['controllerPID'],'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'freshCG':w,'reviewedTitleScreenshotSHA256':'4b337b86a49f1d363f578d88d907eef0453f9d69a0a904fd1addf70014e770a7','readOnlyHitSHA256':'8833dcc6a1f5c50cdd9f2086f473a81ec011ec3f6be2f2232615124252407575','remainingSeconds':left(),'noContentInput':True,'noAutomaticRetry':True})
 ax.g.CGEventCreateMouseEvent.argtypes=[C.c_void_p,C.c_uint,ax.Point,C.c_uint];ax.g.CGEventCreateMouseEvent.restype=C.c_void_p
 for kind in (1,2):
  event=ax.hold(ax.g.CGEventCreateMouseEvent(None,kind,ax.Point(700,215),0));ax.g.CGEventPost(0,event)
 receipt=save('UI-INPUT-%02d-RESULT.json'%seq,{'atUTC':now(),'AXError':0,'intent':intent,'operatorPID':os.getpid(),'operatorPGID':os.getpgrp(),'finishedHelperPIDs':children,'noAutomaticRetry':True,'requiresFreshActualUIObservation':True,'oneNormalFocusClickOnly':True})
 print(json.dumps(receipt))
