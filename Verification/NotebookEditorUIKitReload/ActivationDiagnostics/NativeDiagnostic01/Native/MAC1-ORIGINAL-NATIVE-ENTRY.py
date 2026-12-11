import os,sys,json,time,pathlib,hashlib,fcntl,subprocess,importlib.util,stat,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');control=root/'native-uikit4-diagnostic-format02';ev=root/'native-uikit4-diagnostic-test-01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and not ev.exists()
assert sha(control/'run_uikit4.py')=='e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a'
assert sha(control/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
assert sha(root/'native-uikit4-diagnostic-format02-source-stage-02/PHYSICAL-CLOSURE.json')=='a9f014985eefbc991e9931dedaf3072adad916bbdf62e4e69d6f8b0c6ca07e66'
assert sha(root/'native-uikit4-diagnostic-build-01/PHYSICAL-CLOSURE.json')=='d86f8b36bc1e23ef2e72a9db998aa242c2b6b88c4cd9e9fb1192407ac23ec1e7'
assert sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json')=='c7875d534db42dc619471d2780326179d2e681dd727037e9410ee238e6ee4216'
peer=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/original-natural-resolve-04/PHYSICAL-CLOSURE.json');assert sha(peer)=='67ff4dbf8c37580c3f60d82f833a49e34fb3d7ac1544b8af317f92297fdc6e5f'
p2=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/native-uikit4-diagnostic-format02/CURRENT-P2-WARM-FULL-accc8885.json');assert sha(p2)=='accc8885ebecaf7f728145a1fcd3394bc52b7e6801b4c09942d24476a4fb770f'
closed_peer_pins=[('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-03/PHYSICAL-EXTERNAL-SUPPLEMENT.json', '5bb632f1bcde68a6f0a67846a1516981356999ae53d81ef066850048704f03a4'), ('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01/STREAM-PHYSICAL-CLOSURE-01.json', 'd29992d3bea1868d6c65d4313b442598748bbb8033d22b5abd04c702d9fabd2d'), ('/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-import-01/PACKET-RETIREMENT-20261211-2152.json', '8ff7a8af749d777768ad4b7d3e28a936eec5bcf1f21b920a2ab362fdbd488557')]
for closed_path,expected_sha in closed_peer_pins:assert sha(closed_path)==expected_sha
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='test';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json').read_text());env=m.original_environment();now=time.time();host=m.metadata(['/bin/hostname'],env);assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
forecast={'rootAgentID':m.ROOT_AGENT,'phase':'uikit4-test','hostname':host,'observedAtEpoch':now,'workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':'One original diagnostic native4 on exact5e436/fourpins/currentBFT6bd3/FULL42af. Historical resolve4ebd/c787 reused only through pinnedcompatibility86330; no resolution/build repeated. Exact owned2982 originalcreationbfab and nativeFULL347f are preserved; same initializeddevice/runtime is reverified Shutdown and reused with no creation/erase. Measured warmledgerb80e charges fullsignedapp twice, entireprior original4output,128MiBadditionalwarmboot/logtemp plus48521216growthheadroom, noAPFSsaving or measuredpeak claim. Current Inspector04 FULL67ff at22:31:21 and explicit05 NOT_ENTERED/current0 are consumed. Authentic P2 warmFULLaccc at22:23:57/current0/coldNOT_ENTERED is copied byte-exact from the owner GCP receipt solely for local hash-bound intake; direct admission message26d718 preserves this native GUI window. No closed or proposed peer is charged active; any new actual phase requires a fresh join and any new heavy process refuses. Both301historicalProducts remain retained. Original3RAM/OS4disk/OS2.5RAM/.5ordinary/60boot180bootstatus360test60extract60shutdown/fourselectors/exactactions unchanged.','ownNeedGiB':.375,'foreignMarginGiB':.5,'osMarginGiB':4.0,'ownRAMNeedGiB':3.0,'foreignRAMMarginGiB':.5,'osRAMMarginGiB':2.5,'foreignPhases':[{'owner':'ordinarymetadata','RAMGiB':.5,'newDiskGiB':.5}],'originalTestSeconds':360,'originalBootSeconds':60,'originalBootstatusSeconds':180,'originalExtractSeconds':60,'originalShutdownSeconds':60,'outerObservationDeadlineEpoch':now+900,'noAutomaticRetry':True,'futureNEWBytes':402653184,'sourceSpecificWarmForecastSHA256':'b80eea33a26070a49b6525ee71445cc55d67952bf00842e74ba5b28dfe43c5d0','forecastIsMeasuredPeak':False,'noAPFSGainClaim':True}
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for p in locks:
  h=p.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 heavy=[]
 for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
  row=line.strip().split(None,3)
  if len(row)==4 and pathlib.Path(row[3]).name in ['xcodebuild','swift-frontend','clang','xctest','swift-test','swift']:heavy.append(row)
 assert not heavy,heavy
 assert sha(root/'native-uikit4-diagnostic-build-02/RESULT.json')=='6bd3fe8034871a2bdd7274ba899a9a676e8f1a7c8c7fa88dd887f0b713264f12'
 assert sha(root/'native-uikit4-diagnostic-build-02/PHYSICAL-CLOSURE.json')=='42af41abde8f883fb1343852451c929ba476aa09bfeed034232ca9ec7d9aad38'
 previous_owner=root/'native-uikit4-test-01/SIMULATOR-OWNERSHIP.json';previous_full=root/'native-uikit4-test-01/PHYSICAL-CLOSURE.json'
 assert sha(previous_owner)=='bfab217b162aad02dfd06d84482810da56be0bf5e6de97d1b2c271ae237ae635'
 assert sha(previous_full)=='347f7ae6abcf400779a07c0769d6f36fc4883aac6d650c2a5c32ba26360f4bee'
 owner=json.loads(previous_owner.read_text());assert owner['rootAgentID']==m.ROOT_AGENT and owner['workspaceRoot']==str(root) and owner['udid']=='2982A12E-3932-4539-AD74-80827F789A42'
 devices=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env))
 selected=[d for runtime,rows in devices['devices'].items() if runtime==owner['runtime'] for d in rows if d['udid']==owner['udid']]
 assert len(selected)==1 and selected[0]['state']=='Shutdown' and selected[0]['isAvailable'] is True
 assert selected[0]['name']==owner['name'] and selected[0]['deviceTypeIdentifier']==owner['deviceTypeIdentifier']
 forecast['observedAtEpoch']=time.time();admission=m.capacity(forecast,env);ev.mkdir()
 owner={**owner,'sourceSHA':m.SOURCE_SHA,'observedAtEpoch':time.time(),'initialState':'Shutdown','createdThisAttempt':False,'previousOwnershipSHA256':sha(previous_owner),'previousNativeFullSHA256':sha(previous_full),'ownershipEvidence':'This exact device2982 was created by the original owned UIKit4 phase; originalcreation identity/closure bfab and FULL347f are verified. No foreign or retired device is adopted. Current exact device name/type/runtime/Shutdown and exclusive normal ROOT operation lock are reverified; fresh current P2 GUI and Inspector FULL required. Existing initialized device is reused without creation, erase or newruntime.'}
 (ev/'SIMULATOR-OWNERSHIP.json').write_text(json.dumps(owner,indent=2)+'\n')
 (ev/'PHASE-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
 (ev/'PREENTRY.json').write_text(json.dumps({'at':m.utc(),'capacity':admission,'currentHeavy':heavy,'normalLocksFree':[str(p)for p in locks],'BFTResultSHA256':sha(root/'native-uikit4-diagnostic-build-02/RESULT.json'),'BFTFullSHA256':sha(root/'native-uikit4-diagnostic-build-02/PHYSICAL-CLOSURE.json'),'inspectorFullSHA256':sha(peer),'P2FullSHA256':sha(p2),'ownedDevice':selected[0],'noCreation':True,'nativeCases':0},indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
name='editor-uikit4-diagnostic-5d1c1ec6-test01';command=['/usr/bin/python3',str(control/'submit_gui_job.py'),name,'/usr/bin/python3',str(control/'run_uikit4.py'),'test','--attempt','1','--resolver-attempt','1','--build-attempt','2']
r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env);(ev/'SUBMIT.json').write_text(json.dumps({'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10);(ev/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
match=re.search(r'\bpid = (\d+)',state.stdout);identity=None
if match:identity=m.process_identity(int(match.group(1)))
if identity is None and (ev/'RESULT.json').is_file():identity=json.loads((ev/'RESULT.json').read_text()).get('runnerIdentity')
assert identity is not None,'Actual runner identity unavailable'
dispatch={'at':m.utc(),'label':label,'pid':identity['pid'],'runnerIdentity':identity,'phase':'test','sourceSHA':m.SOURCE_SHA,'command':command,'freeDiskBytes':admission['freeDiskBytes'],'estimatedAvailableMemoryBytes':admission['estimatedAvailableMemoryBytes'],'nativeCases':0,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'forecastSHA256':sha(ev/'PHASE-FORECAST.json')};(ev/'DISPATCH.json').write_text(json.dumps(dispatch,indent=2)+'\n')
print(json.dumps({'dispatch':dispatch,'dispatchSHA256':sha(ev/'DISPATCH.json'),'simulatorOwnershipSHA256':sha(ev/'SIMULATOR-OWNERSHIP.json'),'evidence':str(ev),'alreadyTerminal':(ev/'RESULT.json').exists()}))
