import pathlib,json,hashlib,datetime,time,os,sys,subprocess,signal,socket,resource,ctypes as C,base64,plistlib,fcntl,re
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
P=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/production-sync174-import-preview-source01')
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/production-sync174-import-preview-01')
NAME='Notebook Notes Sync'
PHASE='production-sync174-import-preview-01'
PREVIEW_NAME=NAME
SIGNED='13b085dce94b9f28dfe61ab432ea03b33fe6126b9049a40f95a232221e35bc1c'
UNSIGNED='b7e5eef5b83c0c0e417e520994cd321aecf37a4bbfabca77a6a04b023a9f8db6'
SOURCE='5f44ca8274feeeafa1626c044bbc18d27d31b03c57dcbad0938d5e40d36ffdff'
GRAPH='9ad6f467480d1ccb8d4aa411272ac6fc51c201748c2339a3531484842f59b2d7'
SYNC172={'id':'0E4A4ACB-0DEC-422D-89D4-149355B7B6E1','name':'Notebook Notes Sync','actionCount':172}
RESUME4={'id':'70D2FB9B-672F-4984-B00A-013F491B2AFC','name':'Notebook Notes Resume','actionCount':4}
LEDGER=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
TYPE='com.apple.shortcuts.action';MAX_BYTES=32*1024*1024;MAX_RSS=256*1024*1024
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
MODE=sys.argv[1];assert MODE in ('observe','observe-existing','close-preview','add','copy')
if MODE=='copy':
 identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
 assert identity['id'] not in (SYNC172['id'],RESUME4['id']) and identity['actionCount']==174
 NAME=identity['name']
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
assert set(auth['allowedModes'])<= {'observe','observe-existing','close-preview'}
assert MODE in auth['allowedModes'] and auth['maximumClosePreview']==1
assert auth['maxEnvelopeSeconds']==300 and auth['ownMaxNewDiskBytes']==MAX_BYTES and auth['ownMaxRSSBytes']==MAX_RSS
assert auth['osDiskReserveBytes']==4*1024**3 and auth['osRAMReserveBytes']==2*1024**3
assert auth['maximumObserveExisting']==1
assert auth['operatorSHA256']==sha(pathlib.Path(__file__)) and auth['planSHA256']==sha(E/'IMPORT-PLAN.json')
assert auth['signedSHA256']==SIGNED and auth['maximumAddShortcut']==0 and auth['maximumCopy']==0
assert auth['maximumOpen']==1 and auth['reuseExistingPreview'] is False
assert auth['rootAcceptedApplePhysicalClosure'] is True
handoff=auth['applePhysicalClosure'];assert sha(pathlib.Path(handoff['path']))==handoff['sha256']
BEFORE_SESSION=auth['notesSessionSHA256'];PROTECTED_FILES=auth['protectedNotesFiles']
assert isinstance(BEFORE_SESSION,str) and len(BEFORE_SESSION)==64 and isinstance(PROTECTED_FILES,dict) and 10<=len(PROTECTED_FILES)<=20
assert PROTECTED_FILES[str(LEDGER/'session-v2.json')]==BEFORE_SESSION and str(LEDGER/'state.json') in PROTECTED_FILES
assert sha(P/'Notebook Notes Sync.shortcut')==SIGNED
assert sha(P/'Notebook Notes Sync.unsigned.shortcut')==UNSIGNED
assert sha(P/'Notebook Notes Sync.cherri')==SOURCE and sha(P/'EXPECTED-GRAPH.json')==GRAPH
assert sha(P/'SIGNING-MANIFEST-CANONICAL.json')=='4f9e3db68635e575ff1bf4f898a099d02a14dd75a76f9f4af67d96274984298d'
manifest=json.loads((P/'SIGNING-MANIFEST-CANONICAL.json').read_text())
assert manifest['shortcutName']==PREVIEW_NAME and manifest['signedArtifactSha256']==SIGNED and manifest['unsignedPlistSha256']==UNSIGNED and manifest['sourceSha256']==SOURCE and manifest['nativeActionCount']==174
if MODE=='observe':
 assert not (E/'ENTRY.json').exists() and not (E/'OPEN-INTENT.json').exists()
 age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(auth['atUTC'])).total_seconds();assert 0<=age<=120
 start=datetime.datetime.now(datetime.timezone.utc);deadline=start+datetime.timedelta(seconds=300)
 save('ENTRY.json',{'atUTC':start.isoformat(),'deadlineUTC':deadline.isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'mode':MODE,'wholeSeconds':300,'noWorkflowOrAppIntent':True})
else:deadline=datetime.datetime.fromisoformat(json.loads((E/'ENTRY.json').read_text())['deadlineUTC'])
if MODE=='observe-existing':
 assert not (E/'OBSERVE-EXISTING-INTENT.json').exists()
 save('OBSERVE-EXISTING-INTENT.json',{'atUTC':now(),'maximumObservationContinuations':1,'maximumNewOpen':0,'originalDeadlineUTC':deadline.isoformat()})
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
 rows={n:native(n) for n in ['Notebook Notes Sync','Notebook Notes Resume','Notebook QA edd324e7 scoped manual v2','Notebook-QA-edd324e7-recover-session6D04-v5','Notebook-QA-edd324e7-scoped-materialized-v3']}
 rows[SYNC172['name']]=[r for r in rows[SYNC172['name']] if r['id']==SYNC172['id']]
 assert rows[SYNC172['name']]==[SYNC172] and rows[RESUME4['name']]==[RESUME4],'Protected production172/Resume4 identity or count changed'
 return rows
def exact_session():
 fd=os.open(str(LEDGER/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  value=sha(LEDGER/'session-v2.json');assert value==BEFORE_SESSION,value
  actual={};total=0
  for name,expected in PROTECTED_FILES.items():
   p=pathlib.Path(name);assert p.is_absolute() and str(p).startswith('/Users/m1/') and p.is_file() and not p.is_symlink() and p.stat().st_uid==501
   assert p.resolve()==p,'Protected file has a symlink ancestor'
   total+=p.stat().st_size;assert total<=16*1024*1024
   actual[name]=sha(p);assert actual[name]==expected,{'changedProtectedFile':name}
  pref=plistlib.loads(call(PRE+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],4).encode())
  configuration={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert configuration==auth['configuration'],'Existing parsed Notes configuration changed'
  return {'sha256':value,'protectedNotesFiles':actual,'configuration':configuration,'existingLockDevInode':[os.fstat(fd).st_dev,os.fstat(fd).st_ino],'noCreateOrProductWrite':True}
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
 before=json.loads((E/'PRE-IMPORT.json').read_text())
 assert old_shortcuts()==before['protectedShortcuts']
 data['protectedNotesUnchanged']=exact_session()
 data['protectedOriginal172AndResume4Unchanged']=True
 data.update({'atUTC':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'ownChildrenFinished':children,'resources':budget(),'noWorkflowRun':True,'noAppIntent':True,'noQAAppLaunch':True,'noPasteOrParameterEdit':True})
 receipt=save(name,data);print(json.dumps({'receipt':receipt,'result':data},ensure_ascii=False))
try:
 if MODE in ('observe','observe-existing'):
  assert native(PREVIEW_NAME)==[SYNC172],'A same-name successor or duplicate already exists; reconcile without another import'
  preserved=old_shortcuts();state=cg();assert state['qaAppCount']==0
  if MODE=='observe':
   pressure=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
   disk=int(call(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
   memory=call(['/usr/bin/memory_pressure','-Q']);percent=int(re.search(r'free percentage:\s*(\d+)%',memory).group(1))
   physical=int(call(['/usr/sbin/sysctl','-n','hw.memsize']))
   save('PREFLIGHT-CAPACITY.json',{'atUTC':now(),'pressure':pressure,'freeDiskBytes':disk,'estimatedFreeRAMBytes':physical*percent//100,'requiredDiskBytes':auth['osDiskReserveBytes']+auth['peerFutureNewDiskBytes']+MAX_BYTES,'requiredRAMBytes':auth['osRAMReserveBytes']+auth['peerFutureRAMBytes']+MAX_RSS,'originalNormalPressureGate':1})
   assert pressure==1 and disk>=auth['osDiskReserveBytes']+auth['peerFutureNewDiskBytes']+MAX_BYTES
   assert physical*percent//100>=auth['osRAMReserveBytes']+auth['peerFutureRAMBytes']+MAX_RSS
   save('PRE-IMPORT.json',{'atUTC':now(),'protectedShortcuts':preserved,'CG':state,'session':exact_session(),'sameNameBefore':native(PREVIEW_NAME),'pressure':pressure,'freeDiskBytes':disk,'estimatedFreeRAMBytes':physical*percent//100})
   save('OPEN-INTENT.json',{'atUTC':now(),'signedSHA256':SIGNED,'path':str(P/'Notebook Notes Sync.shortcut'),'maximumOpen':1,'nativeRun':False})
   call(PRE+['/usr/bin/open','-a','/System/Applications/Shortcuts.app',str(P/'Notebook Notes Sync.shortcut')],4)
  else:
   assert (E/'OPEN-INTENT.json').exists() and not (E/'IMPORT-OBSERVATION.json').exists()
   assert not (E/'ADD-INTENT.json').exists()
   assert old_shortcuts()==json.loads((E/'PRE-IMPORT.json').read_text())['protectedShortcuts']
   exact_session()
  oldnums={w['number'] for w in json.loads((E/'PRE-IMPORT.json').read_text())['CG']['windows']}
  candidates=[]
  for _ in range(8):
   state=cg();candidates=[w for w in state['windows'] if w['owner']=='Shortcuts' and w['onScreen'] and w['number'] not in oldnums and w['layer']==0]
   if candidates:break
   time.sleep(min(.15,max(0,left()-2)))
  assert len(candidates)==1,{'newImportWindows':candidates,'oneOpenAlreadyIssued':True,'nextAllowedMode':'observe-existing only within the same original deadline; no repeated Open'}
  w=candidates[0];process_identity(w['pid']);exact_window(w);local_end=time.monotonic()+8
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   buttons=[r for r in rows if r['role']=='AXButton']
   assert PREVIEW_NAME in ts,{'text':ts,'canonicalPreviewNameMissing':True}
  screenshot=shot('BEFORE-ADD.png',w)
  finish('IMPORT-OBSERVATION.json',{'window':w,'AX':rows,'text':ts,'screenshot':screenshot,'nativeNameCountBefore':1,'protectedSync172':SYNC172,'signedSHA256':SIGNED,'observedButtons':buttons,'maximumAddShortcut':1,'addDisposition':'NOT_AUTHORIZED_BY_GENERIC_ADD_LABEL','nonReplacingAddProof':'Requires independent hash-bound root review of actual public non-replacing separate-identity evidence; no proof is prepared or inferred','noNewImportYet':True})
 elif MODE=='close-preview':
  obs=json.loads((E/'IMPORT-OBSERVATION.json').read_text())
  assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-ADD.png')
  assert obs['signedSHA256']==SIGNED and not (E/'ADD-INTENT.json').exists()
  assert not (E/'CLOSE-PREVIEW-INTENT.json').exists() and left()>=120
  assert native(PREVIEW_NAME)==[SYNC172]
  assert old_shortcuts()==json.loads((E/'PRE-IMPORT.json').read_text())['protectedShortcuts']
  exact_session()
  w=obs['window'];process_identity(w['pid']);exact_window(w);local_end=time.monotonic()+8
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   assert ts==obs['text'] and PREVIEW_NAME in ts,'Preview changed; no closing input'
   cancels=[node for row,node in zip(rows,nodes) if row['role']=='AXButton' and 'Cancel' in [row.get('title'),row.get('description'),row.get('value')]]
   assert len(cancels)<=1,'Ambiguous owned Cancel buttons'
   if cancels:
    button=cancels[0];method='observed owned Cancel'
   else:
    button=ax.copy(win,'AXCloseButton')
    assert ax.text(button,'AXRole')=='AXButton' and optional(ax,button,'AXSubrole')=='AXCloseButton'
    method='owned window AXCloseButton'
   save('CLOSE-PREVIEW-INTENT.json',{'atUTC':now(),'window':w,'reviewedImageSHA256':sys.argv[2],'observationSHA256':sha(E/'IMPORT-OBSERVATION.json'),'signedSHA256':SIGNED,'method':method,'maximumInputs':1,'noGlobalKeyboardOrAppTermination':True})
   err=press(ax,button)
   save('CLOSE-PREVIEW-ACTION.json',{'atUTC':now(),'AXError':err,'method':method,'noRetry':True})
  samples=[]
  for _ in range(8):
   state=cg();present=[v for v in state['windows'] if v['number']==w['number'] and v['pid']==w['pid']]
   samples.append({'atUTC':now(),'ownedPreviewWindows':present,'qaAppCount':state['qaAppCount']})
   assert state['qaAppCount']==0
   if len(samples)>=2 and not samples[-1]['ownedPreviewWindows'] and not samples[-2]['ownedPreviewWindows']:break
   time.sleep(min(.2,max(0,left()-2)))
  closed=len(samples)>=2 and not samples[-1]['ownedPreviewWindows'] and not samples[-2]['ownedPreviewWindows']
  finish('CLOSE-PREVIEW-RESULT.json',{'window':w,'method':method,'AXError':err,'ownedPreviewAbsentTwice':closed,'samples':samples,'outcome':'OWNED_PREVIEW_CLOSED' if closed else 'CLOSE_OUTCOME_UNRESOLVED','noNewShortcutImported':native(PREVIEW_NAME)==[SYNC172],'noGlobalCmdWOrTermination':True,'noAutomaticRetry':True})
  assert closed,'Exact owned preview closure not established; preserve and reconcile, do not repeat input'
 elif MODE=='add':
  obs=json.loads((E/'IMPORT-OBSERVATION.json').read_text());assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-ADD.png')
  proofpath=E/'NONREPLACING-ADD-PROOF.json';proof=json.loads(proofpath.read_text())
  assert proof['rootConversation']==auth['rootConversation'] and proof['reviewedByRoot'] is True
  assert proof['observationSHA256']==sha(E/'IMPORT-OBSERVATION.json') and proof['screenshotSHA256']==sys.argv[2]
  assert proof['disposition']=='EXPLICIT_NON_REPLACING_SEPARATE_IDENTITY' and proof['preserveOriginalUUIDs']==[SYNC172['id'],RESUME4['id']]
  label=proof['exactObservedButtonLabel'];quote=proof['exactObservedSeparateIdentityEvidence'];proposed_name=proof['exactObservedProposedNativeName']
  assert isinstance(label,str) and label and not any(x in label.lower() for x in ('replace','run','delete','remove'))
  assert isinstance(quote,str) and quote in obs['text'] and quote not in (PREVIEW_NAME,'Add Shortcut','Cancel')
  assert isinstance(proposed_name,str) and proposed_name and proposed_name in obs['text']
  assert not (E/'ADD-INTENT.json').exists() and native(PREVIEW_NAME)==[SYNC172] and left()>=18
  if proposed_name!=PREVIEW_NAME:assert native(proposed_name)==[]
  assert old_shortcuts()==json.loads((E/'PRE-IMPORT.json').read_text())['protectedShortcuts']
  exact_session()
  w=obs['window'];exact_window(w);process_identity(w['pid']);local_end=time.monotonic()+6
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   assert PREVIEW_NAME in ts and ts==obs['text'] and quote in ts and proposed_name in ts
   buttons=[node for row,node in zip(rows,nodes) if row['role']=='AXButton' and label in [row.get('title'),row.get('description'),row.get('value')]]
   assert len(buttons)==1
   save('ADD-INTENT.json',{'atUTC':now(),'reviewedImageSHA256':sys.argv[2],'nonReplacingProofSHA256':sha(proofpath),'window':w,'observedButtonLabel':label,'proposedNativeName':proposed_name,'signedSHA256':SIGNED,'maximumInputs':1,'noReplace':True})
   err=press(ax,buttons[0]);save('ADD-RESULT.json',{'atUTC':now(),'AXError':err,'noRetry':True});assert err==0
  found=[]
  for _ in range(8):
   found=[v for v in native(proposed_name) if v['id'] not in (SYNC172['id'],RESUME4['id'])]
   if found:break
   time.sleep(min(.15,max(0,left()-2)))
  assert old_shortcuts()==json.loads((E/'PRE-IMPORT.json').read_text())['protectedShortcuts']
  if not found:
   finish('ADD-OUTCOME-UNRESOLVED.json',{'CG':cg(),'nativeCandidates':found,'outcome':'NO_NEW_IDENTITY_OBSERVED_YET','noAutomaticAddOrReplaceOrRetry':True})
   raise SystemExit(0)
  assert len(found)==1 and found[0]['actionCount']==174,found
  identity=found[0];NAME=identity['name'];save('NATIVE-IMPORTED-IDENTITY.json',{'atUTC':now(),'nativeShortcut':identity,'signedSHA256':SIGNED,'canonicalPreviewName':PREVIEW_NAME,'actualImportedNameEqualsCanonical':NAME==PREVIEW_NAME,'noWorkflowRun':True})
  if native(NAME)!=[identity]:
   finish('IMPORT-SEPARATE-IDENTITY-VIEW-PENDING.json',{'nativeShortcut':identity,'outcome':'NEW174_AND_ORIGINAL172_BOTH_PRESERVED_BUT_NAME_NOT_UNIQUE','noAmbiguousViewByName':True,'noCopy':True,'noWorkflowRun':True})
   raise SystemExit(0)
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
    rows=[{'role':'AXWindow','title':NAME,'bounds':candidate['bounds'],'observation':'Original175 public blank-card point; no full174 AX scan'}]
    w=candidate
   break
  assert w is not None,{'settledExactEditor':False,'remainingSeconds':left()}
  screenshot=shot('BEFORE-COPY.png',w)
  finish('EDITOR-OBSERVATION.json',{'nativeShortcut':identity,'window':w,'AX':rows,'screenshot':screenshot,'proposedCardPoint':point,'pointRoles':roles,'noCopyYet':True})
 else:
  obs=json.loads((E/'EDITOR-OBSERVATION.json').read_text());assert sys.argv[2]==obs['screenshot']['sha256']==sha(E/'BEFORE-COPY.png')
  assert not (E/'COPY-INTENT.json').exists() and left()>=10
  identity=obs['nativeShortcut'];assert native(NAME)==[identity] and identity['actionCount']==174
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
  assert meta['changeCount']>before['changeCount'] and meta['types']==[TYPE] and meta['itemCount']==174,meta
  code=prefix+"if(c!=="+str(meta['changeCount'])+"||JSON.stringify(t)!=='[\"com.apple.shortcuts.action\"]'||n!==174)throw Error('Fresh owned type/count mismatch');var rows=[],total=0;for(var i=0;i<n;i++){var x=a.objectAtIndex(i);if(JSON.stringify(ObjC.deepUnwrap(x.types))!=='[\"com.apple.shortcuts.action\"]')throw Error('Item type mismatch');var d=x.dataForType('com.apple.shortcuts.action'),s=Number(d.length);total+=s;if(s<1||total>524288)throw Error('Owned174-item512KiB cap');rows.push({index:i,bytes:s,base64:ObjC.unwrap(d.base64EncodedStringWithOptions(0))});}if(Number(p.changeCount)!==c)throw Error('Clipboard changed');JSON.stringify({changeCount:c,bytes:total,items:rows});"
  data=jxa(code);actions=[];item_rows=[]
  for i,row in enumerate(data['items']):
   raw=base64.b64decode(row['base64'],validate=True);assert row['index']==i and len(raw)==row['bytes']
   p=E/('ACTION-%02d.bin'%i)
   with p.open('xb') as f:f.write(raw)
   os.chown(p,501,20);a=plistlib.loads(raw);assert isinstance(a,dict);actions.append(a);item_rows.append({'index':i,'bytes':len(raw),'sha256':sha(p)})
  assert len(actions)==174
  graph=save('CURRENT-NATIVE-GRAPH.json',{'nativeShortcut':identity,'actionCount':174,'actions':actions,'copyChangeCount':meta['changeCount'],'items':item_rows})
  expected=plistlib.loads((P/'Notebook Notes Sync.unsigned.shortcut').read_bytes())['WFWorkflowActions']
  # Retain the exact public per-item Copy classifications accepted for original175.
  import uuid
  classified=[];unclassified=[]
  def record(i,path,a,n,kind):classified.append({'index':i,'path':'.'.join(path),'expected':a,'native':n,'classification':kind})
  def same(a,n,i,path=()):
   if a==n:return
   if isinstance(a,dict) and isinstance(n,str) and set(a)=={'WFSerializationType','Value'} and a['WFSerializationType']=='WFTextTokenString' and isinstance(a['Value'],dict) and set(a['Value']).issubset({'string','attachmentsByRange'}) and isinstance(a['Value'].get('string'),str) and a['Value'].get('attachmentsByRange',{})=={} and a['Value']['string']==n:
    record(i,path,a,n,'exactLiteralTextTokenUnwrap');return
   if i in (37,78) and path==('WFWorkflowActionParameters','AppIntentDescriptor','BundleIdentifier') and a=='com.apple.mobilenotes' and n=='com.apple.Notes':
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
  assert len(expected)==len(actions)==174
  for i,(a,n) in enumerate(zip(expected,actions)):
   assert a['WFWorkflowActionIdentifier']==n['WFWorkflowActionIdentifier']
   assert a.get('WFWorkflowActionParameters',{}).get('UUID')==n.get('WFWorkflowActionParameters',{}).get('UUID')
   assert ('UUID' in a.get('WFWorkflowActionParameters',{}))==('UUID' in n.get('WFWorkflowActionParameters',{}))
   same(a,n,i)
  production=[i for i,a in enumerate(expected) if a['WFWorkflowActionIdentifier'].startswith('com.davidpovarsky.NotebookHebrew.')]
  assert production==[17,36,45,52,57,94,105,121,138,161,164,165,167,171]
  assert all(actions[i]==expected[i] for i in production),'All14 production route dictionaries must remain exact'
  assert all(actions[i]==expected[i] for i in (156,157,159)),'Encode/Decode/full SetName must match the proved native carrier exactly'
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
  assert len(sourceFrames)==36 and sourceFrames==nativeFrames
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
  comparison=save('CURRENT-GRAPH-COMPARISON.json',{'exactEqual':actions==expected,'knownNativeNormalizationEqual':not unclassified,'expectedUnsignedSHA256':UNSIGNED,'currentGraphSHA256':graph['sha256'],'classifiedDifferences':classified,'unclassifiedDifferences':unclassified,'all174OrderedIdentifiersAndUUIDPresenceExact':True,'all14ProductionDictionariesExact':production,'ordered36FramesExact':sourceFrames,'allOutputUUIDReferencesExactAndResolved':True,'newEncodeDecodeAndSetNameIndices':[156,157,159],'original175ClassifierSHA256':'9253b5e66b737d008bdde369af292c15e2245b8691e50a7113eb3eed00640ae7','perItemCopyNotRoundTripSerialization':True,'neverPasteOrReimport':True})
  assert not unclassified,'New difference outside explicitly retained Copy representation classes'
  assert native(NAME)==[identity]
  before=json.loads((E/'PRE-IMPORT.json').read_text());assert old_shortcuts()==before['protectedShortcuts']
  session=exact_session();state=cg();assert state['qaAppCount']==0
  finish('IMPORT-QUALIFIED.json',{'nativeShortcut':identity,'signedSHA256':SIGNED,'unsignedSHA256':UNSIGNED,'graph':graph,'comparison':comparison,'sameSessionBytesUnchanged':session,'protectedOriginalShortcutsUnchanged':True,'current174ActionsQualified':True,'syncInvocation':'NOT_RUN','noAutomaticSuccessor':True})
except SystemExit:
 raise
except BaseException as ex:
 failure={'atUTC':now(),'mode':MODE,'type':type(ex).__name__,'message':str(ex),'remainingSeconds':left(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'ownChildrenFinished':children,'openIntentExists':(E/'OPEN-INTENT.json').exists(),'addIntentExists':(E/'ADD-INTENT.json').exists(),'copyIntentExists':(E/'COPY-INTENT.json').exists(),'noWorkflowOrAppIntent':True,'noAutomaticRetry':True}
 save(MODE.upper()+'-FAILURE.json',failure);print(json.dumps(failure,ensure_ascii=False));raise
