# Existing trusted NativeAX/CG observation recipe, bound to one normal QA UI phase.
import pathlib,json,hashlib,datetime,time,os,subprocess,signal
E=pathlib.Path(UI_EVIDENCE)
assert E.name in ('qa-s07-outbound-claim-recovery-04b',)
P=json.loads((E/'UI-PLAN.json').read_text());R=json.loads((E/'LAUNCH-PROCESS.json').read_text())
ad=json.loads((E/'PHASE-ADMISSION.json').read_text())
assert ad['phase']==E.name and ad['exclusiveNativeGUI'] is True and ad['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a'
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()==ad['planSHA256']
deadline=datetime.datetime.fromisoformat(R['deadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
assert left()>5 and not (E/'PHASE-RESULT.json').exists()
A=pathlib.Path(P['appPath']);PID=R['appPID'];PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
children=[]
def run(argv,timeout=3):
 budget=min(timeout,left()-1);assert budget>0
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise
 assert p.returncode==0,(p.returncode,e);return o
assert run(['/bin/ps','-p',str(PID),'-o','uid=,comm=']).strip().split(None,1)==['501',str(A/'Contents/MacOS/Notebook')]
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var d=$.CGDisplayBounds($.CGMainDisplayID());var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),display:{X:d.origin.x,Y:d.origin.y,Width:d.size.width,Height:d.size.height},windows:a.map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:Number(w.kCGWindowOwnerPID)==="+str(PID)+"?(w.kCGWindowName||''):'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,alpha:w.kCGWindowAlpha===undefined?null:Number(w.kCGWindowAlpha)};})});"
state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
own=[w for w in state['windows']if w['pid']==PID and w['layer']==0]
assert own and len(own)<=8,own
helper=pathlib.Path(P['nativeHelper']['macPath']);assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['nativeHelper']['sha256']
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-1,local_end-time.monotonic())
def txt(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None
def boolean(ax,node,key):
 try:return ax.boolean(node,key)
 except AssertionError:return None

def configure_owned_actions(ax):
 ax.a.AXUIElementGetPid.argtypes=[C.c_void_p,C.POINTER(C.c_int)];ax.a.AXUIElementGetPid.restype=C.c_int
 ax.a.AXUIElementCopyActionNames.argtypes=[C.c_void_p,C.POINTER(C.c_void_p)];ax.a.AXUIElementCopyActionNames.restype=C.c_int
 ax.f.CFEqual.argtypes=[C.c_void_p,C.c_void_p];ax.f.CFEqual.restype=C.c_bool
def owned_pid(ax,node):
 value=C.c_int();ax.limit(node);code=ax.a.AXUIElementGetPid(node,C.byref(value))
 assert code==0 and value.value==PID,{'AXGetPidError':code,'actualPID':value.value,'requiredPID':PID}
 return value.value
def action_names(ax,node):
 owned_pid(ax,node);value=C.c_void_p();ax.limit(node)
 code=ax.a.AXUIElementCopyActionNames(node,C.byref(value))
 if code!=0:
  if value.value:ax.hold(value.value)
  return {'AXError':code,'names':None}
 value=ax.hold(value.value);assert ax.f.CFGetTypeID(value)==ax.f.CFArrayGetTypeID()
 count=ax.f.CFArrayGetCount(value);assert 0<=count<=32
 names=[]
 for i in range(count):
  ref=ax.f.CFArrayGetValueAtIndex(value,i);assert ax.f.CFGetTypeID(ref)==ax.f.CFStringGetTypeID()
  data=C.create_string_buffer(256);assert ax.f.CFStringGetCString(ref,data,len(data),0x08000100)
  names.append(data.value.decode('utf-8'))
 assert len(names)==len(set(names))
 return {'AXError':0,'names':names}
def shallow(ax,node,path=()):
 role=ax.text(node,'AXRole');subrole=txt(ax,node,'AXSubrole')
 row={'path':list(path),'role':role,'subrole':subrole,'title':txt(ax,node,'AXTitle'),'description':txt(ax,node,'AXDescription'),'identifier':txt(ax,node,'AXIdentifier'),'owningPID':owned_pid(ax,node)}
 secure=role=='AXSecureTextField' or subrole=='AXSecureTextField'
 if not secure:
  if role in ('AXStaticText','AXTextField','AXTextArea','AXButton','AXRow'):row['value']=txt(ax,node,'AXValue')
  row['document']=txt(ax,node,'AXDocument')
  if role=='AXMenuItem':row['commandCharacter']=txt(ax,node,'AXMenuItemCmdChar')
 for k in ['AXEnabled','AXSelected','AXExpanded','AXDisclosing','AXFocused','AXModal']:row[k]=boolean(ax,node,k)
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 if not secure and role in ('AXButton','AXMenuBarItem','AXMenuItem'):row['supportedActions']=action_names(ax,node)
 return row
def application_menu(ax,app):
 import plistlib
 info=plistlib.loads((A/'Contents/Info.plist').read_bytes())
 assert info['CFBundleIdentifier']==P['bundleID'] and info['CFBundleVersion']=='2026121102'
 names={v for k,v in info.items()if k in ('CFBundleName','CFBundleDisplayName')and isinstance(v,str)and v}
 bar=ax.copy(app,'AXMenuBar');assert ax.text(bar,'AXRole')=='AXMenuBar';owned_pid(ax,bar)
 assert ax.f.CFEqual(ax.copy(bar,'AXParent'),app)
 xs=ax.array(bar,'AXChildren');overview=[shallow(ax,n,(i,))for i,n in enumerate(xs)]
 indices=[i for i,n in enumerate(xs)if ax.text(n,'AXRole')=='AXMenuBarItem'and txt(ax,n,'AXTitle')in names]
 assert len(indices)==1,{'applicationMenuCandidates':indices,'signedAppMenuNames':sorted(names),'overview':overview}
 index=indices[0];root=xs[index];assert ax.f.CFEqual(ax.copy(root,'AXParent'),bar)
 return bar,root,index,overview,sorted(names)
def positive_bounds(b):
 import math
 return isinstance(b,dict)and all(type(b.get(k))in(int,float)and math.isfinite(b[k])for k in ('X','Y','Width','Height'))and b['Width']>0 and b['Height']>0
def inside(a,b):return a['X']>=b['X']and a['Y']>=b['Y']and a['X']+a['Width']<=b['X']+b['Width']and a['Y']+a['Height']<=b['Y']+b['Height']
def intersects(a,b):return a['X']<b['X']+b['Width']and b['X']<a['X']+a['Width']and a['Y']<b['Y']+b['Height']and b['Y']<a['Y']+a['Height']
def visible_higher(container,skip=()):
 assert container in state['windows']
 result=[]
 for z in state['windows']:
  if z['number']==container['number']:break
  if z['number']in skip:continue
  assert positive_bounds(z['bounds'])
  # Apple's kCGWindowAlpha contract: only exact0 is fully transparent.
  # Missing, positive or otherwise unknown alpha remains an obstruction.
  if type(z.get('alpha'))in(int,float)and z['alpha']==0:continue
  result.append(z)
 return result
def menu_bar_container(barBounds):
 assert positive_bounds(barBounds)and inside(barBounds,state['display'])
 # The public app AXMenuBar belongs to QA. Its exact display-wide CG surface
 # may be rendered by Window Server; it is a geometry container, never input.
 assert barBounds['X']==state['display']['X']and barBounds['Y']==state['display']['Y']and barBounds['Width']==state['display']['Width']
 matches=[w for w in state['windows']if w['bounds']==barBounds and (w['pid']==PID or w['owner']=='Window Server')and w['layer']>0 and w.get('alpha')!=0]
 assert len(matches)==1,{'exactMenuBarCGContainers':matches}
 return matches[0]
def own_menu_container(bounds):
 assert positive_bounds(bounds)and inside(bounds,state['display'])
 matches=[w for w in state['windows']if w['pid']==PID and w['bounds']==bounds and w.get('alpha')!=0]
 assert len(matches)==1,{'exactOwnMenuCGContainers':matches}
 return matches[0]
def scan(ax,node,path=(),rows=None):
 if rows is None:rows=[]
 assert len(rows)<256 and len(path)<=10,'Owned window tree limit; no completeness or absent-control claim'
 row=shallow(ax,node,path);rows.append(row)
 if row['role']=='AXSecureTextField' or row['subrole']=='AXSecureTextField':return rows
 if len(path)<10:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError as ex:row['childrenObservationError']=str(ex);xs=[]
  for i,x in enumerate(xs):scan(ax,x,path+(i,),rows)
 return rows
out=[];observed=[];focused=[];fileMenu=[];appMenu=None
with NativeAX(axleft)as ax:
 configure_owned_actions(ax);app=ax.application(PID);owned_pid(ax,app)
 try:focused=scan(ax,ax.copy(app,'AXFocusedUIElement'))
 except AssertionError as ex:focused=[{'observationError':str(ex)}]
 # Observe only the exact application's standard menu, never File or a foreign menu.
 try:
  bar,menu,index,overview,appNames=application_menu(ax,app)
  appMenu={'menuBar':shallow(ax,bar),'menuBarItems':overview,'applicationMenuIndex':index,'signedAppMenuNames':appNames,'AX':scan(ax,menu),'noAction':True}
 except AssertionError as ex:appMenu={'observationError':str(ex),'noAction':True}
 wins=ax.array(app,'AXWindows')
 for w in own:
  matches=[]
  for win in wins:
   try:g=ax.geometry(win)
   except AssertionError:continue
   if g==w['bounds']:matches.append(win)
  if len(matches)!=1:
   observed.append({'CG':w,'matchingAXWindows':len(matches),'noInput':True});continue
  assert ax.text(matches[0],'AXRole')=='AXWindow'
  out.append({'CG':w,'AX':scan(ax,matches[0])})
assert out,{'ownCG':own,'unsettled':observed}
existing=list(E.glob('UI-OBSERVATION-*.json'));seq=len(existing)+1;assert seq<=24
shots=[]
for i,item in enumerate(out):
 p=E/('UI-OBSERVATION-%02d-WINDOW-%02d.png'%(seq,i));assert not p.exists()
 run(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(item['CG']['number']),str(p)],3)
 assert p.stat().st_size<=2097152
 shots.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'windowNumber':item['CG']['number']});os.chown(p,501,20)
# Menu pictures are limited to the exact app-menu label and an actual own menu.
# No full-screen, foreign-window or secure-field capture is introduced.
if appMenu and 'observationError'not in appMenu and state['frontmostPID']==PID:
 try:
  barCG=menu_bar_container(appMenu['menuBar']['bounds']);barTarget=appMenu['AX'][0]['bounds']
  assert positive_bounds(barTarget)and inside(barTarget,barCG['bounds'])
  assert not [z for z in visible_higher(barCG)if intersects(barTarget,z['bounds'])]
  b=barTarget;assert all(float(b[k]).is_integer()for k in ('X','Y','Width','Height'))
  p=E/('UI-OBSERVATION-%02d-APPLICATION-MENU-BAR.png'%seq);assert not p.exists()
  run(PRE+['/usr/sbin/screencapture','-x','-o','-R',','.join(str(int(b[k]))for k in ('X','Y','Width','Height')),str(p)],3)
  assert p.stat().st_size<=2097152;os.chown(p,501,20)
  shots.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'appMenuOnlyBounds':b,'geometryContainer':barCG})
  appMenu['menuBarGeometryContainer']=barCG
  openMenus=[]
  for row in appMenu['AX']:
   if row['role']!='AXMenu' or not positive_bounds(row.get('bounds')):continue
   matches=[z for z in state['windows']if z['pid']==PID and z['bounds']==row['bounds']and z.get('alpha')!=0]
   if len(matches)==1:openMenus.append((row,matches[0]))
  assert len(openMenus)<=1
  if openMenus:
   row,cg=openMenus[0];assert not [z for z in visible_higher(cg)if intersects(cg['bounds'],z['bounds'])]
   p=E/('UI-OBSERVATION-%02d-APPLICATION-MENU-OPEN.png'%seq);assert not p.exists()
   run(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(cg['number']),str(p)],3)
   assert p.stat().st_size<=2097152;os.chown(p,501,20)
   shots.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'windowNumber':cg['number'],'applicationMenuOnly':True})
   appMenu['openMenuCG']=cg;appMenu['openMenuAXPath']=row['path']
 except AssertionError as ex:appMenu['menuGeometryObservationError']=str(ex)
v={'atUTC':now(),'phase':E.name,'sequence':seq,'appPID':PID,'appPath':str(A),'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'frontmostPID':state['frontmostPID'],'windows':out,'focusedAX':focused,'fileMenuAX':fileMenu,'applicationMenuAX':appMenu,'unsettledOwnWindows':observed,'visibleDisplayBounds':state['display'],'publicWindowOrder':state['windows'],'publicOtherWindowGeometry':[w for w in state['windows']if w['pid']!=PID],'screenshots':shots,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'noInput':True,'noContentOrStateChange':True}
p=E/('UI-OBSERVATION-%02d.json'%seq)
with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
brief=[]
for w in out:
 controls=[]
 for row in w['AX']:
  if any(row.get(k)for k in ['title','description','identifier','value']) or row['role']in('AXRow','AXOutline','AXTabGroup'):
   z={k:v for k,v in row.items()if v is not None}
   if isinstance(z.get('value'),str)and len(z['value'])>1000:z['value']=z['value'][:1000];z['valuePreviewOnly']=True
   controls.append(z)
 brief.append({'CG':w['CG'],'AXNodeCount':len(w['AX']),'controls':controls})
print(json.dumps({'observation':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sequence':seq,'frontmostPID':state['frontmostPID'],'appPID':PID,'windows':brief,'focusedAX':focused,'fileMenuAX':fileMenu,'unsettled':observed,'screenshots':shots,'fullRawAXRetained':True,'applicationMenuAX':appMenu},ensure_ascii=False))
