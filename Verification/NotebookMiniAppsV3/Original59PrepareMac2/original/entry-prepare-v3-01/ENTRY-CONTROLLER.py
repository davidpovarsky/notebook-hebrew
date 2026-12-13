from pathlib import Path
import os,sys,json,hashlib,importlib.util,time,subprocess,shutil,datetime
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6');SDK=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');E=H/'entry-prepare-v3-01';EV=H/'original59-prepare-01';C=H/'control/run_union10_native_host.py';V=H/'control/physical_close.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not E.exists() and not EV.exists() and os.getuid()==501
assert sha(C)=='7337fc607b1d34851d8bb2a9102066dc14d5a680760e95c3a4f71cdac7a058bc' and sha(V)=='48656beb1635c24d24be29851627e13d50e4d65d5122b9b095800ea3312b089f'
s=importlib.util.spec_from_file_location('original_custody_prepare_entry',SDK/'original-control-f871/run_union10_native_host.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
mem=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
assert mem['pressureLevel']!=4 and mem['availableEstimateBytes']>=8.75*1024**3 and free>=(4+.125+21)*1024**3,(mem,free)
raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=8,check=True).stdout
heavy=[]
for line in raw.splitlines():
 a=line.strip().split(None,3)
 if len(a)==4 and Path(a[3]).name in {'xcodebuild','swift-test','swift-frontend','clang','xctest'}:heavy.append({'pid':int(a[0]),'ppid':int(a[1]),'pgid':int(a[2]),'command':a[3]})
if heavy:
 print(json.dumps({'state':'NOT_ENTERED_CURRENT_PEER_JOIN_NEEDED','observedHeavy':heavy}));sys.exit(2)
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes());now=time.time()
ad={'phase':'prepare','agent':'agent-01487939bbb644a78cd91b7d62ec829b','createdAtUnix':now,'startByUnix':now+120,'osRAMGiB':2.5,'osDiskGiB':4,'ownRAMGiB':.25,'ownNewGiB':.125,'peerRAMGiB':6,'peerNewGiB':21,'forecastBasis':'Original prepare-only source17+736, no compiler. Finite window before Shira App08 per msg-dbf35b8. PeerRAM Daniel2+AyalaUI2+Lilach1.5+ordinary.5=6; peerNEW Daniel3+Ayala2+Lilach1.5+ordinary.5+pendingShira8+oldOtz6=21. No invented OtzRAM6. Prior install729052/FULL064e5749/outer7f0f returned. Source receipt9e7f; current SQC leases must be joined if new heavy roots appear.','sourceCustodyReceipt':str(H/'SOURCE-STAGING-V3-01.json'),'sourceCustodyReceiptSHA256':sha(H/'SOURCE-STAGING-V3-01.json'),'swiftpmMirrorConfig':None,'swiftpmMirrorSHA256':None,'joinedPeerRoots':[],'actualCensusAt':m.utc(),'actualPreflightMemory':mem,'actualPreflightDiskBytes':free,'queue':'P2 Archive remains separate; no build/native successor granted'}
ap=E/'ADMISSION.json';ap.write_text(json.dumps(ad,indent=2)+'\n');bp=H/'control/INSTALLATION13DC-ACTUAL-V3.json';assert sha(bp)=='944f34ead86869176305caf20ff324b4b1f1531876c0fef78a752cc8715c36a1'
name='original13dc-prepare-v3-01';label='com.notebook.qa.1e6.'+name
args=['/opt/homebrew/bin/python3.12','-B',str(C),'prepare','--attempt','1','--admission',str(ap),'--admission-sha256',sha(ap),'--installation-binding',str(bp),'--installation-binding-sha256',sha(bp),'--gui-label',label]
start=time.monotonic();m.EV=E;m.PHASE='prepare-entry';m.WHOLE_DEADLINE=start+60;m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'state':'ENTERED','at':m.utc(),'phase':'prepare','native':False,'build':False,'ownRAMGiB':.25,'ownNEWGiB':.125,'commands':[],'guiLabel':label,'admissionSHA256':sha(ap)};m.save('ENTRY.json',r)
try:
 code,closed=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(H/'control/submit_gui_job.py'),name,*args],H,m.ENV,timeout=8,phase='original-submit-gui');r['commands'].append({'phase':'original-submit-gui','exitCode':code,'closure':closed});assert code==0
 identity=None
 while time.monotonic()-start<30:
  ip=EV/'CONTROLLER-IDENTITY.json';rp=EV/'RESULT.json'
  if ip.is_file():identity=json.loads(ip.read_text())
  if rp.is_file() and identity and m.process_identity(identity['pid']) is None:break
  time.sleep(.1)
 else:raise TimeoutError('Original prepare has not returned within work allocation')
 rc,cl=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(V),'prepare','--attempt','1'],H,m.ENV,timeout=min(30,60-(time.monotonic()-start)),phase='original-independent-close');r['commands'].append({'phase':'original-independent-close','exitCode':rc,'closure':cl})
 actual=json.loads((EV/'RESULT.json').read_text());full=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text())
 r.update(originalResult=actual['state'],originalResultSHA256=sha(EV/'RESULT.json'),physicalState=full['state'],physicalSHA256=sha(EV/'PHYSICAL-CLOSURE.json'),nextPhaseEligible=full['nextPhaseEligible'],state='COMPLETE' if rc==0 and actual['state']=='PREPARED_ORIGINAL_HOST' and full['nextPhaseEligible'] else 'FAILED_PRESERVED')
except BaseException as e:r.update(state='FAILED_PRESERVED',error=repr(e))
finally:r.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start);m.EV=E;m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
