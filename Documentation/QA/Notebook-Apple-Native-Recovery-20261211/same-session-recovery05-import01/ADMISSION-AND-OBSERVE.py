import pathlib,json,datetime,hashlib,subprocess,re,shutil,os,sys,runpy
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence')
P=B/'qa-session6d04-recovery-control-05-preparation';E=B/'qa-session6d04-recovery-control-v5-import01'
utc=datetime.timezone.utc;now=datetime.datetime.now(utc)
assert now<=datetime.datetime.fromisoformat('2026-12-11T12:43:13+00:00'),'Root finite start-by expired'
assert not os.path.lexists(E),'Existing import namespace: inspect, never duplicate'
assert hashlib.sha256((P/'RECOVERY-CONTROL-IMPORT.py').read_bytes()).hexdigest()=='d046c0369d89ec140f101a22c4493a6365289d86eae9dfe0328b18017ba7b0a8'
assert hashlib.sha256((P/'IMPORT-PLAN.json').read_bytes()).hexdigest()=='4b6e1eadc8f919428ecde2c50e5654fd4edafcae073158fdaf06cc3ce9411976'
def cmd(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
rows=[]
for l in cmd(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=l.split(None,3)
 if len(x)==4:rows.append({'pid':int(x[0]),'ppid':int(x[1]),'pgid':int(x[2]),'comm':x[3]})
unknown=[x for x in rows if pathlib.Path(x['comm']).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld']]
shortcuts=cmd(['/bin/ps','-axo','pid=,comm=,args='])
running=[l for l in shortcuts.splitlines() if '/usr/bin/shortcuts run ' in l and 'python' not in l]
assert not unknown and not running,{'unknownHeavyRows':unknown,'activeShortcutCLI':running}
pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
pct=int(re.search(r'free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1))
ram=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']));free=shutil.disk_usage(P).free
needDisk=4294967296+536870912+33554432;needRAM=2684354560+536870912+268435456
assert pressure==1 and free>=needDisk and ram*pct//100>=needRAM,{'disk':free,'availableRAM':ram*pct//100,'pressure':pressure,'requiredDisk':needDisk,'requiredRAM':needRAM}
auth={'atUTC':datetime.datetime.now(utc).isoformat(),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'rootGrant':'msg-c151a97d0921417285d95bead57c4a7f','rootIssuedAtUTC':'2026-12-11T12:41:13Z','startByUTC':'2026-12-11T12:43:13Z','latestWholeStopUTC':'2026-12-11T12:48:13Z','phase':'qa-session6d04-recovery-control-v5-import01','exclusiveNativeGUI':True,'maxEnvelopeSeconds':300,'ownMaxNewDiskBytes':33554432,'ownMaxRSSBytes':268435456,'operatorSHA256':'d046c0369d89ec140f101a22c4493a6365289d86eae9dfe0328b18017ba7b0a8','planSHA256':'4b6e1eadc8f919428ecde2c50e5654fd4edafcae073158fdaf06cc3ce9411976','signedSHA256':'d5e224573b818220cb5c2a0f38fada1e88296b2ca65a9f7c4a617467ace68ccc','maximumOpen':1,'maximumAddShortcut':1,'maximumCopy':1,'reuseExistingPreview':False,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'currentObservation':{'atUTC':datetime.datetime.now(utc).isoformat(),'freeDiskBytes':free,'availableRAMBytes':ram*pct//100,'freeRAMPercent':pct,'pressure':pressure,'unknownHeavyRows':unknown,'activeShortcutCLI':running},'UIKit3PhysicalReturn':'a27ada76d7bc36601f5d2e8753e14b1b8009d287174ec13506c2021a014dbb6c'}
E.mkdir();os.chown(E,501,20)
for n,b in [('IMPORT-PLAN.json',(P/'IMPORT-PLAN.json').read_bytes()),('PHASE-ADMISSION.json',(json.dumps(auth,indent=2)+'\n').encode())]:
 p=E/n
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
print(json.dumps({'admissionSHA256':hashlib.sha256((E/'PHASE-ADMISSION.json').read_bytes()).hexdigest(),'observeControllerPID':os.getpid(),'atUTC':auth['atUTC']}),flush=True)
sys.argv=[str(P/'RECOVERY-CONTROL-IMPORT.py'),'observe']
runpy.run_path(str(P/'RECOVERY-CONTROL-IMPORT.py'),run_name='__main__')
