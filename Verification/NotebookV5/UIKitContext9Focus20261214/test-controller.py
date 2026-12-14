import importlib.util,pathlib,os,json,time,subprocess,fcntl,hashlib,re,traceback,sys
root=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-printsave')
control=root/'uikit-context9'
ev=control/'test01/evidence';ev.mkdir(parents=True,exist_ok=False)
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
m=load('original_uikit',control/'original_uikit.py')
u=load('unit_acceptance',control/'unit_acceptance.py')
m.ROOT=root;m.EV=ev;m.PHASE='test';m.SOURCE_SHA='40c0ce25db930635c318e62a57a526a9c62f516c'
m.ROOT_AGENT='agent-7658883f5c314ba49cac64b7bc1e7641'
m.CONTROL=control/'live-binding'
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
  bftfolder=control/'build01/evidence'
  plan=json.loads((bftfolder/'storage-plan.json').read_text())
  bft=json.loads((bftfolder/'BUILT-HOST-QUALIFICATION.json').read_text())
  # Original execute_test performs strict host admission in this evidence directory.
  vm=m.metadata(['/usr/bin/vm_stat'],env);page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
  available=sum(int(re.search(r'Pages '+n+r':\s+(\d+)',vm).group(1)) for n in ['free','inactive','speculative'])*page
  pressure=int(m.metadata(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],env))
  disk=os.statvfs('/System/Volumes/Data');free=disk.f_bavail*disk.f_frsize
  need=int(2.125*1024**3);reserve=int(1.5*1024**3)
  m.save('CAPACITY.json',{'at':m.utc(),'availableRAMBytes':available,'pressure':pressure,'freeDiskBytes':free,'ownRAMForecastBytes':need,'osAndPeerRAMReserveBytes':reserve,'ownNewDiskForecastBytes':int(2.5*1024**3),'rootBFTWindow':'Root confirmed BFT05 closed and no BFT06 until own Context9 closure. No user session switch.','vmStat':vm,'forecastNotMeasuredPeak':True})
  assert pressure==1 and available>need+reserve and free>8*1024**3,(pressure,available,free)
  runtime='com.apple.CoreSimulator.SimRuntime.iOS-27-0'
  runtimes=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','runtimes','-j'],env))
  assert any(r['identifier']==runtime and r['isAvailable'] for r in runtimes['runtimes'])
  name='Notebook-Gilad-V5-Context9-56df3cb9'
  devices=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env))
  assert not any(d['name']==name for rows in devices['devices'].values() for d in rows)
  dtype='com.apple.CoreSimulator.SimDeviceType.iPad-Pro-11-inch-M5-12GB'
  types=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devicetypes','-j'],env))
  assert any(d['identifier']==dtype for d in types['devicetypes'])
  code,_=m.run_owned(['/usr/bin/xcrun','simctl','create',name,dtype,runtime],root,env,60,phase='create')
  assert code==0
  device=(ev/'create.log').read_text().strip()
  assert re.fullmatch(r'[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}',device)
  m.save('PRIVATE-DEVICE-CREATION.json',{'at':m.utc(),'udid':device,'name':name,'deviceTypeIdentifier':dtype,'runtime':runtime,'createdByThisRun':True,'foreignDevicesUnmodified':True,'retainedAfterShutdown':True})
  owner={'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'workspaceRoot':str(root),'exclusiveDeviceConfirmed':True,'shutdownOnExit':True,'observedAtEpoch':time.time(),'ownershipEvidence':'New private device created in this exact owned phase; original devices were inventoried and not selected or changed. See PRIVATE-DEVICE-CREATION.json.','udid':device,'runtime':runtime,'name':name,'deviceTypeIdentifier':dtype,'initialState':'Shutdown'}
  m.save('SIMULATOR-OWNERSHIP.json',owner)
  m.save('START.json',result|{'actualAqua':True,'sourceFileCount':len(stage['files']),'sourceBeforeMatches':True,'originalNineSelectors':expected['invocations'],'originalQualificationAndNativeFixtures':True})
  result.update(u.execute_test(m,plan,bft,bftfolder,expected,env))
  if result.get('status')=='NATIVE9_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE':
   result['testsPassed']=9;result['outcome']='PASS_AWAITING_INDEPENDENT_CLOSURE'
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
