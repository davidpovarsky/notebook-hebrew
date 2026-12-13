import pathlib,json,hashlib,os,subprocess,time,datetime,signal,collections
start=time.monotonic();deadline=start+30;children=[]
BASE=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
OLD=BASE/'notes-evidence/qa-s07-outbound-claim-recovery-01';E=BASE/'notes-evidence/qa-s07-ssh-notes-request-cancel-01'
assert not E.exists()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T19:10:00+00:00')
E.mkdir();os.chown(E,501,20)
def left():return deadline-time.monotonic()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v):
 p=E/n;b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':len(b)}
def run(argv,timeout=3,ok=(0,)):
 assert left()>1
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=min(timeout,left()-.5))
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
entry=put('ENTRY.json',{'atUTC':now(),'PID':os.getpid(),'PGID':os.getpgrp(),'wholeSeconds':30,'maxNewBytes':16777216,'maxRAMForecastBytes':268435456,'rootAuthorization':'One stale own SSH Notes request cancellation; startBy2026-12-11T19:10:00Z. Same38950/5933, Don’t Allow only, max1input; no successor.','originRequestPID':65865,'originResponsiblePID':65823,'historicalDialogAXSHA256':'155eeeda24f1b5de6a9e3436276a6e845a5ff0b09d0099d6c2ddf6cc7b3aa0f1','historicalImageSHA256':'d2d33b0c386f363d6ee82fb8671506eebb8b573c876ef355679a67522a419b00','latestReadOnlyWindowSHA256':'4e44e4464f4fb16a2a32cbcc1262b656d6d70e0fea1b75781c5127771ad51c0f','historicalLogQualificationNotUniversalQueueCensus':True})
result={'status':'REFUSED_BEFORE_INPUT','inputCount':0,'error':None}
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
TEXT='“sshd-keygen-wrapper” wants access to control “Notes”. Allowing control will provide access to documents and data in “Notes”, and to perform actions within that app.'
EXPECTED={'number':5933,'pid':38950,'owner':'UserNotificationCenter','name':'','layer':8,'bounds':{'X':830,'Height':256,'Y':189,'Width':260}}
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:Number(w.kCGWindowOwnerPID)===38950?(w.kCGWindowName||''):'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
try:
 assert sha(OLD/'PHYSICAL-CLOSURE.json')=='656ac558d919c0626f91e4553d9c12ad5619645932275ddd6b41dcc9ad6e7249'
 assert sha(OLD/'LOCKED-OUTGOING-RECOVERY.json')=='a11c9c079a8550fd75f419589bab3f67027c87fad3bebca72c15749e8c970c64'
 assert sha(OLD/'OWNED-REQUEST-LOG-02/PHYSICAL-CLOSURE.json')=='81e4023698667f49b2cf2d2da71ea09467824d11300c9c2956413ec93ff41883'
 plan=json.loads((OLD/'UI-PLAN.json').read_text())
 fences=OLD/'S07-STATE-FENCES.py';assert sha(fences)=='8a0a3326fb6b34258756341f47f47b995f67c959e32271b07b34def071795600'
 state_ns={};exec(compile(fences.read_text(),str(fences),'exec'),state_ns,state_ns)
 before=state_ns['inspect_s07'](OLD,plan,run);assert before['outgoingLeaseState']=='CLAIMED'
 assert before['stateSHA256']=='1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b'
 put('LOCKED-BEFORE.json',before)
 assert run(['/bin/ps','-p','38950','-o','uid=,comm=']).strip().split(None,1)==['501','/System/Library/CoreServices/UserNotificationCenter.app/Contents/MacOS/UserNotificationCenter']
 absent=run(['/bin/ps','-p','65865,65823','-o','uid=,pid=,ppid=,pgid=,comm='],ok=(0,1)).strip();assert not absent,'Original requester/responsible no longer absent'
 helper=pathlib.Path(plan['nativeHelper']['macPath']);assert sha(helper)=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
 ns={};exec(helper.read_text().split('assert socket.gethostname()')[0],ns,ns)
 def txt(ax,n,k):
  try:return ax.text(n,k)
  except AssertionError:return None
 def scan(ax,n,path=(),rows=None):
  if rows is None:rows=[]
  assert len(rows)<64 and len(path)<=8
  role=ax.text(n,'AXRole');v={'path':list(path),'role':role}
  for k in ['AXSubrole','AXTitle','AXDescription','AXIdentifier']:v[k]=txt(ax,n,k)
  if role!='AXSecureTextField'and role in ('AXStaticText','AXButton','AXTextField'):v['AXValue']=txt(ax,n,'AXValue')
  try:v['AXEnabled']=ax.boolean(n,'AXEnabled')
  except AssertionError:v['AXEnabled']=None
  try:v['bounds']=ax.geometry(n)
  except AssertionError:pass
  rows.append(v)
  if role!='AXSecureTextField':
   try:cs=ax.array(n,'AXChildren')
   except AssertionError:cs=[]
   for i,c in enumerate(cs):scan(ax,c,path+(i,),rows)
  return rows
 with ns['NativeAX'](lambda:min(4,left()-.5))as ax:
  app=ax.application(38950)
  def exact():
   cg=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG],3))
   wins=[w for w in cg['windows']if w['pid']==38950];assert wins==[EXPECTED]and cg['frontmostPID']==38950,{'windows':wins,'frontmost':cg['frontmostPID']}
   aw=ax.array(app,'AXWindows');matches=[n for n in aw if ax.geometry(n)==EXPECTED['bounds']];assert len(matches)==1
   win=matches[0];assert ax.text(win,'AXRole')=='AXWindow'and ax.text(win,'AXSubrole')=='AXSystemDialog'
   rows=scan(ax,win)
   assert collections.Counter(r.get('AXValue')for r in rows if r['role']=='AXStaticText')==collections.Counter([TEXT,''])
   buttons=ax.array(win,'AXChildren');targets=[n for n in buttons if txt(ax,n,'AXIdentifier')=='action-button-2']
   assert len(targets)==1;node=targets[0]
   assert ax.text(node,'AXRole')=='AXButton'and ax.text(node,'AXTitle')=='Don’t Allow'and ax.boolean(node,'AXEnabled')is True
   assert ax.geometry(node)=={'X':845.0,'Y':400.0,'Width':112.0,'Height':30.0}
   return cg,win,node,rows
  cg,win,node,rows=exact()
  image=E/'BEFORE.png';run(PRE+['/usr/sbin/screencapture','-x','-o','-l','5933',str(image)],3);assert image.stat().st_size<=2097152;os.chown(image,501,20)
  before_ui=put('BEFORE-AX.json',{'atUTC':now(),'CG':EXPECTED,'frontmostPID':38950,'AX':rows,'imageSHA256':sha(image),'imageBytes':image.stat().st_size,'originalRequestProcessesAbsent':True})
  cg2,win2,node2,rows2=exact();assert rows2==rows
  assert not run(['/bin/ps','-p','65865,65823','-o','uid=,pid=,ppid=,pgid=,comm='],ok=(0,1)).strip()
  assert left()>8 and not(E/'ACTION-INTENT.json').exists()
  intent=put('ACTION-INTENT.json',{'atUTC':now(),'inputNumber':1,'maximumInputs':1,'action':'AXPress','targetPID':38950,'targetWindow':5933,'targetRole':'AXButton','targetIdentifier':'action-button-2','targetTitle':'Don’t Allow','before':before_ui,'remainingSeconds':left(),'noAllowFallback':True,'requesterAndResponsibleAbsentImmediatelyBeforeAction':True})
  assert left()>5;ax.limit(node2);code=ax.a.AXUIElementPerformAction(node2,ax.string('AXPress'))
  result['inputCount']=1
  put('ACTION-RESULT.json',{'atUTC':now(),'AXError':int(code),'intent':intent,'inputCount':1,'noRetryRegardlessOfOutcome':True})
  assert code==0,code
  samples=[]
  for i in range(3):
   aftercg=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG],3))
   notif=[w for w in aftercg['windows']if w['pid']==38950]
   samples.append({'atUTC':now(),'frontmostPID':aftercg['frontmostPID'],'notificationWindows':notif})
   if not any(w['number']==5933 for w in notif):break
   assert left()>4
   time.sleep(.15)
  assert not any(w['number']==5933 for w in notif),'Original dialog still present; no second input'
  after_ax=[]
  for n in ax.array(app,'AXWindows'):
   after_ax.append(scan(ax,n))
  def overlaps(b):
   return b['X']<1090 and b['X']+b['Width']>830 and b['Y']<445 and b['Y']+b['Height']>189
  secure=[w for w in aftercg['windows']if any(x in w['owner']for x in ['LocalAuthentication','SecurityAgent','loginwindow'])and overlaps(w['bounds'])]
  assert not secure,'Do not capture a secure dialog that replaced the original'
  after_image=E/'AFTER-OLD-REGION.png';run(PRE+['/usr/sbin/screencapture','-x','-R','830,189,260,256',str(after_image)],3);assert after_image.stat().st_size<=2097152;os.chown(after_image,501,20)
  put('AFTER-AX.json',{'atUTC':now(),'samples':samples,'remainingNotificationAX':after_ax,'oldWindowAbsent':True,'imageSHA256':sha(after_image),'imageBytes':after_image.stat().st_size,'imageScope':'Only the exact former dialog rectangle; no input or secure field read','differentDialogUntouched':bool(notif)})
 after=state_ns['inspect_s07'](OLD,plan,run);put('LOCKED-AFTER.json',after)
 def no_time(v):
  if isinstance(v,dict):return{k:no_time(x)for k,x in v.items()if k!='atUTC'}
  if isinstance(v,list):return[no_time(x)for x in v]
  return v
 assert no_time(after)==no_time(before)
 result.update(status='OWN_REQUEST_CANCELLED',oldDialogAbsent=True,protectedStateUnchanged=True,claimStillPresent=True)
except Exception as ex:
 result['error']=repr(ex)
 if result['inputCount']:result['status']='POST_INPUT_QUALIFICATION_FAILED_NO_RETRY'
finally:
 result.update(atUTC=now(),entry=entry,operatorPID=os.getpid(),operatorPGID=os.getpgrp(),finishedHelperPIDs=children,elapsedSeconds=round(time.monotonic()-start,3),noShortcutOrNotesInvocation=True,noTCCDatabaseAccess=True,noSettingsOrConsumerSuccessor=True)
 receipt=put('RESULT.json',result)
 print(json.dumps({'receipt':receipt,'result':result},ensure_ascii=False),flush=True)
