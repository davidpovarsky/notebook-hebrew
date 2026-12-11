import pathlib,hashlib,json,subprocess,datetime,time,os,sys,signal,stat,socket,base64,plistlib,resource,ctypes as C
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-manual175-copy-gate01'
NAME='Notebook QA edd324e7 scoped manual v2'
UUID='F6041994-99B3-4FC9-BFDA-F5500C6CB23A'
PID=79088
WINDOW=5320
MAX_BYTES=32*1024*1024
MAX_RSS=256*1024*1024
TYPE='com.apple.shortcuts.action'
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
MODE=sys.argv[1]
assert MODE in ('observe','copy')
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
assert E.is_dir() and not E.is_symlink() and E.stat().st_uid==501
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,data):
 p=E/name
 with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
auth=json.loads((E/'ROOT-AUTHORIZATION.json').read_text())
assert auth['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a'
assert auth['phase']=='qa-manual175-copy-gate01' and auth['authorizedByRoot'] is True
assert auth['maxEnvelopeSeconds']==60 and auth['ownMaxNewDiskBytes']==MAX_BYTES and auth['ownMaxRSSBytes']==MAX_RSS
assert auth['operatorSHA256']==sha(pathlib.Path(__file__))
assert auth['exclusiveNativeGUI'] is True and auth['maximumCopyInvocations']==1
assert auth['nativeUUID']==UUID and auth['windowNumber']==WINDOW
plan=json.loads((E/'PLAN.json').read_text())
assert auth['planSHA256']==sha(E/'PLAN.json') and plan['operatorSHA256']==sha(pathlib.Path(__file__))
if MODE=='observe':
 assert not (E/'ENTRY.json').exists() and not (E/'COPY-INTENT.json').exists()
 age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(auth['atUTC'])).total_seconds()
 assert 0<=age<=120
 start=datetime.datetime.now(datetime.timezone.utc);deadline=start+datetime.timedelta(seconds=60)
 save('ENTRY.json',{'atUTC':start.isoformat(),'deadlineUTC':deadline.isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'mode':MODE,'wholeSeconds':60,'maximumCopyInvocations':1,'noWorkflowOrAppIntent':True})
else:
 entry=json.loads((E/'ENTRY.json').read_text());deadline=datetime.datetime.fromisoformat(entry['deadlineUTC'])
 assert not (E/'COPY-INTENT.json').exists() and not (E/'COPY-RESULT.json').exists()
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def budget():
 size=sum(p.stat().st_size for p in E.iterdir() if p.is_file() and not p.is_symlink())
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert size<=MAX_BYTES and rss<=MAX_RSS,{'ownedBytes':size,'ownSelfPlusMaxChildRSSBytes':rss}
 assert left()>1,'Whole60 deadline exhausted'
 return {'ownedBytes':size,'ownSelfPlusMaxChildRSSBytes':rss,'remainingSeconds':left()}
counter=0
def call(argv,limit=3):
 global counter
 timeout=min(limit,left()-1);assert timeout>0
 counter+=1
 proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 save(MODE+'-CHILD-'+str(counter)+'.json',{'atUTC':now(),'pid':proc.pid,'pgid':proc.pid,'argv':argv,'timeout':timeout})
 try:out,err=proc.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  try:os.killpg(proc.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:out,err=proc.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(proc.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   out,err=proc.communicate(timeout=.2)
  raise RuntimeError({'ownHelperPID':proc.pid,'timeout':timeout,'exitCode':proc.returncode,'stderr':err})
 assert proc.returncode==0,{'ownHelperPID':proc.pid,'exitCode':proc.returncode,'stderr':err}
 budget()
 return out
def jxa(code,limit=3):return json.loads(call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',code],limit))
def native():
 x=jxa("var a=Application('Shortcuts Events').shortcuts.whose({name:{_equals:"+json.dumps(NAME)+"}})();JSON.stringify(a.map(function(s){return {id:s.id(),name:s.name(),actionCount:s.actionCount()};}));",4)
 assert x==[{'id':UUID,'name':NAME,'actionCount':175}],x
 return x[0]
CG="ObjC.import('ApplicationServices');ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));JSON.stringify({trusted:Boolean($.AXIsProcessTrusted()),frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return Number(w.kCGWindowOwnerPID)===79088||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"
def bound(require_front=True):
 state=jxa(CG)
 matches=[w for w in state['windows'] if w['name']==NAME and w['pid']==PID and w['number']==WINDOW and w['layer']==0]
 assert state['trusted'] and len(matches)==1,state
 if require_front:assert state['frontmostPID']==PID and matches[0]['onScreen'],state
 assert not [w for w in state['windows'] if w['pid']==PID and w['onScreen'] and w['layer']==101],'Open Shortcuts menu'
 return matches[0],state
def screenshot(name,w):
 p=E/name;assert not p.exists()
 call(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(p)],3)
 assert p.is_file() and not p.is_symlink()
 return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size,'atUTC':now(),'window':w}
helper=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert sha(helper)=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
# Reuse only the proven public AX class definitions; never execute its Save picker phase.
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-1,local_end-time.monotonic())
def target(ax,w):
 app=ax.application(PID);wins=[x for x in ax.array(app,'AXWindows') if ax.text(x,'AXTitle')==NAME]
 assert len(wins)==1 and ax.geometry(wins[0])==w['bounds']
 return app,wins[0]
def hit(ax,app,point):
 ax.a.AXUIElementCopyElementAtPosition.argtypes=[C.c_void_p,C.c_float,C.c_float,C.POINTER(C.c_void_p)]
 ax.a.AXUIElementCopyElementAtPosition.restype=C.c_int
 ref=C.c_void_p();ax.limit(app);err=ax.a.AXUIElementCopyElementAtPosition(app,*point,C.byref(ref));assert err==0,err
 return ax.hold(ref.value)
def safe_point(ax,app,w,point):
 node=hit(ax,app,point);roles=[]
 for _ in range(10):
  role=ax.text(node,'AXRole');roles.append(role)
  assert role not in ('AXTextField','AXTextArea','AXButton','AXPopUpButton','AXMenu','AXMenuItem','AXCheckBox','AXSlider'),roles
  if role=='AXWindow':
   assert ax.text(node,'AXTitle')==NAME and ax.geometry(node)==w['bounds']
   break
  node=ax.copy(node,'AXParent')
 else:raise AssertionError({'unboundPointRoles':roles})
 assert roles[0] in ('AXGroup','AXScrollArea','AXList','AXStaticText'),roles
 return roles
def no_overlay(point,state):
 for w in state['windows']:
  b=w['bounds']
  if w['onScreen'] and w['name']=='Force Quit Applications':
   assert not (b['X']<=point[0]<=b['X']+b['Width'] and b['Y']<=point[1]<=b['Y']+b['Height']),w
def emit_result(name,result):
 result.update({'atUTC':now(),'mode':MODE,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'resources':budget(),'noWorkflowRun':True,'noAppIntentCall':True,'noNotebookLaunch':True,'noPasteOrParameterEdit':True})
 receipt=save(name,result);print(json.dumps({'receipt':receipt,'result':result},ensure_ascii=False))
try:
 assert call(['/bin/ps','-p',str(PID),'-o','uid=,comm=']).strip().split(None,1)==['501','/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts']
 native_before=native()
 if MODE=='observe':
  w,state=bound(False)
  save('FOCUS-INTENT.json',{'atUTC':now(),'window':w,'frontmostPIDBefore':state['frontmostPID'],'onlyExistingOwnedWindow':True})
  local_end=time.monotonic()+4
  with NativeAX(axleft) as ax:
   app,win=target(ax,w)
   ax.a.AXUIElementPerformAction.argtypes=[C.c_void_p,C.c_void_p];ax.a.AXUIElementPerformAction.restype=C.c_int
   ax.a.AXUIElementSetAttributeValue.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p];ax.a.AXUIElementSetAttributeValue.restype=C.c_int
   assert ax.a.AXUIElementPerformAction(win,ax.string('AXRaise'))==0
   true=C.c_void_p.in_dll(ax.f,'kCFBooleanTrue')
   assert ax.a.AXUIElementSetAttributeValue(app,ax.string('AXFrontmost'),true)==0
  w,state=bound()
  shot=screenshot('BEFORE-COPY.png',w)
  point=(w['bounds']['X']+600,w['bounds']['Y']+227);no_overlay(point,state)
  local_end=time.monotonic()+5
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);roles=safe_point(ax,app,w,point)
  emit_result('OBSERVATION.json',{'window':w,'nativeShortcut':native_before,'screenshot':shot,'proposedBlankCardPoint':list(point),'pointRoles':roles,'copyNotInvoked':True})
 else:
  obs=json.loads((E/'OBSERVATION.json').read_text())
  assert sys.argv[2]==obs['screenshot']['sha256'] and sha(E/'BEFORE-COPY.png')==sys.argv[2]
  assert left()>=12,'Not enough original60s for single Copy/readback'
  w,state=bound();assert w==obs['window'];point=tuple(obs['proposedBlankCardPoint']);no_overlay(point,state)
  local_end=time.monotonic()+5
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);roles=safe_point(ax,app,w,point);assert roles==obs['pointRoles']
   save('SELECTION-INTENT.json',{'atUTC':now(),'window':w,'point':point,'maximumFocusClicks':1,'maximumSelectAll':1,'imageReviewedSHA256':sys.argv[2]})
   ax.g.CGEventCreateMouseEvent.argtypes=[C.c_void_p,C.c_uint,NativeAX.Point,C.c_uint];ax.g.CGEventCreateMouseEvent.restype=C.c_void_p
   for kind in (1,2):
    event=ax.hold(ax.g.CGEventCreateMouseEvent(None,kind,NativeAX.Point(*point),0));ax.g.CGEventPost(0,event)
   ax.keyboard(0,1<<20)
  w2,state=bound();assert w2==w
  before=jxa("ObjC.import('AppKit');JSON.stringify({changeCount:Number($.NSPasteboard.generalPasteboard.changeCount)});")
  save('COPY-INTENT.json',{'atUTC':now(),'window':w,'beforePasteboardChangeCount':before['changeCount'],'maximumCopyInvocations':1,'noPriorPasteboardContentRead':True})
  local_end=time.monotonic()+3
  with NativeAX(axleft) as ax:
   target(ax,w);ax.keyboard(8,1<<20)
  pbcode="ObjC.import('AppKit');var p=$.NSPasteboard.generalPasteboard;var t=ObjC.deepUnwrap(p.types);JSON.stringify({changeCount:Number(p.changeCount),types:t});"
  after=jxa(pbcode)
  if after['changeCount']==before['changeCount']:
   time.sleep(min(.2,max(0,left()-6)));after=jxa(pbcode)
  assert after['changeCount']>before['changeCount'] and after['types']==[TYPE],{'freshPasteboard':after,'before':before}
  data=jxa("ObjC.import('AppKit');var p=$.NSPasteboard.generalPasteboard;var count=Number(p.changeCount);var types=ObjC.deepUnwrap(p.types);if(count!=="+str(after['changeCount'])+"||JSON.stringify(types)!=="+json.dumps(json.dumps([TYPE],separators=(',',':')))+")throw Error('Fresh type/count mismatch');var d=p.dataForType("+json.dumps(TYPE)+");var n=Number(d.length);if(n<1||n>524288)throw Error('Owned action bytes exceed cap');var b=ObjC.unwrap(d.base64EncodedStringWithOptions(0));if(Number(p.changeCount)!==count)throw Error('Pasteboard changed during read');JSON.stringify({changeCount:count,type:"+json.dumps(TYPE)+",bytes:n,base64:b});")
  raw=base64.b64decode(data['base64'],validate=True);assert len(raw)==data['bytes']<=524288
  path=E/'CURRENT-NATIVE-ACTIONS.bin'
  with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
  os.chown(path,501,20)
  obj=plistlib.loads(raw)
  if isinstance(obj,list):actions=obj
  elif isinstance(obj,dict) and isinstance(obj.get('WFWorkflowActions'),list):actions=obj['WFWorkflowActions']
  elif isinstance(obj,dict) and 'WFWorkflowActionIdentifier' in obj:actions=[obj]
  else:raise AssertionError({'unsupportedPlistShape':type(obj).__name__,'keys':list(obj)[:16] if isinstance(obj,dict) else None})
  save('CURRENT-NATIVE-ACTIONS.json',{'actionCount':len(actions),'actions':actions})
  assert len(actions)==175,{'copiedActionCount':len(actions),'rawSHA256':sha(path)}
  authored=plistlib.loads((E/'MANUAL-175.unsigned.shortcut').read_bytes())['WFWorkflowActions']
  assert len(authored)==175 and sha(E/'MANUAL-175.unsigned.shortcut')=='e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410'
  differences=[{'index':i,'authored':a,'native':n} for i,(a,n) in enumerate(zip(authored,actions)) if a!=n]
  save('GRAPH-COMPARISON.json',{'authoredSHA256':sha(E/'MANUAL-175.unsigned.shortcut'),'nativeSHA256':sha(path),'actionCount':175,'exactEqual':not differences,'differences':differences,'criticalIndicesZeroBased':[43,51,60,62,63,65,106,122,139,161,162,163,169,171,174]})
  after_native=native();w3,state=bound();assert w3==w and native_before==after_native
  routes=[{'index':i,'outer':x.get('WFWorkflowActionIdentifier'),'descriptor':x.get('WFWorkflowActionParameters',{}).get('AppIntentDescriptor'),'action':x.get('WFWorkflowActionParameters',{}).get('action')} for i,x in enumerate(actions) if 'AppleNotesSyncIntent' in x.get('WFWorkflowActionIdentifier','')]
  emit_result('COPY-RESULT.json',{'classification':'CURRENT_175_ACTION_GRAPH_COPIED_REQUIRES_INDEPENDENT_ROUTE_REVIEW','nativeShortcut':after_native,'rawSHA256':sha(path),'rawBytes':len(raw),'copiedActionCount':175,'differentActionCount':len(differences),'routes':routes,'pasteboardBefore':before,'pasteboardAfter':after,'maximumCopyInvocations':1,'allPriorAmbiguityPreserved':True,'noAutomaticNextPhase':True})
except BaseException as ex:
 failure={'atUTC':now(),'mode':MODE,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'type':type(ex).__name__,'message':str(ex),'remainingSeconds':left(),'copyIntentExists':(E/'COPY-INTENT.json').exists(),'nativeActionsFileExists':(E/'CURRENT-NATIVE-ACTIONS.bin').exists(),'noAutomaticRetry':True,'noWorkflowOrAppIntent':True}
 save(MODE.upper()+'-FAILURE.json',failure)
 print(json.dumps(failure,ensure_ascii=False))
 raise
