GRANT={"startByUTC":"2026-12-11T15:31:00+00:00","latestWholeStopUTC":"2026-12-11T15:36:00+00:00","stagePhysicalSHA256":"cbf07b5ba84d625f6b393c4d2016a0cf0b29aa9fb116c65d6fd9c47eac8b435b","stageSHA256":"70443cffbf7d005e8dd2ebccdd7b04387eeb7f540a821bdcc45a445470564768","rootGrant":"Parent direct S07 execute grant after authenticated PRO01 handback msg-fbe2c26baa05496c83ac6ddf01c8e63d and full d24cdc17169a540e75f7b13276a0d3d29eba1b956b4cc7ae905b4fef1d97ab33","rootBroadcast":"Parent direct coordinated S07 stage then one 300-second UI grant; canonical preview physical 9ed85751978a502b46563aa33fc0334fa1d04332073e6530c2295ae3cfc2b01e consumed"}
import pathlib,json,hashlib,datetime,os,subprocess,re,shutil,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01')
now=datetime.datetime.now(datetime.timezone.utc)
startBy=datetime.datetime.fromisoformat(GRANT['startByUTC'])
assert now<=startBy,{'missedEntry':now.isoformat(),'startBy':startBy.isoformat(),'native0':True}
for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']:assert not os.path.lexists(E/n),n
assert hashlib.sha256((E/'STAGE-PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()==GRANT['stagePhysicalSHA256']
assert hashlib.sha256((E/'STAGED-COMPLETE-INPUTS.json').read_bytes()).hexdigest()==GRANT['stageSHA256']
def read(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
unknown=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:unknown.append(x)
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
pct=int(re.search(r'free percentage:\s*(\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1))
ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']));free=shutil.disk_usage(E).free
assert not unknown and pressure==1 and free>=6106906624 and ram*pct//100>=5100273664,{'unknown':unknown,'pressure':pressure,'freeDisk':free,'availableRAM':ram*pct//100,'native0':True}
assert datetime.datetime.now(datetime.timezone.utc)<=startBy
ad={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':E.name,'authorizedByRoot':True,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','rootGrant':GRANT['rootGrant'],'rootBroadcast':GRANT['rootBroadcast'],'startByUTC':startBy.isoformat(),'latestWholeStopUTC':GRANT['latestWholeStopUTC'],'exclusiveNativeGUI':True,'maxSeconds':300,'ownMaxRSSBytes':1073741824,'ownMaxNewDiskBytes':134217728,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'peerFutureNewDiskBytes':1677721600,'peerFutureRAMBytes':1342177280,'runnerSHA256':'85bf3b25454171cdebf56db7d0e28ce40154c617bd88f54fa319b16848f5d4d0','planSHA256':'3f511e5e6681abe9a77410bbe2a2334e5b1365b1815f7b18a0f48592103d3685','freshObservation':{'unknownProducers':unknown,'pressure':pressure,'freeDiskBytes':free,'availableRAMBytes':ram*pct//100},'maximumInputActions':16,'maximumObservations':24,'maximumCalls':48,'oneS07UIEnqueueOnly':True,'noAutomaticSuccessor':True}
p=E/'PHASE-ADMISSION.json'
with p.open('x')as f:json.dump(ad,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'entry':ad['atUTC'],'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp()}),flush=True)
p=E/'RUNNER.py';assert hashlib.sha256(p.read_bytes()).hexdigest()==ad['runnerSHA256']
runpy.run_path(str(p),run_name='__main__')
