import pathlib,json,hashlib,datetime,subprocess,re,os,ctypes,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-04')
expected={'RUNNER.py':'e04730ad012229c94d7f680fe72a9dcbf3148a9f9bf37e7d4fe5d986472947f8','CONSENT-DRIVER.py':'cbe8cd294967076ccf0c86695b0244c0bd3fb742583f1513949df387e7c5b610','PLAN-02.json':'ffdcd275942de80768229c01d2e8e8a0e7604b524d18ab75240edf6c674efa2f'}
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T09:48:00+00:00')
ax=ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices');ax.AXIsProcessTrusted.restype=ctypes.c_bool
cg=ctypes.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics');cg.CGPreflightScreenCaptureAccess.restype=ctypes.c_bool
assert bool(ax.AXIsProcessTrusted()) and bool(cg.CGPreflightScreenCaptureAccess()),'Native0: original trusted observer route unavailable'
assert E.is_dir() and E.stat().st_uid==501 and not E.is_symlink()
for n,h in expected.items():assert hashlib.sha256((E/n).read_bytes()).hexdigest()==h
for n in ['PHASE-ADMISSION.json','APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json','ENTRY-FAILURE.json']:assert not (E/n).exists(),n
def cmd(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
disk=int(cmd(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
pct=int(re.search(r'free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1));physical=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']))
a={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'delegatedAuthority':'Root coord5453952f329d4def92a70a76b306cf10 authorizes one original v3 resumeSync run04 after catalogue physical5345cf90; current importedD7E/a8fff/676ca/3da, exacte927 epoch5 claim769 and sourcee047/cbe8/ffdcd. Original60/80/40/120 unchanged, no successor.','phase':'qa-session6d04-recovery-control-run-04','maxSeconds':60,'maxActiveSeconds':80,'maxEnvelopeSeconds':120,'ownMaxNewDiskBytes':134217728,'ownMaxRSSBytes':1073741824,'nativeUUID':'D7E24EFC-22FC-478B-A28D-DAE0F2238B66','nativeName':'Notebook-QA-edd324e7-recover-session6D04-v3','signedSHA256':'a8d953ccf97dc3bbab98b110e0e6b8a7d7f25a150ff234184aaeb41ddd038093','exclusiveNativeRunCustody':True,'appSourceSHA':'f0b1de974750e5430bdfc747a3568e60aaba4f57','runnerSHA256':expected['RUNNER.py'],'driverSHA256':expected['CONSENT-DRIVER.py'],'planSHA256':expected['PLAN-02.json'],'controlQualificationSHA256':'a8fff1fd816fc40796571a7bbeec7b55a334c13a8fbb8f84d5c8db8121490f39','currentNativeGraphSHA256':'676ca871779db27ebcf79d5d5427acaedf9982a1b2e98a5b57c487ae39c528ea','importPhysicalClosureSHA256':'3da574d9754ea8ca384700a03bd79c30ccef50237f6004dc9b57fd39b1a0122a','osDiskReserveBytes':4294967296,'osRAMReserveBytes':2147483648,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'peers':'Catalogue physical5345cf90 at09:44:38 returned all8PID8PG with noShare orSDK. Ordinarymetadata only512MiB NEW/512MiB RAM. No continuing native GUI hold.','maximumStandardAllowActions':3,'maximumRecoveryInvocations':1,'maximumBatchInvocations':0,'actualPressure':pressure,'actualFreeDiskBytes':disk,'actualEstimatedFreeRAMBytes':physical*pct//100,'actualRAMPercent':pct,'physicalRAMBytes':physical ,'beforeSessionSHA256':'e92725a2df5025d4077bb9bcbb97f9a2b58ab21f6b524e08bfbbc40aa33584ac','priorPartialPhysicalSHA256':'2648828b7519006a3f79d1ae323be035bec5a77ca71718bf3fac3230c64966bf','startByUTC':'2026-12-11T09:48:00+00:00','absoluteWholeClosureUTC':'2026-12-11T09:50:00+00:00'}
a['requiredDiskBytes']=a['ownMaxNewDiskBytes']+a['peerFutureNewDiskBytes']+a['osDiskReserveBytes'];a['requiredRAMBytes']=a['ownMaxRSSBytes']+a['peerFutureRAMBytes']+a['osRAMReserveBytes']
fit=pressure==1 and disk>=a['requiredDiskBytes'] and a['actualEstimatedFreeRAMBytes']>=a['requiredRAMBytes']
p=E/('PHASE-ADMISSION.json' if fit else 'NOT-ADMITTED-CAPACITY.json')
with p.open('x') as f:json.dump(a,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'admitted':fit,'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'admission':a}))

assert fit,'Native0: unchanged fresh fit refused'
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T09:48:00+00:00')
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
