import pathlib,json,hashlib,datetime,subprocess,os,re,runpy,socket,fcntl
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-02')
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T19:55:00+00:00')
assert hashlib.sha256((E/'STAGE-PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='8a689fbbe92d886472bb2e9f0e3bc4f627c298ac24fa241d679ad1c3e7becbca'
for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']:assert not os.path.lexists(E/n),n
assert hashlib.sha256((E/'RUNNER.py').read_bytes()).hexdigest()=='7998a1c24959793d4ffb3ffc885e8adbb3666a2be79eadc328d4bc0c4dffc0cd'
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()=='5fd0efd0646acb2f1a9aaf14e7ccec57338a95fca3d1e2616a15862df962256e'
children=[]
def read(a,t=4):
 p=subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=t)
 except subprocess.TimeoutExpired:
  import signal
  os.killpg(p.pid,signal.SIGTERM);o,e=p.communicate(timeout=1);raise
 assert p.returncode==0,(p.returncode,e);return o
unknown=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.PurePath(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:unknown.append(x)
assert not unknown,unknown
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
pct=int(re.search(r'free percentage:\s*(\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']))
free=int(read(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
assert pressure==1 and free>=4294967296+553648128+134217728 and ram*pct//100>=2684354560+805306368+1073741824,{'pressure':pressure,'percent':pct,'freeDisk':free}
P=json.loads((E/'UI-PLAN.json').read_text())
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
fd=os.open(L/'sync.lock',os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert hashlib.sha256((L/'state.json').read_bytes()).hexdigest()=='1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b'
 assert hashlib.sha256((L/'session-v2.json').read_bytes()).hexdigest()=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
finally:os.close(fd)
helper=pathlib.Path(P['nativeHelper']['macPath']);assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['nativeHelper']['sha256']
ns={};exec(helper.read_text().split('assert socket.gethostname()')[0],ns,ns)
import time
limit=time.monotonic()+4
with ns['NativeAX'](lambda:limit-time.monotonic())as ax:
 C=ns['C'];ax.a.AXUIElementCreateSystemWide.argtypes=[];ax.a.AXUIElementCreateSystemWide.restype=C.c_void_p
 ax.a.AXUIElementGetPid.argtypes=[C.c_void_p,C.POINTER(C.c_int)];ax.a.AXUIElementGetPid.restype=C.c_int
 system=ax.hold(ax.a.AXUIElementCreateSystemWide());app=ax.copy(system,'AXFocusedApplication');focus=ax.copy(app,'AXFocusedUIElement')
 pid=C.c_int();ax.limit(focus);assert ax.a.AXUIElementGetPid(focus,C.byref(pid))==0
 role=ax.text(focus,'AXRole')
 try:subrole=ax.text(focus,'AXSubrole')
 except AssertionError:subrole=None
 assert role!='AXSecureTextField' and subrole!='AXSecureTextField','Authentication currently owns secure keyboard focus'
 focusProof={'PID':pid.value,'role':role,'subrole':subrole,'noValueRead':True}
ad={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':E.name,'authorizedByRoot':True,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','rootGrant':'published82683b geometry02 stage+Settings only; startBy 2026-12-11T19:55:00Z','exclusiveNativeGUI':True,'maxSeconds':300,'ownMaxRSSBytes':1073741824,'ownMaxNewDiskBytes':134217728,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':553648128,'peerFutureRAMBytes':805306368,'peerJoin':{'ordinaryRAMBytes':536870912,'ordinaryNewDiskBytes':536870912,'sourceTransitConservativeRAMBytes':268435456,'sourceTransitConservativeNewDiskBytes':16777216,'InspectorFullSHA256':'24162c8d9febe545314cbd49e3a25572cc1866b3df5fdfe2405361c9cc3d644f'},'runnerSHA256':'7998a1c24959793d4ffb3ffc885e8adbb3666a2be79eadc328d4bc0c4dffc0cd','planSHA256':'5fd0efd0646acb2f1a9aaf14e7ccec57338a95fca3d1e2616a15862df962256e','freshCapacity':{'freeDiskBytes':free,'memoryFreePercent':pct,'availableRAMBytes':ram*pct//100,'pressure':pressure},'unknownProducerRows':unknown,'freshKeyboardMetadataOnly':focusProof,'freshGuardHelperPIDs':children,'dispatcherPID':os.getpid(),'dispatcherPGID':os.getpgrp(),'onlyOriginalSettingsRecovery':True,'noAutomaticSuccessor':True}
p=E/'PHASE-ADMISSION.json'
with p.open('x')as f:json.dump(ad,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'entry':ad}),flush=True)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
