import pathlib,json,hashlib,datetime,time,os,sys,subprocess,signal,socket,resource,ctypes as C,base64,plistlib,fcntl,re
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
P=B/'notes-evidence/qa-session6d04-recovery-control-05-preparation'
E=B/'notes-evidence/qa-session6d04-recovery-control-v5-import01'
NAME='Notebook-QA-edd324e7-recover-session6D04-v5'
PHASE='qa-session6d04-recovery-control-v5-import01'
PREVIEW_NAME='Notebook-QA-edd324e7-recover-session6D04-v5'
SIGNED='d5e224573b818220cb5c2a0f38fada1e88296b2ca65a9f7c4a617467ace68ccc'
UNSIGNED='deb5ed2e73764ed1718fdcce8442069d42a0ff9b5e64178162fdf997afeeba2a'
BEFORE_SESSION='3a215e53707865353061631706abb1e9583c6223e0af0cf40ac59925e0bc00e3'
LEDGER=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
TYPE='com.apple.shortcuts.action';MAX_BYTES=32*1024*1024;MAX_RSS=256*1024*1024
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
MODE=sys.argv[1];assert MODE in ('observe','add','copy')
if MODE=='copy':NAME=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']['name']
assert NAME in ('Notebook-QA-edd324e7-recover-session6D04-v5',PREVIEW_NAME)
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
assert E.is_dir() and not E.is_symlink() and E.stat().st_uid==501
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
auth=json.loads((E/'PHASE-ADMISSION.json').read_text())
assert auth['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a' and auth['authorizedByRoot'] is True
assert auth['phase']==PHASE and auth['exclusiveNativeGUI'] is True
assert auth['maxEnvelopeSeconds']==300 and auth['ownMaxNewDiskBytes']==MAX_BYTES and auth['ownMaxRSSBytes']==MAX_RSS
assert auth['operatorSHA256']==sha(pathlib.Path(__file__)) and auth['planSHA256']==sha(E/'IMPORT-PLAN.json')
assert auth['signedSHA256']==SIGNED and auth['maximumAddShortcut']==1 and auth['maximumCopy']==1
assert auth['maximumOpen']==1 and auth['reuseExistingPreview'] is False
assert sha(B/'notes-evidence/qa-manual175-nextbatch-03/PHYSICAL-CLOSURE.json')=='b100e03f6f2b3cc309214a72988775eb7210b043344727806b4d3d7012944114'
assert sha(B/'notes-evidence/qa-manual175-nextbatch-03/LOCKED-DURABLE-RECONCILIATION.json')=='ef50fee38202df6c16359ecb3608c536b11e8447bb7028aa734b447ae8a4fa42'
assert sha(P/'Notebook-QA-edd324e7-recover-session6D04-v5.shortcut')==SIGNED
assert sha(P/'Notebook-QA-edd324e7-recover-session6D04-v5.unsigned.shortcut')==UNSIGNED
if MODE=='observe':
 assert not (E/'ENTRY.json').exists() and not (E/'OPEN-INTENT.json').exists()
 age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(auth['atUTC'])).total_seconds();assert 0<=age<=120
 start=datetime.datetime.now(datetime.timezone.utc);deadline=start+datetime.timedelta(seconds=300)
 save('ENTRY.json',{'atUTC':start.isoformat(),'deadlineUTC':deadline.isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'mode':MODE,'wholeSeconds':300,'noWorkflowOrAppIntent':True})
else:deadline=datetime.datetime.fromisoformat(json.loads((E/'ENTRY.json').read_text())['deadlineUTC'])
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def budget():
 size=sum(p.stat().st_size for p in E.rglob('*') if p.is_file() and not p.is_symlink())
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert size<=MAX_BYTES and rss<=MAX_RSS and left()>1,{'bytes':size,'rss':rss,'left':left()}
 return {'newEvidenceBytes':size,'peakSelfPlusMaxChildRSSBytes':rss,'remainingSeconds':left()}
children=[];counter=0
def call(argv,limit=3):
 global counter
 timeout=min(limit,left()-1);assert timeout>0;counter+=1
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 children.append(p.pid);save(MODE+'-CHILD-%02d.json'%counter,{'atUTC':now(),'pid':p.pid,'pgid':p.pid,'argv':argv,'timeout':timeout})
 try:o,e=p.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise RuntimeError({'ownHelper':p.pid,'timeout':timeout,'exit':p.returncode})
 assert p.returncode==0,{'ownHelper':p.pid,'exit':p.returncode,'stderr':e[:2000]}
 budget();return o
def jxa(c,limit=3):return json.loads(call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',c],limit))
def native(name=NAME):
 return jxa("var a=Application('Shortcuts Events').shortcuts.whose({name:{_equals:"+json.dumps(name)+"}})();JSON.stringify(a.map(function(s){return {id:s.id(),name:s.name(),actionCount:s.actionCount()};}));",4)
def old_shortcuts():
 return {n:native(n) for n in ['Notebook Notes Sync','Notebook Notes Resume','Notebook QA edd324e7 scoped manual v2']}
def exact_session():
 fd=os.open(str(LEDGER/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  value=sha(LEDGER/'session-v2.json');assert value==BEFORE_SESSION,value
  return {'sha256':value,'existingLockDevInode':[os.fstat(fd).st_dev,os.fstat(fd).st_ino],'noCreateOrProductWrite':True}
 finally:os.close(fd)
CG="ObjC.import('AppKit');ObjC.import('CoreGraphics');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));var qa=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0');JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),qaAppCount:Number(qa.count),windows:a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0||w.kCGWindowName==='Force Quit Applications'||String(w.kCGWindowOwnerName||'').indexOf('LocalAuthentication')>=0;}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName||'',name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"
def cg():return jxa(CG)
def process_identity(pid):
 assert call(['/bin/ps','-p',str(pid),'-o','uid=,comm=']).strip().split(None,1)==['501','/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts']
def shot(n,w):
 p=E/n;assert not p.exists();call(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(p)],3)
 assert p.is_file() and not p.is_symlink()
 return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
helper=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert sha(helper)=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-1,local_end-time.monotonic())
def optional(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None
def target(ax,w):
 app=ax.application(w['pid']);wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds'] and optional(ax,win,'AXRole')=='AXWindow' and (MODE not in ('copy','position') or optional(ax,win,'AXTitle')==NAME):wins.append(win)
  except AssertionError:pass
 assert len(wins)==1,{'window':w,'matches':len(wins)}
 return app,wins[0]
def scan(ax,node,rows=None,nodes=None,depth=0):
 if rows is None:rows=[];nodes=[]
 assert len(rows)<320 and depth<=12
 role=ax.text(node,'AXRole');row={'role':role,'title':optional(ax,node,'AXTitle'),'description':optional(ax,node,'AXDescription')}
 if role in ('AXStaticText','AXTextField','AXTextArea','AXButton'):row['value']=optional(ax,node,'AXValue')
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row);nodes.append(node)
 if depth<12:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError:xs=[]
  for x in xs:scan(ax,x,rows,nodes,depth+1)
 return rows,nodes
def texts(rows):return [r[k] for r in rows for k in ['title','description','value'] if r.get(k)]
def press(ax,node):
 assert ax.boolean(node,'AXEnabled')
 ax.a.AXUIElementPerformAction.argtypes=[C.c_void_p,C.c_void_p];ax.a.AXUIElementPerformAction.restype=C.c_int
 ax.limit(node);return ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))
def hit(ax,app,point):
 ax.a.AXUIElementCopyElementAtPosition.argtypes=[C.c_void_p,C.c_float,C.c_float,C.POINTER(C.c_void_p)]
 ax.a.AXUIElementCopyElementAtPosition.restype=C.c_int
 ref=C.c_void_p();ax.limit(app);err=ax.a.AXUIElementCopyElementAtPosition(app,*point,C.byref(ref));assert err==0,err
 return ax.hold(ref.value)
def safe_point(ax,app,w,point):
 node=hit(ax,app,point);roles=[]
 for _ in range(12):
  role=ax.text(node,'AXRole');roles.append(role)
  assert role not in ('AXTextField','AXTextArea','AXButton','AXPopUpButton','AXMenu','AXMenuItem','AXCheckBox','AXSlider'),roles
  if role=='AXWindow':
   assert optional(ax,node,'AXTitle')==NAME and ax.geometry(node)==w['bounds'];break
  node=ax.copy(node,'AXParent')
 else:raise AssertionError(roles)
 assert roles[0] in ('AXGroup','AXScrollArea','AXList','AXStaticText'),roles
 return roles
def exact_window(w):
 state=cg();matches=[v for v in state['windows'] if v['number']==w['number'] and v['pid']==w['pid'] and v['bounds']==w['bounds'] and v['onScreen']]
 assert len(matches)==1 and state['frontmostPID']==w['pid'] and state['qaAppCount']==0
 def intersects(a,b):
  return max(a['X'],b['X'])<min(a['X']+a['Width'],b['X']+b['Width']) and max(a['Y'],b['Y'])<min(a['Y']+a['Height'],b['Y']+b['Height'])
 blockers=[v for v in state['windows'] if v['onScreen'] and (v['name']=='Force Quit Applications' or 'LocalAuthentication' in v['owner']) and intersects(v['bounds'],w['bounds'])]
 assert not blockers,{'actualTargetOverlap':blockers}
 return state
def finish(name,data):
 data.update({'atUTC':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'ownChildrenFinished':children,'resources':budget(),'noWorkflowRun':True,'noAppIntent':True,'noQAAppLaunch':True,'noPasteOrParameterEdit':True})
 receipt=save(name,data);print(json.dumps({'receipt':receipt,'result':data},ensure_ascii=False))
try:
 if MODE=='observe':
  assert sum((native(n) for n in dict.fromkeys((NAME,PREVIEW_NAME))),[])==[],'Either exact artifact name already exists; do not overwrite or import again'
  preserved=old_shortcuts();assert preserved['Notebook QA edd324e7 scoped manual v2']==[{'id':'F6041994-99B3-4FC9-BFDA-F5500C6CB23A','name':'Notebook QA edd324e7 scoped manual v2','actionCount':175}]
  state=cg();assert state['qaAppCount']==0
  pressure=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
  disk=int(call(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
  memory=call(['/usr/bin/memory_pressure','-Q']);percent=int(re.search(r'free percentage:\s*(\d+)%',memory).group(1))
  physical=int(call(['/usr/sbin/sysctl','-n','hw.memsize']))
  save('PREFLIGHT-CAPACITY.json',{'atUTC':now(),'pressure':pressure,'freeDiskBytes':disk,'estimatedFreeRAMBytes':physical*percent//100,'requiredDiskBytes':auth['osDiskReserveBytes']+auth['peerFutureNewDiskBytes']+MAX_BYTES,'requiredRAMBytes':auth['osRAMReserveBytes']+auth['peerFutureRAMBytes']+MAX_RSS,'originalNormalPressureGate':1})
  assert pressure==1 and disk>=auth['osDiskReserveBytes']+auth['peerFutureNewDiskBytes']+MAX_BYTES
  assert physical*percent//100>=auth['osRAMReserveBytes']+auth['peerFutureRAMBytes']+MAX_RSS
  save('PRE-IMPORT.json',{'atUTC':now(),'protectedShortcuts':preserved,'CG':state,'session':exact_session(),'pressure':pressure,'freeDiskBytes':disk,'estimatedFreeRAMBytes':physical*percent//100})
  oldnums={w['number'] for w in state['windows']}
  save('OPEN-INTENT.json',{'atUTC':now(),'signedSHA256':SIGNED,'path':str(P/'Notebook-QA-edd324e7-recover-session6D04-v5.shortcut'),'maximumOpen':1,'nativeRun':False})
  call(PRE+['/usr/bin/open','-a','/System/Applications/Shortcuts.app',str(P/'Notebook-QA-edd324e7-recover-session6D04-v5.shortcut')],4)
  candidates=[]
  for _ in range(8):
   state=cg();candidates=[w for w in state['windows'] if w['owner']=='Shortcuts' and w['onScreen'] and w['number'] not in oldnums and w['layer']==0]
   if candidates:break
   time.sleep(min(.15,max(0,left()-2)))
  assert len(candidates)==1,{'newImportWindows':candidates}
  w=candidates[0];process_identity(w['pid']);exact_window(w);local_end=time.monotonic()+8
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   adds=[r for r in rows if r['role']=='AXButton' and 'Add Shortcut' in [r.get('title'),r.get('description'),r.get('value')]]
   assert PREVIEW_NAME in ts and len(adds)==1,{'text':ts,'addButtonCount':len(adds)}
   assert not any('Replace Shortcut' in t for t in ts),ts
  screenshot=shot('BEFORE-ADD.png',w)
  finish('IMPORT-OBSERVATION.json',{'window':w,'AX':rows,'text':ts,'screenshot':screenshot,'nativeNameCountBefore':0,'signedSHA256':SIGNED,'maximumAddShortcut':1})
 elif MODE=='add':
  obs=json.loads((E/'IMPORT-OBSERVATION.json').read_text());assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-ADD.png')
  assert not (E/'ADD-INTENT.json').exists() and sum((native(n) for n in dict.fromkeys((NAME,PREVIEW_NAME))),[])==[] and left()>=18
  w=obs['window'];exact_window(w);process_identity(w['pid']);local_end=time.monotonic()+6
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   assert PREVIEW_NAME in ts and ts==obs['text'] and not any('Replace Shortcut' in t for t in ts)
   buttons=[node for row,node in zip(rows,nodes) if row['role']=='AXButton' and 'Add Shortcut' in [row.get('title'),row.get('description'),row.get('value')]]
   assert len(buttons)==1
   save('ADD-INTENT.json',{'atUTC':now(),'reviewedImageSHA256':sys.argv[2],'window':w,'nativeName':NAME,'signedSHA256':SIGNED,'maximumInputs':1})
   err=press(ax,buttons[0]);save('ADD-RESULT.json',{'atUTC':now(),'AXError':err,'noRetry':True});assert err==0
  found=[]
  for _ in range(8):
   found=sum((native(n) for n in dict.fromkeys((NAME,PREVIEW_NAME))),[])
   if found:break
   time.sleep(min(.15,max(0,left()-2)))
  assert len(found)==1 and found[0]['actionCount']==3,found
  identity=found[0];NAME=identity['name'];save('NATIVE-IMPORTED-IDENTITY.json',{'atUTC':now(),'nativeShortcut':identity,'signedSHA256':SIGNED,'noWorkflowRun':True})
  save('VIEW-INTENT.json',{'atUTC':now(),'name':NAME,'nativeUUID':identity['id'],'maximumView':1,'noRun':True})
  call(PRE+['/usr/bin/shortcuts','view',NAME],4)
  w=None;previous_window=None
  for attempt in range(12):
   state=cg();windows=[v for v in state['windows'] if v['name']==NAME and v['owner']=='Shortcuts' and v['layer']==0 and v['onScreen']]
   assert len(windows)<=1,windows
   if not windows:
    time.sleep(min(.1,max(0,left()-2)));continue
   candidate=windows[0]
   if candidate!=previous_window:
    previous_window=candidate
    time.sleep(min(.1,max(0,left()-2)));continue
   process_identity(candidate['pid']);exact_window(candidate);local_end=time.monotonic()+8
   with NativeAX(axleft) as ax:
    app=ax.application(candidate['pid']);matches=[]
    for win in ax.array(app,'AXWindows'):
     try:
      if ax.geometry(win)==candidate['bounds'] and optional(ax,win,'AXRole')=='AXWindow' and optional(ax,win,'AXTitle')==NAME:matches.append(win)
     except AssertionError:pass
    assert len(matches)<=1,{'window':candidate,'matchingAXWindows':len(matches)}
    if not matches:
     save('EDITOR-AX-TRANSITION-%02d.json'%attempt,{'atUTC':now(),'window':candidate,'matchingAXWindows':0,'noInput':True,'remainingSeconds':left()})
     time.sleep(min(.1,max(0,left()-2)));continue
    win=matches[0];assert optional(ax,win,'AXTitle')==NAME
    rows,nodes=scan(ax,win);choices=[]
    for row in rows:
     if row['role']=='AXStaticText' and 'Nothing' in [row.get('title'),row.get('description'),row.get('value')] and row.get('bounds'):
      b=row['bounds'];point=(b['X']+b['Width']/2,b['Y']+b['Height']/2)
      try:roles=safe_point(ax,app,candidate,point);choices.append((point,roles))
      except AssertionError:pass
    assert choices,{'noSafeNothingCardPoint':rows}
    point,roles=choices[0];w=candidate
   break
  assert w is not None,{'settledExactEditor':False,'remainingSeconds':left()}
  screenshot=shot('BEFORE-COPY.png',w)
  finish('EDITOR-OBSERVATION.json',{'nativeShortcut':identity,'window':w,'AX':rows,'screenshot':screenshot,'proposedCardPoint':point,'pointRoles':roles,'noCopyYet':True})
 else:
  obs=json.loads((E/'EDITOR-OBSERVATION.json').read_text());assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-COPY.png')
  assert not (E/'COPY-INTENT.json').exists() and left()>=10
  identity=obs['nativeShortcut'];assert native(NAME)==[identity] and identity['actionCount']==3
  w=obs['window'];exact_window(w);point=tuple(obs['proposedCardPoint']);local_end=time.monotonic()+5
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);assert safe_point(ax,app,w,point)==obs['pointRoles']
   save('SELECTION-INTENT.json',{'atUTC':now(),'window':w,'point':point,'reviewedImageSHA256':sys.argv[2],'maximumFocusClicks':1,'maximumSelectAll':1})
   ax.g.CGEventCreateMouseEvent.argtypes=[C.c_void_p,C.c_uint,NativeAX.Point,C.c_uint];ax.g.CGEventCreateMouseEvent.restype=C.c_void_p
   for kind in (1,2):
    event=ax.hold(ax.g.CGEventCreateMouseEvent(None,kind,NativeAX.Point(*point),0));ax.g.CGEventPost(0,event)
   ax.keyboard(0,1<<20)
  exact_window(w)
  before=jxa("ObjC.import('AppKit');JSON.stringify({changeCount:Number($.NSPasteboard.generalPasteboard.changeCount)});")
  save('COPY-INTENT.json',{'atUTC':now(),'nativeShortcut':identity,'window':w,'beforePasteboardChangeCount':before['changeCount'],'maximumCopy':1,'noPreviousClipboardContentRead':True})
  local_end=time.monotonic()+3
  with NativeAX(axleft) as ax:target(ax,w);ax.keyboard(8,1<<20)
  prefix="ObjC.import('AppKit');var p=$.NSPasteboard.generalPasteboard;var c=Number(p.changeCount);var t=ObjC.deepUnwrap(p.types);var a=p.pasteboardItems;var n=Number(a.count);"
  meta=jxa(prefix+"JSON.stringify({changeCount:c,types:t,itemCount:n});")
  if meta['changeCount']==before['changeCount']:
   time.sleep(min(.15,max(0,left()-5)));meta=jxa(prefix+"JSON.stringify({changeCount:c,types:t,itemCount:n});")
  save('COPY-METADATA.json',meta)
  assert meta['changeCount']>before['changeCount'] and meta['types']==[TYPE] and meta['itemCount']==3,meta
  code=prefix+"if(c!=="+str(meta['changeCount'])+"||JSON.stringify(t)!=='[\"com.apple.shortcuts.action\"]'||n!==3)throw Error('Fresh owned type/count mismatch');var rows=[],total=0;for(var i=0;i<n;i++){var x=a.objectAtIndex(i);if(JSON.stringify(ObjC.deepUnwrap(x.types))!=='[\"com.apple.shortcuts.action\"]')throw Error('Item type mismatch');var d=x.dataForType('com.apple.shortcuts.action'),s=Number(d.length);total+=s;if(s<1||total>65536)throw Error('Owned three-action cap');rows.push({index:i,bytes:s,base64:ObjC.unwrap(d.base64EncodedStringWithOptions(0))});}if(Number(p.changeCount)!==c)throw Error('Clipboard changed');JSON.stringify({changeCount:c,bytes:total,items:rows});"
  data=jxa(code);actions=[];item_rows=[]
  for i,row in enumerate(data['items']):
   raw=base64.b64decode(row['base64'],validate=True);assert row['index']==i and len(raw)==row['bytes']
   p=E/('ACTION-%02d.bin'%i)
   with p.open('xb') as f:f.write(raw)
   os.chown(p,501,20);a=plistlib.loads(raw);assert isinstance(a,dict);actions.append(a);item_rows.append({'index':i,'bytes':len(raw),'sha256':sha(p)})
  assert len(actions)==3
  graph=save('CURRENT-NATIVE-GRAPH.json',{'nativeShortcut':identity,'actionCount':3,'actions':actions,'copyChangeCount':meta['changeCount'],'items':item_rows})
  expected=plistlib.loads((P/'Notebook-QA-edd324e7-recover-session6D04-v5.unsigned.shortcut').read_bytes())['WFWorkflowActions']
  def normalize(v):
   if isinstance(v,list):return [normalize(x) for x in v]
   if not isinstance(v,dict):return v
   d={k:normalize(x) for k,x in v.items() if not(k=='attachmentsByRange' and x=={}) and not(k=='OutputName' and v.get('Type')=='ActionOutput')}
   if d.get('WFSerializationType')=='WFTextTokenString' and isinstance(d.get('Value'),dict) and set(d['Value'])=={'string'}:return d['Value']['string']
   return d
  comparison=save('CURRENT-GRAPH-COMPARISON.json',{'exactEqual':actions==expected,'knownNativeNormalizationEqual':normalize(actions)==normalize(expected),'expectedUnsignedSHA256':UNSIGNED,'currentGraphSHA256':graph['sha256'],'differences':[{'index':i,'expected':a,'native':n} for i,(a,n) in enumerate(zip(expected,actions)) if a!=n]})
  assert normalize(actions)==normalize(expected),'Unexpected current native graph/route/payload difference'
  assert native(NAME)==[identity]
  before=json.loads((E/'PRE-IMPORT.json').read_text());assert old_shortcuts()==before['protectedShortcuts']
  session=exact_session();state=cg();assert state['qaAppCount']==0
  finish('IMPORT-QUALIFIED.json',{'nativeShortcut':identity,'signedSHA256':SIGNED,'unsignedSHA256':UNSIGNED,'graph':graph,'comparison':comparison,'sameSessionBytesUnchanged':session,'protectedOriginalShortcutsUnchanged':True,'current3ActionsQualified':True,'recoveryInvocation':'NOT_RUN','noAutomaticSuccessor':True})
except BaseException as ex:
 failure={'atUTC':now(),'mode':MODE,'type':type(ex).__name__,'message':str(ex),'remainingSeconds':left(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'ownChildrenFinished':children,'openIntentExists':(E/'OPEN-INTENT.json').exists(),'addIntentExists':(E/'ADD-INTENT.json').exists(),'copyIntentExists':(E/'COPY-INTENT.json').exists(),'noWorkflowOrAppIntent':True,'noAutomaticRetry':True}
 save(MODE.upper()+'-FAILURE.json',failure);print(json.dumps(failure,ensure_ascii=False));raise
