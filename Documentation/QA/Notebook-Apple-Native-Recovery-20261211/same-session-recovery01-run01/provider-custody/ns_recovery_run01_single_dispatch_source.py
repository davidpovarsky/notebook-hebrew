import ctypes,datetime,runpy,pathlib,sys
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T07:17:00+00:00')
ax=ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices');ax.AXIsProcessTrusted.restype=ctypes.c_bool
cg=ctypes.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics');cg.CGPreflightScreenCaptureAccess.restype=ctypes.c_bool
trusted=bool(ax.AXIsProcessTrusted());screen=bool(cg.CGPreflightScreenCaptureAccess())
print({'trustedSentinelAX':trusted,'trustedSentinelScreen':screen},flush=True)
assert trusted and screen,'Native0: required actual consent observation route not trusted'
import pathlib,json,hashlib,datetime,subprocess,re,os
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-01')
expected={'RUNNER.py':'5e94a73ddd2f72e56a48fdaebc3e927a38351071287676f8ed03edc7c928f8e8','CONSENT-DRIVER.py':'fd8feb14726857d58c1e29f2728dfa4b3dec4fd5681390c01782ecc96a31c5bf','PLAN-02.json':'353737273ad553ac97b044b3d6454fcfc00e561e07b68e2aa65d8650e61df1c9'}
assert E.is_dir() and E.stat().st_uid==501 and not E.is_symlink()
for n,h in expected.items():assert hashlib.sha256((E/n).read_bytes()).hexdigest()==h
for n in ['PHASE-ADMISSION.json','APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json','ENTRY-FAILURE.json']:assert not (E/n).exists(),n
def cmd(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
disk=int(cmd(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
pct=int(re.search(r'free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1));physical=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']))
a={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'delegatedAuthority':'Root explicitly authorized one original recovery after actual Sidebar8509/sign-exporte07b/BFT042b37 physical closure; reserve forthcoming BFT05 and metadata. No successor.','phase':'qa-session6d04-recovery-control-run-01','maxSeconds':60,'maxActiveSeconds':80,'maxEnvelopeSeconds':120,'ownMaxNewDiskBytes':134217728,'ownMaxRSSBytes':1073741824,'nativeUUID':'E7094509-000B-42E6-AA3D-25841C363A30','nativeName':'Notebook-QA-edd324e7-recover-session6D04-v1','signedSHA256':'555ab33e44ca2508c6517c2f0bd6b6cc1fd90b4c261e7c294eb15b3067208dab','exclusiveNativeRunCustody':True,'appSourceSHA':'f0b1de974750e5430bdfc747a3568e60aaba4f57','runnerSHA256':expected['RUNNER.py'],'driverSHA256':expected['CONSENT-DRIVER.py'],'planSHA256':expected['PLAN-02.json'],'controlQualificationSHA256':'bd0b33909f9bebf74160b598130da79dad1a67ecb9c73606581114806c6dbfa7','currentNativeGraphSHA256':'315d862f913e16a43b26559fa4021054743581e229b627aa664b27c47aca9a6e','importPhysicalClosureSHA256':'b7c93d17266fc4e14f6ec0161f9429c27aed598b55c85c85b2357690a5221529','osDiskReserveBytes':4294967296,'osRAMReserveBytes':2147483648,'peerFutureNewDiskBytes':3355443200,'peerFutureRAMBytes':3758096384,'peers':{'forthcomingBFT05':{'newDiskGiB':3,'ramGiB':3},'metadata':{'newDiskGiB':.125,'ramGiB':.5}},'maximumStandardAllowActions':3,'maximumRecoveryInvocations':1,'maximumBatchInvocations':0,'actualPressure':pressure,'actualFreeDiskBytes':disk,'actualEstimatedFreeRAMBytes':physical*pct//100,'actualRAMPercent':pct,'physicalRAMBytes':physical,'sidebarPhysicalClosureSHA256':'8509bc5ffa8a68a294ae9aee04eb403df7564f3b2ea5468cc0a7b5cac7c9f0bd','signExportPhysicalClosureSHA256':'e07bde22b64025d4c8c44f97ac534a5793b2e9eb749afe77fab07e30a68f7f79','BFT04PhysicalClosureSHA256':'2b37f4394be12639b010108db12222a8e9787c0fe590eda9f293628b61d42e9b'}
a['requiredDiskBytes']=a['ownMaxNewDiskBytes']+a['peerFutureNewDiskBytes']+a['osDiskReserveBytes'];a['requiredRAMBytes']=a['ownMaxRSSBytes']+a['peerFutureRAMBytes']+a['osRAMReserveBytes']
fit=pressure==1 and disk>=a['requiredDiskBytes'] and a['actualEstimatedFreeRAMBytes']>=a['requiredRAMBytes']
p=E/('PHASE-ADMISSION.json' if fit else 'NOT-ADMITTED-CAPACITY.json')
with p.open('x') as f:json.dump(a,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'admitted':fit,'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'admission':a}))

assert fit,'Native0: unchanged fresh resource gate refused'
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T07:17:00+00:00')
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
