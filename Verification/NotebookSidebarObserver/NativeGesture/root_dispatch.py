import sys,os,json,time,subprocess,threading,signal,fcntl,re,types,traceback,argparse,copy,plistlib,stat,uuid,math
from pathlib import Path
budget_started_monotonic=time.monotonic()
budget_started_epoch=time.time()
work_deadline=budget_started_monotonic+300
hard_deadline=budget_started_monotonic+330
root_abort=threading.Event()
parser=argparse.ArgumentParser()
parser.add_argument('--attempt',type=int,required=True)
parser.add_argument('--owner-join',type=Path,required=True)
arguments=parser.parse_args()
assert 7<=arguments.attempt<=99
attempt=arguments.attempt
root=Path('/Users/m1/builds/notebook-sidebar-observer-5d1c1ec6')
sys.path.insert(0,str(root/'runner'))
sys.path.insert(0,str(root/'runner/NativeGesture'))
import observe_sidebar as o
from xcui_observe import XCTestSidebarObserver
from xcui_gesture import ready as validate_ready
from input_custody import DriverInputCustody
assert os.getuid()==0
BFT=Path('/Users/m1/builds/notebook-sidebar-gesture-bft-5d1c1ec6')
PRODUCTS=Path('/Users/m1/caches/managed/derived/5dbf2b9c41cefec49cd55afc/Build/Products')
DESCRIPTOR=PRODUCTS/'NotebookSidebarGestureTests_macosx27.2-arm64.xctestrun'
DESCRIPTOR_SHA='172f88798b323eef0422374ebfddceb84b6175d12f953bd5e33231b05e13561b'
PRODUCTS_MANIFEST_SHA='0fbf56c5baba60a26e1fc61529f5df0dbc4e0c5f8bdc430258816512828f7628'
BUILT_SOURCE='dd60e0303b6a2e548052d66e2367e2e33c761c72'
DRIVER_APP=PRODUCTS/'Debug/NotebookSidebarGestureTests-Runner.app'
DRIVER_EXE=DRIVER_APP/'Contents/MacOS/NotebookSidebarGestureTests-Runner'
DEVELOPER='/Applications/Xcode_27.2.app/Contents/Developer'
driver_process=None;driver_process_birth=None;driver_identity=None
input_custody=None;control=None;configuration_hash=None;driver_log=None
initial_driver_pids=set()
receipt_root=root/('mac1-dispatch-%02d'%attempt)
receipt_root.mkdir(exist_ok=False)
locks=[]; launched=None; launched_birth=None; observer=None; stop=threading.Event();monitor=None
receipt={'at':o.now(),'conversation':'conv-5d1c1ec613fe40c59493eafc1452cfdb','rootAgentID':o.ROOT_AGENT,'workerAgentID':'agent-b9056924491c4923bd4bce8bb5423d1d','sourceSHA':o.SOURCE,'appLaunches':0,'observerExecuted':False,'foreignProcessesTerminated':[],'originalNativeBudgetStartedAtEpoch':budget_started_epoch,'originalWorkDeadlineEpoch':budget_started_epoch+300,'originalHardDeadlineEpoch':budget_started_epoch+330}
def save(name,data):o.save_once(receipt_root/name,data)
def run(args,timeout=6,check=True,safety=True):
    check_root(safety=safety)
    timeout=min(timeout,(work_deadline if safety else hard_deadline)-time.monotonic())
    assert timeout>0
    p=subprocess.Popen(o.PREFIX+list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:out,err=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGTERM)
        try:out,err=p.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=2)
        raise RuntimeError('Owned dispatcher child timeout '+str(p.pid))
    if check and p.returncode:raise RuntimeError('Owned dispatcher child failed '+str(p.returncode)+' '+err[-1200:])
    return {'rc':p.returncode,'out':out,'err':err}
def jxa(code,safety=True):return json.loads(run(['/usr/bin/osascript','-l','JavaScript','-e',code],safety=safety)['out'])
helper=types.SimpleNamespace(app=o.APP,exe=str(o.APP/'Contents/MacOS/Notebook'),library=root/'library',pid=0,run=run,jxa=jxa)
for method in ['pid_rows','scope_matches','apps','state','app_action']:
    setattr(helper,method,types.MethodType(getattr(o.ORIGINAL.Recovery,method),helper))
def process_rows():
    r=subprocess.run(['/bin/ps','-ww','-axo','pid=,ppid=,pgid=,rss=,args='],text=True,capture_output=True,timeout=5)
    assert r.returncode==0 and not r.stderr.strip()
    out=[]
    for l in r.stdout.splitlines():
        p=l.split(None,4)
        assert len(p)==5
        out.append({'pid':int(p[0]),'ppid':int(p[1]),'pgid':int(p[2]),'rss':int(p[3])*1024,'args':p[4]})
    return out
def resources():
    m=subprocess.run(['/usr/bin/memory_pressure','-Q'],capture_output=True,text=True,check=True,timeout=5).stdout
    pct=int(re.search(r'free percentage:\s*(\d+)%',m).group(1))
    pressure=int(subprocess.run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],capture_output=True,text=True,check=True,timeout=5).stdout)
    f=os.statvfs(root)
    return {'at':o.now(),'freeDiskBytes':f.f_bavail*f.f_frsize,'availableRAMBytes':17179869184*pct//100,'memoryPressure':pressure}
def relevant(rows):
    return [r for r in rows if r['args'].startswith('/Applications/') and '/usr/bin/xcodebuild ' in r['args'] and (' test ' in (' '+r['args']+' ') or ' test-without-building ' in (' '+r['args']+' '))]
def monitor_scope():
    while not stop.is_set():
        try:
            sample=resources();rows=process_rows();ids={pid for pid in (os.getpid(),launched) if pid is not None}
            if driver_process is not None:ids.add(driver_process.pid)
            if driver_identity is not None:
                current_driver=o.process_identity(driver_identity['pid'])
                if current_driver is not None:
                    assert current_driver['birth']==driver_identity['birth'] and current_driver['pgid']==driver_identity['pgid'],'Bound driver identity changed during resource observation'
                    ids.add(driver_identity['pid'])
            if driver_process is not None and driver_identity is None:
                prospective=[r for r in rows if r['args']==str(DRIVER_EXE) or r['args'].startswith(str(DRIVER_EXE)+' ')]
                assert len(prospective)<=1,'Ambiguous dedicated runner during resource observation'
                for row in prospective:
                    identity=o.process_identity(row['pid'])
                    if identity is not None:
                        assert row['pid'] not in initial_driver_pids and identity['birth'][0]+identity['birth'][1]/1e6>=budget_started_epoch-1
                        assert process_path(row['pid'])==str(DRIVER_EXE)
                        ids.add(row['pid'])
            if observer is not None:
                with observer.children_lock:ids.update(observer.child_pids)
            for _ in range(10):
                new=ids|{r['pid'] for r in rows if r['ppid'] in ids}
                if new==ids:break
                ids=new
            record_native_identities(rows,ids)
            sample['ownRSSBytes']=sum(r['rss'] for r in rows if r['pid'] in ids)
            sample['ownPIDs']=sorted(ids);sample['foreignUITestPIDs']=[r['pid'] for r in relevant(rows) if r['pid'] not in ids]
            with (receipt_root/'ROOT-RESOURCES.jsonl').open('a') as f:f.write(json.dumps(sample)+'\n');f.flush();os.fsync(f.fileno())
            if sample['freeDiskBytes']<disk_floor or sample['availableRAMBytes']<ram_floor or sample['memoryPressure']>=4 or sample['ownRSSBytes']>own_ram_limit or sample['foreignUITestPIDs']:
                root_abort.set()
                if observer is not None:observer.abort.set()
                receipt['resourceAbort']=sample;return
        except BaseException as e:
            receipt['resourceObservationError']=repr(e)
            root_abort.set()
            if observer is not None:observer.abort.set()
            return
        stop.wait(2)

native_records={}
native_records_lock=threading.Lock()

def record_native_identities(rows,ids):
    with native_records_lock:
        for row in rows:
            pid=row['pid']
            if pid not in ids or pid==os.getpid():continue
            identity=o.process_identity(pid)
            if identity is None:continue
            previous=native_records.get(pid)
            if previous is not None:assert previous['birth']==identity['birth'],'Observed owned PID was replaced'
            native_records[pid]=identity

def signal_own_launch_group(sig):
    assert driver_process is not None
    leader=o.process_identity(driver_process.pid)
    if leader is not None:
        assert o.birth(leader)==driver_process_birth and leader['pgid']==driver_process.pid
    rows=process_rows()
    members=[r for r in rows if r['pgid']==driver_process.pid]
    if not members:return []
    with native_records_lock:
        remembered=dict(native_records)
    known={driver_process.pid} if leader is not None else set()
    for row in members:
        identity=o.process_identity(row['pid'])
        if identity is None:continue
        previous=remembered.get(row['pid'])
        if previous is not None:
            assert previous['birth']==identity['birth'],'Remembered group member was replaced'
            known.add(row['pid'])
    for _ in range(len(members)+1):
        expanded=known|{r['pid'] for r in members if r['ppid'] in known}
        if expanded==known:break
        known=expanded
    assert all(r['pid'] in known for r in members),'Unknown group member: refuse broad signal'
    verified=[]
    for row in members:
        identity=o.process_identity(row['pid'])
        if identity is None:continue
        assert identity['pgid']==driver_process.pid
        previous=remembered.get(row['pid'])
        if previous is not None:assert identity['birth']==previous['birth']
        verified.append(identity)
    if verified:os.killpg(driver_process.pid,sig)
    return verified

def wait_own_launch(maximum):
    remaining=min(maximum,hard_deadline-time.monotonic())
    assert remaining>0,'Original hard deadline exhausted during owned cleanup'
    return driver_process.wait(timeout=remaining)

def check_root(safety=True):
    until = work_deadline if safety else hard_deadline
    assert time.monotonic() < until, 'Original root work/hard deadline exhausted'
    if safety:
        assert not root_abort.is_set(), 'Original resource/work guard stopped this attempt'

def process_path(pid):
    import ctypes,errno
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    lib.proc_pidpath.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32]
    lib.proc_pidpath.restype=ctypes.c_int
    buffer=ctypes.create_string_buffer(4096)
    ctypes.set_errno(0)
    count=lib.proc_pidpath(pid,buffer,4096)
    if count==0 and ctypes.get_errno()==errno.ESRCH:return None
    assert count>0 and count<4096,'Exact public driver path unavailable'
    return os.fsdecode(buffer.value)

def verify_products():
    manifest_path=BFT/'BFT01/PRODUCTS-MANIFEST.json'
    assert o.digest(manifest_path)==PRODUCTS_MANIFEST_SHA
    manifest=json.loads(manifest_path.read_text())
    assert manifest['source']==BUILT_SOURCE and manifest['productsRoot']==str(PRODUCTS)
    for entry in manifest['members']:
        p=PRODUCTS/entry['path'];st=p.lstat()
        assert p.resolve()==p and stat.S_IMODE(st.st_mode)==entry['mode']
        if entry['kind']=='file':
            assert stat.S_ISREG(st.st_mode) and st.st_size==entry['bytes'] and o.digest(p)==entry['sha256']
        else:assert entry['kind']=='directory' and stat.S_ISDIR(st.st_mode)
    return {'at':o.now(),'members':len(manifest['members']),'manifestSHA256':PRODUCTS_MANIFEST_SHA,
            'source':BUILT_SOURCE,'nativeAcceptanceClaim':False}

def replace_testroot(value):
    if isinstance(value,str):return value.replace('__TESTROOT__',str(PRODUCTS))
    if isinstance(value,list):return [replace_testroot(x) for x in value]
    if isinstance(value,dict):return {k:replace_testroot(v) for k,v in value.items()}
    return value

def create_test_descriptor(configuration_path,control):
    assert o.digest(DESCRIPTOR)==DESCRIPTOR_SHA
    frozen=plistlib.loads(DESCRIPTOR.read_bytes())
    assert set(frozen)=={'NotebookSidebarGestureTests','__xctestrun_metadata__'}
    target=frozen['NotebookSidebarGestureTests']
    assert target['UseUITargetAppProvidedByTests'] is True and 'UITargetAppPath' not in target
    assert target['IsUITestBundle'] is True and target['IsXCTRunnerHostedTestBundle'] is True
    current=replace_testroot(frozen)
    native=current['NotebookSidebarGestureTests']
    assert Path(native['TestHostPath'])==DRIVER_APP
    for key in ('EnvironmentVariables','TestingEnvironmentVariables'):
        assert 'NOTEBOOK_SIDEBAR_XCTEST_CONFIG' not in native[key]
        native[key]['NOTEBOOK_SIDEBAR_XCTEST_CONFIG']=str(configuration_path)
    # All generated non-path settings, including tests-provided AUT selection,
    # remain original. Do not introduce an auto-launched target-app binding.
    rebuilt=copy.deepcopy(current)
    for key in ('EnvironmentVariables','TestingEnvironmentVariables'):
        del rebuilt['NotebookSidebarGestureTests'][key]['NOTEBOOK_SIDEBAR_XCTEST_CONFIG']
    assert rebuilt==replace_testroot(frozen)
    output=control/'NotebookSidebarGestureTests.xctestrun'
    with output.open('xb') as stream:plistlib.dump(current,stream)
    save('XCTEST-DESCRIPTOR-DELTA.json',{
        'originalPath':str(DESCRIPTOR),'originalSHA256':DESCRIPTOR_SHA,
        'executionPath':str(output),'executionSHA256':o.digest(output),
        'pathRelocation':'__TESTROOT__ to the original already-built Products directory',
        'addedEnvironmentOnly':{'NOTEBOOK_SIDEBAR_XCTEST_CONFIG':str(configuration_path)},
        'UseUITargetAppProvidedByTests':True,'UITargetAppPathAdded':False,
        'allOtherGeneratedFieldsEqual':True,'nativeInputs':0})
    return output

def exact_driver_identity(ready=None):
    assert driver_process is not None, 'No owned XCTest launch exists'
    rows=process_rows()
    candidates=[r for r in rows if r['args']==str(DRIVER_EXE) or r['args'].startswith(str(DRIVER_EXE)+' ')]
    assert len(candidates)<=1, 'Original signed runner path is ambiguous'
    if not candidates:return None
    row=candidates[0];identity=o.process_identity(row['pid'])
    assert identity is not None and process_path(row['pid'])==str(DRIVER_EXE)
    assert identity['birth'][0]+identity['birth'][1]/1e6>=budget_started_epoch-1
    assert row['pid'] not in initial_driver_pids
    if ready is not None:
        assert ready['driverPID']==row['pid'] and ready['driverPGID']==identity['pgid']
        assert [ready['driverBirth']['seconds'],ready['driverBirth']['microseconds']]==identity['birth']
    return identity

def close_test_runtime():
    global driver_identity
    data={'at':o.now(),'nativeInputsReplayed':0,'driverChecks':[],'signals':[]}
    if control is not None:
        stop_path=control/'STOP.json'
        if not stop_path.exists():
            o.save_once(stop_path,{'schema':'NotebookSidebarXCTestStop.v1',
                'configurationSHA256':configuration_hash,'originalObserverFinished':True})
    if input_custody is not None:
        data['inputCustody']=input_custody.stop_watcher()
    if driver_process is not None:
        # The one original case has no retry flag/iteration. Its immutable READY
        # also refuses any replacement before a request loop can execute.
        if driver_identity is None:
            driver_identity=exact_driver_identity()
        if driver_process.poll() is None:
            try:wait_own_launch(6)
            except subprocess.TimeoutExpired:
                ident=o.process_identity(driver_process.pid)
                assert ident is None or (o.birth(ident)==driver_process_birth and ident['pgid']==driver_process.pid)
                if ident is not None:
                    verified=signal_own_launch_group(signal.SIGTERM)
                    data['signals'].append({'ownedLaunchGroup':driver_process.pid,'signal':'SIGTERM','verifiedMembers':verified})
                try:wait_own_launch(2)
                except subprocess.TimeoutExpired:
                    ident=o.process_identity(driver_process.pid)
                    assert ident is None or (o.birth(ident)==driver_process_birth and ident['pgid']==driver_process.pid)
                    if ident is not None:
                        verified=signal_own_launch_group(signal.SIGKILL)
                        data['signals'].append({'ownedLaunchGroup':driver_process.pid,'signal':'SIGKILL','verifiedMembers':verified})
                    wait_own_launch(2)
        data['xcodeExitCode']=driver_process.returncode
        if driver_identity is not None:
            current=o.process_identity(driver_identity['pid'])
            if current is not None:
                assert current['birth']==driver_identity['birth'] and process_path(current['pid'])==str(DRIVER_EXE)
                os.kill(current['pid'],signal.SIGKILL)
                data['signals'].append({'ownedDriverPID':current['pid'],'signal':'SIGKILL'})
            for index in range(2):
                current=o.process_identity(driver_identity['pid'])
                data['driverChecks'].append({'at':o.now(),'absent':current is None})
                if index==0:time.sleep(min(.05,max(0,hard_deadline-time.monotonic())))
            data['exactDriverAbsentTwice']=all(x['absent'] for x in data['driverChecks'])
        try:os.killpg(driver_process.pid,0);group_live=True
        except ProcessLookupError:group_live=False
        data['ownXcodeGroupAbsent']=not group_live
    data['productsAfter']=verify_products()
    data['atEnd']=o.now()
    save('XCTEST-ROOT-CLOSURE.json',data)
    return data

try:
    runtime_expected={
        'input_custody.py':'40c85c09463a4df26c55d8e27b7c4e8e9a4e51066cb086f2de4d2886e11f5a27',
        'xcui_observe.py':'b9a6317a54a62f5b6b1c5cbd370bd9e18677f0c28a748d00c4425f72ab1e38f8',
        'xcui_gesture.py':'0eaa93d124a03b772dc8f77bed9a09e682084d339afb7967cf8b919b7ed3674f'}
    assert all(o.digest(root/'runner/NativeGesture'/p)==sha for p,sha in runtime_expected.items())
    receipt['runtimeSourceSHA256']=runtime_expected
    join_path=arguments.owner_join
    assert join_path==join_path.resolve() and join_path.parent==root
    join=json.loads(join_path.read_text())
    assert join['schema']=='NotebookSidebarCurrentOwnerJoin.v1'
    assert join['conversation']=='conv-5d1c1ec613fe40c59493eafc1452cfdb' and join['attempt']==attempt
    assert join['hostID']=='host_4b47bdb65d00e49d' and join['guiHandoffEvidence']
    assert 0<=time.time()-join['observedAtEpoch']<180
    assert join['ownNeedGiB']==.25 and join['ownRAMNeedGiB']==.5
    assert join['osMarginGiB']>=1 and join['osRAMMarginGiB']>=1
    fields=('ownNeedGiB','foreignMarginGiB','osMarginGiB','ownRAMNeedGiB','foreignRAMMarginGiB','osRAMMarginGiB')
    assert all(type(join[k]) in (int,float) and math.isfinite(join[k]) and join[k]>=0 for k in fields)
    disk_floor=sum(join[k] for k in fields[:3])*o.GIB
    ram_floor=sum(join[k] for k in fields[3:])*o.GIB
    own_ram_limit=join['ownRAMNeedGiB']*o.GIB
    save('CURRENT-OWNER-JOIN.json',dict(join,sourcePath=str(join_path),sourceSHA256=o.digest(join_path)))
    prior=json.loads((root/'mac1-dispatch-06/ROOT-TERMINAL.json').read_text())
    prior_observer=json.loads((root/'attempt-06/RESULT.json').read_text())
    assert o.digest(root/'mac1-dispatch-06/ROOT-TERMINAL.json')=='965a155d6ee3d1113c1b185d1e262fa93c5ddbf2ca2374f65f8607dadcbf9373'
    assert o.digest(root/'attempt-06/RESULT.json')=='6cb59f25ac925f3b6373a80e0e41654bc009d795ad3ea7937af023d12fc5c3d1'
    assert prior['ownAppPhysicallyClosed'] is True and prior['observerExecuted'] is True
    assert not prior['sourcePayloadMismatches'] and not prior['copiedPayloadMismatches'] and prior['fullAppMembersExactAfter'] is True
    assert not prior['ownedControllerChildGroupMembersAfter']
    assert prior_observer['error']=="AssertionError('Native wheel dispatch did not establish actual Sidebar movement')"
    assert not (root/('attempt-%02d'%attempt)).exists() and not (root/('PLAN-%02d.json'%attempt)).exists(),'No replay of native sequence'
    receipt['priorClosedLaunchSHA256']=o.digest(root/'mac1-dispatch-06/ROOT-TERMINAL.json')
    receipt['priorNativeFailureSHA256']=o.digest(root/'attempt-06/RESULT.json')
    receipt['recoveryReason']='Actual06 genuine original CmdK/query/Return/full body passed, but one PID-bound CG wheel did not establish movement. Frozen public XCTest coordinate driver dd60 built once and signed/physically qualified. This attempt changes only the genuine coordinate input, preserves original full body/movement/return/clickrow assertions and exact frozen app/fixture, and independently closes the exact synchronous driver within the unchanged6s command on failure. All setup and cleanup share this original300/330s root interval. No replay or native acceptance from source/BFT.'
    receipt['hostID']='host_4b47bdb65d00e49d'
    receipt['guiHandoffReference']=join['guiHandoffEvidence']
    assert '__FRESH_' not in receipt['guiHandoffReference']
    with (receipt_root/'ROOT-DISPATCH.py').open('x') as f:f.write(Path(__file__).read_text())
    receipt['dispatcherSHA256']=o.digest(receipt_root/'ROOT-DISPATCH.py')
    assert o.digest(BFT/'BFT01/ROOT-PHYSICAL-CLOSURE.json')=='872d99d805a4e7048348e425c6a0eae31fe3f84bc5acce5b6e70f9988550c868'
    assert o.digest(BFT/'BFT01/ARTIFACT-QUALIFICATION.json')=='6fce6c1b7a50e5f6e6bbfb61f28e9423a9216a6df112cfb62522d95d69a8f6f3'
    assert json.loads((BFT/'BFT01/ROOT-PHYSICAL-CLOSURE.json').read_text())['state']=='PASS_BUILD_AND_PHYSICALLY_CLOSED'
    built=json.loads((BFT/'SOURCE.json').read_text())
    assert built['sourceCommit']==BUILT_SOURCE and len(built['files'])==8
    assert all(o.digest(BFT/'source'/p)==sha for p,sha in built['files'].items())
    save('XCTEST-PRODUCTS-BEFORE.json',verify_products())
    run(['/usr/bin/codesign','--verify','--deep','--strict',DRIVER_APP])
    # Mac1 Save61 has no global GUI lock (PRO02 msg-5dc05e26). Mac2 phase locks stay on Mac2.
    # Probe the genuine Sidebar lock normally before launch; the unchanged consumer takes it before input.
    with (root/'sidebar-observation.lock').open('a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        receipt['originalSidebarLockAvailableBeforeLaunch']=str(f.name)
    receipt['normallyAcquiredOriginalLocks']=[]
    receipt['hostSpecificCoordination']='PRO02 explicit current GUI handback; original Sidebar exclusive lock before input; no Mac2 workflow locks invented on Mac1.'
    rows=process_rows()
    initial_driver_pids={r['pid'] for r in rows if r['args']==str(DRIVER_EXE) or r['args'].startswith(str(DRIVER_EXE)+' ')}
    assert not initial_driver_pids,'Dedicated original test runner already active; do not duplicate'
    # Cross-host Mac2 PIDs are historical evidence, never Mac1 process identities.
    assert not relevant(rows),'Foreign UI tests active'
    assert not any(r['args'].startswith(helper.exe) for r in rows),'Original app already active; do not duplicate'
    assert not helper.apps(),'Own copied library app already active'
    initial=resources();assert initial['freeDiskBytes']>=disk_floor and initial['availableRAMBytes']>=ram_floor and initial['memoryPressure']<4
    receipt['currentResources']=initial
    trust=jxa('ObjC.import("ApplicationServices");JSON.stringify({axTrusted:Boolean($.AXIsProcessTrusted())});')
    assert trust['axTrusted'] is True
    assert o.digest(root/'runner/public_ax_reader.py') == '816f3215dc89e3b23306c505effa053415774bd153b175cad91cad0cccf442c1'
    from public_ax_reader import NativeAX
    trust_start=time.monotonic()
    with NativeAX(lambda:3-(time.monotonic()-trust_start)) as ax:
        trust['rootPublicAXTrusted']=bool(ax.a.AXIsProcessTrusted())
    assert trust['rootPublicAXTrusted'] is True
    assert run(['/bin/launchctl','managername'])['out'].strip()=='Aqua' and run(['/bin/launchctl','manageruid'])['out'].strip()=='501'
    trustdata={'at':o.now(),'route':o.ROUTE,'actual':trust,'requestedPermission':False,'beforeAppLaunch':True}
    save('ROOT-TRUST-BEFORE-LAUNCH.json',trustdata)
    values=o.plistlib.loads(run(['/usr/bin/defaults','export',o.BUNDLE,'-'])['out'].encode());cfg=json.loads(values['AppleNotesSync.configuration.v1'])
    assert cfg['automatically'] is False and values['AppleNotesSync.direction.v2']=='importOnly' and values['AppleNotesSync.batchSize.v2']==1
    assert o.digest(root/'runner/observe_sidebar.py')=='08331180ff0e4a63162596cc44bbd75529d8d613ace92fc719bd1bf204cc4db8'
    assert o.ORIGINAL.Recovery.app_identity(helper)==json.loads((root/'APP-MEMBERS.json').read_text())
    run(['/usr/bin/codesign','--verify','--deep','--strict',o.APP])
    man=json.loads((root/'LIBRARY-MANIFEST.json').read_text())
    assert all(o.digest(Path(man['sourceLibrary'])/f['path'])==f['sha256'] and o.digest(helper.library/f['path'])==f['sha256'] for f in man['files'])
    check_root()
    monitor=threading.Thread(target=monitor_scope,daemon=True);monitor.start()
    receipt['launchIntentAt']=o.now()
    save('ROOT-LAUNCH-INTENT.json',receipt)
    # One original launch, never retried after any uncertainty.
    opened=run(['/usr/bin/open','-n',o.APP,'--args','-NotebookLibrary',helper.library,'-NotebookDemo','NO','-NotebookDemoExport','NO','-AppleLanguages','(he)','-AppleLocale','he_IL','-debugCommandFile',root/'commands.txt'])
    receipt['appLaunches']=1;receipt['openResult']=opened
    until=min(work_deadline,time.monotonic()+15)
    while time.monotonic()<until:
        check_root()
        apps=helper.apps()
        if apps:
            assert len(apps)==1;launched=apps[0]['pid'];break
        time.sleep(.2)
    assert launched is not None,'No exact owned app after one launch'
    launched_birth=o.birth(o.process_identity(launched));helper.pid=launched
    receipt.update(appPID=launched,processBirth=launched_birth,controllerPID=os.getpid(),controllerBirth=o.birth(o.process_identity(os.getpid())))
    save('ROOT-LAUNCH.json',receipt)
    # Existing AppKit activation, no synthetic click/focus workaround.
    result=helper.app_action('activate')
    assert result['accepted'] is True
    until=min(work_deadline,time.monotonic()+20);window=None;bootstrap=[]
    command_log=Path(str(root/'commands.txt')+'.log')
    while time.monotonic()<until:
        check_root()
        offset=command_log.stat().st_size if command_log.exists() else 0
        with (root/'commands.txt').open('a') as f:f.write('windows\n');f.flush();os.fsync(f.fileno())
        time.sleep(.2)
        tail=command_log.read_bytes()[offset:].decode() if command_log.exists() else ''
        state=helper.state()
        bootstrap.append({'at':o.now(),'originalReadonlyQuery':'windows','nativeState':state,'logTail':tail})
        wins=[w for w in state['windows'] if w.get('kCGWindowIsOnscreen') and w.get('kCGWindowBounds',{}).get('Width',0)>500 and w.get('kCGWindowBounds',{}).get('Height',0)>200]
        if state['frontmostPID']==launched and len(wins)==1 and wins[0].get('kCGWindowName') and 'window "' in tail:
            w=wins[0];b=w['kCGWindowBounds'];window={'id':w['kCGWindowNumber'],'title':w['kCGWindowName'],'bounds':{'x':b['X'],'y':b['Y'],'width':b['Width'],'height':b['Height']}};break
    save('ORIGINAL-READONLY-BOOTSTRAP.json',bootstrap)
    assert window is not None,'No exact sole native owned window after original readonly readiness bootstrap'
    plan={'schema':'NotebookSidebarObservationPlan.v1','sourceSHA':o.SOURCE,'rootAgentID':o.ROOT_AGENT,'route':o.ROUTE,'originalRecoverySHA256':o.ORIGINAL_SHA,'runnerSHA256':o.digest(root/'runner/observe_sidebar.py'),'attempt':attempt,'rootOwnsAppWindowAndCommandFile':True,'rootGUIAdmitted':True,'rootContinuousResourceObservationConfirmed':True,'rootObservedCurrentRouteTrustedBeforeAppLaunch':True,'rootTrustBeforeAppLaunchEvidence':str(receipt_root/'ROOT-TRUST-BEFORE-LAUNCH.json'),'ownerJoinEvidence':'Current exact owner join '+str(join_path)+' SHA256 '+o.digest(join_path)+'; '+receipt['guiHandoffReference'],'observedAtEpoch':time.time(),'wallSeconds':330,'language':'he','pid':launched,'processBirth':launched_birth,'appPath':str(o.APP),'appBinarySHA256':o.APP_SHA,'bundleIdentifier':o.BUNDLE,'sourceLibraryPath':str(o.ORIGINAL_LIBRARY),'libraryPath':str(helper.library),'commandsPath':str(root/'commands.txt'),'appMembersPath':str(root/'APP-MEMBERS.json'),'appMembersSHA256':o.digest(root/'APP-MEMBERS.json'),'libraryManifestPath':str(root/'LIBRARY-MANIFEST.json'),'libraryManifestSHA256':o.digest(root/'LIBRARY-MANIFEST.json'),'targetRelativePath':'acceptance-02/F-LOCAL1000/LOCAL-000990.md','targetSHA256':o.digest(helper.library/'acceptance-02/F-LOCAL1000/LOCAL-000990.md'),'window':window,'ownNeedGiB':join['ownNeedGiB'],'foreignMarginGiB':join['foreignMarginGiB'],'osMarginGiB':join['osMarginGiB'],'ownRAMNeedGiB':join['ownRAMNeedGiB'],'foreignRAMMarginGiB':join['foreignRAMMarginGiB'],'osRAMMarginGiB':join['osRAMMarginGiB']}

    control=root/('xcui-%02d'%attempt)
    control.mkdir(exist_ok=False);os.chown(control,501,20)
    controller_identity=o.process_identity(os.getpid())
    config={
        'schema':'NotebookSidebarXCTestConfiguration.v1','nonce':str(uuid.uuid4()),
        'sourceSHA':o.SOURCE,'appPath':str(o.APP),'appBinarySHA256':o.APP_SHA,'bundleIdentifier':o.BUNDLE,
        'appPID':launched,'appBirth':{'seconds':launched_birth[0],'microseconds':launched_birth[1]},
        'controllerPID':os.getpid(),'controllerBirth':{'seconds':controller_identity['birth'][0],'microseconds':controller_identity['birth'][1]},
        'windowID':window['id'],'directory':str(control),'startedAtEpoch':budget_started_epoch,
        'workDeadlineEpoch':budget_started_epoch+300,'hardDeadlineEpoch':budget_started_epoch+330}
    configuration_path=control/'CONFIG.json';o.save_once(configuration_path,config)
    configuration_hash=o.digest(configuration_path)
    descriptor=create_test_descriptor(configuration_path,control)
    plan.update(nativeBudgetStartedAtEpoch=budget_started_epoch,xcuiDriver={
        'configurationPath':str(configuration_path),'configurationSHA256':configuration_hash,
        'adapterSHA256':o.digest(root/'runner/NativeGesture/xcui_observe.py'),
        'transportSHA256':o.digest(root/'runner/NativeGesture/xcui_gesture.py'),
        'custodySHA256':o.digest(root/'runner/NativeGesture/input_custody.py'),
        'builtSourceSHA':BUILT_SOURCE,'originalDescriptorSHA256':DESCRIPTOR_SHA,
        'nativeDeadlineSeconds':6,'inputCutoffSeconds':4.5})
    plan_path=root/('PLAN-%02d.json'%attempt);o.save_once(plan_path,plan)
    observer=XCTestSidebarObserver(plan_path)
    observer.start=budget_started_monotonic;observer.deadline=work_deadline;observer.hard_deadline=hard_deadline
    check_root()
    command=['/Users/m1/.local/bin/mac-storage','build','--workspace',str(BFT/'source'),
        '--project','NotebookSidebarGestureTests','--profile','macos27.2-gesture-5d1c1ec6',
        '--need-gib',str(join['ownNeedGiB']),'--margin-gib',str(join['foreignMarginGiB']+join['osMarginGiB']),
        '--','/usr/bin/xcodebuild','test-without-building','-xctestrun',str(descriptor),
        '-destination','platform=macOS,arch=arm64','-parallel-testing-enabled','NO','-test-iterations','1',
        '-only-testing:NotebookSidebarGestureTests/SidebarCoordinateDriverTests/testOriginalOwnedSidebarCoordinateScroll',
        '-resultBundlePath',str(control/'NativeGesture.xcresult')]
    save('XCTEST-LAUNCH-INTENT.json',{'at':o.now(),'command':command,'source':BUILT_SOURCE,
        'originalWorkDeadlineEpoch':budget_started_epoch+300,'originalHardDeadlineEpoch':budget_started_epoch+330,
        'nativeRequestsPublished':0,'retriesEnabled':False,'allRuntimeSetupInsideOriginalBudget':True})
    driver_log=(control/'xcodebuild.log').open('x')
    driver_process=subprocess.Popen(o.PREFIX+['/usr/bin/env','DEVELOPER_DIR='+DEVELOPER]+command,
        stdout=driver_log,stderr=subprocess.STDOUT,text=True,start_new_session=True)
    driver_process_birth=o.birth(o.process_identity(driver_process.pid))
    with native_records_lock:native_records[driver_process.pid]=o.process_identity(driver_process.pid)
    assert o.process_identity(driver_process.pid)['pgid']==driver_process.pid
    save('XCTEST-LAUNCH.json',{'at':o.now(),'pid':driver_process.pid,'birth':driver_process_birth,
        'pgid':driver_process.pid,'privateGroupCreatedByThisController':True})
    ready_until=min(work_deadline,time.monotonic()+20)
    while not (control/'READY.json').is_file():
        check_root()
        assert time.monotonic()<ready_until,'Original bounded XCTest setup readiness expired'
        assert driver_process.poll() is None,'Original XCTest exited before driver readiness'
        time.sleep(.05)
    ready=validate_ready(config,configuration_hash)
    driver_identity=exact_driver_identity(ready)
    assert driver_identity is not None
    save('XCTEST-OWNED-DRIVER.json',{'at':o.now(),'ready':ready,'identity':driver_identity,
        'executable':str(DRIVER_EXE),'binarySHA256':o.digest(DRIVER_EXE),
        'ownershipBasis':'Exact previously absent dedicated signed runner path, current owned managed launch, immutable config nonce/hash, new birth and original READY; no shared driver group authority'})
    input_custody=DriverInputCustody(control,configuration_hash,ready,str(DRIVER_EXE),
        o.process_identity,process_path,observer.abort,work_deadline,hard_deadline)
    observer.bind_root_runtime(input_custody,budget_started_monotonic,budget_started_epoch)
    receipt['observerExecuted']=True
    receipt['observerExit']=observer.execute()

except BaseException as e:
    receipt['error']=repr(e);receipt['traceback']=traceback.format_exc()
finally:
    try:receipt["xctestClosure"]=close_test_runtime()
    except BaseException as e:receipt["xctestClosureError"]=repr(e)
    stop.set()
    if monitor:monitor.join(timeout=max(0,min(8,hard_deadline-time.monotonic())))
    if launched is not None:
        try:
            ident=o.process_identity(launched)
            if ident is not None:
                assert o.birth(ident)==launched_birth
                assert [r['pid'] for r in helper.apps()]==[launched]
                receipt['normalOwnedTermination']=jxa('ObjC.import("AppKit");var a=$.NSRunningApplication.runningApplicationWithProcessIdentifier(%d);if(a.isNil()||a.executableURL.path.js!==%s)throw Error("Wrong owned app");JSON.stringify({requested:Boolean(a.terminate)});'%(launched,json.dumps(helper.exe)),safety=False)
                until=min(hard_deadline,time.monotonic()+8)
                while time.monotonic()<until and o.process_identity(launched) is not None:time.sleep(.2)
                ident=o.process_identity(launched)
                if ident is not None:
                    assert o.birth(ident)==launched_birth and [r['pid'] for r in helper.apps()]==[launched]
                    os.kill(launched,signal.SIGTERM);receipt['ownedSIGTERM']=launched
                    until=min(hard_deadline,time.monotonic()+5)
                    while time.monotonic()<until and o.process_identity(launched) is not None:time.sleep(.2)
            physical=[]
            for i in range(2):
                physical.append({'at':o.now(),'ownAppAbsent':o.process_identity(launched) is None,'exactLibraryAppCandidates':helper.apps()})
                if i==0:time.sleep(.5)
            receipt['physicalClosureChecks']=physical
            receipt['ownAppPhysicallyClosed']=all(x['ownAppAbsent'] and not x['exactLibraryAppCandidates'] for x in physical)
        except BaseException as e:receipt['closureError']=repr(e)
    try:
        man=json.loads((root/'LIBRARY-MANIFEST.json').read_text())
        receipt['sourcePayloadMismatches']=[f['path'] for f in man['files'] if o.digest(Path(man['sourceLibrary'])/f['path'])!=f['sha256']]
        receipt['copiedPayloadMismatches']=[f['path'] for f in man['files'] if o.digest(root/'library'/f['path'])!=f['sha256']]
        receipt['fullAppMembersExactAfter']=o.ORIGINAL.Recovery.app_identity(helper)==json.loads((root/'APP-MEMBERS.json').read_text())
        if observer:
            rows=process_rows();known={r['pid'] for r in observer.children_history}
            receipt['ownedControllerChildGroupMembersAfter']=[{'pid':r['pid'],'ppid':r['ppid'],'pgid':r['pgid'],'args':r['args']} for r in rows if r['pgid'] in known or r['pid'] in known]
    except BaseException as e:receipt['postflightError']=repr(e)
    if driver_log is not None:driver_log.close()
    receipt['runtimeSourcesUnchangedAfter']=all(o.digest(root/'runner/NativeGesture'/p)==sha for p,sha in receipt.get('runtimeSourceSHA256',{}).items())
    for f in locks:f.close()
    receipt['originalLocksReleasedByOwner']=len(locks);receipt['endedAt']=o.now()
    receipt['totalElapsedSeconds']=time.monotonic()-budget_started_monotonic
    receipt['original330SecondDeadlineSatisfied']=time.monotonic()<=hard_deadline
    with native_records_lock:receipt['knownOwnedProcessIdentities']=list(native_records.values())
    closure=receipt.get('xctestClosure',{})
    receipt['nativeAcceptanceClaim']=False
    receipt['nativeInputObservationEligibleForVisualReview']=(receipt.get('observerExit')==0 and closure.get('xcodeExitCode')==0 and closure.get('exactDriverAbsentTwice') is True and closure.get('ownXcodeGroupAbsent') is True and not closure.get('inputCustody',{}).get('failed',True) and not closure.get('inputCustody',{}).get('watcherAlive',True) and receipt.get('ownAppPhysicallyClosed') is True and receipt['original330SecondDeadlineSatisfied'] and not receipt.get('resourceAbort') and not receipt.get('resourceObservationError') and not receipt.get('error') and not receipt.get('postflightError') and not receipt.get('sourcePayloadMismatches') and not receipt.get('copiedPayloadMismatches') and receipt.get('fullAppMembersExactAfter') is True and not receipt.get('ownedControllerChildGroupMembersAfter') and receipt['runtimeSourcesUnchangedAfter'])
    save('ROOT-TERMINAL.json',receipt)
    print(json.dumps(receipt,ensure_ascii=False),flush=True)

sys.exit(0 if receipt.get("nativeInputObservationEligibleForVisualReview") else 1)
