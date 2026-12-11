import pathlib,json,hashlib,subprocess,os,datetime,sys
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-02')
assert not (E/'PHASE-ADMISSION.json').exists() and not (E/'LAUNCH-INTENT.json').exists()
child=r"""import pathlib,json,os,time,ctypes as C,datetime
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-02')
assert os.getuid()==501
P=json.loads((E/'UI-PLAN.json').read_text());p=pathlib.Path(P['nativeHelper']['macPath'])
import hashlib
assert hashlib.sha256(p.read_bytes()).hexdigest()==P['nativeHelper']['sha256']
ns={};exec(p.read_text().split('assert socket.gethostname()')[0],ns,ns)
end=time.monotonic()+6
out={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'uid':os.getuid(),'PID':os.getpid(),'PGID':os.getpgrp(),'sessionID':os.getsid(0),'parentPID':os.getppid(),'noAXValueRead':True,'noInput':True}
with ns['NativeAX'](lambda:end-time.monotonic())as ax:
 ax.a.AXIsProcessTrusted.argtypes=[];ax.a.AXIsProcessTrusted.restype=C.c_bool
 out['AXIsProcessTrusted']=bool(ax.a.AXIsProcessTrusted())
 ax.a.AXUIElementCreateSystemWide.argtypes=[];ax.a.AXUIElementCreateSystemWide.restype=C.c_void_p
 ax.a.AXUIElementGetPid.argtypes=[C.c_void_p,C.POINTER(C.c_int)];ax.a.AXUIElementGetPid.restype=C.c_int
 try:
  system=ax.hold(ax.a.AXUIElementCreateSystemWide());app=ax.copy(system,'AXFocusedApplication')
  apid=C.c_int();ax.limit(app);assert ax.a.AXUIElementGetPid(app,C.byref(apid))==0
  focus=ax.copy(app,'AXFocusedUIElement');pid=C.c_int();ax.limit(focus);assert ax.a.AXUIElementGetPid(focus,C.byref(pid))==0
  role=ax.text(focus,'AXRole')
  try:subrole=ax.text(focus,'AXSubrole')
  except AssertionError:subrole=None
  out['focusedApplicationPID']=apid.value;out['focusedElement']={'PID':pid.value,'role':role,'subrole':subrole}
  out['secureFocus']=role=='AXSecureTextField'or subrole=='AXSecureTextField'
  out['focusQuery']='COMPLETE'
 except Exception as ex:out['focusQuery']='FAILED';out['error']=repr(ex)
print(json.dumps(out))
"""
argv=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1','/usr/bin/python3','-c',child]
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
o,e=p.communicate(timeout=12)
v={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outerContext':{'uid':os.getuid(),'PID':os.getpid(),'PGID':os.getpgrp(),'sessionID':os.getsid(0),'parentPID':os.getppid()},'originalAquaRoute':argv[:9],'childPID':p.pid,'childPGID':p.pid,'exitCode':p.returncode,'stdout':o,'stderr':e,'priorError':{'job':'job_c7256694fc99','atUTC':'2026-12-11T19:50:52.593893Z','uid':0,'attribute':'AXFocusedApplication','AXError':-25204,'beforeAdmissionOrApp':True},'noInputOrPermissionChange':True,'namespaceAdmissionPresent':(E/'PHASE-ADMISSION.json').exists()}
q=E/'PREADMISSION-AQUA-FOCUS-01.json'
with q.open('x')as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({'receiptPath':str(q),'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'receipt':v}))
