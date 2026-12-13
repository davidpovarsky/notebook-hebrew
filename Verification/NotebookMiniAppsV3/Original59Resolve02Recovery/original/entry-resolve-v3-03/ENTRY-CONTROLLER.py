from pathlib import Path
import os,sys,json,hashlib,importlib.util,time,subprocess,shutil
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6');SDK=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');E=H/'entry-resolve-v3-03';EV=H/'original59-resolve-02';C=H/'control/run_union10_native_host.py';V=H/'control/physical_close.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not E.exists() and not EV.exists() and os.getuid()==501
assert sha(C)=='7337fc607b1d34851d8bb2a9102066dc14d5a680760e95c3a4f71cdac7a058bc' and sha(V)=='48656beb1635c24d24be29851627e13d50e4d65d5122b9b095800ea3312b089f'
sp=importlib.util.spec_from_file_location('original_custody_resolve_entry',SDK/'original-control-f871/run_union10_native_host.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
closures=[
('/Users/m1/builds/pinkha-v3-ayala-ui-49d39a71-36d7adfc/ui-build-validation/PHYSICAL_CLOSURE.json','c74def2161664f602d352cc70f81b0011cafe663dd0e00c38112bdde7cda833b'),
('/Users/m1/builds/pinkha-docx-current-lilach-49d39a71-mac2/candidate/evidence/original20-current-attempt02/INDEPENDENT-CLOSURE.json','60fa49776225a4ea5dab8a1a2f68e12b1c9255fb2babaec9b6539c36276f65d0'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/mac-install-attempt02/CLOSURE.json','0d8432e60354be7f2bee8fdfdec11ec5f06391dcfef2f2fcc90a3703d4d0ef91'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/native-artifact03/CLOSURE.json','7c9dc8f8e429fc1fcf07ca44c56973b5000a8f3b28b3d84f424f4ca69d9812f5')]
closures.append(('/Users/m1/builds/pinkha-shira-v3-49d39a71/bft-attempt09/INDEPENDENT_RETURN_1630.json','18ba5e0e6637889ea3840076461643105d986047234770c9c71813b510a3f147'))
for p,h in closures:assert sha(p)==h
assert sha(H/'original59-prepare-01/PHYSICAL-CLOSURE.json')=='446f556bc8c2c63fec4f5fe53cf07ce77e6ae7f7e751dd4d9c99e572b7569053'
assert sha(H/'original59-resolve-01/PHYSICAL-CLOSURE.json')=='e0d84f6bf086e6babe50660563346eb0eed81663fc3944478eb3eeb56e57ca70'
assert sha(H/'entry-resolve-v3-02/OUTER-PHYSICAL-READBACK.json')=='55bb4a3137883663db53464150743d89f4a61fd8026894730e1bd03b6ef117a5'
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
joined=[];unknown=[];sqc_count=0;shira_active=0;ayala_active=0
for row in top:
 pid=row['pid']
 p=subprocess.run(['/usr/sbin/lsof','-a','-p',str(pid),'-d','cwd','-Fn'],capture_output=True,text=True,timeout=5)
 cwds=[s[1:] for s in p.stdout.splitlines() if s.startswith('n')]
 identity=m.process_identity(pid)
 if identity is None:continue
 if len(cwds)!=1:unknown.append({'row':row,'cwd':cwds});continue
 cwd=cwds[0]
 if cwd=='/Users/m1/builds/pinkha-shira-v3-49d39a71/source':label='Shira actual successor, original maximum aggregateRSS2.5GiB and8GiBNEW';forecast=2.5;shira_active+=1
 elif cwd.startswith('/Users/m1/builds/pinkha-v3-ayala-ui-49d39a71-'):label='Ayala current UI-only build family, forecast2GiB/2NEW';forecast=2;ayala_active+=1
 elif cwd.startswith('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c'):label='Daniel actual source03; full2GiB/3NEW held until qualified return';forecast=2
 elif cwd.startswith('/Users/m1/builds/sqc'):
  label='Actual SQC4af3 Swift family at '+cwd+'; ownership name unresolved, read-only process join only';forecast=2.5;sqc_count+=1
 else:unknown.append({'row':row,'cwd':cwd});continue
 joined.append({'identity':identity,'label':label,'workspace':cwd,'observedRSSKiB':row['rssKiB'],'forecastRAMGiB':forecast,'forecastIsEstimateNotHardCap':True})
if unknown:
 print(json.dumps({'state':'NOT_ENTERED_CURRENT_PEER_JOIN_NEEDED','unknown':unknown}));sys.exit(2)
peerRAM=.5+2+.5+2.5*max(1,sqc_count)+2.5*shira_active+2*ayala_active;peerNEW=15+8*shira_active+2*ayala_active
mem=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
required=(2.5+.75+peerRAM)*1024**3;diskRequired=(4+2+peerNEW)*1024**3
if mem['pressureLevel']==4 or mem['availableEstimateBytes']<required or free<diskRequired:
 print(json.dumps({'state':'NOT_ENTERED_CAPACITY','memory':mem,'disk':free,'requiredRAMBytes':required,'requiredDiskBytes':diskRequired,'joinedPeerRoots':joined}));sys.exit(2)
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes());now=time.time()
ad={'phase':'resolve','agent':'agent-01487939bbb644a78cd91b7d62ec829b','createdAtUnix':now,'startByUnix':now+120,'osRAMGiB':2.5,'osDiskGiB':4,'ownRAMGiB':.75,'ownNewGiB':2,'peerRAMGiB':peerRAM,'peerNewGiB':peerNEW,'forecastBasis':'Original cold APP20 resolver .75RAM/2NEW; original240s resolve/360s whole. New observed16:38 condition: only1 SQC Swift family, prior3 families absent from live census; original Shira09 independent18ba5e0e genuinely returned and source10 proposal is not a standing reservation per msg-d94459d. PeerRAM ordinary.5+Daniel source03 full2 (actualENTRY1644f748; terminal alone not release)+Lilach archive.5+SQC2.5 per observed family, minimumone while sequential tests continue. Any actual Shira successor adds2.5, any actual Ayala UI family adds2. No original gate/metric changed. PeerNEW15=oldOtz6+Cherri2+Daniel3+SQC3+ordinary.5+Lilach.5; any actual Shira adds8/Ayala adds2. Proposed future tasks require their own fresh admission and receive ours on entry. Prior source prepare and peer returns exact; original source/controller/lock/pins preserved.','sourceCustodyReceipt':str(H/'original59-prepare-01/PHYSICAL-CLOSURE.json'),'sourceCustodyReceiptSHA256':sha(H/'original59-prepare-01/PHYSICAL-CLOSURE.json'),'swiftpmMirrorConfig':None,'swiftpmMirrorSHA256':None,'joinedPeerRoots':joined,'actualCensusAt':m.utc(),'actualPreflightMemory':mem,'actualPreflightDiskBytes':free,'qualifiedPeerClosures':[{'path':p,'sha256':h} for p,h in closures],'queue':'P2 Archive separate; no build/native successor reservation'}
ap=E/'ADMISSION.json';ap.write_text(json.dumps(ad,indent=2)+'\n');bp=H/'control/INSTALLATION13DC-ACTUAL-V3.json';assert sha(bp)=='944f34ead86869176305caf20ff324b4b1f1531876c0fef78a752cc8715c36a1'
name='original13dc-resolve-v3-03';label='com.notebook.qa.1e6.'+name
args=['/opt/homebrew/bin/python3.12','-B',str(C),'resolve','--attempt','2','--preparation-attempt','1','--admission',str(ap),'--admission-sha256',sha(ap),'--installation-binding',str(bp),'--installation-binding-sha256',sha(bp),'--gui-label',label]
start=time.monotonic();m.EV=E;m.PHASE='resolve-entry';m.WHOLE_DEADLINE=start+360;m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'state':'ENTERED','at':m.utc(),'phase':'resolve','native':False,'build':False,'ownRAMGiB':.75,'ownNEWGiB':2,'commands':[],'guiLabel':label,'admissionSHA256':sha(ap),'wholeDeadlineSeconds':360};m.save('ENTRY.json',r)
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
 rc,cl=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(V),'resolve','--attempt','2'],H,m.ENV,timeout=min(30,remaining),phase='original-independent-close');r['commands'].append({'phase':'original-independent-close','exitCode':rc,'closure':cl})
 actual=json.loads((EV/'RESULT.json').read_text());full=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text())
 r.update(originalResult=actual['state'],originalError=actual.get('error'),originalResultSHA256=sha(EV/'RESULT.json'),physicalState=full['state'],physicalSHA256=sha(EV/'PHYSICAL-CLOSURE.json'),nextPhaseEligible=full['nextPhaseEligible'],resolvedDependencies=actual.get('resolvedDependencies'),state='COMPLETE' if rc==0 and actual['state']=='RESOLVED' and full['nextPhaseEligible'] else 'FAILED_PRESERVED')
except BaseException as e:r.update(state='FAILED_PRESERVED',error=repr(e))
finally:r.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start);m.EV=E;m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
