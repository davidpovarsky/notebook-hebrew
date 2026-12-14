import importlib.util,pathlib,os,json,time,subprocess,fcntl,hashlib,re,traceback,sys
root=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-printsave')
control=root/'uikit-context9'
ev=control/'test03/evidence';ev.mkdir(parents=True,exist_ok=False)
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
m=load('original_uikit',control/'original_uikit.py')
u=load('unit_acceptance',control/'unit_acceptance.py')
u11=load('unit_acceptance11',control/'unit_acceptance11.py')
m.ROOT=root;m.EV=ev;m.PHASE='test';m.SOURCE_SHA='61d5195c32f5d96e9c5cb0efda9cffefd5b52531'
m.ROOT_AGENT='agent-7658883f5c314ba49cac64b7bc1e7641'
m.CONTROL=control/'live-binding03'
env=os.environ.copy();env['DEVELOPER_DIR']='/Applications/Xcode.app/Contents/Developer'
stage=json.loads((root/'STAGE.json').read_text())
def verify_source():
 return [r['path'] for r in stage['files'] if not (root/r['path']).is_file() or m.sha(root/r['path'])!=r['sha256'] or ((root/r['path']).stat().st_mode&0o777)!=r['mode']]
result={'sourceSHA':m.SOURCE_SHA,'startedUTC':m.utc(),'outcome':'NOT_RUN','controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'testsPassed':0}
device=None
with (control/'.context9-test.lock').open('a+b') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 try:
  assert os.getuid()==501
  assert m.metadata(['/bin/launchctl','managername'],env)=='Aqua'
  assert m.metadata(['/bin/launchctl','manageruid'],env)=='501'
  assert m.metadata(['/usr/bin/xcodebuild','-version'],env)=='Xcode 27.0\nBuild version 27A266a'
  assert m.metadata(['/usr/bin/xcodebuild','-version','-sdk','iphonesimulator','SDKVersion'],env)=='27.0'
  assert stage['source']==m.SOURCE_SHA and not verify_source()
  intake=json.loads((control/'POSTMERGE-INTAKE.json').read_text())
  assert intake['mergeSHA']==m.SOURCE_SHA and intake['treeIdenticalToValidatedHead'] is True
  assert intake['allSourcePostimagesMatchNative11'] is True and intake['sourceFileCount']==len(stage['files'])==457
  assert intake['validatedProductSource']=='194684aacd40538412e10e118a90884fffa2eb5b'
  m.save('POSTMERGE-INTAKE.json',intake)
  original=json.loads((control/'EXPECTED-UIKIT-CONTEXT9.json').read_text())
  def binding(v):
   if isinstance(v,dict):return {k:(x.removeprefix('source/') if k=='path' and isinstance(x,str) else binding(x)) for k,x in v.items()}
   if isinstance(v,list):return [binding(x) for x in v]
   return v
  expected=binding(original);expected['sourceSHA']=m.SOURCE_SHA;expected['recoveredSourceSHA']=original['sourceSHA']
  assert expected['invocations']==original['invocations'] and expected['caseIdentifiers']==original['caseIdentifiers']
  m.CONTROL.mkdir(exist_ok=False)
  expectedpath=m.CONTROL/'EXPECTED-UIKIT-CONTEXT9.json';expectedpath.write_text(json.dumps(expected,indent=2)+'\n')
  checked=u.expected_ledger(m,m.sha(expectedpath));assert checked==expected
  negative=root/'Packages/NotebookKit/NativeTests/iOS/EditorSDKUIKitFocusDepartureTests.swift'
  assert m.sha(negative)=='c7ab584baab4c536ba48d15c75ff39ebd867b7136cfcab654c59cc89f35b5f48'
  methods=['testDeliberateResignationDoesNotRefocusOnALaterMove','testAnotherFieldKeepsItsFocusDuringTheSameTurnMove']
  assert re.findall(r'^\s*func (test\w+)\(',negative.read_text(),re.MULTILINE)==methods
  extra=['EditorSDKUIKitFocusDepartureTests/'+name for name in methods]
  expected['caseIdentifiers']=expected['caseIdentifiers']+extra
  expected['invocations']=expected['invocations']+[m.TEST_TARGET+'/'+name for name in extra]
  expected['count']=11
  m.save('EXPECTED11.json',{'sourceSHA':m.SOURCE_SHA,'originalNineInvocations':original['invocations'],'additionalNegativeCases':extra,'negativeFixtureSHA256':m.sha(negative),'exactInvocations':expected['invocations'],'count':11})
  bftfolder=control/'build03/evidence'
  plan=json.loads((bftfolder/'storage-plan.json').read_text())
  bft=json.loads((bftfolder/'BUILT-HOST-QUALIFICATION.json').read_text())
  # Original execute_test performs strict host admission in this evidence directory.
  vm=m.metadata(['/usr/bin/vm_stat'],env);page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
  available=sum(int(re.search(r'Pages '+n+r':\s+(\d+)',vm).group(1)) for n in ['free','inactive','speculative'])*page
  pressure=int(m.metadata(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],env))
  disk=os.statvfs('/System/Volumes/Data');free=disk.f_bavail*disk.f_frsize
  need=int(2.125*1024**3);reserve=int(2.0*1024**3)
  m.save('CAPACITY.json',{'at':m.utc(),'availableRAMBytes':available,'pressure':pressure,'freeDiskBytes':free,'ownRAMForecastBytes':need,'osAndPeerRAMReserveBytes':reserve,'rootSourceCopyRAMForecastBytes':int(0.5*1024**3),'unchangedHostReserveBytes':int(1.5*1024**3),'ownNewDiskForecastBytes':int(2.5*1024**3),'rootBFTWindow':'Root BFT08 independently closed; actual coordinated postmerge11 admission is recorded in MAC2-NATIVE03-DISPATCH.json before bootstrap. No user session switch.','vmStat':vm,'forecastNotMeasuredPeak':True})
  assert pressure==1 and available>need+reserve and free>8*1024**3,(pressure,available,free)
  runtime='com.apple.CoreSimulator.SimRuntime.iOS-27-0'
  runtimes=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','runtimes','-j'],env))
  assert any(r['identifier']==runtime and r['isAvailable'] for r in runtimes['runtimes'])
  name='Notebook-Gilad-V5-Context9-56df3cb9'
  prior=json.loads((control/'test02/evidence/INDEPENDENT-CLOSURE.json').read_text())
  creation=json.loads((control/'test01/evidence/PRIVATE-DEVICE-CREATION.json').read_text())
  device=creation['udid'];dtype=creation['deviceTypeIdentifier']
  assert prior['privateSimulator']=={'udid':device,'state':'Shutdown'}
  assert prior['ownLaunchAgentUnloaded']=='com.notebook.qa.editor-uikit-context9.gilad-v5-56df3cb9-test02'
  devices=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env))
  selected=[d for d in devices['devices'][runtime] if d['udid']==device]
  assert len(selected)==1 and selected[0]['isAvailable'] and selected[0]['state']=='Shutdown'
  assert selected[0]['name']==name and selected[0]['deviceTypeIdentifier']==dtype
  m.save('PRIVATE-DEVICE-REUSE.json',{'at':m.utc(),'udid':device,'name':name,'initialState':'Shutdown','originalCreationReceiptSHA256':m.sha(control/'test01/evidence/PRIVATE-DEVICE-CREATION.json'),'priorIndependentClosureSHA256':m.sha(control/'test02/evidence/INDEPENDENT-CLOSURE.json'),'sameOwningAgent':m.ROOT_AGENT,'foreignDevicesUnmodified':True})
  owner={'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'workspaceRoot':str(root),'exclusiveDeviceConfirmed':True,'shutdownOnExit':True,'observedAtEpoch':time.time(),'ownershipEvidence':'Original private device created by this same V5 agent, independently closed in test02 and revalidated Shutdown now. See PRIVATE-DEVICE-REUSE.json.','udid':device,'runtime':runtime,'name':name,'deviceTypeIdentifier':dtype,'initialState':'Shutdown'}
  m.save('SIMULATOR-OWNERSHIP.json',owner)
  m.save('START.json',result|{'actualAqua':True,'sourceFileCount':len(stage['files']),'sourceBeforeMatches':True,'originalNineSelectors':original['invocations'],'additionalNegativeSelectors':expected['invocations'][-2:],'originalQualificationAndNativeFixtures':True})
  result.update(u11.execute_test(m,plan,bft,bftfolder,expected,env))
  if result.get('status')=='NATIVE11_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE':
   result['testsPassed']=11;result['outcome']='PASS_AWAITING_INDEPENDENT_CLOSURE'
  else:result['outcome']='FAILED_OR_UNQUALIFIED_NATIVE'
 except BaseException as error:
  result['error']=repr(error);result['traceback']=traceback.format_exc();result['outcome']='FAILED_OR_REFUSED'
  for name in ['TEST-OBSERVATION.json','TEST-OBSERVATION-PRE-CLOSURE.json']:
   path=ev/name
   if path.exists():result['nativeObservation']=json.loads(path.read_text());break
 finally:
  if device:
   ds=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env))
   found=[d for rows in ds['devices'].values() for d in rows if d['udid']==device]
   if found and found[0]['state']!='Shutdown':
    code,close=m.run_owned(['/usr/bin/xcrun','simctl','shutdown',device],root,env,60,phase='final-shutdown')
    result['finalShutdownExitCode']=code
   result['privateDevice']=device
  result['sourceChangesAfter']=verify_source()
  result['finishedUTC']=m.utc()
  m.save('RESULT.json',result)
  print(json.dumps(result),flush=True)
raise SystemExit(0 if result['outcome']=='PASS_AWAITING_INDEPENDENT_CLOSURE' else 1)
