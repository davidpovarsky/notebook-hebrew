import pathlib,json,hashlib,os,subprocess,time,datetime,ctypes as C
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-ssh-notes-request-cancel-01')
start=time.monotonic();children=[]
def left():return 12-(time.monotonic()-start)
def run(a):
 p=subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=min(3,left()))
 except subprocess.TimeoutExpired:
  import signal
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  p.communicate(timeout=.5);raise
 assert p.returncode==0,(p.returncode,e);return o
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
cg="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
meta=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',cg]))
helper=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py')
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
ns={};exec(helper.read_text().split('assert socket.gethostname()')[0],ns,ns)
path=[];owner=None
with ns['NativeAX'](lambda:min(4,left()))as ax:
 a=ax.a;a.AXUIElementCreateSystemWide.argtypes=[];a.AXUIElementCreateSystemWide.restype=C.c_void_p
 a.AXUIElementCopyElementAtPosition.argtypes=[C.c_void_p,C.c_float,C.c_float,C.POINTER(C.c_void_p)];a.AXUIElementCopyElementAtPosition.restype=C.c_int
 a.AXUIElementGetPid.argtypes=[C.c_void_p,C.POINTER(C.c_int)];a.AXUIElementGetPid.restype=C.c_int
 system=a.AXUIElementCreateSystemWide();hit=C.c_void_p()
 try:
  ax.limit(system);err=a.AXUIElementCopyElementAtPosition(system,960,300,C.byref(hit));assert err==0,err
  pid=C.c_int();assert a.AXUIElementGetPid(hit,C.byref(pid))==0;owner=pid.value
  node=hit.value
  for depth in range(12):
   role=ax.text(node,'AXRole');row={'depth':depth,'role':role}
   for key in ['AXSubrole','AXTitle','AXDescription']:
    try:row[key]=ax.text(node,key)
    except AssertionError:row[key]=None
   try:row['bounds']=ax.geometry(node)
   except AssertionError:pass
   path.append(row)
   if role=='AXWindow':break
   node=ax.copy(node,'AXParent')
 finally:
  if hit.value:ax.f.CFRelease(hit)
  ax.f.CFRelease(system)
assert owner and owner>0
process=run(['/bin/ps','-p',str(owner),'-o','uid=,pid=,ppid=,pgid=,comm=']).strip()
wins=[w for w in meta['windows']if w['pid']==owner]
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'noInput':True,'noAXValueOrSecureValueRead':True,'noAppleEventRequestToNotesOrApplicationLaunch':True,'point':{'x':960,'y':300,'basis':'Text region of the previously captured foreign XCTest panel, not its password input'},'publicHitOwnerPID':owner,'process':process,'ancestorRoles':path,'ownerCGWindows':wins,'frontmostPID':meta['frontmostPID'],'oldSSHDWindow5933Absent':all(w['number']!=5933 for w in meta['windows']),'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'previousImageSHA256':'cfed8550bd3b3e9ec75182fc3e0b2919417e1ef767044121fcfe9ff994e9fe27','elapsedSeconds':time.monotonic()-start}
p=E/'FOREIGN-AUTH-OWNER-READONLY-01.json'
with p.open('x')as f:json.dump(o,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'observation':o}))
