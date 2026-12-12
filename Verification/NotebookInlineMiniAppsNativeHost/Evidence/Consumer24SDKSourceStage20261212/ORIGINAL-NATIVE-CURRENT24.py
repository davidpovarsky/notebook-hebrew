import pathlib,subprocess,json,hashlib,os,datetime,time,shutil,signal,traceback,sys,fcntl,importlib.util,types,re
START=time.monotonic();WHOLE=1200;G=1024**3
sys.dont_write_bytecode=True
ROOT=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6')
SOURCE_STAGE_SHA256='0fd8c159caf4352ab3bacb7482b37537895fa1c40c3c269c920cccae7e9cf242'
BUILD_RECEIPT_SHA256='PENDING_ACTUAL_ORIGINAL24_BFT'
BUILD_FULL_SHA256='PENDING_ACTUAL_ORIGINAL24_BFT_FULL'
PEER_RAM_BYTES=0;PEER_NEW_BYTES=0;PEER_EVIDENCE='PENDING_CURRENT_ACTUAL_OWNER_JOIN'
assert all(len(x)==64 for x in [SOURCE_STAGE_SHA256,BUILD_RECEIPT_SHA256,BUILD_FULL_SHA256]) and not PEER_EVIDENCE.startswith('PENDING'), 'Source-only original native binding; real current source/BFT/physical/peer evidence required'
EV=pathlib.Path(__file__).parent
SRC=ROOT/'source'
assert len(sys.argv)==2
BUILD=ROOT/sys.argv[1]
assert BUILD.parent==ROOT and BUILD.name=='original-consumer24-bft-01'
STAGE=ROOT/'source-stage-24-sdk-02'
HANLIN=ROOT/'raw-hanlin'
ENV=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode_27.2.app/Contents/Developer',SWIFTPM_MIRROR_CONFIG=str(ROOT/'inputs/ORIGINAL-C11-mirrors.json'),GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1',PYTHONDONTWRITEBYTECODE='1',NOTEBOOK_HANLIN_BRIDGE_PACKAGE=str(HANLIN/'Packages/HanlinMiniAppsBridge'),NOTEBOOK_HANLIN_PRESENTATION_PACKAGE=str(HANLIN/'Packages/HanlinPresentationSDK'))
ENV.pop('NOTEBOOK_HANLIN_SDK_ROOT',None)
TARGET='NotebookInlineMiniAppsNativeTests'
SOURCE='3f40f87e034e00e6b7c55dfb475e82c1a5164602'
assert len(SOURCE)==40
LOCK=SRC/'Verification/NotebookInlineMiniAppsNativeHost/NotebookInlineMiniAppsNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
manifest=json.loads((ROOT/'inputs/SOURCE-TRANSPORT-CURRENT24-SDK.json').read_text())
phases=[];owned=None
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(name,value):(EV/name).write_text(json.dumps(value,indent=2,default=str)+'\n')
def verify():
    changed=[]
    for key,root in [('notebook',SRC),('hanlin',HANLIN)]:
        actual=subprocess.check_output(['/usr/bin/git','-C',str(root),'rev-parse','HEAD'],text=True,env=ENV,timeout=10).strip()
        if actual!=manifest[key]['sourceSHA']:changed.append(key+':HEAD')
        for f in manifest[key]['files']:
            p=root/f['path']
            if not p.is_file() or p.is_symlink():
                changed.append(key+':'+f['path']);continue
            b=p.read_bytes()
            if hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()!=f['oid'] or len(b)!=f['bytes'] or p.stat().st_mode&0o777!=int(f['mode'],8)&0o777:changed.append(key+':'+f['path'])
    return changed
def identified(pid):
    identity=custody.process_identity(pid)
    if rec is not None and identity is not None and identity['pid']==identity['pgid']==pid and identity['ppid']==os.getpid():
        rec['child_pid']=pid;rec['child_identity']=identity;storage.atomic(lease,rec)
    return identity
def phase(name,command,timeout=120,check=True):
    left=WHOLE-(time.monotonic()-START)
    assert left>timeout+(0 if name=='shutdown-owned-simulator' else 60),('Preserve original phase bound and closure',name,left)
    start=time.time();record={'name':name,'command':list(map(str,command)),'startedAt':utc(),'timeoutSeconds':timeout}
    write('RUN-'+name+'.json',record)
    rc,closed=custody.run_owned(list(map(str,command)),SRC,ENV,timeout=timeout,identify=identified,phase=name)
    record.update(exitCode=rc,timedOut=closed['timedOut'],finishedAt=utc(),elapsedSeconds=round(time.time()-start,3),logBytes=(EV/(name+'.log')).stat().st_size,logSHA256=sha(EV/(name+'.log')),ownedClosure=closed)
    phases.append(record);write('RESULT-'+name+'.json',record)
    print(json.dumps({'phase':name,'exit':rc,'seconds':record['elapsedSeconds'],'timedOut':closed['timedOut']}),flush=True)
    if not closed['ownedGroupClosed'] or (check and (rc!=0 or closed['timedOut'])):raise RuntimeError(name+' failed: '+str(rc))
    return record
assert os.getuid()==501 and not any((EV/name).exists() for name in ['ENTRY.json','RUN.json','RESULT.json'])
assert sha(STAGE/'RESULT.json')==SOURCE_STAGE_SHA256
assert sha(STAGE/'PHYSICAL-CLOSURE.json')=='9849ff49cab7cafe3b685d967edd10fb43a1d53de406e2040cf716622fc8adde'
stage=json.loads((STAGE/'RESULT.json').read_text())
assert sha(ROOT/'inputs/SOURCE-TRANSPORT-CURRENT24-SDK.json')==stage['sourceManifestSHA256']
assert sha(ROOT/'inputs/ORIGINAL-C11-mirrors.json')=='64864bce5bcd076c0381997c46048b550c0e39df5bda2077021eae03d5ee9596'
for name,digest in stage['generated'].items():assert sha(SRC/name)==digest,name
assert sha(BUILD/'RESULT-BUILD.json')==BUILD_RECEIPT_SHA256 and sha(BUILD/'PHYSICAL-CLOSURE.json')==BUILD_FULL_SHA256
expected=json.loads((SRC/'Verification/NotebookInlineMiniAppsNativeHost/EXPECTED.json').read_text())
assert expected['declared_methods']==24 and [len(x['methods']) for x in expected['suites']]==[14,5,5]
assert len({(x['class'],m) for x in expected['suites'] for m in x['methods']})==24
manager_file=pathlib.Path('/Users/m1/.local/share/mac-storage/mac_storage.py');assert sha(manager_file)=='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
sys.path.insert(0,str(manager_file.parent))
spec=importlib.util.spec_from_file_location('original_c24_native_storage',manager_file);storage=importlib.util.module_from_spec(spec);sys.modules[spec.name]=storage;spec.loader.exec_module(storage)
owned_file=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py');assert sha(owned_file)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_c24_native_custody',owned_file);custody=importlib.util.module_from_spec(spec);sys.modules[spec.name]=custody;spec.loader.exec_module(custody);custody.EV=EV
os.environ['DEVELOPER_DIR']=ENV['DEVELOPER_DIR']
plan=json.loads((STAGE/'RESULT.json').read_text())['plan']
assert plan==storage.plan(types.SimpleNamespace(workspace=str(SRC),project='NotebookInlineMiniApps',profile='ios-inline14-authoring-xcode27.2-5d1c1ec6',dependency_file=[str(LOCK)]))
lease=storage.STATE/'leases'/(plan['job_key']+'.json');handles=[];rec=None
def interruption(signum,frame):raise KeyboardInterrupt('Owned original current24 native interrupted '+str(signum))
for signum in [signal.SIGINT,signal.SIGTERM]:signal.signal(signum,interruption)
write('ENTRY.json',{'at':utc(),'pid':os.getpid(),'pgid':os.getpgid(0),'sourceSHA':SOURCE,'wholeSecondsIncludingClosure':WHOLE,'originalNativeSeconds':420,'originalCaseSeconds':300,'ownRAMBytes':3*G,'ownNEWBytes':3*G,'osRAMBytes':int(2.5*G),'osNEWBytes':4*G,'ordinaryRAMBytes':int(.5*G),'ordinaryNEWBytes':int(.5*G),'peerRAMBytes':PEER_RAM_BYTES,'peerNEWBytes':PEER_NEW_BYTES,'peerEvidence':PEER_EVIDENCE,'compileInvocations':0,'resolverInvocations':0})
result={'sourceSHA':SOURCE,'state':'PREPARING','nativeStatus':'NOT_RUN','startedAt':utc(),'expectedMethodCount':24,'expectedInvocationCount':24}
try:
    assert not (EV/'RUN.json').exists()
    assert manifest['notebook']['sourceSHA']==SOURCE and manifest['notebook']['fileCount']==444 and manifest['hanlin']['fileCount']==1586 and not verify(),verify()
    assert sha(LOCK)=='769399b30af3c74e3ae595b6f219f32b03235e72bc18e7e47e419aac2abc1ee4'
    build=json.loads((BUILD/'RESULT-BUILD.json').read_text())
    assert build['state']=='BUILT_FOR_TESTING' and build['signatures']=='PASS' and not build['changedInputs']
    assert build['sourceSHA']==SOURCE
    descriptor=pathlib.Path(build['descriptorPath'])
    assert sha(descriptor)==build['descriptorSHA256']
    for product in build['products']:assert sha(product['path'])==product['sha256'],product['path']
    owned=json.loads((BUILD/'OWNED-SIMULATOR.json').read_text())
    assert owned['createdByThisRun'] and owned['runtime']=='com.apple.CoreSimulator.SimRuntime.iOS-27-0'
    assert owned['name']=='Notebook-Inline24-current-5d1c1ec6' and owned['sourceSHA']==SOURCE
    device=owned['uuid']
    manager=subprocess.check_output(['/bin/launchctl','managername'],text=True).strip()
    manageruid=subprocess.check_output(['/bin/launchctl','manageruid'],text=True).strip()
    assert os.getuid()==501 and manager=='Aqua' and manageruid=='501'
    free=shutil.disk_usage('/System/Volumes/Data').free
    required_disk=int(7.5*G)+PEER_NEW_BYTES;required_ram=6*G+PEER_RAM_BYTES
    assert free>=required_disk,(free,required_disk)
    pressure=int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=10));total=int(subprocess.check_output(['/usr/sbin/sysctl','-n','hw.memsize'],text=True,timeout=10));memory=subprocess.check_output(['/usr/bin/memory_pressure','-Q'],text=True,timeout=10);m=re.search(r'free percentage:\s*(\d+)%',memory);assert m
    available_ram=total*int(m.group(1))//100;assert pressure==1 and available_ram>=required_ram,(pressure,available_ram,required_ram)
    heavy=[]
    for line in subprocess.check_output(['/bin/ps','-axo','pid,ppid,pgid,comm,args'],text=True,timeout=10).splitlines()[1:]:
        fields=line.strip().split(None,4)
        if len(fields)>=4 and pathlib.Path(fields[3]).name in {'xcodebuild','swift-frontend','swiftc','swift-package','swift-build','swift-test','clang','clang++','xctest','testmanagerd_sim'}:heavy.append(line)
    assert not heavy,('Unjoined native/compiler',heavy)
    write('CURRENT-RESOURCE-ADMISSION.json',{'at':utc(),'freeBytes':free,'requiredDiskBytes':required_disk,'availableRAMBytes':available_ram,'requiredRAMBytes':required_ram,'pressure':pressure,'heavy':heavy,'peerEvidence':PEER_EVIDENCE})
    for path in [ROOT/'.operation.lock',storage.STATE/'locks'/plan['workspace_lock_key']]:
        assert path.is_file() and not path.is_symlink();h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
    assert not [j for j in storage.leases() if any(j.get(k)==plan[k] for k in ['workspace','sources','derived','packages'])], 'Managed lane has a live owner'
    previous=json.loads(lease.read_text());assert previous['state']=='finished' and previous['sourceSHA']==SOURCE and previous['scope']=='original-c11-current24-bft'
    write('PRESERVED-PRIOR-FINISHED-LEASE.json',previous)
    rec={**plan,'state':'running','pid':os.getpid(),'started':storage.utc(),'estimate_incremental_bytes':3*G,'before_bytes':free,'ephemeral':False,'ownerAgentID':'agent-137d4f38ed924d66aa5f89274edc929a','sourceSHA':SOURCE,'scope':'original-c11-current24-native','originalControlSHA256':'20db1182742aa30af57c68d74a562f1b436d83a3847282468dc7d601bf066e74'};storage.atomic(lease,rec);write('LEASE-START.json',rec)
    current=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=ENV,text=True))
    matches=[x for group in current['devices'].values() for x in group if x['udid']==device]
    assert len(matches)==1 and matches[0]['name']==owned['name'] and matches[0]['state']=='Shutdown',matches
    write('PREFLIGHT.json',{'utc':utc(),'uid':os.getuid(),'manager':manager,'manageruid':manageruid,'freeBytes':free,'incrementalBudgetBytes':3*1024**3,'osMarginBytes':4*1024**3,'sourceFiles':2030,'sourceUnchanged':True,'buildReceiptSHA256':sha(BUILD/'RESULT-BUILD.json'),'descriptorSHA256':sha(descriptor),'ownedSimulator':owned,'environment':{k:ENV[k] for k in ['DEVELOPER_DIR','SWIFTPM_MIRROR_CONFIG']}})
    write('RUN.json',{**result,'state':'RUNNING','runnerPID':os.getpid(),'ownedSimulator':owned})
    phase('boot-simulator',['/usr/bin/xcrun','simctl','boot',device],60)
    phase('bootstatus',['/usr/bin/xcrun','simctl','bootstatus',device,'-b'],180)
    command=['/usr/bin/xcodebuild','test-without-building','-xctestrun',str(descriptor),'-destination','platform=iOS Simulator,id='+device,'-resultBundlePath',str(EV/'Tests.xcresult'),'-parallel-testing-enabled','NO','-test-timeouts-enabled','YES','-maximum-test-execution-time-allowance','300','-only-testing:'+TARGET,'-derivedDataPath',plan['derived'],'-clonedSourcePackagesDirPath',plan['sources'],'-packageCachePath',plan['packages']]
    actual=phase('test-without-building',command,420,False)
    result.update(nativeStatus='EXECUTED_AWAITING_RECONCILIATION',testProcessExitCode=actual['exitCode'],testTimedOut=actual['timedOut'],state='EXECUTED_REQUIRES_EXACT_RECONCILIATION' if actual['exitCode']==0 and not actual['timedOut'] else 'FAIL_NATIVE_EXECUTION')
    if (EV/'Tests.xcresult').exists():
        for name in ['tests','summary']:
            phase('test-results-'+name,['/usr/bin/xcrun','xcresulttool','get','test-results',name,'--path',str(EV/'Tests.xcresult'),'--format','json'],60,False)
    assert sha(descriptor)==build['descriptorSHA256']
except BaseException as error:
    result.update(state='FAIL_NATIVE_OR_ADMISSION',error=repr(error),traceback=traceback.format_exc())
finally:
    if owned is not None and (EV/'RUN-boot-simulator.json').exists():
        phase('shutdown-owned-simulator',['/usr/bin/xcrun','simctl','shutdown',owned['uuid']],60,False)
    exits=[json.loads(p.read_text()) for p in EV.glob('OWNED-PHASE-EXIT-*.json')];closed=len(exits)==len(list(EV.glob('PROCESS-*.json'))) and all(x.get('ownedGroupClosed') is True for x in exits)
    result['ownedChildrenClosureQualified']=closed
    if not closed:result['state']='FAIL_OWNED_CLOSURE'
    if rec is not None:rec.update(state='finished' if closed else 'closure_unproved',finished=storage.utc(),outcome=result['state']);storage.atomic(lease,rec)
    for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
    result.update(finishedAt=utc(),phases=phases,changedInputs=verify(),inputFiles=2030,lockAfterSHA256=sha(LOCK),freeAfterBytes=shutil.disk_usage('/System/Volumes/Data').free,nextPhaseAllocation=0,expectedSuites=expected['suites'])
    write('RESULT.json',result)
    print(json.dumps(result),flush=True)
raise SystemExit(0 if result['state']=='EXECUTED_REQUIRES_EXACT_RECONCILIATION' else 1)
