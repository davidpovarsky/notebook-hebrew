import pathlib,json,hashlib,os,subprocess,time,datetime,selectors,signal
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-01')
D=E/'OWNED-REQUEST-LOG-02';assert not D.exists()
start=time.monotonic();whole=30;limit=16*1024*1024;children=[]
def left():return whole-(time.monotonic()-start)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
D.mkdir();os.chown(D,501,20)
def put(n,v):
 p=D/n;b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':h(p),'bytes':len(b)}
def run(argv,timeout=3,ok=(0,)):
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=min(timeout,left()-1))
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise
 assert p.returncode in ok,(p.returncode,e);return o
assert run(['/bin/ps','-p','38950','-o','uid=,comm=']).strip().split(None,1)==['501','/System/Library/CoreServices/UserNotificationCenter.app/Contents/MacOS/UserNotificationCenter']
known=run(['/bin/ps','-p','65865,65823','-o','uid=,pid=,ppid=,pgid=,comm='],ok=(0,1)).strip()
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
cg="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return Number(w.kCGWindowOwnerPID)===38950;}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
meta=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',cg]))
helper=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py')
assert h(helper)=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
ns={};exec(helper.read_text().split('assert socket.gethostname()')[0],ns,ns)
def txt(ax,n,key):
 try:return ax.text(n,key)
 except AssertionError:return None
def scan(ax,n,path=(),rows=None):
 if rows is None:rows=[]
 assert len(rows)<64 and len(path)<=8
 role=ax.text(n,'AXRole');r={'path':list(path),'role':role}
 for k in ['AXSubrole','AXTitle','AXDescription','AXIdentifier']:r[k]=txt(ax,n,k)
 if role!='AXSecureTextField' and role in ('AXStaticText','AXButton','AXTextField'):r['AXValue']=txt(ax,n,'AXValue')
 try:r['AXEnabled']=ax.boolean(n,'AXEnabled')
 except AssertionError:r['AXEnabled']=None
 try:r['bounds']=ax.geometry(n)
 except AssertionError:pass
 rows.append(r)
 if role!='AXSecureTextField':
  try:cs=ax.array(n,'AXChildren')
  except AssertionError:cs=[]
  for i,c in enumerate(cs):scan(ax,c,path+(i,),rows)
 return rows
observed=[]
with ns['NativeAX'](lambda:min(5,left()-1))as ax:
 app=ax.application(38950);wins=ax.array(app,'AXWindows')
 for w in meta['windows']:
  if w['number']!=5933:continue
  matches=[n for n in wins if ax.geometry(n)==w['bounds']]
  observed.append({'CG':w,'matchingAXWindows':len(matches),'AX':scan(ax,matches[0])if len(matches)==1 else[]})
snapshot=put('CURRENT-WINDOW.json',{'atUTC':now(),'globalFrontmostPID':meta['frontmostPID'],'notificationWindows':meta['windows'],'observedExactOldWindow':observed,'originalRequestProcessRows':known,'exactOldRequesterAndResponsibleAbsent':not known,'noInput':True,'noSecureValueRead':True,'helperSHA256':h(helper),'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children[:]})
end=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S+0000')
predicate='(process == "tccd" OR process == "UserNotificationCenter") AND (eventMessage CONTAINS "AppleEvents" OR eventMessage CONTAINS "Notes" OR eventMessage CONTAINS "sshd-keygen-wrapper")'
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 18:22:45+0000','--end',end,'--info','--debug','--predicate',predicate]
entry=put('ENTRY.json',{'atUTC':now(),'PID':os.getpid(),'PGID':os.getpgrp(),'wholeSeconds':30,'maximumOutputBytes':limit,'maximumRSSForecastBytes':268435456,'argv':argv,'readOnly':True,'noAppleEventsNoTCCDatabaseNoGUIInput':True,'windowSnapshot':snapshot})
assert left()>10
proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);children.append(proc.pid)
child=put('PROCESS.json',{'atUTC':now(),'PID':proc.pid,'PGID':proc.pid,'startNewSession':True,'argv':argv})
sel=selectors.DefaultSelector();sel.register(proc.stdout,selectors.EVENT_READ,'stdout');sel.register(proc.stderr,selectors.EVENT_READ,'stderr')
outputs={'stdout':D/'RAW.json','stderr':D/'STDERR.txt'};handles={k:p.open('xb')for k,p in outputs.items()}
total=0;reason='NATURAL_EXIT';signals=[];log_start=time.monotonic()
try:
 while sel.get_map():
  remaining=min(8-(time.monotonic()-log_start),left()-3)
  if remaining<=0:reason='LOG_READ_TIMEOUT';break
  for key,_ in sel.select(min(.2,remaining)):
   data=os.read(key.fileobj.fileno(),min(65536,limit-total+1))
   if not data:sel.unregister(key.fileobj);continue
   room=limit-total
   if len(data)>room:handles[key.data].write(data[:room]);total+=room;reason='OUTPUT_LIMIT_16_MIB';break
   handles[key.data].write(data);total+=len(data)
  if reason!='NATURAL_EXIT':break
finally:
 if proc.poll()is None:
  try:os.killpg(proc.pid,signal.SIGTERM);signals.append({'PGID':proc.pid,'signal':'SIGTERM','atUTC':now()})
  except ProcessLookupError:pass
  try:proc.wait(timeout=1)
  except subprocess.TimeoutExpired:
   try:os.killpg(proc.pid,signal.SIGKILL);signals.append({'PGID':proc.pid,'signal':'SIGKILL','atUTC':now()})
   except ProcessLookupError:pass
   proc.wait(timeout=1)
 else:proc.wait(timeout=1)
 for f in handles.values():f.flush();os.fsync(f.fileno());f.close()
 sel.close()
 for p in outputs.values():os.chown(p,501,20)
raw=outputs['stdout'].read_bytes();parsed=None;parseError=None
try:parsed=json.loads(raw)
except Exception as ex:parseError=repr(ex)
events=[]
if isinstance(parsed,list):
 for i,r in enumerate(parsed):
  if isinstance(r,dict):events.append({'rawIndex':i,**{k:r.get(k)for k in ['timestamp','processID','processImagePath','subsystem','category','eventMessage']}})
selection=put('SELECTION.json',{'atUTC':now(),'rawSHA256':h(outputs['stdout']),'events':events,'eventCount':len(events)})
prompts=[r for r in events if 'Prompting for access' in (r.get('eventMessage')or'') and 'Notes' in (r.get('eventMessage')or'')]
notes_requests=[r for r in events if 'AppleEvents' in(r.get('eventMessage')or'')]
receipt=put('RESULT.json',{'atUTC':now(),'entry':entry,'process':child,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'argv':argv,'exitCode':proc.returncode,'reason':reason,'elapsedSeconds':round(time.monotonic()-start,3),'raw':{'path':str(outputs['stdout']),'sha256':h(outputs['stdout']),'bytes':len(raw)},'stderr':{'path':str(outputs['stderr']),'sha256':h(outputs['stderr']),'bytes':outputs['stderr'].stat().st_size},'outputTruncated':reason=='OUTPUT_LIMIT_16_MIB','parseError':parseError,'signals':signals,'windowSnapshot':snapshot,'noApplicationNotesOrGUIInput':True,'noTCCDatabaseAccess':True,'explicitNotesPrompts':prompts,'explicitAppleEventsRows':notes_requests,'laterForeignPendingRequestsNotAutomaticallyInferredAbsent':True})
print(json.dumps({'receipt':receipt,'selection':selection,'windowSnapshot':snapshot,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'eventCount':len(events),'explicitNotesPrompts':prompts,'explicitAppleEventsRows':notes_requests,'currentWindow':{'frontmost':meta['frontmostPID'],'windows':meta['windows'],'observed':observed,'requestRows':known},'readOnly':True},ensure_ascii=False))
