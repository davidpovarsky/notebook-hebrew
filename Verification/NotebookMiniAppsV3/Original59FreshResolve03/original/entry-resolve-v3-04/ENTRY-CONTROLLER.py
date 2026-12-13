from pathlib import Path
import os,sys,json,hashlib,importlib.util,time,subprocess,shutil
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6');SDK=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');E=H/'entry-resolve-v3-04';EV=H/'original59-resolve-03';C=H/'control/run_union10_native_host.no-maintenance-v3.py';V=H/'control/physical_close.no-maintenance-v3.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not E.exists() and not EV.exists() and os.getuid()==501
assert sha(C)=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026' and sha(V)=='34501118f5a272e7ceca93acadf6cc21dfb5f34729c9cc479c4a24e076cb5db6'
sp=importlib.util.spec_from_file_location('original_custody_resolve_entry',C);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
# Original prepare remains valid; old resolved graph is not reused because all
# three original managed-cache paths are absent in current readback.
closures=[
('/Users/m1/builds/pinkha-shira-v3-49d39a71/bft-attempt15/INDEPENDENT-RETURN.json','efeff63fedc7cde447fc947fe88e914cb0be896f38c4de1acd7a8c66e8d78601'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/mac-check-attempt01/CLOSURE.json','5d88a0c3d690777ebb737f16f1edc55dfdfad4f7bdf604d6bd26620f4b09ca75')]
for p,h in closures:assert sha(p)==h
assert sha(H/'original59-prepare-01/PHYSICAL-CLOSURE.json')=='446f556bc8c2c63fec4f5fe53cf07ce77e6ae7f7e751dd4d9c99e572b7569053'
assert sha(H/'original59-resolve-02/PHYSICAL-CLOSURE-LATE-V3-01.json')=='75ad413983c84872376f07ea68df451e9845ecdd28434be72c6de1e509dd7b94'
assert sha(H/'entry-late-return-v3-01/OUTER-PHYSICAL-READBACK.json')=='eedb3c5898a19ad0054afe37acf3039406e50dabb2043915a583e884c8652874'
assert sha('/Users/m1/.local/share/mac-storage/mac_storage.py')=='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
assert sha(H/'control/submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
for name,h in {'mac_storage612.original.py':'612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9','mac_storage_no_maintenance.py':'a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495','storage_pressure_v4.py':'6444822d29833c700ef25d8cc73c9afc474d589a6b66851bee5d1f237f3218c3','storage_retire_v4.py':'7119ab0db1026d2537d855b16d807d01a6b8705549080dd605ef530ec33eb15a'}.items():assert sha(H/'control/managed-storage-no-maintenance13dc'/name)==h
oldplan=H/'original59-resolve-02/MANAGED-PLAN.json'
assert sha(oldplan)=='5347e99eb78650f84a61e7e62d80cdc2859855278c3ea2a3594fc80388c32a09'
oldpaths=json.loads(oldplan.read_text())
for key in ['derived','sources','packages']:
 assert not os.path.lexists(oldpaths[key]), ('Expected absent historical cache; do not borrow a replacement',key,oldpaths[key])

raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,rss=,comm='],capture_output=True,text=True,timeout=10,check=True).stdout
rows={}
for line in raw.splitlines():
 a=line.strip().split(None,4)
 if len(a)==5:
  pid,ppid,pgid,rss=map(int,a[:4]);rows[pid]={'pid':pid,'ppid':ppid,'pgid':pgid,'rssKiB':rss,'command':a[4]}
heavy={p:r for p,r in rows.items() if Path(r['command']).name in {'xcodebuild','swift-test','swift-frontend','clang','xctest'}}
top=[]
for pid,row in heavy.items():
 ancestor=row['ppid'];seen=set();covered=False
 while ancestor in rows and ancestor not in seen:
  if ancestor in heavy:covered=True;break
  seen.add(ancestor);ancestor=rows[ancestor]['ppid']
 if not covered:top.append(row)
joined=[];unknown=[];sqc_count=0;shira_active=0;ayala_active=0;daniel_active=0
for row in top:
 pid=row['pid']
 p=subprocess.run(['/usr/sbin/lsof','-a','-p',str(pid),'-d','cwd','-Fn'],capture_output=True,text=True,timeout=5)
 cwds=[s[1:] for s in p.stdout.splitlines() if s.startswith('n')]
 identity=m.process_identity(pid)
 if identity is None:continue
 if len(cwds)!=1:unknown.append({'row':row,'cwd':cwds});continue
 cwd=cwds[0]
 if cwd=='/Users/m1/builds/pinkha-shira-v3-49d39a71/source':label='Shira actual successor, current bounded2.5GiB RSS and4GiBNEW';forecast=2.5;shira_active+=1
 elif cwd.startswith('/Users/m1/builds/pinkha-v3-ayala-ui-49d39a71-'):label='Ayala current UI-only build family, forecast2GiB/2NEW';forecast=2;ayala_active+=1
 elif cwd.startswith('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c'):label='Daniel observed current family; reserve2GiB/3NEW until qualified return';forecast=2;daniel_active+=1
 elif cwd.startswith('/Users/m1/builds/sqc'):
  label='Actual SQC4af3 Swift family at '+cwd+'; ownership name unresolved, read-only process join only';forecast=2.5;sqc_count+=1
 else:unknown.append({'row':row,'cwd':cwd});continue
 joined.append({'identity':identity,'label':label,'workspace':cwd,'observedRSSKiB':row['rssKiB'],'forecastRAMGiB':forecast,'forecastIsEstimateNotHardCap':True})
if unknown:
 print(json.dumps({'state':'NOT_ENTERED_CURRENT_PEER_JOIN_NEEDED','unknown':unknown}));sys.exit(2)
peerRAM=.5+2.5*max(1,sqc_count)+2.5*shira_active+2*ayala_active+2*daniel_active;peerNEW=.5+3*max(1,sqc_count)+4*shira_active+2*ayala_active+3*daniel_active
mem=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
required=(2.5+1+peerRAM)*1024**3;diskRequired=(4+4+peerNEW)*1024**3
if mem['pressureLevel']==4 or mem['availableEstimateBytes']<required or free<diskRequired:
 print(json.dumps({'state':'NOT_ENTERED_CAPACITY','memory':mem,'disk':free,'requiredRAMBytes':required,'requiredDiskBytes':diskRequired,'joinedPeerRoots':joined}));sys.exit(2)
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes());now=time.time()
ad={'phase':'resolve','agent':'agent-01487939bbb644a78cd91b7d62ec829b','createdAtUnix':now,'startByUnix':now+120,'osRAMGiB':2.5,'osDiskGiB':4,'ownRAMGiB':1,'ownNewGiB':4,'peerRAMGiB':peerRAM,'peerNewGiB':peerNEW,'forecastBasis':'Fresh original20-pin resolver after observed absence of all original managed paths; no warm or foreign-cache credit. Original phase240/whole360/jobs2/guards remain. Cold forecast1GiB RAM/4GiB NEW exceeds original minima. Original memory_state (physical*memory_pressure freePercent) is unchanged; supplemental vm_stat queues are not substituted. OS2.5RAM/4NEW. PeerRAM ordinary.5 plus SQC2.5 per observed family with minimumone still held; no SQC return assumed. PeerNEW ordinary.5+SQC3 per family minimumone. Shira15 returnefeff and Danielcheck5d88 are exact; any currently observed successor adds Shira2.5/4, Ayala2/2, Daniel2/3. Unknown heavy roots refuse. Historical Otz6 futureNEW was qualified separately by root f56dcfd7 preboot receipt and Cherri2 was an unentered forecast, not standing; neither is silently transferred or freed. All retained data and foreign leases unchanged. Fresh current census is required again by original worker. This is one resolve only; BFT/Native/mounted14 each need separate original admission','sourceCustodyReceipt':str(H/'original59-prepare-01/PHYSICAL-CLOSURE.json'),'sourceCustodyReceiptSHA256':sha(H/'original59-prepare-01/PHYSICAL-CLOSURE.json'),'swiftpmMirrorConfig':None,'swiftpmMirrorSHA256':None,'joinedPeerRoots':joined,'actualCensusAt':m.utc(),'actualPreflightMemory':mem,'actualPreflightDiskBytes':free,'qualifiedPeerClosures':[{'path':p,'sha256':h} for p,h in closures],'queue':'P2 Archive separate; no build/native successor reservation'}
ap=E/'ADMISSION.json';ap.write_text(json.dumps(ad,indent=2)+'\n');bp=H/'control/INSTALLATION13DC-ACTUAL-V3.json';assert sha(bp)=='944f34ead86869176305caf20ff324b4b1f1531876c0fef78a752cc8715c36a1'
name='original13dc-resolve-v3-04';label='com.notebook.qa.1e6.'+name
args=['/opt/homebrew/bin/python3.12','-B',str(C),'resolve','--attempt','3','--preparation-attempt','1','--admission',str(ap),'--admission-sha256',sha(ap),'--installation-binding',str(bp),'--installation-binding-sha256',sha(bp),'--gui-label',label]
start=time.monotonic();m.EV=E;m.PHASE='resolve-entry';m.WHOLE_DEADLINE=start+360;m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'state':'ENTERED','at':m.utc(),'phase':'resolve','native':False,'build':False,'ownRAMGiB':1,'ownNEWGiB':4,'commands':[],'guiLabel':label,'admissionSHA256':sha(ap),'wholeDeadlineSeconds':360};m.save('ENTRY.json',r)
try:
 code,closed=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(H/'control/submit_gui_job.py'),name,*args],H,m.ENV,timeout=8,phase='original-submit-gui');r['commands'].append({'phase':'original-submit-gui','exitCode':code,'closure':closed});assert code==0
 identity=None
 while time.monotonic()-start<330:
  ip=EV/'CONTROLLER-IDENTITY.json';rp=EV/'RESULT.json'
  if ip.is_file():identity=json.loads(ip.read_text())
  if rp.is_file() and identity and m.process_identity(identity['pid']) is None:break
  time.sleep(.2)
 else:r['workerReturnWait']='original deadline reached; original independent closer still required'
 remaining=360-(time.monotonic()-start)
 assert remaining>0
 rc,cl=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(V),'resolve','--attempt','3'],H,m.ENV,timeout=min(30,remaining),phase='original-independent-close');r['commands'].append({'phase':'original-independent-close','exitCode':rc,'closure':cl})
 actual=json.loads((EV/'RESULT.json').read_text());full=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text())
 r.update(originalResult=actual['state'],originalError=actual.get('error'),originalResultSHA256=sha(EV/'RESULT.json'),physicalState=full['state'],physicalSHA256=sha(EV/'PHYSICAL-CLOSURE.json'),nextPhaseEligible=full['nextPhaseEligible'],resolvedDependencies=actual.get('resolvedDependencies'),state='COMPLETE' if rc==0 and actual['state']=='RESOLVED' and full['nextPhaseEligible'] else 'FAILED_PRESERVED')
except BaseException as e:r.update(state='FAILED_PRESERVED',error=repr(e))
finally:r.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start);m.EV=E;m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
