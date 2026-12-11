import pathlib,json,hashlib,datetime,subprocess,re,os,ctypes,runpy,sys
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v4-import01')
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T11:10:59+00:00')
ax=ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices');ax.AXIsProcessTrusted.restype=ctypes.c_bool
cg=ctypes.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics');cg.CGPreflightScreenCaptureAccess.restype=ctypes.c_bool
assert ax.AXIsProcessTrusted() and cg.CGPreflightScreenCaptureAccess()
def cmd(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
expected={'RECOVERY-CONTROL-IMPORT.py':'c92fd55652bdeec3e7edde798d7e058de79997c63ad830ff7c4f0e51e412c935','IMPORT-PLAN.json':'17fbdbf042e9bef9f2f4225739cc2e929f8544af94d94a8e385db5a25f5b96d2','NOT-ADMITTED-CAPACITY.json':'77141efbddb5615bf5282b529eff1c05b1151afced41c8896df8aca975b1325f','PREFLIGHT-REFUSAL-CLOSURE.json':'e851e64d4d1d2d9c197989e67f546e4e2eb4c2bb209c63f77fe8d606ded98204'}
for n,h in expected.items():assert hashlib.sha256((E/n).read_bytes()).hexdigest()==h
for n in ['ENTRY.json','OPEN-INTENT.json','ADD-INTENT.json','COPY-INTENT.json','PHASE-ADMISSION.json']:assert not os.path.lexists(E/n),n
pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
disk=int(cmd(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
pct=int(re.search(r'free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1));physical=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']))
rows=cmd(['/bin/ps','-axo','pid=,comm=']).splitlines()
heavy=[x for x in rows if len(x.split(None,1))==2 and pathlib.Path(x.split(None,1)[1]).name in ['xcodebuild','swift-frontend','swift-build','swiftc']]
assert not heavy,{'unjoinedNativeProducer':heavy}
a={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'phase':'qa-session6d04-recovery-control-v4-import01','exclusiveNativeGUI':True,'maxEnvelopeSeconds':300,'ownMaxNewDiskBytes':33554432,'ownMaxRSSBytes':268435456,'operatorSHA256':'c92fd55652bdeec3e7edde798d7e058de79997c63ad830ff7c4f0e51e412c935','planSHA256':'17fbdbf042e9bef9f2f4225739cc2e929f8544af94d94a8e385db5a25f5b96d2','signedSHA256':'9703f3d8b1e3dcfd7c24d5492fda51af7c5555ea0791fe019a890045b8a20e9a','maximumOpen':1,'maximumAddShortcut':1,'maximumView':1,'maximumCopy':1,'reuseExistingPreview':False,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2147483648,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'rootGrant':'msg-b7d4a7f891444caa954fafdf29166e98 issued11:08:59UTC. Exact original c92/17fb/9703 import01. Prior refusal77141 and closuree851 remain. BFT actual result65728d and physical91368 at10:44:46 prove98PID98PG/five locks free,4RAM2.5NEW returned. Only ordinary.5/.5 peers. OneOpen/Add/View/Copy and optional one owned-editor position92d9. No QAapp/Notes/config/SDK run; current2a7d unchanged.','startByUTC':'2026-12-11T11:10:59+00:00','absoluteLatestClosureUTC':'2026-12-11T11:15:59+00:00','actualPressure':pressure,'actualFreeDiskBytes':disk,'actualFreeRAMBytes':physical*pct//100,'actualRAMPercent':pct,'noUnjoinedNamedCompiler':True}
fit=pressure==1 and disk>=a['osDiskReserveBytes']+a['peerFutureNewDiskBytes']+a['ownMaxNewDiskBytes'] and a['actualFreeRAMBytes']>=a['osRAMReserveBytes']+a['peerFutureRAMBytes']+a['ownMaxRSSBytes']
p=E/('PHASE-ADMISSION.json' if fit else 'NOT-ADMITTED-CAPACITY-02.json')
with p.open('x')as f:json.dump(a,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20);print(json.dumps({'admitted':fit,'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'atUTC':a['atUTC'],'pressure':pressure,'disk':disk,'RAMPercent':pct}),flush=True)
assert fit
sys.argv=[str(E/'RECOVERY-CONTROL-IMPORT.py'),'observe'];runpy.run_path(sys.argv[0],run_name='__main__')

