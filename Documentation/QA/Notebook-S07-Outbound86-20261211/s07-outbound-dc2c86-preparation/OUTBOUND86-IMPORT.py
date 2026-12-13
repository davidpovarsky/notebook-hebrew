import pathlib,json,hashlib,datetime,time,os,sys,subprocess,signal,socket,resource,ctypes as C,base64,plistlib,fcntl,re
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
P=B/'notes-evidence/qa-s07-outbound-dc2c86-preparation'
E=B/'notes-evidence/qa-s07-outbound-dc2c86-import01'
NAME='Notebook-QA-edd324e7-S07-DC2C-outbound-v1'
PHASE='qa-s07-outbound-dc2c86-import01'
PREVIEW_NAME='Notebook-QA-edd324e7-S07-DC2C-outbound-v1'
SIGNED='28544fd8480b318b0b154de29c58075663fae223f5606e0bac59eeff078d14e6'
UNSIGNED='2647e4d1f045dfbcc5a9243f313d397a0355f07947f1f9be7ce4975cb6da9069'
BEFORE_SESSION='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
LEDGER=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
TYPE='com.apple.shortcuts.action';MAX_BYTES=32*1024*1024;MAX_RSS=256*1024*1024
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
MODE=sys.argv[1];assert MODE in ('observe','add','copy')
if MODE=='copy':NAME=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']['name']
assert NAME in ('Notebook-QA-edd324e7-S07-DC2C-outbound-v1',PREVIEW_NAME)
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
assert sha(B/'notes-evidence/qa-s07-saved-copy-continuation-03/PHYSICAL-CLOSURE.json')=='811406f11b031f18228879f0fe01ecb32080399d223e3a5b8e82dc9b481459ee'
assert sha(B/'notes-evidence/qa-s07-saved-copy-continuation-03/LOCKED-QUEUE-RECONCILIATION.json')=='22b9ec7ac6cc1d078c20f8404b9213636dc0963911dc227d50099a2fa37b00c8'
assert sha(P/'Notebook-QA-edd324e7-S07-DC2C-outbound-v1.shortcut')==SIGNED
assert sha(P/'Notebook-QA-edd324e7-S07-DC2C-outbound-v1.unsigned.shortcut')==UNSIGNED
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
 return {n:native(n) for n in ['Notebook Notes Sync','Notebook Notes Resume','Notebook QA edd324e7 scoped manual v2','Notebook-QA-edd324e7-recover-session6D04-v5','Notebook-QA-edd324e7-scoped-materialized-v3']}
def exact_session():
 baselineFile=P/'POST-QUEUE-BASELINE.json'
 assert sha(baselineFile)=='22b9ec7ac6cc1d078c20f8404b9213636dc0963911dc227d50099a2fa37b00c8'
 proof=json.loads(baselineFile.read_text());assert proof['stableAcrossTwoReads'] and proof['exactOneOriginalUIQueuedCopy']
 baseline=proof['samples'][0]['value'];assert all(x['guardError'] is None for x in proof['samples'])
 assert baseline['sessionSHA256']==BEFORE_SESSION and baseline['stateSHA256']=='e9a7b5276efdaa8f57b5c6b3c27df5c74584368b73247ff86634313dd06ef302'
 def inventory(root):
  xs=sorted(root.rglob('*'));assert len(xs)<=1024 and all(not p.is_symlink() for p in xs)
  rows=[];total=0
  for p in xs:
   if p.is_file():
    b=p.read_bytes();total+=len(b);assert total<=8388608
    rows.append({'name':str(p.relative_to(root)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
  return rows
 fd=os.open(str(LEDGER/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  assert not (LEDGER/'session-v2.json').is_symlink() and not (LEDGER/'state.json').is_symlink()
  value=sha(LEDGER/'session-v2.json');stateSHA=sha(LEDGER/'state.json')
  assert value==BEFORE_SESSION and stateSHA==baseline['stateSHA256']
  current=json.loads((LEDGER/'state.json').read_text());assert current==baseline['state']
  assert current['outbox']==[baseline['queueOperation']] and current['unclaimedOutboxIDs']==['DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5']
  assert not current.get('outboxLeaseIDs') and not current.get('outboxClaimGeneration')
  assert all(not os.path.lexists(LEDGER/n) for n in ['pending.json','entry-window.json'])
  managed=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes')
  assert managed.is_dir() and not managed.is_symlink() and (B/'library').is_dir() and not (B/'library').is_symlink()
  assert inventory(managed)==baseline['managedFiles'] and len(baseline['managedFiles'])==8
  assert inventory(B/'library')==baseline['localFiles'] and len(baseline['localFiles'])==1
  local=baseline['localFiles'][0];assert local['bytes']==97 and local['sha256']=='3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2'
  assert (B/'library'/local['name']).read_text()==baseline['queueOperation']['markdown']
  pref=plistlib.loads(call(PRE+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],4).encode())
  config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert config==baseline['configuration'] and config['direction']=='both' and config['batchSize']==1
  return {'sha256':value,'stateSHA256':stateSHA,'configuration':config,'sameEightManagedFilesAnd97BPrivateInventory':True,'soleUnclaimedOperation':'DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5','existingLockDevInode':[os.fstat(fd).st_dev,os.fstat(fd).st_ino],'noCreateOrProductWrite':True}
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
  assert preserved['Notebook-QA-edd324e7-recover-session6D04-v5']==[{'id':'2DF95A8C-4EE3-4222-A620-746DFB2350FE','name':'Notebook-QA-edd324e7-recover-session6D04-v5','actionCount':3}]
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
  save('OPEN-INTENT.json',{'atUTC':now(),'signedSHA256':SIGNED,'path':str(P/'Notebook-QA-edd324e7-S07-DC2C-outbound-v1.shortcut'),'maximumOpen':1,'nativeRun':False})
  call(PRE+['/usr/bin/open','-a','/System/Applications/Shortcuts.app',str(P/'Notebook-QA-edd324e7-S07-DC2C-outbound-v1.shortcut')],4)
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
  assert len(found)==1 and found[0]['actionCount']==86,found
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
    point=(candidate['bounds']['X']+600,candidate['bounds']['Y']+227)
    roles=safe_point(ax,app,candidate,point)
    rows=[{'role':'AXWindow','title':NAME,'bounds':candidate['bounds'],'observation':'Original175 public blank-card point; no full86 AX scan'}]
    w=candidate
   break
  assert w is not None,{'settledExactEditor':False,'remainingSeconds':left()}
  screenshot=shot('BEFORE-COPY.png',w)
  finish('EDITOR-OBSERVATION.json',{'nativeShortcut':identity,'window':w,'AX':rows,'screenshot':screenshot,'proposedCardPoint':point,'pointRoles':roles,'noCopyYet':True})
 else:
  obs=json.loads((E/'EDITOR-OBSERVATION.json').read_text());assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-COPY.png')
  assert not (E/'COPY-INTENT.json').exists() and left()>=10
  identity=obs['nativeShortcut'];assert native(NAME)==[identity] and identity['actionCount']==86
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
  assert meta['changeCount']>before['changeCount'] and meta['types']==[TYPE] and meta['itemCount']==86,meta
  code=prefix+"if(c!=="+str(meta['changeCount'])+"||JSON.stringify(t)!=='[\"com.apple.shortcuts.action\"]'||n!==86)throw Error('Fresh owned type/count mismatch');var rows=[],total=0;for(var i=0;i<n;i++){var x=a.objectAtIndex(i);if(JSON.stringify(ObjC.deepUnwrap(x.types))!=='[\"com.apple.shortcuts.action\"]')throw Error('Item type mismatch');var d=x.dataForType('com.apple.shortcuts.action'),s=Number(d.length);total+=s;if(s<1||total>524288)throw Error('Owned86-item512KiB cap');rows.push({index:i,bytes:s,base64:ObjC.unwrap(d.base64EncodedStringWithOptions(0))});}if(Number(p.changeCount)!==c)throw Error('Clipboard changed');JSON.stringify({changeCount:c,bytes:total,items:rows});"
  data=jxa(code);actions=[];item_rows=[]
  for i,row in enumerate(data['items']):
   raw=base64.b64decode(row['base64'],validate=True);assert row['index']==i and len(raw)==row['bytes']
   p=E/('ACTION-%02d.bin'%i)
   with p.open('xb') as f:f.write(raw)
   os.chown(p,501,20);a=plistlib.loads(raw);assert isinstance(a,dict);actions.append(a);item_rows.append({'index':i,'bytes':len(raw),'sha256':sha(p)})
  assert len(actions)==86
  graph=save('CURRENT-NATIVE-GRAPH.json',{'nativeShortcut':identity,'actionCount':86,'actions':actions,'copyChangeCount':meta['changeCount'],'items':item_rows})
  expected=plistlib.loads((P/'Notebook-QA-edd324e7-S07-DC2C-outbound-v1.unsigned.shortcut').read_bytes())['WFWorkflowActions']
  # Retain the exact public per-item Copy classifications accepted for original175.
  import uuid
  classified=[];unclassified=[]
  def record(i,path,a,n,kind):classified.append({'index':i,'path':'.'.join(path),'expected':a,'native':n,'classification':kind})
  def same(a,n,i,path=()):
   if a==n:return
   if isinstance(a,dict) and isinstance(n,str) and set(a)=={'WFSerializationType','Value'} and a['WFSerializationType']=='WFTextTokenString' and isinstance(a['Value'],dict) and set(a['Value']).issubset({'string','attachmentsByRange'}) and isinstance(a['Value'].get('string'),str) and a['Value'].get('attachmentsByRange',{})=={} and a['Value']['string']==n:
    record(i,path,a,n,'exactLiteralTextTokenUnwrap');return
   if i in (25,) and path==('WFWorkflowActionParameters','AppIntentDescriptor','BundleIdentifier') and a=='com.apple.mobilenotes' and n=='com.apple.Notes':
    record(i,path,a,n,'exactKnownNotesBundlePair');return
   if isinstance(a,dict) and isinstance(n,dict):
    for k in sorted(set(a)|set(n)):
     if k not in a or k not in n:
      present=a[k] if k in a else n[k]
      if k=='attachmentsByRange' and k in a and k not in n and present=={}:record(i,path+(k,),a.get(k),n.get(k),'emptyAttachmentMapOmission');continue
      unclassified.append({'index':i,'path':'.'.join(path+(k,)),'expected':a.get(k),'native':n.get(k),'missingKey':True});continue
     if a[k]==n[k]:continue
     if k=='GroupingIdentifier' and path==('WFWorkflowActionParameters',):
      try:
       assert isinstance(a[k],str) and isinstance(n[k],str)
       uuid.UUID(a[k]);uuid.UUID(n[k])
       record(i,path+(k,),a[k],n[k],'perItemCopyGroupToken');continue
      except (ValueError,AssertionError):pass
     if k=='OutputName' and a.get('Type')==n.get('Type')=='ActionOutput' and a.get('OutputUUID')==n.get('OutputUUID') and isinstance(a.get('OutputUUID'),str) and isinstance(a[k],str) and isinstance(n[k],str):
      record(i,path+(k,),a[k],n[k],'displayNameSameOutputUUIDAndType');continue
     same(a[k],n[k],i,path+(k,))
    return
   if isinstance(a,list) and isinstance(n,list) and len(a)==len(n):
    for j,(x,y) in enumerate(zip(a,n)):same(x,y,i,path+(str(j),))
    return
   unclassified.append({'index':i,'path':'.'.join(path),'expected':a,'native':n})
  assert len(expected)==len(actions)==86
  for i,(a,n) in enumerate(zip(expected,actions)):
   assert a['WFWorkflowActionIdentifier']==n['WFWorkflowActionIdentifier']
   assert a.get('WFWorkflowActionParameters',{}).get('UUID')==n.get('WFWorkflowActionParameters',{}).get('UUID')
   assert ('UUID' in a.get('WFWorkflowActionParameters',{}))==('UUID' in n.get('WFWorkflowActionParameters',{}))
   same(a,n,i)
  qa=[i for i,a in enumerate(expected) if a['WFWorkflowActionIdentifier'].startswith('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0.')]
  assert len(qa)==4 and all(actions[i]==expected[i] for i in qa),'All4 QA route dictionaries must remain exact'
  def frames(acts):
   stack=[];out=[]
   for i,a in enumerate(acts):
    p=a.get('WFWorkflowActionParameters',{})
    if 'WFControlFlowMode' not in p:continue
    mode=p['WFControlFlowMode']
    if mode==0:stack.append({'start':i,'identifier':a['WFWorkflowActionIdentifier'],'branches':[]})
    elif mode==1:assert stack;stack[-1]['branches'].append(i)
    elif mode==2:
     assert stack;f=stack.pop();f['end']=i;out.append(f)
    else:raise AssertionError({'unknownControlMode':mode,'index':i})
   assert not stack
   return out
  sourceFrames=frames(expected);nativeFrames=frames(actions)
  assert len(sourceFrames)==18 and sourceFrames==nativeFrames
  def outputrefs(v):
   if isinstance(v,dict):
    own=[(v['Type'],v['OutputUUID'])] if v.get('Type')=='ActionOutput' and 'OutputUUID' in v else []
    return own+sum((outputrefs(x) for x in v.values()),[])
   if isinstance(v,list):return sum((outputrefs(x) for x in v),[])
   return []
  from collections import Counter
  refs=outputrefs(actions);assert Counter(refs)==Counter(outputrefs(expected))
  identifiers={a.get('WFWorkflowActionParameters',{}).get('UUID') for a in actions}
  assert all(v in identifiers for _,v in refs)
  comparison=save('CURRENT-GRAPH-COMPARISON.json',{'exactEqual':actions==expected,'knownNativeNormalizationEqual':not unclassified,'expectedUnsignedSHA256':UNSIGNED,'currentGraphSHA256':graph['sha256'],'classifiedDifferences':classified,'unclassifiedDifferences':unclassified,'all86OrderedIdentifiersAndUUIDPresenceExact':True,'all4QADictionariesExact':qa,'ordered18FramesExact':sourceFrames,'allOutputUUIDReferencesExactAndResolved':True,'claimFindCreateReadMarkerBodyACKIndices':[2,25,47,49,50,51,53],'original175ClassifierSHA256':'9253b5e66b737d008bdde369af292c15e2245b8691e50a7113eb3eed00640ae7','perItemCopyNotRoundTripSerialization':True,'neverPasteOrReimport':True})
  assert not unclassified,'New difference outside explicitly retained Copy representation classes'
  assert native(NAME)==[identity]
  before=json.loads((E/'PRE-IMPORT.json').read_text());assert old_shortcuts()==before['protectedShortcuts']
  session=exact_session();state=cg();assert state['qaAppCount']==0
  finish('IMPORT-QUALIFIED.json',{'nativeShortcut':identity,'signedSHA256':SIGNED,'unsignedSHA256':UNSIGNED,'graph':graph,'comparison':comparison,'sameSessionBytesUnchanged':session,'protectedOriginalShortcutsUnchanged':True,'current86ActionsQualified':True,'syncInvocation':'NOT_RUN','noAutomaticSuccessor':True})
except BaseException as ex:
 failure={'atUTC':now(),'mode':MODE,'type':type(ex).__name__,'message':str(ex),'remainingSeconds':left(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'ownChildrenFinished':children,'openIntentExists':(E/'OPEN-INTENT.json').exists(),'addIntentExists':(E/'ADD-INTENT.json').exists(),'copyIntentExists':(E/'COPY-INTENT.json').exists(),'noWorkflowOrAppIntent':True,'noAutomaticRetry':True}
 save(MODE.upper()+'-FAILURE.json',failure);print(json.dumps(failure,ensure_ascii=False));raise
