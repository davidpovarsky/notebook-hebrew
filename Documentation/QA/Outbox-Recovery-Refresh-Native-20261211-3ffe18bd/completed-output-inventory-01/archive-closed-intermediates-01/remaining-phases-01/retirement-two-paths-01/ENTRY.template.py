import os,sys,time,json,pathlib,hashlib,subprocess,socket,importlib.util,traceback,re,stat,base64
sys.dont_write_bytecode=True
START=time.time();MONO=time.monotonic()
OPAQUE_PAYLOAD=json.loads(__OPAQUE_PAYLOAD_JSON__)
FILES={}
for name,item in OPAQUE_PAYLOAD.items():
 assert name in ('RETIREMENT-CONTROL.py','PHASE-PLAN.json','PHASE-GRANT.json')
 b=base64.b64decode(item['base64'],validate=True)
 assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'],name
 FILES[name]=b
assert set(FILES)=={'RETIREMENT-CONTROL.py','PHASE-PLAN.json','PHASE-GRANT.json'}
assert hashlib.sha256(FILES['RETIREMENT-CONTROL.py']).hexdigest()=='87a18ae463f037bc028d7cccbe2d96b02f1c274099cf8e7d25e0138d42695aab'
assert hashlib.sha256(FILES['PHASE-PLAN.json']).hexdigest()=='4f11d956b3690d67d0811ed026c3d27bbd7008a325fbdb612c50b1b933358328'
ROOT_GRANT_RAW=FILES['PHASE-GRANT.json'].decode()
ROOT_GRANT_SHA=OPAQUE_PAYLOAD['PHASE-GRANT.json']['sha256']
assert hashlib.sha256(ROOT_GRANT_RAW.encode()).hexdigest()==ROOT_GRANT_SHA
request=json.loads(ROOT_GRANT_RAW);DEADLINE=request['wholeDeadlineEpoch']
assert request['rootAllocationConfirmed'] and request['phase']=='RETIRE_VERIFIED_INTERMEDIATES'
assert request['distinctPhaseAfterVerifiedRestore'] and request['latePackPeerOmissionAcknowledged']
assert time.time()<=request['startByEpoch'] and 90<DEADLINE-time.time()<=120
ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd')
CONTROL=ROOT/'control-archive-retirement-01';EV=ROOT/'archive-closed-intermediates-01';CN=ROOT/'retire-archived-c846-intermediates-01'
EXPECTED_CONTROLLER="87a18ae463f037bc028d7cccbe2d96b02f1c274099cf8e7d25e0138d42695aab"
EXPECTED_PLAN="4f11d956b3690d67d0811ed026c3d27bbd7008a325fbdb612c50b1b933358328"
MODULE=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
HELPER=pathlib.Path('/Users/m1/.local/bin/archive-object.py')
PEERS={'ordinary':{'RAMBytes':536870912,'NEWBytes':536870912},'rootFreshJoinedAdditionalScope':{'RAMBytes':request['peerExtraRAMBytes'],'NEWBytes':request['peerExtraDiskBytes'],'evidence':request['peerScopeEvidence']}}
peerRAM=sum(x['RAMBytes'] for x in PEERS.values());peerNEW=sum(x['NEWBytes'] for x in PEERS.values())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def md(a,t=5):
 r=subprocess.run(a,capture_output=True,text=True,timeout=min(t,max(.001,DEADLINE-time.time())),env=dict(os.environ,LC_ALL='C',TZ='UTC',PYTHONDONTWRITEBYTECODE='1'))
 assert r.returncode==0,(a[0],r.returncode,r.stderr[:500])
 assert len(r.stdout.encode())+len(r.stderr.encode())<=4*1024**2
 return r.stdout
def write(name,value):
 p=CONTROL/name
 with p.open('x') as f:json.dump(value,f,indent=2);f.write('\n')
 os.chown(p,501,20);os.chmod(p,0o644)
def stage(name,body):
 p=CONTROL/name
 assert isinstance(body,bytes)
 with p.open('xb') as f:f.write(body)
 os.chown(p,501,20);os.chmod(p,0o644)
 return sha(p)
entered=False
try:
 assert os.getuid()==0 and sys.platform=='darwin' and socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04'
 assert sha(MODULE)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
 assert sha(HELPER)=='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
 for p in [ROOT,*ROOT.parents]:assert not p.is_symlink()
 assert ROOT.is_dir() and ROOT.stat().st_uid==501
 assert not CONTROL.exists() and not CONTROL.is_symlink() and not CN.exists() and not CN.is_symlink()
 assert EV.is_dir() and not EV.is_symlink() and EV.stat().st_uid==501
 assert sha(ROOT/'control-archive-transfer-01/FAILED-PREFLIGHT-PHYSICAL.json')=='2666bc92cb31aa28408e7053e99de27c2a3c78756de75ee7ac7e16329fb2e75a'
 assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
 assert sha(EV/'PACKAGING.json')=='eb0ba56f7fa2f8c1ea489a8bd5a790007ad6c3a51fe7f64c9bd89caf0a82b9a2'
 assert sha(EV/'metadata-get-only-01/PHYSICAL-CLOSURE.json')=='e2503afcf7bcb2b9d5f4c05d54e5fcf5b4871ba681135b9376d60be9f93571c0'
 assert sha(EV/'metadata-get-only-01/OFFLOAD-AND-FRESH-RESTORE.json')=='efb0c33131680a1ab61e293596b1c8a485af7b68b7abcb9cbff57fe654a738c8'
 assert sha(EV/'transfer-only-01/PHYSICAL-CLOSURE.json')=='80ccb3ae75e6f71f0caa73f70462e05f65cd4e0ef3891120ad02546811b2aa1f'
 assert sha(EV/'transfer-only-01/OFFLOAD-AND-FRESH-RESTORE.json')=='d32be58d4db8036660d0fd2f99b11123fa222124014183c41f00d6176ceb0486'
 assert sha(EV/'PACK-PHYSICAL-CLOSURE.json')=='286e14f4eb5873917a8d2dc7d8c1b3134ab08b5b8d38fcb3e5313939dfa597f6'
 assert sha(EV/'restore-only-01/FILESYSTEM-FRESH-RESTORE.json')=='3b85ed9b13fc3174da4d8a98768f1ae48df0ef7e0441180f6f1f9e054e79ba15'
 assert sha(EV/'restore-only-01/RESTORE-PHYSICAL-CLOSURE.json')=='7ff4844c341d9f368b5a84e9868fecb80cfa35986c523e249bbed055e4ca2315'
 assert request['authorizedRetirementPaths']==[str(pathlib.Path('/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex')),str(EV/'restore-only-01/FreshIntermediates/Intermediates.noindex')]
 assert request['controllerSHA256']==EXPECTED_CONTROLLER and request['planSHA256']==EXPECTED_PLAN
 assert sha(ROOT/'control-archive-closed-intermediates-01/FAILED-PREFLIGHT-PHYSICAL.json')=='f75d502038900705795bc3fef52db2c6d012c0e08417dd8f83b892a26823ae98'
 pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-H','-u','m1']
 assert md(pre+['/bin/launchctl','managername']).strip()=='Aqua'
 total=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip())
 pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 pct=re.search(r'System-wide memory free percentage:\s*(\d+)%',md(['/usr/bin/memory_pressure','-Q']))
 assert pct
 available=total*int(pct.group(1))//100;v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 requiredDisk=4294967296+67108864+peerNEW;requiredRAM=2684354560+268435456+peerRAM
 assert pressure<4 and free>=requiredDisk and available>=requiredRAM,('fresh capacity',free,requiredDisk,available,requiredRAM,pressure)
 table=[x.split(None,4) for x in md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args=']).splitlines()];table=[x for x in table if len(x)==5]
 heavy=[{'pid':int(x[0]),'pgid':int(x[2]),'name':pathlib.Path(x[3]).name} for x in table if pathlib.Path(x[3]).name in ('xcodebuild','swift-frontend','swift-build','swift-package','xctest','clang','XCBBuildService')]
 assert not heavy,('Unjoined actual producer',heavy)
 assert time.time()<=request['startByEpoch'] and DEADLINE-time.time()>90
 CONTROL.mkdir(mode=0o755);os.chown(CONTROL,501,20)
 for name,body in FILES.items():stage(name,body)
 assert sha(CONTROL/'RETIREMENT-CONTROL.py')==EXPECTED_CONTROLLER and sha(CONTROL/'PHASE-PLAN.json')==EXPECTED_PLAN
 assert sha(CONTROL/'PHASE-GRANT.json')==ROOT_GRANT_SHA
 write('ENTRY-CAPACITY.json',{'authenticPeerSupplement':request['peerScopeEvidence'],'freeBytes':free,'availableRAMBytes':available,'pressure':pressure,'requiredDiskBytes':requiredDisk,'requiredRAMBytes':requiredRAM,'heavyProcesses':heavy,'peers':PEERS,'rootGrantSHA256':ROOT_GRANT_SHA})
 spec=importlib.util.spec_from_file_location('original_owned_archive_outer',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.EV=CONTROL;m.PHASE='retirement-controller'
 write('OUTER-ENTRY.json',{'at':m.utc(),'identity':m.process_identity(os.getpid()),'wholeDeadlineEpoch':DEADLINE,'source':request,'stageFiles':{k:sha(CONTROL/k) for k in FILES}})
 print(json.dumps({'state':'RETIREMENT_CONTROLLER_DISPATCH','at':m.utc(),'outerPID':os.getpid(),'outerPG':os.getpgrp(),'wholeDeadlineEpoch':DEADLINE,'controllerSHA256':EXPECTED_CONTROLLER,'planSHA256':EXPECTED_PLAN,'freeBytes':free,'availableRAMBytes':available,'requiredDiskBytes':requiredDisk,'requiredRAMBytes':requiredRAM}),flush=True)
 entered=True
 rc=None;closure=None
 try:
  remaining=DEADLINE-time.time()-60;assert remaining>0 and time.time()<=request['startByEpoch']
  rc,closure=m.run_owned(pre+['/usr/bin/env','PYTHONDONTWRITEBYTECODE=1','/usr/bin/python3',str(CONTROL/'RETIREMENT-CONTROL.py')],ROOT,dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=remaining,phase='retirement-controller')
 finally:
  p=CONTROL/'OWNED-PHASE-EXIT-retirement-controller.json'
  if p.exists():
   closure=json.loads(p.read_text());write('OUTER-EXIT.json',closure)
   for q in CONTROL.iterdir():
    if q.is_file() and not q.is_symlink():os.chown(q,501,20)
 resultPath=CN/'RETIREMENT-RESULT.json'
 result=json.loads(resultPath.read_text()) if resultPath.exists() else None
 print(json.dumps({'state':'RETIREMENT_CONTROLLER_TERMINAL','returncode':rc,'resultPath':str(resultPath) if resultPath.exists() else None,'resultSHA256':sha(resultPath) if resultPath.exists() else None,'result':result,'outerExitPath':str(CONTROL/'OUTER-EXIT.json'),'wholeDeadlineEpoch':DEADLINE,'elapsedSeconds':time.monotonic()-MONO,'externalPhysicalReturn':'PENDING'}),flush=True)
 assert time.time()<DEADLINE
 sys.exit(0 if rc==0 and result and result.get('status')=='ARCHIVED_VERIFIED_RESTORED_INTERMEDIATES_RETIRED' else 1)
except BaseException as e:
 if isinstance(e,SystemExit):raise
 value={'outcome':'RETIREMENT_ENTRY_OR_RUNTIME_REFUSAL','enteredLauncher':entered,'error':repr(e),'traceback':traceback.format_exc(),'outerPID':os.getpid(),'outerPG':os.getpgrp(),'entryEpoch':START,'wholeDeadlineEpoch':DEADLINE,'elapsedSeconds':time.monotonic()-MONO,'physicalReturn':'PENDING'}
 if CONTROL.exists():
  try:write('OUTER-FAILURE.json',value)
  except BaseException:pass
 print(json.dumps(value),flush=True)
 raise
