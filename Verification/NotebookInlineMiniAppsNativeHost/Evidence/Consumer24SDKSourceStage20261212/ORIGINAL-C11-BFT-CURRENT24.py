import pathlib,subprocess,json,hashlib,os,datetime,time,shutil,signal,plistlib,traceback,sys,re,fcntl,importlib.util,types
START=time.monotonic();WHOLE=1800;G=1024**3
sys.dont_write_bytecode=True
ROOT=pathlib.Path('/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6')
SRC=ROOT/'source'
EV=ROOT/'original-consumer24-bft-01'
STAGE=ROOT/'source-stage-24-sdk-02'
HANLIN=ROOT/'raw-hanlin'
STAGE_RESULT_SHA256='0fd8c159caf4352ab3bacb7482b37537895fa1c40c3c269c920cccae7e9cf242'
STAGE_FULL_SHA256='9849ff49cab7cafe3b685d967edd10fb43a1d53de406e2040cf716622fc8adde'
PEER_RAM_BYTES=0;PEER_NEW_BYTES=0
PEER_EVIDENCE='PENDING_CURRENT_OWNER_FULL_AND_ADMISSION'
assert len(STAGE_RESULT_SHA256)==len(STAGE_FULL_SHA256)==64 and not PEER_EVIDENCE.startswith('PENDING'), 'Source-only binding; actual source stage and current ownership must be pinned before execution'
INPUT=ROOT/'inputs'
SOURCE_SHA='3f40f87e034e00e6b7c55dfb475e82c1a5164602'
ENV=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode_27.2.app/Contents/Developer',SWIFTPM_MIRROR_CONFIG=str(INPUT/'ORIGINAL-C11-mirrors.json'),GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1',PYTHONDONTWRITEBYTECODE='1',NOTEBOOK_HANLIN_BRIDGE_PACKAGE=str(HANLIN/'Packages/HanlinMiniAppsBridge'),NOTEBOOK_HANLIN_PRESENTATION_PACKAGE=str(HANLIN/'Packages/HanlinPresentationSDK'))
ENV.pop('NOTEBOOK_HANLIN_SDK_ROOT',None)
PROJECT=SRC/'Verification/NotebookInlineMiniAppsNativeHost/NotebookInlineMiniAppsNativeHost.xcodeproj'
LOCK=PROJECT/'project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
SCHEME='NotebookInlineMiniAppsNativeHost'
TARGET='NotebookInlineMiniAppsNativeTests'
DERIVED=pathlib.Path('/Users/m1/caches/managed/derived/7e3100386b0b6a5ab5de8a98')
SOURCES=pathlib.Path('/Users/m1/caches/managed/sources/7e3100386b0b6a5ab5de8a98')
manifest=json.loads((INPUT/'SOURCE-TRANSPORT-CURRENT24-SDK.json').read_text())
phases=[]
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(name,data): (EV/name).write_text(json.dumps(data,indent=2,default=str)+'\n')
def verify_source():
    changed=[]
    for key,root in [('notebook',SRC),('hanlin',HANLIN)]:
        head=subprocess.check_output(['/usr/bin/git','-C',str(root),'rev-parse','HEAD'],env=ENV,text=True,timeout=10).strip()
        if head!=manifest[key]['sourceSHA']:changed.append(key+':HEAD')
        for f in manifest[key]['files']:
            p=root/f['path']
            if not p.is_file() or p.is_symlink():
                changed.append(key+':'+f['path']);continue
            data=p.read_bytes()
            oid=hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()
            if oid!=f['oid'] or len(data)!=f['bytes'] or (p.stat().st_mode&0o777)!=(int(f['mode'],8)&0o777):changed.append(key+':'+f['path'])
    return changed
def identified(pid):
    identity=owned.process_identity(pid)
    if rec is not None and identity is not None and identity['pid']==identity['pgid']==pid and identity['ppid']==os.getpid():
        rec['child_pid']=pid;rec['child_identity']=identity;storage.atomic(lease,rec)
    return identity
def phase(name,cmd,timeout=900):
    assert WHOLE-(time.monotonic()-START)>timeout+60, ('Preserve original phase and closure bounds',name)
    start=time.time()
    record={'name':name,'command':list(map(str,cmd)),'startedAt':utc(),'timeoutSeconds':timeout}
    write('RUN-'+name+'.json',record)
    rc,closed=owned.run_owned(list(map(str,cmd)),SRC,ENV,timeout=timeout,identify=identified,phase=name)
    record.update(exitCode=rc,timedOut=closed['timedOut'],finishedAt=utc(),elapsedSeconds=round(time.time()-start,3),logBytes=(EV/(name+'.log')).stat().st_size,logSHA256=sha(EV/(name+'.log')),ownedClosure=closed)
    phases.append(record);write('RESULT-'+name+'.json',record)
    print(json.dumps({'phase':name,'exit':rc,'timedOut':closed['timedOut'],'seconds':record['elapsedSeconds']}),flush=True)
    if rc!=0 or closed['timedOut'] or not closed['ownedGroupClosed']:raise RuntimeError(name+' failed: '+str(rc))
    return (EV/(name+'.log')).read_text(errors='replace')
def wrapper():
    # Exact final command from original mac-storage.run_build, with its original
    # plan, lease and workspace custody retained here. Avoid unrelated global
    # maintain() in the shared fleet, using that helper's supported manual route.
    return ['/usr/bin/xcodebuild','-derivedDataPath',plan['derived'],'-clonedSourcePackagesDirPath',plan['sources'],'-packageCachePath',plan['packages']]
assert os.getuid()==501 and not EV.exists()
assert sha(STAGE/'RESULT.json')==STAGE_RESULT_SHA256 and sha(STAGE/'PHYSICAL-CLOSURE.json')==STAGE_FULL_SHA256
assert sha(INPUT/'SOURCE-TRANSPORT-CURRENT24-SDK.json')=='7bb29518cdc5a9269e5d4bbe70da14bbbbaaba4920ebadc14678b05b2e939cb7'
assert sha(INPUT/'ORIGINAL-C11-BFT.py')=='9b8aaaa0b9d78eb63ff2660c3c3e79f7583863ac1256a7a37f0f94ecf11ffea7'
assert sha(INPUT/'ORIGINAL-C11-mirrors.json')=='64864bce5bcd076c0381997c46048b550c0e39df5bda2077021eae03d5ee9596'
stage=json.loads((STAGE/'RESULT.json').read_text())
assert stage['outcome']=='ORIGINAL_CONSUMER24_SOURCE_STAGE_PASS' and stage['nativeExecuted']==stage['compilerInvocations']==stage['resolverInvocations']==0
assert stage['sourceNotebook']==SOURCE_SHA and stage['sourceHanlin']=='e56f8ef72f94cf532d12acf0b8f0256c279bad22'
assert stage['notebookFiles']==444 and stage['hanlinFiles']==1586
expected=json.loads((SRC/'Verification/NotebookInlineMiniAppsNativeHost/EXPECTED.json').read_text())
assert expected['declared_methods']==24 and [len(x['methods']) for x in expected['suites']]==[14,5,5]
assert len({(x['class'],m) for x in expected['suites'] for m in x['methods']})==24
assert expected['suites'][0]['source_sha256']=='74b9a706a670759b6aa4eb3dbbe2acf7e0c9e07e33a16bc56a2022c0415cf0e6'
assert expected['suites'][1]['source_sha256']=='85c8367cb6c18855b7e60d69bd92683682773b11f7e99dc7a35f2634125e8dd5'
assert expected['suites'][2]['source_sha256']=='e9ae005829c569365828faa59deca5d6cae06ef98208ef0a6d93c67fbec05b00'
for name,digest in stage['generated'].items():assert sha(SRC/name)==digest,name
plan=stage['plan']
manager_file=pathlib.Path('/Users/m1/.local/share/mac-storage/mac_storage.py')
assert sha(manager_file)=='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
sys.path.insert(0,str(manager_file.parent))
spec=importlib.util.spec_from_file_location('original_c24_storage',manager_file);storage=importlib.util.module_from_spec(spec);sys.modules[spec.name]=storage;spec.loader.exec_module(storage)
owned_file=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
assert sha(owned_file)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_c24_custody',owned_file);owned=importlib.util.module_from_spec(spec);sys.modules[spec.name]=owned;spec.loader.exec_module(owned)
os.environ['DEVELOPER_DIR']=ENV['DEVELOPER_DIR']
assert plan==storage.plan(types.SimpleNamespace(workspace=str(SRC),project='NotebookInlineMiniApps',profile='ios-inline14-authoring-xcode27.2-5d1c1ec6',dependency_file=[str(LOCK)]))
assert plan['job_key']=='7e3100386b0b6a5ab5de8a98' and plan['derived']==str(DERIVED) and plan['sources']==str(SOURCES)
lease=storage.STATE/'leases'/(plan['job_key']+'.json')
handles=[];rec=None
EV.mkdir();(EV/'CONTROLLER.py').write_bytes(pathlib.Path(__file__).read_bytes());owned.EV=EV
def interruption(signum,frame):raise KeyboardInterrupt('Owned original C24 BFT interrupted '+str(signum))
for signum in [signal.SIGINT,signal.SIGTERM]:signal.signal(signum,interruption)
write('ENTRY.json',{'at':utc(),'pid':os.getpid(),'pgid':os.getpgid(0),'sourceSHA':SOURCE_SHA,'wholeSecondsIncludingClosure':WHOLE,'originalBFTSeconds':900,'originalSettingsSeconds':240,'ownRAMBytes':3*G,'ownNEWBytes':6*G,'osRAMBytes':int(2.5*G),'osNEWBytes':4*G,'ordinaryRAMBytes':int(.5*G),'ordinaryNEWBytes':int(.5*G),'peerRAMBytes':PEER_RAM_BYTES,'peerNEWBytes':PEER_NEW_BYTES,'peerEvidence':PEER_EVIDENCE,'nativeAutochain':False})
COMMON=['-project',str(PROJECT),'-scheme',SCHEME,'-configuration','Debug','-destination','generic/platform=iOS Simulator','-skipPackageUpdates','-disableAutomaticPackageResolution','-onlyUsePackageVersionsFromResolvedFile','-jobs','2','ARCHS=arm64','ONLY_ACTIVE_ARCH=YES']
result={'sourceSHA':SOURCE_SHA,'state':'PREPARING','nativeTests':'NOT_RUN','startedAt':utc(),'expectedNativeInvocations':24,'declaredMethods':24}
try:
    assert sha(ROOT/'original-natural-resolve-05/RESULT.json')=='982dbdf3b1e63cbe7a9b08fdada6895a52667b6136372844f23150aee2863906'
    assert sha(ROOT/'original-natural-resolve-05/PHYSICAL-CLOSURE.json')=='335af388c7f6b150bdf1306bd504b15e1c9df70478fc307a888bf94adaea6e90'
    reused=json.loads((STAGE/'ORIGINAL-NATURAL23-REUSED.json').read_text())
    assert reused['sameDeviceInodeModeUIDGID'] and not reused['copiedOrRewritten'] and reused['allRemotePackageDeclarationsUnchanged']
    assert reused['sha256']==sha(LOCK)=='769399b30af3c74e3ae595b6f219f32b03235e72bc18e7e47e419aac2abc1ee4'
    write('DEPENDENCY-ADMISSION-REUSED.json',{'originalResolverReceipt':str(ROOT/'original-natural-resolve-05/RESULT.json'),'receiptSHA256':sha(ROOT/'original-natural-resolve-05/RESULT.json'),'currentStageResultSHA256':STAGE_RESULT_SHA256,'currentStagePhysicalSHA256':STAGE_FULL_SHA256,'sameIssuedLock':reused,'actualCheckoutsRevalidatedBelow':True})
    assert not (EV/'RUN-BUILD.json').exists(),'A previous build receipt already exists'
    assert not verify_source(),verify_source()
    manager=subprocess.check_output(['/bin/launchctl','managername'],text=True).strip()
    manageruid=subprocess.check_output(['/bin/launchctl','manageruid'],text=True).strip()
    assert os.getuid()==501 and manager=='Aqua' and manageruid=='501',(os.getuid(),manager,manageruid)
    native=[]
    for line in subprocess.check_output(['/bin/ps','-axo','pid,ppid,uid,comm,args'],text=True).splitlines():
        if any(x in line for x in ['xcodebuild','swift-frontend','/swiftc','xctest','/clang ']) and 'script_job' not in line:
            fields=line.split(None,4);native.append({'pid':fields[0],'ppid':fields[1],'uid':fields[2],'comm':fields[3] if len(fields)>3 else '', 'arguments':fields[4] if len(fields)>4 else ''})
    assert not native,native
    free=shutil.disk_usage('/System/Volumes/Data').free
    required_disk=int(10.5*G)+PEER_NEW_BYTES
    assert free>=required_disk,('Original6GiB NEW plus4GiB OS, ordinary and actual peers',free,required_disk)
    memory=subprocess.run(['/usr/bin/memory_pressure','-Q'],capture_output=True,text=True,timeout=10)
    assert memory.returncode==0,(memory.returncode,memory.stderr)
    pressure=int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=10));total=int(subprocess.check_output(['/usr/sbin/sysctl','-n','hw.memsize'],text=True,timeout=10));match=re.search(r'free percentage:\s*(\d+)%',memory.stdout);assert match
    available_ram=total*int(match.group(1))//100;required_ram=6*G+PEER_RAM_BYTES
    assert pressure==1 and available_ram>=required_ram,(pressure,available_ram,required_ram)
    write('MEMORY-BEFORE-BUILD.json',{'utc':utc(),'stdout':memory.stdout,'stderr':memory.stderr,'exitCode':memory.returncode,'availableRAMBytes':available_ram,'requiredRAMBytes':required_ram,'pressure':pressure})
    pre={'utc':utc(),'uid':os.getuid(),'manager':manager,'manageruid':manageruid,'freeBytes':free,'incrementalBudgetBytes':6*1024**3,'osMarginBytes':4*1024**3,'activeNativeJobs':native,'environment':{k:ENV[k] for k in ['DEVELOPER_DIR','SWIFTPM_MIRROR_CONFIG']},'sourceFiles':2030,'sourceUnchanged':True}
    pre.update(requiredDiskBytes=required_disk,requiredRAMBytes=required_ram,peerRAMBytes=PEER_RAM_BYTES,peerNEWBytes=PEER_NEW_BYTES,peerEvidence=PEER_EVIDENCE)
    write('PREFLIGHT.json',pre)
    for path in [ROOT/'.operation.lock',storage.STATE/'locks'/plan['workspace_lock_key']]:
        assert path.is_file() and not path.is_symlink(),str(path)
        h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
    assert not [j for j in storage.leases() if any(j.get(k)==plan[k] for k in ['workspace','sources','derived','packages'])], 'Managed lane has another live owner'
    assert sha(lease)=='9c1f332f68a9d0310213bf2b11b2746969526ac7896716af5f2cc2c0c464035a'
    prior_lease=json.loads(lease.read_text());assert prior_lease['state']=='finished'
    write('PRESERVED-PRIOR-FINISHED-LEASE.json',prior_lease)
    for k in ['derived','sources']:
        path=pathlib.Path(plan[k]);assert path.is_dir() and not path.is_symlink() and path.stat().st_uid==501
    packages=pathlib.Path(plan['packages']);assert not packages.is_symlink()
    if packages.exists():assert packages.is_dir() and packages.stat().st_uid==501
    else:packages.mkdir(parents=True)
    rec={**plan,'state':'running','pid':os.getpid(),'started':storage.utc(),'estimate_incremental_bytes':6*G,'before_bytes':free,'ephemeral':False,'ownerAgentID':'agent-137d4f38ed924d66aa5f89274edc929a','sourceSHA':SOURCE_SHA,'scope':'original-c11-current24-bft','originalControlSHA256':sha(INPUT/'ORIGINAL-C11-BFT.py'),'manualInvocationReason':'Original documented manual final xcodebuild command; preserve plan/lease/normal locks without unrelated global maintain'}
    storage.atomic(lease,rec);write('LEASE-START.json',rec)
    write('RUN-BUILD.json',{**result,'state':'RUNNING','runnerPID':os.getpid()})
    lock=json.loads(LOCK.read_text());pins={x['identity']:x for x in lock['pins']}
    deps=json.loads((SOURCES/'workspace-state.json').read_text())['object']['dependencies']
    records=[]
    for d in deps:
        if d['state']['name']!='sourceControlCheckout': continue
        identity=d['packageRef']['identity'];q=SOURCES/'checkouts'/d['subpath']
        actual=subprocess.check_output(['/usr/bin/git','-C',str(q),'rev-parse','HEAD'],env=ENV,timeout=10,text=True).strip()
        dirty=subprocess.check_output(['/usr/bin/git','-C',str(q),'status','--porcelain=v1'],env=ENV,timeout=60,text=True).splitlines()
        expected=pins[identity]['state']['revision']
        assert actual==expected and not dirty,(identity,actual,expected,dirty)
        records.append({'identity':identity,'path':str(q),'revision':actual,'clean':True})
    assert len(records)==23 and set(x['identity'] for x in records)==set(pins)
    write('CHECKOUTS-BEFORE.json',{'lockSHA256':sha(LOCK),'records':records})
    previous=INPUT/'ORIGINAL-A2UI-REFERENCE-bd565.json'
    assert sha(previous)=='bd565c9b6771fa84f94ce4860ffcd7018c1dca1e6705a24141c99bc3da26b660'
    original=json.loads(previous.read_text())
    assert original['revision']=='3ed9601862ecc78027e20ac80ad8b1b98a5d9079'
    assert original['compiler']=='/Applications/Xcode_27.2.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc'
    a2ui=next(pathlib.Path(x['path']) for x in records if x['identity']=='a2ui')
    for path,expected in original['inputs'].items():assert sha(a2ui/path)==expected,path
    generator=INPUT/'ORIGINAL-stage_a2ui_schemas.py'
    assert sha(generator)=='dbd8d4f9ec21c113ba2dbb23c05959d10d0ded75ce7bfa302221a711d2bae8b1'
    prior_generated=ROOT/'original-a2ui-prerequisite-01/original-a2ui-schemas/result.json'
    assert sha(ROOT/'original-a2ui-prerequisite-01/RESULT.json')=='c693a85b96fdf183b9b5d0dcf27959e0ff0f760994b4a728ee1958cb6a44313b'
    assert sha(ROOT/'original-a2ui-prerequisite-01/PHYSICAL-CLOSURE.json')=='f194b0134dc8f6285b757aaa362435023c2a969bcc2b35acf2fee107a88612a2'
    prior_record=json.loads(prior_generated.read_text())
    reusable=all(pathlib.Path(x['path']).is_file() and sha(x['path'])==x['sha256'] for x in prior_record['outputs'].values())
    if reusable:
        regenerated=prior_record
        write('REUSED-A2UI.json',{'sourceReceipt':str(prior_generated),'receiptSHA256':sha(prior_generated),'allTwelveOriginalInputsEqual':True,'outputs':regenerated['outputs'],'reason':'Same original source, generator, inputs and own cache outputs; all output hashes reverified; no regeneration'})
    else:
        phase('original-a2ui-schemas',['/opt/homebrew/opt/python@3.12/libexec/bin/python3',str(generator),'--source-packages-path',str(SOURCES),'--derived-data-path',str(DERIVED),'--evidence',str(EV/'original-a2ui-schemas')],180)
        regenerated=json.loads((EV/'original-a2ui-schemas/result.json').read_text())
    assert regenerated['inputs']==original['inputs'] and regenerated['revision']==original['revision'] and regenerated['compiler']==original['compiler']
    assert set(regenerated['outputs'])==set(original['outputs'])
    for name,record in regenerated['outputs'].items():
        assert sha(record['path'])==record['sha256']==original['outputs'][name]['sha256'],name
    write('A2UI-OUTPUT-EQUIVALENCE.json',{'sourceReceipt':str(previous),'receiptSHA256':sha(previous),'generatorSHA256':sha(generator),'outputs':regenerated['outputs'],'allTwelveOriginalInputsEqual':True,'bothGeneratedOutputsByteEqual':True,'reusedWithoutRegeneration':reusable})
    devices=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=ENV,text=True))
    simulator_name='Notebook-Inline24-current-5d1c1ec6'
    runtime='com.apple.CoreSimulator.SimRuntime.iOS-27-0'
    assert not [x for group in devices['devices'].values() for x in group if x['name']==simulator_name], 'Do not duplicate an existing owned device'
    created=phase('create-owned-simulator',['/usr/bin/xcrun','simctl','create',simulator_name,'com.apple.CoreSimulator.SimDeviceType.iPhone-18-Pro',runtime],60).strip()
    assert re.fullmatch(r'[0-9A-Fa-f-]{36}',created),created
    uuid=created
    devices=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=ENV,text=True,timeout=15))
    matches=[x for group in devices['devices'].values() for x in group if x['udid']==uuid]
    assert len(matches)==1 and matches[0]['name']==simulator_name and matches[0]['state']=='Shutdown' and matches[0]['isAvailable'],matches
    assert any(x['udid']==uuid for x in devices['devices'][runtime])
    owned_device={'createdByThisRun':True,'name':simulator_name,'uuid':uuid,'runtime':runtime,'deviceType':'com.apple.CoreSimulator.SimDeviceType.iPhone-18-Pro','bootedByThisRun':False,'createdAt':utc(),'sourceSHA':SOURCE_SHA}
    write('OWNED-SIMULATOR.json',owned_device);result['ownedSimulator']=owned_device
    COMMON[COMMON.index('-destination')+1]='platform=iOS Simulator,id='+uuid
    text=phase('build-settings',wrapper()+COMMON+['-showBuildSettings','-json','test'],240)
    candidates=[]
    decoder=json.JSONDecoder()
    for i,c in enumerate(text):
        if c!='[': continue
        try: value,_=decoder.raw_decode(text[i:])
        except json.JSONDecodeError: continue
        if isinstance(value,list) and value and all(isinstance(x,dict) and 'buildSettings' in x for x in value): candidates.append(value)
    assert len(candidates)==1,len(candidates)
    settings=candidates[0];by={x['target']:x['buildSettings'] for x in settings}
    assert set(by)=={SCHEME,TARGET},list(by)
    for name,s in by.items():
        assert s['ARCHS']=='arm64' and s['ONLY_ACTIVE_ARCH']=='YES' and s['IPHONEOS_DEPLOYMENT_TARGET']=='27.0' and s['SWIFT_VERSION']=='6.0',(name,s.get('ONLY_ACTIVE_ARCH'),s.get('IPHONEOS_DEPLOYMENT_TARGET'),s.get('SWIFT_VERSION'))
        assert s['CODE_SIGN_STYLE']=='Automatic' and s['CODE_SIGNING_ALLOWED']=='YES',(name,s.get('CODE_SIGN_STYLE'),s.get('CODE_SIGNING_ALLOWED'))
    app=pathlib.Path(by[SCHEME]['TARGET_BUILD_DIR'])/by[SCHEME]['FULL_PRODUCT_NAME']
    test=pathlib.Path(by[TARGET]['TARGET_BUILD_DIR'])/by[TARGET]['FULL_PRODUCT_NAME']
    assert by[TARGET]['TEST_HOST']==str(app/SCHEME)
    assert by[TARGET]['BUNDLE_LOADER']==by[TARGET]['TEST_HOST']
    write('BUILD-SETTINGS.json',settings)
    phase('build-for-testing',wrapper()+COMMON+['-resultBundlePath',str(EV/'Build.xcresult'),'-showBuildTimingSummary','-only-testing:'+TARGET,'build-for-testing'],900)
    assert not verify_source(),verify_source()
    assert sha(LOCK)=='769399b30af3c74e3ae595b6f219f32b03235e72bc18e7e47e419aac2abc1ee4'
    signatures=[]
    framework=app/'Frameworks/NotebookKit.framework'
    for path in [app,framework,test]:
        assert path.exists(),str(path)
        for mode,args in [('display',['-dvvv']),('verify',['--verify','--strict','--verbose=3'])]:
            cmd=['/usr/bin/codesign']+args+[str(path)]
            r=subprocess.run(cmd,text=True,capture_output=True,timeout=30)
            signatures.append({'path':str(path),'mode':mode,'command':cmd,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    write('SIGNATURES.json',{'records':signatures,'productionSigningUnchanged':True})
    assert all(x['exitCode']==0 for x in signatures),signatures
    descriptors=list((DERIVED/'Build/Products').glob(SCHEME+'*.xctestrun'))
    assert len(descriptors)==1,[str(x) for x in descriptors]
    desc=descriptors[0];raw=desc.read_bytes();plist=plistlib.loads(raw)
    (EV/'GENERATED.xctestrun').write_bytes(raw)
    write('DESCRIPTOR.json',{'path':str(desc),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'contents':plist,'unchanged':True})
    products=[]
    for path in sorted(x for x in app.rglob('*') if x.is_file()):
        assert path.is_file(),str(path)
        products.append({'path':str(path),'bytes':path.stat().st_size,'sha256':sha(path)})
    write('PRODUCTS.json',{'app':str(app),'framework':str(framework),'testBundle':str(test),'files':products})
    result.update(state='BUILT_FOR_TESTING',buildExitCode=0,signatures='PASS',descriptorSHA256=sha(desc),descriptorPath=str(desc),products=products,nativeTests='NOT_RUN')
except BaseException as error:
    result.update(state='FAIL_PRELAUNCH',error=repr(error),traceback=traceback.format_exc())
finally:
    exits=[json.loads(p.read_text()) for p in EV.glob('OWNED-PHASE-EXIT-*.json')]
    custody=len(exits)==len(list(EV.glob('PROCESS-*.json'))) and all(x.get('ownedGroupClosed') is True for x in exits)
    result['ownedChildrenClosureQualified']=custody
    if not custody:result['state']='FAIL_OWNED_CLOSURE'
    if rec is not None:
        rec.update(state='finished' if custody else 'closure_unproved',finished=storage.utc(),outcome=result['state']);storage.atomic(lease,rec)
    for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
    result.update(finishedAt=utc(),phases=phases,changedInputs=verify_source(),inputFiles=2030,freeAfterBytes=shutil.disk_usage('/System/Volumes/Data').free,lockAfterSHA256=sha(LOCK),nextPhaseAllocation=0)
    write('RESULT-BUILD.json',result)
    print(json.dumps(result),flush=True)
raise SystemExit(0 if result['state']=='BUILT_FOR_TESTING' else 1)
