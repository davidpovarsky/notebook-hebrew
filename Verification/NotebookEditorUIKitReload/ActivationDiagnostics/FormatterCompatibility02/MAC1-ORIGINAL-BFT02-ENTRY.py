import os,sys,json,time,pathlib,hashlib,fcntl,subprocess,importlib.util,stat,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');control=root/'native-uikit4-diagnostic-format02';ev=root/'native-uikit4-diagnostic-build-02'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and not ev.exists()
assert sha(control/'run_uikit4.py')=='e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a'
assert sha(control/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
assert sha(root/'native-uikit4-diagnostic-format02-source-stage-02/PHYSICAL-CLOSURE.json')=='a9f014985eefbc991e9931dedaf3072adad916bbdf62e4e69d6f8b0c6ca07e66'
assert sha(root/'native-uikit4-diagnostic-build-01/PHYSICAL-CLOSURE.json')=='d86f8b36bc1e23ef2e72a9db998aa242c2b6b88c4cd9e9fb1192407ac23ec1e7'
assert sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json')=='c7875d534db42dc619471d2780326179d2e681dd727037e9410ee238e6ee4216'
peer=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/original-natural-resolve-03/PHYSICAL-CLOSURE.json');assert sha(peer)=='a7a9206a6dd7d3a0400dccceace81405bd7119377411b6519666801b0aa6e835'
closed_peer_pins=[('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-03/PHYSICAL-EXTERNAL-SUPPLEMENT.json', '5bb632f1bcde68a6f0a67846a1516981356999ae53d81ef066850048704f03a4'), ('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01/STREAM-PHYSICAL-CLOSURE-01.json', 'd29992d3bea1868d6c65d4313b442598748bbb8033d22b5abd04c702d9fabd2d'), ('/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-import-01/PACKET-RETIREMENT-20261211-2152.json', '8ff7a8af749d777768ad4b7d3e28a936eec5bcf1f21b920a2ab362fdbd488557')]
for closed_path,expected_sha in closed_peer_pins:assert sha(closed_path)==expected_sha
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='build';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json').read_text());env=m.original_environment();now=time.time();host=m.metadata(['/bin/hostname'],env);assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
forecast={'rootAgentID':m.ROOT_AGENT,'phase':'uikit4-build','hostname':host,'observedAtEpoch':now,'workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':'Exact two diagnostic formatter calls5e/source436 staged PASSa72/FULLa9f at22:21:24; all production/four graph pins unchanged. New e217 prerequisite pins actual historical b217 resolve4ebd/FULLc787 through exact86330 compatibility; no relabelled resolution or native acceptance. Failed diagnosticBFT7354/FULLd86 retained. Original301-file retention already complete and exact receipt0374 plus actual destination manifest are reverified, never recopied; total approved536870912 minus completed247042048 leaves only289828864 futureNEW. Original target ledger1c304/rootf278/UIaf464 and900/jobs2/RAM3/OS4/custody remain. Inspector03 FULLa7a920 at22:13:34/current0. P2 latest authenticated msg3800 says tiny1102stage then originalwarm1RAM128MiB; until actualreply arrives that entire maximum is conservatively joined for compatible BFT, explicitly not claimed as an entered phase. No GUI/native phase is dispatched by this entry. Root/UI Mac1 current0; any genuinely new heavy scope must refuse this census.','ownNeedGiB':289828864/1024**3,'foreignMarginGiB':.625,'osMarginGiB':4.0,'ownRAMNeedGiB':3.0,'foreignRAMMarginGiB':1.5,'osRAMMarginGiB':2.5,'foreignPhases':[{'owner':'ordinary metadata','RAMGiB':.5,'newDiskGiB':.5},{'owner':'P2 stated maximum1102warm scope conservatively joined; entry pending explicit receipt','RAMGiB':1,'newDiskGiB':.125,'actualEntryClaim':False}],'originalBuildCommandSeconds':900,'jobs':2,'outerObservationDeadlineEpoch':now+1020,'noBFTOrNativeAutochain':True,'totalApprovedNEWBytes':536870912,'completedVerifiedRetentionBytes':247042048,'remainingFutureNEWBytes':289828864,'completedRetentionReceiptSHA256':'0374fbcee52bf449bbb3589f3019cd581684bb0bfa4eacc4238d2cf1b79a90a1','forecastLedgerSHA256':'1c304889bf9f1a56f91a249aff4edeb90133f45c7d0121c7aa1f3d5c5202a16b','rootReviewSHA256':'f2782c49c5247e6437f2505b6177fae28d74b412160fb50816d75e23e78dc1b5','forecastIsMeasuredPeak':False,'noAPFSGainClaim':True}
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for p in locks:
  h=p.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 heavy=[]
 for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
  row=line.strip().split(None,3)
  if len(row)==4 and pathlib.Path(row[3]).name in ['xcodebuild','swift-frontend','clang','xctest','swift-test','swift']:heavy.append(row)
 assert not heavy,heavy
 retention=root/'native-uikit4-diagnostic-build-01/HISTORICAL-PRODUCT-RETENTION.json'
 assert sha(retention)=='0374fbcee52bf449bbb3589f3019cd581684bb0bfa4eacc4238d2cf1b79a90a1'
 retained=[]
 for dirname in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01']:
  folder=root/dirname;manifest=folder/'PRODUCTS-MANIFEST.json';rows=json.loads(manifest.read_text())['files'];assert len(rows)==301
  bad=[]
  for row in rows:
   p=folder/'Products'/row['path']
   if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:bad.append(row['path'])
  assert not bad,bad
  retained.append({'path':str(folder/'Products'),'members':301,'manifestSHA256':sha(manifest)})
 assert forecast['totalApprovedNEWBytes']-forecast['completedVerifiedRetentionBytes']==forecast['remainingFutureNEWBytes']==289828864
 forecast['observedAtEpoch']=time.time()
 admission=m.capacity(forecast,env);ev.mkdir()
 accounting={'at':m.utc(),'totalOwnNEWBudgetBytes':536870912,'completedReservedRetentionBytes':247042048,'remainingOwnNEWBudgetBytes':289828864,'completionReceiptPath':str(retention),'completionReceiptSHA256':sha(retention),'retained':retained,'currentPartialProductsAcceptanceClaim':False,'recopyPerformed':False,'notAPFSOrExclusivePhysicalGainClaim':True}
 (ev/'RETENTION-BUDGET-ACCOUNTING.json').write_text(json.dumps(accounting,indent=2)+'\n')
 forecast['retentionBudgetAccountingSHA256']=sha(ev/'RETENTION-BUDGET-ACCOUNTING.json')
 (ev/'PHASE-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
 (ev/'PREENTRY.json').write_text(json.dumps({'at':m.utc(),'capacity':admission,'currentHeavy':heavy,'normalLocksFree':[str(p) for p in locks],'resolverResultSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/RESULT.json'),'resolverFullSHA256':sha(root/'native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json'),'inspectorFullSHA256':sha(peer),'historicalProductRetentionSHA256':sha(retention),'stageFullSHA256':sha(root/'native-uikit4-diagnostic-format02-source-stage-02/PHYSICAL-CLOSURE.json'),'nativeCases':0},indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
name='editor-uikit4-diagnostic-5d1c1ec6-build02';command=['/usr/bin/python3',str(control/'submit_gui_job.py'),name,'/usr/bin/python3',str(control/'run_uikit4.py'),'build','--attempt','2','--resolver-attempt','1']
r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env);(ev/'SUBMIT.json').write_text(json.dumps({'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10);(ev/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
match=re.search(r'\bpid = (\d+)',state.stdout);identity=None
if match:identity=m.process_identity(int(match.group(1)))
if identity is None and (ev/'RESULT.json').is_file():identity=json.loads((ev/'RESULT.json').read_text()).get('runnerIdentity')
assert identity is not None,'Actual runner identity unavailable'
dispatch={'at':m.utc(),'label':label,'pid':identity['pid'],'runnerIdentity':identity,'phase':'build','sourceSHA':m.SOURCE_SHA,'command':command,'freeDiskBytes':admission['freeDiskBytes'],'estimatedAvailableMemoryBytes':admission['estimatedAvailableMemoryBytes'],'nativeCases':0,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'forecastSHA256':sha(ev/'PHASE-FORECAST.json')};(ev/'DISPATCH.json').write_text(json.dumps(dispatch,indent=2)+'\n')
print(json.dumps({'dispatch':dispatch,'dispatchSHA256':sha(ev/'DISPATCH.json'),'retentionSHA256':sha(retention),'evidence':str(ev),'alreadyTerminal':(ev/'RESULT.json').exists()}))
