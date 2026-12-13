from pathlib import Path
import os,sys,json,hashlib,importlib.util,time,subprocess,shutil
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6');SDK=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');E=H/'entry-build-v3-03';EV=H/'original59-build-01';C=H/'control/run_union10_native_host.no-maintenance-v3.py';V=H/'control/physical_close.no-maintenance-v3.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not E.exists() and not EV.exists() and os.getuid()==501
assert sha(C)=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026' and sha(V)=='34501118f5a272e7ceca93acadf6cc21dfb5f34729c9cc479c4a24e076cb5db6'
private_helper=H/'control/managed-storage-no-maintenance13dc'
for helper_name,helper_hash in {'mac_storage612.original.py': '612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9', 'mac_storage_no_maintenance.py': 'a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495', 'storage_pressure_v4.py': '6444822d29833c700ef25d8cc73c9afc474d589a6b66851bee5d1f237f3218c3', 'storage_retire_v4.py': '7119ab0db1026d2537d855b16d807d01a6b8705549080dd605ef530ec33eb15a'}.items():assert sha(private_helper/helper_name)==helper_hash,helper_name
sp=importlib.util.spec_from_file_location('original_custody_resolve_entry',SDK/'original-control-f871/run_union10_native_host.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
closures=[
('/Users/m1/builds/pinkha-v3-ayala-ui-49d39a71-36d7adfc/ui-build-validation/PHYSICAL_CLOSURE.json','c74def2161664f602d352cc70f81b0011cafe663dd0e00c38112bdde7cda833b'),
('/Users/m1/builds/pinkha-docx-current-lilach-49d39a71-mac2/candidate/evidence/original20-current-attempt02/INDEPENDENT-CLOSURE.json','60fa49776225a4ea5dab8a1a2f68e12b1c9255fb2babaec9b6539c36276f65d0'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/mac-check-attempt01/CLOSURE.json','5d88a0c3d690777ebb737f16f1edc55dfdfad4f7bdf604d6bd26620f4b09ca75'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/native-artifact03/CLOSURE.json','7c9dc8f8e429fc1fcf07ca44c56973b5000a8f3b28b3d84f424f4ca69d9812f5')]
closures.append(('/Users/m1/builds/pinkha-shira-v3-49d39a71/bft-attempt09/INDEPENDENT_RETURN_1630.json','18ba5e0e6637889ea3840076461643105d986047234770c9c71813b510a3f147'))
for p,h in closures:assert sha(p)==h
oq=H/'inputs/OLD-OTZ-PREBOOT-QUALIFICATION.original.json'
assert sha(oq)=='1f5f3a54b234de84db1baa6d1f5649e7fe551565f3b714aac8408382977c62f4'
oqv=json.loads(oq.read_text())
assert oqv['historicalFutureIncrementalBytes']==0 and oqv['sourceCustodyAndOriginalResult']=='UNKNOWN_NOT_REQUALIFIED' and not oqv['leaseOrSourceModified']
assert sha(H/'original59-prepare-01/PHYSICAL-CLOSURE.json')=='446f556bc8c2c63fec4f5fe53cf07ce77e6ae7f7e751dd4d9c99e572b7569053'
assert sha(H/'original59-resolve-01/PHYSICAL-CLOSURE.json')=='e0d84f6bf086e6babe50660563346eb0eed81663fc3944478eb3eeb56e57ca70'
assert sha(H/'entry-late-return-v3-01/OUTER-PHYSICAL-READBACK.json')=='eedb3c5898a19ad0054afe37acf3039406e50dabb2043915a583e884c8652874'
assert sha(H/'original59-resolve-02/PHYSICAL-CLOSURE-LATE-V3-01.json')=='75ad413983c84872376f07ea68df451e9845ecdd28434be72c6de1e509dd7b94'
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
 if cwd.startswith('/Users/m1/builds/sqc'):
  label='Actual SQC4af3 Swift family at '+cwd+'; ownership name unresolved, read-only process join only';forecast=2.5;sqc_count+=1
 else:unknown.append({'row':row,'cwd':cwd});continue
 joined.append({'identity':identity,'label':label,'workspace':cwd,'observedRSSKiB':row['rssKiB'],'forecastRAMGiB':forecast,'forecastIsEstimateNotHardCap':True})
if unknown:
 print(json.dumps({'state':'NOT_ENTERED_CURRENT_PEER_JOIN_NEEDED','unknown':unknown}));sys.exit(2)
peerRAM=.5+.5+2.5*max(1,sqc_count);peerNEW=4
mem=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
required=(2.5+4+peerRAM)*1024**3;diskRequired=(4+2.5+peerNEW)*1024**3
if mem['pressureLevel']==4 or mem['availableEstimateBytes']<required or free<diskRequired:
 print(json.dumps({'state':'NOT_ENTERED_CAPACITY','memory':mem,'disk':free,'requiredRAMBytes':required,'requiredDiskBytes':diskRequired,'joinedPeerRoots':joined}));sys.exit(2)
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes());now=time.time()
ad={'phase':'build','agent':'agent-01487939bbb644a78cd91b7d62ec829b','createdAtUnix':now,'startByUnix':now+120,'osRAMGiB':2.5,'osDiskGiB':4,'ownRAMGiB':4,'ownNewGiB':2.5,'peerRAMGiB':peerRAM,'peerNewGiB':peerNEW,'forecastBasis':'Original BFT minimum4RAM/2.5NEW; whole1440/settings240/BFT900/jobs2 unchanged. Current live SQC roots retain2.5RAM per observed family with minimumone until qualified return; ordinary.5RAM/.5NEW, Lilach archive forecast.5/.5. Historical oldOtz6NEW future is zero only for pre-boot invocation, per rootf56dcfd7 qualification1f5f3a54: originallease e4e0c479 predates currentboot; originalPIDs absenttwice. Lease/source/retainedbytes remain unchanged and originalresult/sourcecustodyUNKNOWN. This is not an allocation claim for any newOtz scope. SQC3NEW aggregate remains. Accounting correction: earlier generic Cherri2NEW had no bound owner/lease/receipt. Tamar current msg-f9b6a912297d47efa17dfc6274943876 states new stream1/1 and intake1/1 are NOT_ENTERED, not standing allocations; no2NEW is reserved for these proposals. This is not a Cherri4/Mac1 return and preserves all earlier forecasts unchanged. Daniel check5d88 and Shira09 independent18ba actually returned; proposed successors are not standing allocations. Any unexpected build root refuses this admission until concrete current peer binding. No source/pins/gates changed. Original resolve02 already passed; failed old closef1ee/deadline are preserved. Source custody is newly qualified75ad with independently returned outereedb; not old whole-attempt success.','sourceCustodyReceipt':str(H/'original59-resolve-02/PHYSICAL-CLOSURE-LATE-V3-01.json'),'sourceCustodyReceiptSHA256':sha(H/'original59-resolve-02/PHYSICAL-CLOSURE-LATE-V3-01.json'),'lateResolvePhysicalQualification':True,'lateQualificationOuterReceipt':str(H/'entry-late-return-v3-01/OUTER-PHYSICAL-READBACK.json'),'lateQualificationOuterReceiptSHA256':sha(H/'entry-late-return-v3-01/OUTER-PHYSICAL-READBACK.json'),'swiftpmMirrorConfig':None,'swiftpmMirrorSHA256':None,'joinedPeerRoots':joined,'actualCensusAt':m.utc(),'actualPreflightMemory':mem,'actualPreflightDiskBytes':free,'qualifiedPeerClosures':[{'path':p,'sha256':h} for p,h in closures],'historicalOtzFutureOnlyQualification':{'path':str(oq),'sha256':sha(oq),'rootCommit':'f56dcfd7fdb2228000998e8fa775f5983c19d343'},'queue':'P2 Archive separate; no native successor reservation'}
ap=E/'ADMISSION.json';ap.write_text(json.dumps(ad,indent=2)+'\n');bp=H/'control/INSTALLATION13DC-ACTUAL-V3.json';assert sha(bp)=='944f34ead86869176305caf20ff324b4b1f1531876c0fef78a752cc8715c36a1'
name='original13dc-build-v3-03';label='com.notebook.qa.1e6.'+name
args=['/opt/homebrew/bin/python3.12','-B',str(C),'build','--attempt','1','--preparation-attempt','1','--resolver-attempt','2','--admission',str(ap),'--admission-sha256',sha(ap),'--installation-binding',str(bp),'--installation-binding-sha256',sha(bp),'--gui-label',label]
start=time.monotonic();m.EV=E;m.PHASE='build-entry';m.WHOLE_DEADLINE=start+1440;m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'state':'ENTERED','at':m.utc(),'phase':'build','native':False,'build':True,'ownRAMGiB':4,'ownNEWGiB':2.5,'commands':[],'guiLabel':label,'admissionSHA256':sha(ap),'wholeDeadlineSeconds':1440};m.save('ENTRY.json',r)
try:
 code,closed=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(H/'control/submit_gui_job.py'),name,*args],H,m.ENV,timeout=8,phase='original-submit-gui');r['commands'].append({'phase':'original-submit-gui','exitCode':code,'closure':closed});assert code==0
 identity=None
 while time.monotonic()-start<1410:
  ip=EV/'CONTROLLER-IDENTITY.json';rp=EV/'RESULT.json'
  if ip.is_file():identity=json.loads(ip.read_text())
  if rp.is_file() and identity and m.process_identity(identity['pid']) is None:break
  time.sleep(.2)
 else:r['workerReturnWait']='original deadline reached; original independent closer still required'
 remaining=1440-(time.monotonic()-start)
 assert remaining>0
 rc,cl=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(V),'build','--attempt','1'],H,m.ENV,timeout=min(30,remaining),phase='original-independent-close');r['commands'].append({'phase':'original-independent-close','exitCode':rc,'closure':cl})
 actual=json.loads((EV/'RESULT.json').read_text());full=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text())
 r.update(originalResult=actual['state'],originalError=actual.get('error'),originalResultSHA256=sha(EV/'RESULT.json'),physicalState=full['state'],physicalSHA256=sha(EV/'PHYSICAL-CLOSURE.json'),nextPhaseEligible=full['nextPhaseEligible'],resolvedDependencies=actual.get('resolvedDependencies'),state='COMPLETE' if rc==0 and actual['state']=='BUILT_FOR_TESTING' and full['nextPhaseEligible'] else 'FAILED_PRESERVED')
except BaseException as e:r.update(state='FAILED_PRESERVED',error=repr(e))
finally:r.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start);m.EV=E;m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
