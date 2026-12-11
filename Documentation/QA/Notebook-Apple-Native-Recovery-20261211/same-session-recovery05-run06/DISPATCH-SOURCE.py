import pathlib,json,hashlib,datetime,os,subprocess,re,shutil,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-06')
now=datetime.datetime.now(datetime.timezone.utc)
assert now<=datetime.datetime.fromisoformat('2026-12-11T13:17:27+00:00'),'Root start-by expired; native0'
for n,h in {'RUNNER.py':'99607bf0cf2891b22e7489958a8cc4d8933c42b058c22dc4b4a4dcb9d7c9d3c1','CONSENT-DRIVER.py':'9e70979cbc9a3b3a3e4b9453ac7a5bdff988500bb78bccc3f3f7ac7ec5dadb89','PLAN-02.json':'954be871e7885d144c56c385543f8fef0a9e5b58021795abafb0bdf79024038f','ALIAS-STAGE-PHYSICAL.json':'96349a3d87de1ef6406087c952d887949ca72b23ebd844b6225e96adb6d01fa5'}.items():
 assert not (E/n).is_symlink() and hashlib.sha256((E/n).read_bytes()).hexdigest()==h,n
for n in ['PHASE-ADMISSION.json','ENTRY.json','APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json','CLI-OUTPUT.txt']:assert not os.path.lexists(E/n),n
def read(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
rows=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:rows.append(x)
assert not rows,('Unjoined producer',rows)
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']));pct=int(re.search(r'free percentage:\s*(\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']))
free=shutil.disk_usage(E).free
assert pressure==1 and free>=4966055936 and ram*pct//100>=4294967296,{'pressure':pressure,'free':free,'ram':ram*pct//100}
a={'phase':'qa-session6d04-recovery-control-run-06','authorizedByRoot':True,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','rootGrantMessage':'msg-dff023b73f59451c96e4b5d05e1619b4','maxSeconds':60,'maxActiveSeconds':80,'maxEnvelopeSeconds':120,'ownMaxNewDiskBytes':134217728,'ownMaxRSSBytes':1073741824,'nativeUUID':'2DF95A8C-4EE3-4222-A620-746DFB2350FE','signedSHA256':'d5e224573b818220cb5c2a0f38fada1e88296b2ca65a9f7c4a617467ace68ccc','exclusiveNativeRunCustody':True,'appSourceSHA':'f0b1de974750e5430bdfc747a3568e60aaba4f57','runnerSHA256':'99607bf0cf2891b22e7489958a8cc4d8933c42b058c22dc4b4a4dcb9d7c9d3c1','driverSHA256':'9e70979cbc9a3b3a3e4b9453ac7a5bdff988500bb78bccc3f3f7ac7ec5dadb89','planSHA256':'954be871e7885d144c56c385543f8fef0a9e5b58021795abafb0bdf79024038f','controlQualificationSHA256':'bc659bd777fe7564129ce21926bfb49c8142b24a285197f8a81f4cde07976d91','currentNativeGraphSHA256':'abb4b08c8bb9c9eb6b0ad2edcb03d9c633e7bbb4e14be7d76a973fa5ebdff11c','importPhysicalClosureSHA256':'c38cb8c88b1e5c30a044d1d9ff4384b9791e16dd0bb7e99dfcf346ebca1d8d11','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'maximumStandardAllowActions':3,'actualFreeDiskBytes':free,'actualAvailableRAMBytes':ram*pct//100,'actualPressure':pressure,'unknownProducerRows':rows,'noAutomaticSuccessor':True}
for n,v in [('PHASE-ADMISSION.json',a),('ENTRY.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'runnerSHA256':a['runnerSHA256'],'rootGrantMessage':a['rootGrantMessage'],'maxWholeSeconds':120,'maximumNativeDispatch':1})]:
 with (E/n).open('x') as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(E/n,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
