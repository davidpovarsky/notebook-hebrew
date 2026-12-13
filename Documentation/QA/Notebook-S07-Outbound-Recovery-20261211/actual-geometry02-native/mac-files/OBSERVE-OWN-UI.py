# Existing trusted NativeAX/CG observation recipe, bound to one normal QA UI phase.
import pathlib,json,hashlib,datetime,time,os,subprocess,signal
E=pathlib.Path(UI_EVIDENCE)
assert E.name in ('qa-s07-outbound-claim-recovery-02',)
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
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var d=$.CGDisplayBounds($.CGMainDisplayID());var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),display:{X:d.origin.x,Y:d.origin.y,Width:d.size.width,Height:d.size.height},windows:a.map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:Number(w.kCGWindowOwnerPID)==="+str(PID)+"?(w.kCGWindowName||''):'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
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
def scan(ax,node,path=(),rows=None):
 if rows is None:rows=[]
 assert len(rows)<256 and len(path)<=10,'Owned window tree limit; no completeness or absent-control claim'
 role=ax.text(node,'AXRole')
 row={'path':list(path),'role':role,'subrole':txt(ax,node,'AXSubrole'),'title':txt(ax,node,'AXTitle'),'description':txt(ax,node,'AXDescription'),'identifier':txt(ax,node,'AXIdentifier')}
 secure=role=='AXSecureTextField' or row['subrole']=='AXSecureTextField'
 if not secure:
  if role in ('AXStaticText','AXTextField','AXTextArea','AXButton','AXRow'):row['value']=txt(ax,node,'AXValue')
  row['document']=txt(ax,node,'AXDocument')
 for k in ['AXEnabled','AXSelected','AXExpanded','AXDisclosing','AXFocused']:row[k]=boolean(ax,node,k)
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row)
 if secure:return rows
 if len(path)<10:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError as ex:row['childrenObservationError']=str(ex);xs=[]
  for i,x in enumerate(xs):scan(ax,x,path+(i,),rows)
 return rows
out=[];observed=[];focused=[];fileMenu=[]
with NativeAX(axleft)as ax:
 app=ax.application(PID)
 try:focused=scan(ax,ax.copy(app,'AXFocusedUIElement'))
 except AssertionError as ex:focused=[{'observationError':str(ex)}]
 if (globals().get('UI_REQUEST') or {}).get('observeFileMenu',False):
  menu=ax.copy(app,'AXMenuBar')
  matches=[n for n in ax.array(menu,'AXChildren')if txt(ax,n,'AXTitle')=='File']
  assert len(matches)==1,'Only the actual own File menu is observed'
  fileMenu=scan(ax,matches[0])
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
v={'atUTC':now(),'phase':E.name,'sequence':seq,'appPID':PID,'appPath':str(A),'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'frontmostPID':state['frontmostPID'],'windows':out,'focusedAX':focused,'fileMenuAX':fileMenu,'unsettledOwnWindows':observed,'visibleDisplayBounds':state['display'],'publicOtherWindowGeometry':[w for w in state['windows']if w['pid']!=PID],'screenshots':shots,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'noInput':True,'noContentOrStateChange':True}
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
print(json.dumps({'observation':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sequence':seq,'frontmostPID':state['frontmostPID'],'appPID':PID,'windows':brief,'focusedAX':focused,'fileMenuAX':fileMenu,'unsettled':observed,'screenshots':shots,'fullRawAXRetained':True},ensure_ascii=False))
