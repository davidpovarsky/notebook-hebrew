"""Finite outer ownership controller for the unchanged original mounted14 BFT."""
from pathlib import Path
import ctypes
import datetime
import errno
import fcntl
import hashlib
import json
import math
import os
import re
import signal
import subprocess
import sys
import time
import traceback

ROOT = Path('/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c')
PREPARED = ROOT / 'original-bft13dc-no-maintenance-control'
EV = ROOT / 'evidence-bft-controller13dc-01'
BFT_EV = ROOT / 'evidence-bft-sdk-13dc-01'
BFT = PREPARED / 'BFT.py'
COMMON = PREPARED / 'native_common.py'
BFT_SHA = 'UNBOUND_GENERATED_BFT_SHA'
COMMON_SHA = 'cde6918819de573d7e971c86d61b447b49eb5429c1ffd42b597b4b1a4ba9cdd3'
MANIFEST_SHA = '9eabcbc11b6d9d0c0728dfcc3684fab198b295bbba6f089ba4795cf61124420d'
LOCK_SHA = '1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
RESOLVER_SHA = 'UNBOUND_RESOLVE_PHASE_SHA'
RESOLVER_CLOSURE_SHA = 'UNBOUND_RESOLVE_PHYSICAL_SHA'
ROOT_AGENT = 'agent-84692119a8ba45c7bc5b4f066c54a93d'
PHASES = {'build-settings', 'build-for-testing'}
WHOLE_BFT_SECONDS = 1800
INITIAL_METADATA_SECONDS = 180
IDENTITY_QUERY_SECONDS = 3
CLEANUP_SECONDS = 45

RESOLVER_RECEIPTS = {'evidence-resolve-sdk-13dc-01/RESULT.json': 'UNBOUND_RESOLVE_RESULT_SHA', 'evidence-resolve-sdk-13dc-01/RESULT-resolve.json': 'UNBOUND_RESOLVE_PHASE_SHA', 'evidence-resolve-sdk-13dc-01/CHECKOUTS.json': 'UNBOUND_RESOLVE_CHECKOUTS_SHA', 'evidence-resolve-controller13dc-02/RESULT.json': 'UNBOUND_RESOLVE_CONTROLLER_RESULT_SHA', 'evidence-resolve-controller13dc-02/PHYSICAL-CLOSURE.json': 'UNBOUND_RESOLVE_PHYSICAL_SHA', 'resolver-entry13dc-02/RESULT.json': 'UNBOUND_RESOLVE_ENTRY_RESULT_SHA'}


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def metadata(command, env):
    completed = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
    if completed.returncode:
        raise RuntimeError('Read-only metadata command failed: ' + json.dumps({
            'command': command, 'exitCode': completed.returncode,
            'stderr': completed.stderr[:2000]}))
    return completed.stdout.strip()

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

def capacity(forecast, env):
    assert forecast['rootAgentID'] == ROOT_AGENT
    assert forecast['phase'] == 'mounted14-bft'
    assert forecast['workspaceOwnershipConfirmed'] is True and forecast['packageCacheLaneOwnershipConfirmed'] is True
    assert isinstance(forecast['ownershipEvidence'], str) and forecast['ownershipEvidence'].strip()
    assert 0 <= time.time() - forecast['observedAtEpoch'] < 180
    keys = ('ownNeedGiB', 'foreignMarginGiB', 'osMarginGiB', 'ownRAMNeedGiB', 'foreignRAMMarginGiB', 'osRAMMarginGiB')
    for key in keys:
        assert type(forecast[key]) in (int, float) and math.isfinite(forecast[key]) and forecast[key] >= 0
    assert forecast['ownNeedGiB'] > 0 and forecast['ownRAMNeedGiB'] > 0
    assert forecast['osMarginGiB'] >= 1 and forecast['osRAMMarginGiB'] >= 1
    disk = os.statvfs('/System/Volumes/Data')
    free_bytes = disk.f_bavail * disk.f_frsize
    memory_size = int(metadata(['/usr/sbin/sysctl', '-n', 'hw.memsize'], env))
    pressure_level = int(metadata(['/usr/sbin/sysctl', '-n', 'kern.memorystatus_vm_pressure_level'], env))
    memory_report = metadata(['/usr/bin/memory_pressure', '-Q'], env)
    match = re.search(r'System-wide memory free percentage:\s*(\d+)%', memory_report)
    assert match, 'Original memory-pressure availability could not be read'
    available = memory_size * int(match.group(1)) // 100
    disk_required = int(sum(forecast[key] for key in keys[:3]) * 1024 ** 3)
    memory_required = int(sum(forecast[key] for key in keys[3:]) * 1024 ** 3)
    assert pressure_level < 4 and free_bytes >= disk_required and available >= memory_required
    return {'at': utc(), 'freshRootForecast': forecast, 'freeDiskBytes': free_bytes,
            'requiredDiskBytes': disk_required, 'estimatedAvailableMemoryBytes': available,
            'requiredMemoryBytes': memory_required, 'memoryPressureLevel': pressure_level,
            'memoryReport': memory_report, 'continuousMemoryLimitClaim': False}


def save(folder, name, value):
    path = folder / name
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def identities(pids):
    completed = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--identities',
                                ','.join(map(str, sorted(set(pids))))],
                               capture_output=True, text=True, timeout=IDENTITY_QUERY_SECONDS)
    if completed.returncode:
        raise RuntimeError('Bounded original identity query failed: ' + completed.stderr[-2000:])
    parsed = json.loads(completed.stdout)
    assert set(parsed) == set(map(str, pids))
    return {int(pid): value for pid, value in parsed.items()}


def supervise(command, source, env, evidence, child_evidence, timeout=WHOLE_BFT_SECONDS,
              identify=identities, cleanup_seconds=CLEANUP_SECONDS):
    """Only receipt-bound original groups; wider physical closure stays with root."""
    started = time.monotonic()
    child = initial = None
    failure = None
    tracked, pending, actions, uncertainties = {}, {}, [], []
    result = {'startedAt': utc(), 'wholeInvocationTimeoutSeconds': timeout,
              'initialMetadataTimeoutSeconds': INITIAL_METADATA_SECONDS,
              'cleanupBudgetSeconds': cleanup_seconds, 'globalPhysicalClosure': 'ROOT_MUST_VERIFY',
              'nativeTestsRun': False}

    def discover(final=False):
        for path in sorted(child_evidence.glob('PROCESS-*.json')):
            name = path.name.removeprefix('PROCESS-').removesuffix('.json')
            assert name in PHASES, ('Unknown original phase receipt', path.name)
            body = path.read_bytes()
            if name in tracked:
                assert hashlib.sha256(body).hexdigest() == tracked[name]['receiptSHA256'], 'Original phase receipt changed'
                continue
            try:
                record = json.loads(body)
            except json.JSONDecodeError:
                since = pending.setdefault(name, time.monotonic())
                if final or time.monotonic() - since > 3:
                    raise RuntimeError('Incomplete original phase receipt: ' + path.name)
                continue
            assert type(record['pid']) is int and record['pid'] > 1
            assert record['pid'] == record['processGroup'] and record['runnerPID'] == child.pid
            pid = record['pid']
            current = identify([pid])[pid]
            exists = group_exists(pid)
            if current is not None and current['ppid'] == child.pid and current['pid'] == current['pgid'] == pid and initial is not None and current['birth'] >= initial['birth']:
                owned = current
            elif not exists:
                owned = None
            else:
                raise RuntimeError('Live original phase lacks observed child birth/group ownership: ' + name)
            tracked[name] = {'receipt': str(path), 'receiptSHA256': hashlib.sha256(body).hexdigest(),
                             'pid': pid, 'pgid': pid, 'identity': owned, 'groupAbsentAtObservation': not exists}
            pending.pop(name, None)

    def signal_owned(sig):
        candidates = [('original-bft', child.pid, initial)] + [(name, row['pid'], row['identity']) for name, row in tracked.items()]
        try:
            current = identify([pid for _, pid, _ in candidates])
        except BaseException as error:
            current = {}
            uncertainties.append({'at': utc(), 'identityQueryError': repr(error)})
        for name, pid, wanted in candidates:
            observed = current.get(pid)
            try:
                if same_process(wanted, observed):
                    os.killpg(pid, sig)
                    actions.append({'at': utc(), 'phase': name, 'signal': sig.name, 'scope': 'birth-matched-owned-group', 'identity': observed})
                elif name == 'original-bft' and child.returncode is None:
                    child.send_signal(sig)
                    actions.append({'at': utc(), 'phase': name, 'signal': sig.name, 'scope': 'unreaped-owned-leader-only'})
                elif group_exists(pid):
                    uncertainties.append({'at': utc(), 'phase': name, 'pgid': pid, 'signalWithheld': sig.name,
                                          'reason': 'Fresh original PID/birth/PG ownership unavailable'})
            except ProcessLookupError:
                pass
            except BaseException as error:
                uncertainties.append({'at': utc(), 'phase': name, 'signalError': repr(error)})

    def remaining_groups():
        rows = [{'phase': 'original-bft', 'pgid': child.pid, 'stillExists': group_exists(child.pid)}]
        rows += [{'phase': name, 'pgid': row['pgid'], 'stillExists': group_exists(row['pgid'])} for name, row in tracked.items()]
        return rows

    try:
        with (evidence / 'original-bft.log').open('xb') as output:
            child = subprocess.Popen(command, cwd=source, env=env, stdout=output,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            initial = identify([child.pid])[child.pid]
            assert initial is not None and initial['pid'] == initial['pgid'] == child.pid and initial['ppid'] == os.getpid()
            save(evidence, 'PROCESS-original-bft.json', {'at': utc(), 'identity': initial, 'command': command,
                 'runnerPID': os.getpid(), 'timeoutSeconds': timeout})
            while True:
                discover()
                if child.poll() is not None:
                    discover(final=True)
                    break
                if time.monotonic() - started >= timeout:
                    raise subprocess.TimeoutExpired(command, timeout)
                if not (child_evidence / 'RUN-build-settings.json').exists() and not tracked and time.monotonic() - started >= INITIAL_METADATA_SECONDS:
                    raise subprocess.TimeoutExpired(command, INITIAL_METADATA_SECONDS)
                time.sleep(0.2)
    except BaseException as error:
        failure = error
    finally:
        if child is not None:
            cleanup_started = time.monotonic()
            try:
                discover(final=True)
            except BaseException as error:
                uncertainties.append({'at': utc(), 'finalReceiptDiscoveryError': repr(error)})
                failure = failure or error
            try:
                open_groups = remaining_groups()
                if child.returncode is None or any(row['stillExists'] for row in open_groups):
                    for sig in [signal.SIGTERM, signal.SIGKILL]:
                        if time.monotonic() - cleanup_started >= cleanup_seconds:
                            break
                        signal_owned(sig)
                        grace_until = min(cleanup_started + cleanup_seconds, time.monotonic() + 10)
                        while time.monotonic() < grace_until:
                            child.poll()
                            try:
                                discover(final=True)
                            except BaseException as error:
                                uncertainties.append({'at': utc(), 'cleanupReceiptDiscoveryError': repr(error)})
                                failure = failure or error
                                break
                            if child.returncode is not None and not any(row['stillExists'] for row in remaining_groups()):
                                break
                            time.sleep(0.2)
                        if child.returncode is not None and not any(row['stillExists'] for row in remaining_groups()):
                            break
                if child.returncode is None:
                    try:
                        child.wait(timeout=max(0.001, min(5, cleanup_seconds - (time.monotonic() - cleanup_started))))
                    except subprocess.TimeoutExpired:
                        uncertainties.append({'at': utc(), 'knownLeaderNotReapedWithinCleanupBudget': child.pid})
                result['groupsAfter'] = remaining_groups()
                result['childReaped'] = child.returncode is not None
                result['ownedGroupsClosed'] = result['childReaped'] and not any(row['stillExists'] for row in result['groupsAfter']) and not uncertainties and not pending
            except BaseException as error:
                uncertainties.append({'at': utc(), 'closureReadError': repr(error)})
                result['ownedGroupsClosed'] = False
                failure = failure or error
            result['cleanupSeconds'] = round(time.monotonic() - cleanup_started, 3)
        result.update(finishedAt=utc(), elapsedSeconds=round(time.monotonic() - started, 3),
                      exitCode=None if child is None else child.returncode,
                      timedOut=isinstance(failure, subprocess.TimeoutExpired),
                      failure=None if failure is None else repr(failure),
                      phaseReceipts=tracked, cleanupActions=actions, uncertainties=uncertainties)
        save(evidence, 'OWNED-BFT-CONTROLLER-CLOSURE.json', result)
    return result


def main():
    assert re.fullmatch(r'[a-f0-9]{64}', BFT_SHA) and all(re.fullmatch(r'[a-f0-9]{64}', value) for value in RESOLVER_RECEIPTS.values()), 'Actual resolver receipts and derived BFT source must be bound before entry'
    assert Path(__file__).resolve().parent == PREPARED
    assert len(sys.argv) == 3 and not BFT_EV.exists()
    need, margin = map(float, sys.argv[1:])
    assert math.isfinite(need) and math.isfinite(margin) and need > 0 and margin >= 1
    EV.mkdir(exist_ok=False)
    operation = (ROOT / 'mounted14-bft-operation.lock').open('a')
    fcntl.flock(operation, fcntl.LOCK_EX | fcntl.LOCK_NB)
    env = dict(os.environ, DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer')
    sdk_reader = None
    result = {'state': 'NOT_RUN', 'startedAt': utc(), 'nativeTestsRun': False,
              'original59GateForFutureMountedExecution': 'UNCHANGED; NOT_SATISFIED_BY_BFT',
              'rootPhysicalClosureRequired': True}
    def interrupted(number, frame):
        raise InterruptedError('Outer BFT controller interrupted by signal ' + str(number))
    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        sdk_reader = Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6/operation.lock').open('rb')
        fcntl.flock(sdk_reader, fcntl.LOCK_SH | fcntl.LOCK_NB)
        assert sha(BFT) == BFT_SHA and sha(COMMON) == COMMON_SHA
        assert sha(ROOT / 'SOURCE-MANIFEST.json') == MANIFEST_SHA
        lock = ROOT / 'source/Verification/NotebookCurrentMountedMiniApps13DCV3/NotebookMountedMiniAppsNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
        assert sha(lock) == LOCK_SHA
        for name, expected in RESOLVER_RECEIPTS.items():
            assert sha(ROOT / name) == expected, name
        assert RESOLVER_RECEIPTS['evidence-resolve-sdk-13dc-01/RESULT-resolve.json'] == RESOLVER_SHA
        assert RESOLVER_RECEIPTS['evidence-resolve-controller13dc-02/PHYSICAL-CLOSURE.json'] == RESOLVER_CLOSURE_SHA
        forecast = json.loads((ROOT / 'BFT-CONTROLLER-ADMISSION13DC-01.json').read_text())
        assert forecast['ownNeedGiB'] == need and forecast['foreignMarginGiB'] + forecast['osMarginGiB'] == margin
        assert os.getuid() == 501 and metadata(['/bin/launchctl', 'managername'], env) == 'Aqua'
        assert metadata(['/bin/launchctl', 'manageruid'], env) == '501'
        save(EV, 'CAPACITY-ADMISSION.json', capacity(forecast, env))
        assert 0 <= time.time() - forecast['observedAtEpoch'] < 180
        command = [sys.executable, str(BFT), str(need), str(margin)]
        closure = supervise(command, ROOT / 'source', env, EV, BFT_EV)
        result['supervision'] = closure
        assert sha(BFT) == BFT_SHA and sha(COMMON) == COMMON_SHA and sha(lock) == LOCK_SHA
        original_result = BFT_EV / 'RESULT.json'
        if original_result.exists():
            result['originalBFTResultSHA256'] = sha(original_result)
            result['originalBFTResult'] = json.loads(original_result.read_text())
        if closure['exitCode'] == 0 and closure.get('ownedGroupsClosed') is True and closure['failure'] is None and result.get('originalBFTResult', {}).get('status') == 'PASS_BFT_SIGNATURES_RESOURCES':
            result['state'] = 'ORIGINAL_BFT_PASS_PENDING_ROOT_PHYSICAL_CLOSURE'
        else:
            result['state'] = 'BFT_FAILED_OR_CLOSURE_UNQUALIFIED'
    except BaseException as error:
        result.update(state='CONTROLLER_FAILURE', error=repr(error), traceback=traceback.format_exc())
    finally:
        result['finishedAt'] = utc()
        save(EV, 'RESULT.json', result)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        if sdk_reader is not None:
            sdk_reader.close()
        operation.close()
        print(json.dumps(result), flush=True)
    return 0 if result['state'] == 'ORIGINAL_BFT_PASS_PENDING_ROOT_PHYSICAL_CLOSURE' else 1


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--identities':
        print(json.dumps({str(pid): process_identity(pid) for pid in map(int, sys.argv[2].split(','))}))
    else:
        sys.exit(main())
