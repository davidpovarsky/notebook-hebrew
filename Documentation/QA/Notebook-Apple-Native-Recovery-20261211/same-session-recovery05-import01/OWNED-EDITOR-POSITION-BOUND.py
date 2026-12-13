import pathlib,sys,json,hashlib,ctypes as C
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v5-import01')
p=E.parent/'qa-session6d04-recovery-control-05-preparation/RECOVERY-CONTROL-IMPORT.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='d046c0369d89ec140f101a22c4493a6365289d86eae9dfe0328b18017ba7b0a8'
__file__=str(p);sys.argv=[str(p),'copy'];exec(p.read_text().split("try:\n if MODE=='observe':")[0])
MODE='position';counter=0;children=[]
assert not (E/'COPY-INTENT.json').exists() and not (E/'EDITOR-OBSERVATION.json').exists() and left()>30
identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
assert identity['name']=='Notebook-QA-edd324e7-recover-session6D04-v5' and identity['actionCount']==3 and native(NAME)==[identity]
assert json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['signedSHA256']==SIGNED and json.loads((E/'ADD-RESULT.json').read_text())['AXError']==0
import uuid
assert str(uuid.UUID(identity['id'])).upper()==identity['id']
state=cg();current=[w for w in state['windows'] if w['name']==NAME and w['owner']=='Shortcuts' and w['layer']==0 and w['onScreen']]
assert len(current)==1 and state['frontmostPID']==current[0]['pid'] and state['qaAppCount']==0
w=current[0];process_identity(w['pid'])
display=jxa("ObjC.import('AppKit');ObjC.import('CoreGraphics');var b=$.CGDisplayBounds($.CGMainDisplayID());var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({display:{X:b.origin.x,Y:b.origin.y,Width:b.size.width,Height:b.size.height},foreign:a.filter(function(w){return w.kCGWindowName==='Force Quit Applications'||String(w.kCGWindowOwnerName||'').indexOf('LocalAuthentication')>=0;}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',bounds:w.kCGWindowBounds};})});")
target_position={'X':710.0,'Y':110.0,'Width':w['bounds']['Width'],'Height':w['bounds']['Height']}
d=display['display'];assert target_position['X']>=d['X'] and target_position['Y']>=d['Y'] and target_position['X']+target_position['Width']<=d['X']+d['Width'] and target_position['Y']+target_position['Height']<=d['Y']+d['Height']
def overlap(a,b):return max(a['X'],b['X'])<min(a['X']+a['Width'],b['X']+b['Width']) and max(a['Y'],b['Y'])<min(a['Y']+a['Height'],b['Y']+b['Height'])
assert not [v for v in display['foreign'] if overlap(v['bounds'],target_position)],display
local_end=time.monotonic()+8
with NativeAX(axleft) as ax:
 app,win=target(ax,w);assert optional(ax,win,'AXTitle')==NAME
 ax.a.AXUIElementIsAttributeSettable.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(C.c_bool)];ax.a.AXUIElementIsAttributeSettable.restype=C.c_int
 settable=C.c_bool();ax.limit(win);err=ax.a.AXUIElementIsAttributeSettable(win,ax.string('AXPosition'),C.byref(settable));assert err==0 and settable.value
 save('OWNED-EDITOR-POSITION-INTENT.json',{'atUTC':now(),'nativeShortcut':identity,'fromWindow':w,'toBounds':target_position,'visibleDisplay':d,'foreignWindowsMetadata':display['foreign'],'maximumPositionChanges':1,'noForeignInput':True,'originalDeadlineUnchanged':True})
 point_value=NativeAX.Point(target_position['X'],target_position['Y'])
 ax.a.AXValueCreate.argtypes=[C.c_int,C.c_void_p];ax.a.AXValueCreate.restype=C.c_void_p
 val=ax.hold(ax.a.AXValueCreate(1,C.byref(point_value)))
 ax.a.AXUIElementSetAttributeValue.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p];ax.a.AXUIElementSetAttributeValue.restype=C.c_int
 ax.limit(win);err=ax.a.AXUIElementSetAttributeValue(win,ax.string('AXPosition'),val)
 save('OWNED-EDITOR-POSITION-RESULT.json',{'atUTC':now(),'AXError':err,'noRetry':True});assert err==0
settled=None
for _ in range(12):
 state=cg();matches=[v for v in state['windows'] if v['number']==w['number'] and v['pid']==w['pid'] and v['name']==NAME and v['onScreen'] and v['bounds']==target_position]
 if matches:settled=matches[0];break
 time.sleep(min(.1,max(0,left()-2)))
assert settled is not None
w=settled;exact_window(w);local_end=time.monotonic()+8
with NativeAX(axleft) as ax:
 app,win=target(ax,w);rows,nodes=scan(ax,win);choices=[]
 for row in rows:
  if row['role']=='AXStaticText' and 'Nothing' in [row.get('title'),row.get('description'),row.get('value')] and row.get('bounds'):
   b=row['bounds'];point=(b['X']+b['Width']/2,b['Y']+b['Height']/2)
   try:roles=safe_point(ax,app,w,point);choices.append((point,roles))
   except AssertionError:pass
 assert choices,rows
 point,roles=choices[0]
screenshot=shot('BEFORE-COPY.png',w)
finish('EDITOR-OBSERVATION.json',{'nativeShortcut':identity,'window':w,'AX':rows,'screenshot':screenshot,'proposedCardPoint':point,'pointRoles':roles,'noCopyYet':True,'positionCorrectionOnly':True,'priorAddFailurePreserved':True})
