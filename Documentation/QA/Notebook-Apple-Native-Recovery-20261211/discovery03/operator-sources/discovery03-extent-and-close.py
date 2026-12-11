import pathlib,hashlib,json,subprocess,datetime,time,os,ctypes as C,signal
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-version02-discovery-03'
A=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
p=json.loads((E/'LAUNCH-PROCESS.json').read_text());deadline=datetime.datetime.fromisoformat(p['deadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def remaining():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def run(argv,limit=3):
 budget=min(limit,remaining()-2);assert budget>0
 x=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=x.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  try:os.killpg(x.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=x.communicate(timeout=.5)
  except subprocess.TimeoutExpired:
   try:os.killpg(x.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=x.communicate(timeout=.25)
  raise RuntimeError({'helperPID':x.pid,'helperPGID':x.pid,'timeout':budget,'exitCode':x.returncode,'stderr':e})
 assert x.returncode==0,{'pid':x.pid,'exitCode':x.returncode,'stderr':e}
 return o
def save(n,v):
 f=E/n
 with f.open('x') as h:json.dump(v,h,indent=2,ensure_ascii=False);h.write('\n');h.flush();os.fsync(h.fileno())
 os.chown(f,501,20)
 return {'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
assert p['appPath']==str(A) and not (E/'PHASE-RESULT.json').exists() and remaining()>=15
actual=run(['/bin/ps','-p',str(p['appPID']),'-o','pid=,comm=']).strip().split(None,1)
assert len(actual)==2 and int(actual[0])==p['appPID'] and actual[1]==str(A/'Contents/MacOS/Notebook'),actual
shortcuts=run(['/bin/ps','-p','79088','-o','uid=,comm=']).strip().split(None,1)
assert shortcuts==['501','/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts'],shortcuts
h=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert hashlib.sha256(h.read_bytes()).hexdigest()=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
exec(h.read_text().split('assert socket.gethostname()')[0])
localEnd=time.monotonic()+8
def axleft():return min(remaining()-2,localEnd-time.monotonic())
CG="ObjC.import('ApplicationServices');ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));JSON.stringify({trusted:Boolean($.AXIsProcessTrusted()),frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return Number(w.kCGWindowOwnerPID)===79088||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"
def cg():return json.loads(run(pre+['/usr/bin/osascript','-l','JavaScript','-e',CG],3))
def target(ax):
 app=ax.application(79088);wins=ax.array(app,'AXWindows');found=[]
 for w in wins:
  if ax.text(w,'AXTitle')=='Notebook QA edd324e7 scoped manual v2':found.append(w)
 assert len(found)==1,{'exactManualEditorWindowCount':len(found)}
 return app,found[0]
def capture(n,w):
 f=E/n;assert not f.exists()
 run(pre+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(f)],3)
 assert f.is_file() and not f.is_symlink()
 return {'path':str(f),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'atUTC':now(),'window':w}
def fresh_bound():
 state=cg();candidates=[w for w in state['windows'] if w['name']=='Notebook QA edd324e7 scoped manual v2' and w['pid']==79088 and w['layer']==0 and w['onScreen']]
 assert state['trusted'] and state['frontmostPID']==79088 and len(candidates)==1,state
 return candidates[0],state
def no_overlay(point,state):
 for w in state['windows']:
  b=w['bounds']
  if w['onScreen'] and w['name']=='Force Quit Applications':
   assert not (b['X']<=point[0]<=b['X']+b['Width'] and b['Y']<=point[1]<=b['Y']+b['Height']),w

w,state=fresh_bound();menu=[x for x in state['windows'] if x['number']==5290 and x['onScreen'] and x['pid']==79088 and x['layer']==101];assert len(menu)==1
prior=json.loads((E/'ACTION-MENU-HIT-AX.json').read_text());assert len(prior['items'])==14
point=(889,480);no_overlay(point,state)
save('MENU-EXTENT-SCROLL-INTENT.json',{'atUTC':now(),'menu':menu[0],'point':point,'pixels':-700,'selectsValue':False,'remainingSeconds':remaining()})
with NativeAX(axleft) as ax:
 app=ax.application(79088);assert ax.boolean(app,'AXFrontmost')
 ax.g.CGEventCreateScrollWheelEvent.argtypes=[C.c_void_p,C.c_uint,C.c_uint,C.c_int];ax.g.CGEventCreateScrollWheelEvent.restype=C.c_void_p
 ax.g.CGEventSetLocation.argtypes=[C.c_void_p,ax.Point];ax.g.CGEventSetLocation.restype=None
 ev=ax.hold(ax.g.CGEventCreateScrollWheelEvent(None,0,1,-700));ax.g.CGEventSetLocation(ev,ax.Point(*point));ax.g.CGEventPost(0,ev)
time.sleep(.1)
state2=cg();current=[x for x in state2['windows'] if x['number']==5290 and x['onScreen']];assert current==menu
im=capture('MANUAL-04-MENU-EXTENT.png',w)
with NativeAX(axleft) as ax:
 app=ax.application(79088);ax.a.AXUIElementCopyElementAtPosition.argtypes=[C.c_void_p,C.c_float,C.c_float,C.POINTER(C.c_void_p)];ax.a.AXUIElementCopyElementAtPosition.restype=C.c_int;ref=C.c_void_p();ax.limit(app);assert ax.a.AXUIElementCopyElementAtPosition(app,890,530,C.byref(ref))==0;node=ax.hold(ref.value)
 if ax.text(node,'AXRole')=='AXMenuItem':node=ax.copy(node,'AXParent')
 assert ax.text(node,'AXRole')=='AXMenu';mg=ax.geometry(node);children=ax.array(node,'AXChildren');items=[]
 for item in children:items.append({'title':ax.text(item,'AXTitle'),'role':ax.text(item,'AXRole'),'geometry':ax.geometry(item)})
 assert [x['title'] for x in items]==[x['title'] for x in prior['items']]
 extent={'atUTC':now(),'menu':menu[0],'menuGeometry':mg,'children':items,'completeChildCount':len(items),'actionChoiceCount':12,'scrollDownPixels':-700,'titlesAndMenuBoundsUnchangedAfterScroll':True,'image':im,'selectionCount':0}
 extentReceipt=save('ACTION-MENU-EXTENT.json',extent)
 assert remaining()>=15
 save('DISMISS-MENU-INTENT.json',{'atUTC':now(),'menu':menu[0],'action':'Escape once; no value selected','remainingSeconds':remaining()})
 ax.keyboard(53)
time.sleep(.1)
w,state3=fresh_bound();assert not any(x['number']==5290 and x['onScreen'] for x in state3['windows'])
after=capture('MANUAL-05-DISMISSED.png',w);save('MANUAL-05-DISMISSED.json',{'atUTC':now(),'image':after,'menuAbsent':True,'parameterSelections':0,'noWorkflowRun':True})
identity=json.loads(run(pre+['/usr/bin/osascript','-l','JavaScript','-e',"var s=Application('Shortcuts Events').shortcuts.byId('F6041994-99B3-4FC9-BFDA-F5500C6CB23A');JSON.stringify({id:s.id(),name:s.name(),actionCount:s.actionCount()});"],4));assert identity['actionCount']==175 and identity['name']=='Notebook QA edd324e7 scoped manual v2'
labels=[x['title'] for x in items if x['title'] and x['title']!='Variables…']
done={'atUTC':now(),'qualification':'ACTUAL_NATIVE_ENUM_MISMATCH','qaAppPID':p['appPID'],'qaAppPath':str(A),'manualIdentityAfter':identity,'nativeActionChoices':labels,'actualCompleteAXMenuChildren':14,'actualActionChoiceCount':12,'staticMetadataExpectedActionChoiceCount':14,'missingChoices':['Read saved note sync checkpoint','Confirm Notebook notification'],'existingCheckpointCardFieldText':'Action','extentReceipt':extentReceipt,'dismissedImage':after,'noShortcutRun':True,'noAppIntentCall':True,'noParameterSelections':True,'noNotesOrLedgerWrites':True,'observerRoute':'public AX by bound app PID/window and actual menu hit-test; no broad System Events traversal','initialFocusedElementAXParentUnsupportedPreserved':True,'noImportOrACKAcceptance':True,'remainingOriginalObservationSeconds':remaining()}
receipt=save('DISCOVERY-DONE.json',done);print(json.dumps({'receipt':receipt,'outcome':done},ensure_ascii=False))
