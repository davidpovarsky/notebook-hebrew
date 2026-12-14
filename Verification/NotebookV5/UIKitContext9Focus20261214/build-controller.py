import pathlib,subprocess,json,hashlib,datetime,os,signal,time,re,ctypes,errno,plistlib,sys
from pathlib import Path
def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name, value):
    with (EV / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')

class ProcBSDInfo(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in (
        'flags', 'status', 'xstatus', 'pid', 'ppid', 'uid', 'gid', 'ruid', 'rgid', 'svuid', 'svgid', 'rfu')]
    _fields_ += [('comm', ctypes.c_char * 16), ('name', ctypes.c_char * 32)]
    _fields_ += [(name, ctypes.c_uint32) for name in ('nfiles', 'pgid', 'jobc', 'tdev', 'tpgid')]
    _fields_ += [('nice', ctypes.c_int32), ('start_sec', ctypes.c_uint64), ('start_usec', ctypes.c_uint64)]

def process_identity(pid):
    # Same public PROC_PIDTBSDINFO layout already checked against the installed Apple SDK.
    assert sys.platform == 'darwin' and ctypes.sizeof(ProcBSDInfo) == 136
    lib = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    if count == 0 and ctypes.get_errno() == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError('Unable to identify owned process: pid=%s bytes=%s errno=%s' % (pid, count, ctypes.get_errno()))
    return {'pid': int(value.pid), 'ppid': int(value.ppid), 'pgid': int(value.pgid),
            'birth': [int(value.start_sec), int(value.start_usec)]}

def same_process(first, second):
    return first is not None and second is not None and all(first[key] == second[key] for key in ('pid', 'pgid', 'birth'))

def group_exists(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False

def run_owned(command, cwd, env, timeout=600, identify=process_identity, phase=None):
    phase = phase or PHASE
    started = time.monotonic()
    child, initial, failure = None, None, None
    actions = []
    log = EV / (phase + '.log')
    try:
        with log.open('xb') as stream:
            child = subprocess.Popen(command, cwd=cwd, env=env, stdout=stream,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            initial = identify(child.pid)
            assert initial is not None and initial['pid'] == initial['pgid'] == child.pid and initial['ppid'] == os.getpid()
            save('PROCESS-' + phase + '.json', {'at': utc(), 'phase': phase, 'identity': initial,
                 'runnerPID': os.getpid(), 'command': command, 'timeoutSeconds': timeout})
            child.wait(timeout=max(0.001, timeout - (time.monotonic() - started)))
    except BaseException as error:
        failure = error
    finally:
        if child is not None and child.returncode is None:
            # An unreaped Popen leader remains our child. Only a matching birth/PG
            # permits a group signal; otherwise stop the known leader and leave
            # the wider physical closure explicitly unqualified.
            for sig, grace in [(signal.SIGTERM, 10), (signal.SIGKILL, 10)]:
                try:
                    try:
                        current = identify(child.pid)
                    except BaseException as identity_error:
                        current = None
                        actions.append({'identityReadError': repr(identity_error), 'pid': child.pid})
                    if same_process(initial, current) and current['ppid'] == os.getpid():
                        os.killpg(child.pid, sig)
                        actions.append({'signal': sig.name, 'scope': 'owned-process-group', 'identity': current})
                    else:
                        child.send_signal(sig)
                        actions.append({'signal': sig.name, 'scope': 'unreaped-owned-leader-only', 'groupIdentityUnqualified': True})
                    child.wait(timeout=grace)
                    break
                except ProcessLookupError:
                    try:
                        child.wait(timeout=grace)
                    except subprocess.TimeoutExpired:
                        continue
                    break
                except subprocess.TimeoutExpired:
                    continue
                except BaseException as cleanup_error:
                    actions.append({'cleanupError': repr(cleanup_error), 'signal': sig.name})
                    failure = failure or cleanup_error
        closure = {'at': utc(), 'phase': phase, 'identity': initial,
                   'pid': None if child is None else child.pid,
                   'returncode': None if child is None else child.returncode,
                   'timedOut': isinstance(failure, subprocess.TimeoutExpired),
                   'childReaped': child is not None and child.returncode is not None,
                   'cleanupActions': actions, 'seconds': time.monotonic() - started,
                   'globalPhysicalClosure': 'NOT_CLAIMED; root verifies the host'}
        try:
            closure['ownedGroupStillExists'] = None if child is None else group_exists(child.pid)
            closure['leaderIdentityAfter'] = None if child is None else identify(child.pid)
        except BaseException as closure_error:
            closure['closureError'] = repr(closure_error)
            failure = failure or closure_error
        closure['ownedGroupClosed'] = closure['childReaped'] and closure.get('ownedGroupStillExists') is False
        if log.exists():
            closure['logSHA256'] = sha(log)
        save('OWNED-PHASE-EXIT-' + phase + '.json', closure)
    if failure:
        raise failure
    assert closure['ownedGroupClosed'], 'Owned process group closure was not established'
    return child.returncode, closure
import pathlib,subprocess,json,hashlib,datetime,os,signal,time,re,ctypes,errno,plistlib,sys
root=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-printsave')
EV=root/'uikit-context9'/'build01'/'evidence';EV.mkdir(parents=True,exist_ok=False)
PHASE='build'
stage=json.loads((root/'STAGE.json').read_text())
assert stage['source']=='40c0ce25db930635c318e62a57a526a9c62f516c'
def source_check():
 bad=[]
 for row in stage['files']:
  f=root/row['path']
  if not f.is_file() or f.is_symlink() or hashlib.sha256(f.read_bytes()).hexdigest()!=row['sha256'] or (f.stat().st_mode&0o777)!=row['mode']:bad.append(row['path'])
 return bad
assert not source_check()
env=os.environ.copy();env['DEVELOPER_DIR']='/Applications/Xcode.app/Contents/Developer'
assert 'NOTEBOOK_UNIFIED_DOCUMENTS_ROOT' not in env and 'GIT_CONFIG_COUNT' not in env
base=root/'Packages/NotebookKit/Package.resolved'
project=root/'Packages/NotebookKit/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj'
project_lock=project/'project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
assert sha(base)==sha(project_lock)
pins=json.loads(base.read_text())['pins'];assert len(pins)==4
alloc=['--workspace',str(root),'--project','NotebookEditorSDK','--profile','ios27-Debug-Context9-V5-56df3cb9','--dependency-file',str(base)]
helper='/Users/m1/.local/bin/mac-storage'
planrun=subprocess.run([helper,'plan',*alloc],env=env,capture_output=True,text=True,timeout=20)
assert planrun.returncode==0,planrun.stderr
plan=json.loads(planrun.stdout);save('storage-plan.json',plan)
save('DEPENDENCY-PINS.json',{'packageResolvedSHA256':sha(base),'hostResolvedSHA256':sha(project_lock),'pins':pins})
vm=subprocess.check_output(['vm_stat'],text=True)
pressure=int(subprocess.check_output(['sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True))
page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
available=sum(int(re.search(r'Pages '+n+r':\s+(\d+)',vm).group(1)) for n in ['free','inactive','speculative'])*page
free=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
active=subprocess.check_output(['ps','-axo','pid,ppid,rss,comm'],text=True)
save('CAPACITY.json',{'at':utc(),'freeDiskBytes':free,'availableRAMBytes':available,'pressure':pressure,'ownRAMForecastBytes':4*1024**3,'ownNewDiskForecastBytes':5*1024**3,'foreignRAMMarginBytes':5*1024**3,'osRAMMarginBytes':2*1024**3,'vmStat':vm,'activeAppleProcesses':[l for l in active.splitlines() if any(s in l.lower() for s in ['swift','clang','xctest','xcodebuild','notebook'])],'forecastNotMeasuredPeak':True})
assert pressure==1 and available>11*1024**3 and free>18*1024**3,(pressure,available,free)
cmd=[helper,'build',*alloc,'--need-gib','5','--margin-gib','13','--','/usr/bin/xcodebuild','-project',str(project),'-scheme','NotebookEditorSDKNativeHost','-configuration','Debug','-destination','generic/platform=iOS Simulator','ARCHS=arm64','-jobs','2','-disableAutomaticPackageResolution','-onlyUsePackageVersionsFromResolvedFile','-skipPackageUpdates','-parallel-testing-enabled','NO','-resultBundlePath',str(EV/'Build.xcresult'),'build-for-testing']
save('START.json',{'startedUTC':utc(),'sourceSHA':stage['source'],'sourceFileCount':len(stage['files']),'sourceBeforeMatches':True,'command':cmd,'fixturesUnchanged':True,'controllerProcessOwnershipMechanism':'original Context9 run_owned and process_identity functions copied verbatim'})
print(json.dumps({'phase':'build','source':stage['source'],'entryUTC':utc(),'availableRAMBytes':available,'freeDiskBytes':free}),flush=True)
code=None;failure=None;closure=None
try:code,closure=run_owned(cmd,root,env,timeout=520)
except BaseException as e:failure=repr(e)
changes=source_check()
deps=[]
checkoutroot=pathlib.Path(plan['sources'])/'checkouts'
if checkoutroot.is_dir():
 for p in sorted(checkoutroot.iterdir()):
  if not p.is_dir():continue
  head=subprocess.check_output(['/usr/bin/git','--no-optional-locks','-C',str(p),'rev-parse','HEAD'],text=True).strip()
  status=subprocess.check_output(['/usr/bin/git','--no-optional-locks','-C',str(p),'status','--porcelain'],text=True).strip()
  deps.append({'identity':p.name.lower(),'head':head,'status':status})
save('DEPENDENCIES-AFTER.json',deps)
result={'finishedUTC':utc(),'sourceSHA':stage['source'],'returncode':code,'failure':failure,'sourceChanges':changes,'sourceFiles':len(stage['files']),'closure':closure,'testsRun':False,'nativeAcceptanceClaim':False}
save('RESULT.json',result)
print(json.dumps(result),flush=True)
assert not failure and code==0 and not changes,result
byname={p['identity']:p for p in pins}
assert set(d['identity'] for d in deps)==set(byname)
assert all(d['head']==byname[d['identity']]['state']['revision'] and not d['status'] for d in deps)
