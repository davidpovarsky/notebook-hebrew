import os,sys,json,time,pathlib,hashlib,fcntl,subprocess,importlib.util,stat,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');control=root/'native-uikit-reload-ui01';ev=root/'native-uikit-reload-ui01-build-01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and not ev.exists()
assert sha(control/'run_uikit4.py')=='b06485698cf0274ebe5705e14379e099e972cc08f2a169b04c5785132746f5fa'
assert sha(control/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
assert sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json')=='c7875d534db42dc619471d2780326179d2e681dd727037e9410ee238e6ee4216'
peer=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/original-a2ui-prerequisite-01/PHYSICAL-CLOSURE.json');assert sha(peer)=='f194b0134dc8f6285b757aaa362435023c2a969bcc2b35acf2fee107a88612a2'
closed_peer_pins=[(str(root/'native-uikit-reload-ui01-source-stage-01/PHYSICAL-CLOSURE.json'),'47a2f12f53a87405ea3126d451995917033458bc0c6aa00cbb8f92e2bb743ab1'),(str(root/'native-uikit4-diagnostic-test-02/PHYSICAL-CLOSURE.json'),'14e05c71d687463de77419464ef225d59e564650cce3afaab5bd755ea2ba8a77'),(str(root/'retire-closed-uikit4-1785-01/PHYSICAL-CLOSURE.json'),'0fb88579ac1547719b38fbd0bb3f5feb4556402a76f96f8a1e7bfbf12361f110'),('__CURRENT_P2_PHYSICAL_PATH__','__CURRENT_P2_PHYSICAL_SHA__')]
for closed_path,expected_sha in closed_peer_pins:assert sha(closed_path)==expected_sha
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='build';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text());env=m.original_environment();now=time.time();host=m.metadata(['/bin/hostname'],env);assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
forecast={'rootAgentID':m.ROOT_AGENT,'phase':'uikit4-build','hostname':host,'observedAtEpoch':now,'workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':'__CURRENT_PEER_AUTHORITY__ Exact eb825 published source-stage FULL47a2 verifies440source/4pins/current301/historical903. Reuse original strict4-pin resolve4ebd/FULLc787 only through pinned five-input and project-object compatibility. New supported XCTest UI target requires actual generated UI runner/target/descriptor and both manifests/signatures. Compiler caches were retired; declared3GiB NEW is a conservative cold forecast including NEW exact d2 Products301 retention247111680B. Debit only that completed verified copy; remaining2974113792B. No previous historical copy debit, no APFS gain/peak claim. OriginalOS4disk/2.5RAM,ordinary.5/.5,RAM3,900/jobs2 and custody remain; no native autochain.','ownNeedGiB':3.0,'foreignMarginGiB':__PEER_NEW_PLUS_ORDINARY_GIB__,'osMarginGiB':4.0,'ownRAMNeedGiB':3.0,'foreignRAMMarginGiB':__PEER_RAM_PLUS_ORDINARY_GIB__,'osRAMMarginGiB':2.5,'foreignPhases':__ACTUAL_PEER_PHASES__,'originalBuildCommandSeconds':900,'jobs':2,'outerObservationDeadlineEpoch':now+1020,'noBFTOrNativeAutochain':True,'measuredRetainedState':{'currentProductManifestSHA256':'4af6d8fd403d1ed11ef8d10d8c1461711d08d96bc2a9609ac3c86868e3bf2ff5','currentProductMembers':301,'currentProductLogicalBytes':246385027,'newProductPreservationReservationBytes':247111680,'priorEntireDerivedMeasuredBytes':848740352,'extraTemporaryLogAndIndexBytes':134217728,'newUITargetColdForecastHeadroomBytes':1991155712,'forecastIsMeasuredPeak':False,'allWarmCachesRetained':False,'newCurrentProductsRetentionIncluded':True,'priorHistoricalRetentionsNotDebited':True,'forecastLedgerSHA256':'539a082f16e97711db3bfebb69f27cc9ef03cd6c4e0bc7915869bac17b6f8e76'}}
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for p in locks:
  h=p.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 heavy=[]
 for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
  row=line.strip().split(None,3)
  if len(row)==4 and pathlib.Path(row[3]).name in ['xcodebuild','swift-frontend','clang','xctest','swift-test','swift']:heavy.append(row)
 assert not heavy,heavy
 admission=m.capacity(forecast,env);ev.mkdir();(ev/'TOTAL-ENTRY-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n');(ev/'TOTAL-ENTRY-ADMISSION.json').write_text(json.dumps(admission,indent=2)+'\n')
 previous_path=root/'native-uikit-reload-ui01-source-stage-01/PRESERVED-CURRENT-PRODUCTS.json';previous=json.loads(previous_path.read_text());assert len(previous['files'])==301 and sum(r['bytes'] for r in previous['files'])==246385027
 assert previous['priorBFTResultSHA256']=='65bdec2ee237305ccb999a3338cd48c0b09382b9bfd8742fd635f734c96a1469'
 current_manifest=root/'native-uikit4-diagnostic-build-03/CURRENT-PRODUCTS-MANIFEST.json';assert sha(current_manifest)=='4af6d8fd403d1ed11ef8d10d8c1461711d08d96bc2a9609ac3c86868e3bf2ff5' and previous['files']==json.loads(current_manifest.read_text())['files']
 products=pathlib.Path('/Users/m1/caches/managed/derived/40468b72adab42877bc28607/Build/Products');destination=root/'historical-uikit4-d2-automation-native02'/'Products';assert not destination.exists()
 def verify(folder):
  bad=[]
  for row in previous['files']:
   p=folder/row['path']
   if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:bad.append(row['path'])
  assert not bad,bad
 verify(products);destination.parent.mkdir(exist_ok=False)
 intent={'at':m.utc(),'source':str(products),'destination':str(destination),'members':301,'manifestSHA256':sha(previous_path),'originalBFTSHA256':previous['priorBFTResultSHA256'],'originalDescriptorSHA256':'511d9646acc26a29f5435ef3eb4fba0db622a6eac839e1b8a7be0de1adac01d5','preservedBuildSource':'d2ee3e5d2551456a9737f31f5397073d60a223e8','preservedNativeStatus':'1 PASS / 3 FAIL; no native acceptance','withinBuildForecast':True}
 (ev/'HISTORICAL-PRODUCT-RETENTION-INTENT.json').write_text(json.dumps(intent,indent=2)+'\n')
 code,closed=m.run_owned(['/usr/bin/ditto',str(products),str(destination)],root,env,60,phase='retain-uikit4-products');assert code==0;verify(destination);verify(products)
 (destination.parent/'PRODUCTS-MANIFEST.json').write_text(json.dumps(previous,indent=2)+'\n')
 (ev/'HISTORICAL-PRODUCT-RETENTION.json').write_text(json.dumps({**intent,'at':m.utc(),'verifiedMembers':301,'sourceUnchanged':True,'ownedPhaseClosed':closed},indent=2)+'\n')
 total_new_bytes=3221225472;completed_retention_reservation_bytes=247111680;remaining_new_bytes=2974113792
 assert total_new_bytes-completed_retention_reservation_bytes==remaining_new_bytes and forecast['ownNeedGiB']==total_new_bytes/1024**3
 assert len(previous['files'])==301
 accounting={'at':m.utc(),'totalOwnNEWBudgetBytes':total_new_bytes,'completedReservedRetentionBytes':completed_retention_reservation_bytes,'remainingOwnNEWBudgetBytes':remaining_new_bytes,'completionReceiptSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'verifiedProductMembers':301,'sourceAndDestinationVerifiedBeforeDebit':True,'notAPFSOrExclusivePhysicalGainClaim':True,'basis':'Debit only the completed reserved exact301-file preservation step; conservative cold new-UI-target rewrite/temp allowance and all OS/peer/RAM/deadline guards remain.'}
 (ev/'RETENTION-BUDGET-ACCOUNTING.json').write_text(json.dumps(accounting,indent=2)+'\n')
 forecast={**forecast,'ownNeedGiB':remaining_new_bytes/1024**3,'observedAtEpoch':time.time(),'totalOwnNEWBudgetBytes':total_new_bytes,'completedReservedRetentionBytes':completed_retention_reservation_bytes,'remainingOwnNEWBudgetBytes':remaining_new_bytes,'retentionBudgetAccountingSHA256':sha(ev/'RETENTION-BUDGET-ACCOUNTING.json')}
 (ev/'PHASE-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
 admission=m.capacity(forecast,env)
 (ev/'PREENTRY.json').write_text(json.dumps({'at':m.utc(),'capacity':admission,'currentHeavy':heavy,'normalLocksFree':[str(p) for p in locks],'resolverResultSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/RESULT.json'),'resolverFullSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json'),'inspectorFullSHA256':sha(peer),'historicalProductRetentionSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'nativeCases':0},indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
name='editor-uikit-reload-ui-5d1c1ec6-build01';command=['/usr/bin/python3',str(control/'submit_gui_job.py'),name,'/usr/bin/python3',str(control/'run_uikit4.py'),'build','--attempt','1','--resolver-attempt','1']
r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env);(ev/'SUBMIT.json').write_text(json.dumps({'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10);(ev/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
match=re.search(r'\bpid = (\d+)',state.stdout);identity=None
if match:identity=m.process_identity(int(match.group(1)))
if identity is None and (ev/'RESULT.json').is_file():identity=json.loads((ev/'RESULT.json').read_text()).get('runnerIdentity')
assert identity is not None,'Actual runner identity unavailable'
dispatch={'at':m.utc(),'label':label,'pid':identity['pid'],'runnerIdentity':identity,'phase':'build','sourceSHA':m.SOURCE_SHA,'command':command,'freeDiskBytes':admission['freeDiskBytes'],'estimatedAvailableMemoryBytes':admission['estimatedAvailableMemoryBytes'],'nativeCases':0,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'forecastSHA256':sha(ev/'PHASE-FORECAST.json')};(ev/'DISPATCH.json').write_text(json.dumps(dispatch,indent=2)+'\n')
print(json.dumps({'dispatch':dispatch,'dispatchSHA256':sha(ev/'DISPATCH.json'),'retentionSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'evidence':str(ev),'alreadyTerminal':(ev/'RESULT.json').exists()}))
