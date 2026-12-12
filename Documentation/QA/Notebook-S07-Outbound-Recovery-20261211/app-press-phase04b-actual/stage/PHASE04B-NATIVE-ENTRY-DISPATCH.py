import pathlib,json,hashlib,datetime,subprocess,os,re,runpy,socket,fcntl
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-04b')
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T23:20:00+00:00')
assert hashlib.sha256((E/'STAGE-PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='b1ebae4b3a95374ae92473f02bf95e2c0121c383da3edc7ea70e9c015cfef0fe'
for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']:assert not os.path.lexists(E/n),n
assert hashlib.sha256((E/'RUNNER.py').read_bytes()).hexdigest()=='a2ec27c7fb56776a2be7b1776f3c28f9aff1b3562a0858977c501cc3cbaa9d29'
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()=='b04a1537093237753c3ec48fbfa73137ee36d65f59a3f6e6db44be70135f1607'
C=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01")
for n,h in {"PHYSICAL-CLOSURE.json":"b6dd8f4052cce3cef8d9b859e0c81c775b0b4c5e1727ed6714b59bbe976a9c64","LOCKED-AFTER-PHYSICAL.json":"5b1f24b4ac68f2f3a06827e0ab391837d0662b70488d633ffc4f2f127b4a9080","PHASE-RESULT.json":"b4ca8cf25ff48aa62404a3f6cf428b0e5aafaed6200ceaa6e0eb7eb31004a32b"}.items():assert hashlib.sha256((C/n).read_bytes()).hexdigest()==h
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
ad={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':E.name,'authorizedByRoot':True,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','rootGrant':'root SOURCE GO3000e117, conditional coldFULL satisfied; one explicit app-owned AXPress04b Settings recovery only; startBy 2026-12-11T23:20:00Z','exclusiveNativeGUI':True,'maxSeconds':300,'ownMaxRSSBytes':1073741824,'ownMaxNewDiskBytes':134217728,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':553648128,'peerFutureRAMBytes':805306368,'peerJoin':{'ordinaryRAMBytes':536870912,'ordinaryNewDiskBytes':536870912,'storageTenFileReadRAMBytes':268435456,'storageTenFileReadNewDiskBytes':16777216,'storageActualJob':'job_c59e80cc2d30','storageDeadlineUTC':'2026-12-11T23:06:30.785923+00:00','coldFullSHA256':'b6dd8f4052cce3cef8d9b859e0c81c775b0b4c5e1727ed6714b59bbe976a9c64','coldLockedSHA256':'5b1f24b4ac68f2f3a06827e0ab391837d0662b70488d633ffc4f2f127b4a9080','coldProviderNaturalExit':0},'runnerSHA256':'a2ec27c7fb56776a2be7b1776f3c28f9aff1b3562a0858977c501cc3cbaa9d29','planSHA256':'b04a1537093237753c3ec48fbfa73137ee36d65f59a3f6e6db44be70135f1607','freshCapacity':{'freeDiskBytes':free,'memoryFreePercent':pct,'availableRAMBytes':ram*pct//100,'pressure':pressure},'unknownProducerRows':unknown,'explicitAppOwnedAXPressMethod':True,'noGlobalKeyboardMouseScrollOrSystemWide':True,'originalPhase03FailuresPreserved':True,'reviewed04bMethodAndBoundsUnchanged':True,'freshGuardHelperPIDs':children,'dispatcherPID':os.getpid(),'dispatcherPGID':os.getpgrp(),'onlyOriginalSettingsRecovery':True,'noAutomaticSuccessor':True}
p=E/'PHASE-ADMISSION.json'
with p.open('x')as f:json.dump(ad,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'entry':ad}),flush=True)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
