import os,sys,json,time,pathlib,hashlib,fcntl,subprocess,importlib.util,datetime,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');control=root/'native-uikit4-diagnostic';ev=root/'native-uikit4-diagnostic-resolve-01'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==501
assert sha(control/'run_uikit4.py')=='6fd1f74ed5a78111368e8f1d8d15ebb58bf5f98a951faf5f4e1142b55c8a85ff'
assert sha(control/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
assert sha(root/'native-uikit4-diagnostic-source-stage-01/PHYSICAL-CLOSURE.json')=='c44b7f1db793d317374c459b4fbd56420b232d2ebefbcba7823c586e5a954ec0'
assert not ev.exists()
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='resolve';m.EV=ev
env=m.original_environment();now=time.time();host=m.metadata(['/bin/hostname'],env)
assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
forecast={'rootAgentID':m.ROOT_AGENT,'phase':'uikit4-resolve','hostname':host,'observedAtEpoch':now,'workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':'Current b217 diagnostic-only fixture stage PASS4a601/FULLc44b at20:57:44, original436 source/four pins/301 current Products and301 historical UIKit3 Products exact. Original runner6fd same-source prerequisite requires this one strict240s resolve; no old8a06 receipt relabeled. Inspector consumer source FULL79d0 at20:54:25 and closed compiler retirement FULLcf579 at21:00:18 returned; ownB2C6 retirement FULL92ec at21:03:50 returned. P2 Settings FULL53d1618e and Gauge FULL46a770 returned; no newly entered Mac1 peer reported in direct current inbox. Current peer is ordinary metadata only, all other actual successors require rejoin. No BFT/native autochain; original locks/custody/source/signatures and240s/360s remain.','ownNeedGiB':0.5,'foreignMarginGiB':0.5,'osMarginGiB':4.0,'ownRAMNeedGiB':0.75,'foreignRAMMarginGiB':0.5,'osRAMMarginGiB':2.5,'foreignPhases':[{'owner':'ordinary metadata','RAMGiB':0.5,'newDiskGiB':0.5}],'originalResolveCommandSeconds':240,'outerObservationDeadlineEpoch':now+360,'noBFTOrNativeAutochain':True}
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')]
handles=[]
try:
 for p in locks:
  h=p.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 census=m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env)
 heavy=[]
 for line in census.splitlines():
  row=line.strip().split(None,3)
  if len(row)==4 and pathlib.Path(row[3]).name in ['xcodebuild','swift-frontend','clang','xctest','swift-test','swift']:heavy.append(row)
 assert not heavy,heavy
 admission=m.capacity(forecast,env)
 ev.mkdir()
 (ev/'PHASE-FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
 (ev/'PREENTRY.json').write_text(json.dumps({'at':m.utc(),'currentHeavy':heavy,'sourceStageFullSHA256':sha(root/'native-uikit4-diagnostic-source-stage-01/PHYSICAL-CLOSURE.json'),'normalLocksFree':[str(p) for p in locks],'capacity':admission,'runnerSHA256':sha(control/'run_uikit4.py'),'guiHelperSHA256':sha(control/'submit_gui_job.py'),'nativeCases':0},indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
name='editor-uikit4-diagnostic-5d1c1ec6-resolve01';command=['/usr/bin/python3',str(control/'submit_gui_job.py'),name,'/usr/bin/python3',str(control/'run_uikit4.py'),'resolve','--attempt','1']
r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env);(ev/'SUBMIT.json').write_text(json.dumps({'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10);(ev/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
match=re.search(r'\bpid = (\d+)',state.stdout);identity=None
if match:identity=m.process_identity(int(match.group(1)))
if identity is None and (ev/'RESULT.json').is_file():identity=json.loads((ev/'RESULT.json').read_text()).get('runnerIdentity')
assert identity is not None,'Actual runner identity unavailable; preserve launch result for readback'
dispatch={'at':m.utc(),'label':label,'pid':identity['pid'],'runnerIdentity':identity,'phase':'resolve','sourceSHA':m.SOURCE_SHA,'command':command,'freeDiskBytes':admission['freeDiskBytes'],'estimatedAvailableMemoryBytes':admission['estimatedAvailableMemoryBytes'],'nativeCases':0,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'forecastSHA256':sha(ev/'PHASE-FORECAST.json')}
(ev/'DISPATCH.json').write_text(json.dumps(dispatch,indent=2)+'\n')
print(json.dumps({'dispatch':dispatch,'dispatchSHA256':sha(ev/'DISPATCH.json'),'evidence':str(ev),'alreadyTerminal':(ev/'RESULT.json').exists()}))
