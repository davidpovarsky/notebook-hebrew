import os,sys,json,time,pathlib,hashlib,fcntl,subprocess,importlib.util,stat,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');control=root/'native-uikit4-automation01';ev=root/'native-uikit4-diagnostic-build-03'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and not ev.exists()
assert sha(control/'run_uikit4.py')=='98332beb9c7230a11bcc5131ba555f378f4a0526434acadefe7ce013eac96b3e'
assert sha(control/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
assert sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json')=='c7875d534db42dc619471d2780326179d2e681dd727037e9410ee238e6ee4216'
peer=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/original-a2ui-prerequisite-01/PHYSICAL-CLOSURE.json');assert sha(peer)=='f194b0134dc8f6285b757aaa362435023c2a969bcc2b35acf2fee107a88612a2'
closed_peer_pins=[('/Users/m1/builds/notebook-hanlin-application473-5d1c1ec6/original-application747-install-02/PHYSICAL-INDEPENDENT-01.json','99171a6bac898f3ef88d912cdf83b25bce216628492d240759b3fa0f3d06ef86'),('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/native-uikit4-automation01-source-stage-01/PHYSICAL-CLOSURE.json','f4441ba21d0655c8028cc9390945d5cb82e197953ef6276aacfe060234aa44b0')]
closed_peer_pins.append(('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/ios-products-export-03/evidence/products-transfer-01/PHYSICAL-CLOSURE.json','1861c8eed6dfde0ce8682eb04581b97b83ed081a75fbee87c89847f06bbbf03b'))
for closed_path,expected_sha in closed_peer_pins:assert sha(closed_path)==expected_sha
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='build';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json').read_text());env=m.original_environment();now=time.time();host=m.metadata(['/bin/hostname'],env);assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
forecast={'rootAgentID': m.ROOT_AGENT, 'phase': 'uikit4-build', 'hostname': host, 'observedAtEpoch': now, 'workspaceOwnershipConfirmed': True, 'packageCacheLaneOwnershipConfirmed': True, 'ownershipEvidence': 'Current d2ee fixture changes only original public accessibility traversal. Source stage must pass exact436source/fourpins/toolchain/current301 and historical602; original resolve4ebd/FULLc787 remains dependency-only valid. Inspector A2UI original PASS/FULLf194 at23:31:02 returned3RAM1NEW. Root747 original11 install/check PASS3c9d/FULL99171a at23:49:26 returned all1RAM/remainingNEW; root current0 with only .25RAM16MiB ordinary metadata inside the retained ordinary margin. P2 transfer03 natural0, Mac1 exporterFULL1861 at23:43:05 and GCP/dual-hostFULL6cf554 verified, no newer Mac1 heavy scope reported in root GO. Our current source-stage PASSf30ad/FULLf444 at23:51:48 returned .25RAM16MiB,436source/fourpins/current301/historical602 exact. The .5GiB entry forecast includes a NEW copy of current5e Products301,246365583 logical bytes,247091200 rounded reservation. Only after exactcopy verification debit that completed reservation, leaving289779712; historical0374 is unchanged and not debited again. Source-specific55-command original graph charges entire affected host/test products80326656,targetIntermediates3452928,XCBuildData19111936,128MiBtransients and52670464headroom. OriginalOS4disk/2.5RAM,ordinary.5/.5,RAM3,900/jobs2,signatures,custody remain. No native autochain or APFS gain.', 'ownNeedGiB': 0.5, 'foreignMarginGiB': 0.5, 'osMarginGiB': 4.0, 'ownRAMNeedGiB': 3.0, 'foreignRAMMarginGiB': 0.5, 'osRAMMarginGiB': 2.5, 'foreignPhases': [{'owner': 'ordinary metadata', 'RAMGiB': 0.5, 'newDiskGiB': 0.5}], 'originalBuildCommandSeconds': 900, 'jobs': 2, 'outerObservationDeadlineEpoch': now+1020, 'noBFTOrNativeAutochain': True, 'measuredRetainedState': {'currentProductManifestSHA256': '9150a39f2a13689e116e86c0cf3a35f526619e79d090e34c37a1b694ec703db3', 'currentProductMembers': 301, 'currentProductLogicalBytes': 246365583, 'newProductPreservationReservationBytes': 247091200, 'hostAppAndNativeProductsRewriteBytes': 80326656, 'nativeTargetPriorMeasuredAllocatedBytes': 3452928, 'entireXCBuildDataPriorMeasuredAllocatedBytes': 19111936, 'extraTemporaryLogAndIndexBytes': 134217728, 'roundingHeadroomBytes': 52670464, 'forecastIsMeasuredPeak': False, 'allWarmCachesRetained': True, 'newCurrentProductsRetentionIncluded': True, 'historical0374NotDebited': True, 'forecastLedgerSHA256': '4c740d1973c1ee8a739ac5a446f14fb9f2e6485ff2d68e134ef3c3c0830cb244'}}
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
 previous_path=root/'native-uikit4-automation01-source-stage-01/PRESERVED-CURRENT-PRODUCTS.json';previous=json.loads(previous_path.read_text());assert len(previous['files'])==301 and sum(r['bytes'] for r in previous['files'])==246365583
 assert previous['priorBFTResultSHA256']=='6bd3fe8034871a2bdd7274ba899a9a676e8f1a7c8c7fa88dd887f0b713264f12'
 current_manifest=root/'retire-closed-uikit4-2982-01/CURRENT-PRODUCTS-BEFORE.json';assert sha(current_manifest)=='9150a39f2a13689e116e86c0cf3a35f526619e79d090e34c37a1b694ec703db3' and previous['files']==json.loads(current_manifest.read_text())
 products=pathlib.Path('/Users/m1/caches/managed/derived/40468b72adab42877bc28607/Build/Products');destination=root/'historical-uikit4-5e-diagnostic-native01'/'Products';assert not destination.exists()
 def verify(folder):
  bad=[]
  for row in previous['files']:
   p=folder/row['path']
   if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:bad.append(row['path'])
  assert not bad,bad
 verify(products);destination.parent.mkdir(exist_ok=False)
 intent={'at':m.utc(),'source':str(products),'destination':str(destination),'members':301,'manifestSHA256':sha(previous_path),'originalBFTSHA256':previous['priorBFTResultSHA256'],'originalDescriptorSHA256':'511d9646acc26a29f5435ef3eb4fba0db622a6eac839e1b8a7be0de1adac01d5','preservedBuildSource':'5e87016656bd9c9bd7e0825cd4ed1e0d576c3d1b','preservedNativeStatus':'1 PASS / 3 FAIL; no native acceptance','withinBuildForecast':True}
 (ev/'HISTORICAL-PRODUCT-RETENTION-INTENT.json').write_text(json.dumps(intent,indent=2)+'\n')
 code,closed=m.run_owned(['/usr/bin/ditto',str(products),str(destination)],root,env,60,phase='retain-uikit4-products');assert code==0;verify(destination);verify(products)
 (destination.parent/'PRODUCTS-MANIFEST.json').write_text(json.dumps(previous,indent=2)+'\n')
 (ev/'HISTORICAL-PRODUCT-RETENTION.json').write_text(json.dumps({**intent,'at':m.utc(),'verifiedMembers':301,'sourceUnchanged':True,'ownedPhaseClosed':closed},indent=2)+'\n')
 total_new_bytes=536870912;completed_retention_reservation_bytes=247091200;remaining_new_bytes=289779712
 assert total_new_bytes-completed_retention_reservation_bytes==remaining_new_bytes and forecast['ownNeedGiB']==total_new_bytes/1024**3
 assert len(previous['files'])==301
 accounting={'at':m.utc(),'totalOwnNEWBudgetBytes':total_new_bytes,'completedReservedRetentionBytes':completed_retention_reservation_bytes,'remainingOwnNEWBudgetBytes':remaining_new_bytes,'completionReceiptSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'verifiedProductMembers':301,'sourceAndDestinationVerifiedBeforeDebit':True,'notAPFSOrExclusivePhysicalGainClaim':True,'basis':'Debit only the completed reserved exact301-file preservation step; approved measured changed-target rewrite/temp allowance and all OS/peer/RAM/deadline guards remain.'}
 (ev/'RETENTION-BUDGET-ACCOUNTING.json').write_text(json.dumps(accounting,indent=2)+'\n')
 forecast={**forecast,'ownNeedGiB':remaining_new_bytes/1024**3,'observedAtEpoch':time.time(),'totalOwnNEWBudgetBytes':total_new_bytes,'completedReservedRetentionBytes':completed_retention_reservation_bytes,'remainingOwnNEWBudgetBytes':remaining_new_bytes,'retentionBudgetAccountingSHA256':sha(ev/'RETENTION-BUDGET-ACCOUNTING.json')}
 (ev/'PHASE-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
 admission=m.capacity(forecast,env)
 (ev/'PREENTRY.json').write_text(json.dumps({'at':m.utc(),'capacity':admission,'currentHeavy':heavy,'normalLocksFree':[str(p) for p in locks],'resolverResultSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/RESULT.json'),'resolverFullSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json'),'inspectorFullSHA256':sha(peer),'historicalProductRetentionSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'nativeCases':0},indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
name='editor-uikit4-automation-5d1c1ec6-build03';command=['/usr/bin/python3',str(control/'submit_gui_job.py'),name,'/usr/bin/python3',str(control/'run_uikit4.py'),'build','--attempt','3','--resolver-attempt','1']
r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env);(ev/'SUBMIT.json').write_text(json.dumps({'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10);(ev/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
match=re.search(r'\bpid = (\d+)',state.stdout);identity=None
if match:identity=m.process_identity(int(match.group(1)))
if identity is None and (ev/'RESULT.json').is_file():identity=json.loads((ev/'RESULT.json').read_text()).get('runnerIdentity')
assert identity is not None,'Actual runner identity unavailable'
dispatch={'at':m.utc(),'label':label,'pid':identity['pid'],'runnerIdentity':identity,'phase':'build','sourceSHA':m.SOURCE_SHA,'command':command,'freeDiskBytes':admission['freeDiskBytes'],'estimatedAvailableMemoryBytes':admission['estimatedAvailableMemoryBytes'],'nativeCases':0,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'forecastSHA256':sha(ev/'PHASE-FORECAST.json')};(ev/'DISPATCH.json').write_text(json.dumps(dispatch,indent=2)+'\n')
print(json.dumps({'dispatch':dispatch,'dispatchSHA256':sha(ev/'DISPATCH.json'),'retentionSHA256':sha(ev/'HISTORICAL-PRODUCT-RETENTION.json'),'evidence':str(ev),'alreadyTerminal':(ev/'RESULT.json').exists()}))
