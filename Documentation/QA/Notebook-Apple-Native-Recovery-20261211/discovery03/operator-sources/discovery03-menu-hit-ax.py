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

save('ACTION-MENU-FOCUS-AX-FAILURE.json',json.loads("{\"ok\":false,\"interpreter\":\"python3\",\"sudo\":true,\"cwd\":null,\"cleanup\":false,\"command\":[\"sudo\",\"python3\",\"/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_a773db2a2bdf4485ba129ecbb021f262/discovery03-menu-ax.py\"],\"output\":\"Traceback (most recent call last):\\n  File \\\"/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_a773db2a2bdf4485ba129ecbb021f262/discovery03-menu-ax.py\\\", line 72, in <module>\\n    node=ax.copy(node,'AXParent')\\n  File \\\"<string>\\\", line 81, in copy\\nAssertionError: {'attribute': 'AXParent', 'AXError': -25205}\",\"duration\":0.26,\"returncode\":1,\"script_path\":\"/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_a773db2a2bdf4485ba129ecbb021f262/discovery03-menu-ax.py\",\"workdir\":\"/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_a773db2a2bdf4485ba129ecbb021f262\",\"hub_request_id\":\"hreq_81202182c8104291\"}"))
w,state=fresh_bound();menus=[x for x in state['windows'] if x['number']==5290 and x['onScreen'] and x['pid']==79088 and x['layer']==101];assert len(menus)==1
out={'atUTC':now(),'menuCG':menus[0],'point':[890,530],'reads':[],'parameterSelections':0,'noWorkflowRun':True}
def safe(label,fn):
 try:v=fn();out['reads'].append({'attribute':label,'value':v});return v
 except Exception as ex:out['reads'].append({'attribute':label,'error':str(ex)});return None
with NativeAX(axleft) as ax:
 app=ax.application(79088)
 ax.a.AXUIElementCopyElementAtPosition.argtypes=[C.c_void_p,C.c_float,C.c_float,C.POINTER(C.c_void_p)];ax.a.AXUIElementCopyElementAtPosition.restype=C.c_int
 ref=C.c_void_p();ax.limit(app);code=ax.a.AXUIElementCopyElementAtPosition(app,890,530,C.byref(ref));out['hitTestAXError']=code
 if code==0 and ref.value:
  node=ax.hold(ref.value);role=None
  for i in range(4):
   role=safe('hit-or-parent'+str(i)+'.AXRole',lambda node=node:ax.text(node,'AXRole'))
   if role=='AXMenu':break
   try:node=ax.copy(node,'AXParent')
   except Exception as ex:out['parentError']=str(ex);break
  if role=='AXMenu':
   out['menuGeometry']=safe('menu.geometry',lambda:ax.geometry(node))
   children=ax.array(node,'AXChildren');out['menuChildCount']=len(children);items=[]
   for i,item in enumerate(children):
    if axleft()<.3:out['readStoppedAtDeadline']=True;break
    items.append({'index':i,'role':safe('item'+str(i)+'.AXRole',lambda item=item:ax.text(item,'AXRole')),'title':safe('item'+str(i)+'.AXTitle',lambda item=item:ax.text(item,'AXTitle'))})
   out['items']=items
out['remainingSeconds']=remaining();receipt=save('ACTION-MENU-HIT-AX.json',out);print(json.dumps({'receipt':receipt,'observation':out},ensure_ascii=False))
