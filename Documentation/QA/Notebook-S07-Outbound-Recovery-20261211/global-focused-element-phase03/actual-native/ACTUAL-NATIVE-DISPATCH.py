import pathlib,json,hashlib,datetime,subprocess,os,re,runpy,socket,fcntl
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-03')
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T21:55:00+00:00')
assert hashlib.sha256((E/'STAGE-PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='5cae77bf73538398ed376173467c1a6477890255099bd92d1afc51931a213bc3'
for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']:assert not os.path.lexists(E/n),n
assert hashlib.sha256((E/'RUNNER.py').read_bytes()).hexdigest()=='773b175bcb52986ef3e35d9195a1a889b52a1c2fda563ae25051dc05b1570259'
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()=='72068c16b40bdd8e5e4acc45f1b4bb20e8e9f9438c638e05fef6b8efd35e795c'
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
assert pressure==1 and free>=4294967296+536870912+134217728 and ram*pct//100>=2684354560+536870912+1073741824,{'pressure':pressure,'percent':pct,'freeDisk':free}
P=json.loads((E/'UI-PLAN.json').read_text())
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
fd=os.open(L/'sync.lock',os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert hashlib.sha256((L/'state.json').read_bytes()).hexdigest()=='1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b'
 assert hashlib.sha256((L/'session-v2.json').read_bytes()).hexdigest()=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
finally:os.close(fd)
ad={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':E.name,'authorizedByRoot':True,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','rootGrant':'Root grant phase03 after full ffc4c252; published31306a94; startBy 2026-12-11T21:55:00Z','exclusiveNativeGUI':True,'maxSeconds':300,'ownMaxRSSBytes':1073741824,'ownMaxNewDiskBytes':134217728,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'peerJoin':{'ordinaryRAMBytes':536870912,'ordinaryNewDiskBytes':536870912,'InspectorFutureScope':0,'InspectorAuthenticatedFullReference':'Root FULL fea636 at21:36:48','UIKitFutureScope':0,'UIKitAuthenticatedFullReference':'Root FULL ec709 at21:42:57'},'runnerSHA256':'773b175bcb52986ef3e35d9195a1a889b52a1c2fda563ae25051dc05b1570259','planSHA256':'72068c16b40bdd8e5e4acc45f1b4bb20e8e9f9438c638e05fef6b8efd35e795c','freshCapacity':{'freeDiskBytes':free,'memoryFreePercent':pct,'availableRAMBytes':ram*pct//100,'pressure':pressure},'unknownProducerRows':unknown,'noAddedPrelaunchAXProbe':True,'acceptedGlobalFocusedElementPredicate':True,'previousPhasePhysicalSHA256':'3f35102e233f470da91f97011abb5d5dbf4fb8c726bbf96ac83a04869023c194','publishedPerInputSecureHitOcclusionGuardsUnchanged':True,'freshGuardHelperPIDs':children,'dispatcherPID':os.getpid(),'dispatcherPGID':os.getpgrp(),'onlyOriginalSettingsRecovery':True,'noAutomaticSuccessor':True}
p=E/'PHASE-ADMISSION.json'
with p.open('x')as f:json.dump(ad,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'entry':ad}),flush=True)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
