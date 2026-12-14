"""NEW, root-dispatched SwiftPM graph setup; this is not native test evidence."""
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
import stat
import subprocess
import sys
import time
import traceback

ROOT = Path('/Users/m1/builds/notebook-torah-final-010da439')
EV = ROOT / 'evidence-sefaria2-resolve01'
SOURCE_SHA = '5c08d365419bbd25ba9ca5c65edaff0907f5f422'
PROVIDER_SHA = 'b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599'
MANIFEST_SHA = 'b25138c192c4a7b6174edbc6f776914e13f6744026f74dab07bc86554b1f28f1'
LOCK_SHA = 'b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189'
ROOT_AGENT = 'agent-84692119a8ba45c7bc5b4f066c54a93d'
PLAN_PATH = ROOT / 'sefaria2-source-cache-stage-01/inputs/STORAGE-PLAN.json'
PLAN_FIELDS = {
    'workspace': str(ROOT / 'source'),
    'workspace_lock_key': 'd23e592e545e6b56021efaf3.workspace.lock',
    'project': 'NotebookTorahIntegration',
    'profile': 'macOS-TorahSession15-Final-010da439',
    'job_key': '5bb556151acc996a1d3c3da6',
    'package_key': '531d350288f23d256d9f2e49',
    'derived': '/Users/m1/caches/managed/derived/5bb556151acc996a1d3c3da6',
    'sources': '/Users/m1/caches/managed/sources/5bb556151acc996a1d3c3da6',
    'packages': '/Users/m1/caches/managed/packages/531d350288f23d256d9f2e49',
}


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(name, value):
    path = EV / name
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def metadata(command, env):
    completed = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
    if completed.returncode:
        raise RuntimeError('Read-only metadata command failed: ' + json.dumps({
            'command': command, 'exitCode': completed.returncode,
            'stderr': completed.stderr[:2000]}))
    return completed.stdout.strip()


def source_snapshot(root, manifest):
    observed, mismatches = [], []
    for row in manifest['files']:
        rel = Path(row['path'])
        assert not rel.is_absolute() and '..' not in rel.parts
        assert rel.parts[0] in {'source', 'original-b849'}
        path = root / rel
        item = {'path': row['path'], 'expectedGitMode': row['gitMode']}
        try:
            info = path.lstat()
            item['mode'] = format(stat.S_IMODE(info.st_mode), '04o')
            if row['gitMode'] == '120000':
                okay = stat.S_ISLNK(info.st_mode) and path.resolve().is_relative_to(root)
                body = os.readlink(path).encode() if stat.S_ISLNK(info.st_mode) else b''
                item['linkTarget'] = body.decode(errors='replace')
            else:
                okay = stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == int(row['gitMode'][-3:], 8)
                body = path.read_bytes() if stat.S_ISREG(info.st_mode) else b''
            item.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                        gitBlob=hashlib.sha1(('blob ' + str(len(body)) + '\0').encode() + body).hexdigest())
            okay = okay and item['bytes'] == row['bytes'] and item['sha256'] == row['sha256'] and item['gitBlob'] == row['gitBlob']
        except OSError as error:
            okay = False
            item['error'] = str(error)
        item['matchesFrozenInput'] = bool(okay)
        observed.append(item)
        if not okay:
            mismatches.append(row['path'])
    return {'at': utc(), 'entryCount': len(observed), 'mismatches': mismatches, 'files': observed}


def location_key(value):
    return value.rstrip('/').removesuffix('.git').lower()


def cache_snapshot(plan, pins, env):
    folder = Path(plan['packages']) / 'repositories'
    assert folder.is_dir() and not folder.is_symlink()
    by_location = {location_key(pin['location']): name for name, pin in pins.items()}
    assert len(by_location) == 7
    found = {}
    for repo in sorted(folder.iterdir()):
        if not repo.is_dir():
            continue
        assert not repo.is_symlink(), ('Symlinked cache repository', str(repo))
        prefix = ['/usr/bin/git', '--no-optional-locks', '-C', str(repo)]
        assert metadata(prefix + ['rev-parse', '--is-bare-repository'], env) == 'true'
        origin = metadata(prefix + ['config', '--get', 'remote.origin.url'], env)
        identity = by_location.get(location_key(origin))
        assert identity is not None and identity not in found, ('Unexpected/duplicate cache repository', repo.name)
        revision = pins[identity]['state']['revision']
        metadata(prefix + ['cat-file', '-e', revision + '^{commit}'], env)
        found[identity] = {'path': str(repo), 'location': pins[identity]['location'],
                           'revisionObjectPresent': revision, 'bare': True}
    assert set(found) == set(pins), ('Incomplete original bare repository cache', sorted(found))
    return found


def checkout_snapshot(plan, pins, env, require_complete):
    folder = Path(plan['derived']) / 'checkouts'
    found = {}
    if folder.exists():
        assert folder.is_dir() and not folder.is_symlink()
        for checkout in sorted(folder.iterdir()):
            assert checkout.is_dir() and not checkout.is_symlink(), ('Unexpected checkout entry', checkout.name)
            identity = checkout.name.lower()
            assert identity in pins and identity not in found, ('Unexpected/duplicate checkout', identity)
            prefix = ['/usr/bin/git', '--no-optional-locks', '-C', str(checkout)]
            head = metadata(prefix + ['rev-parse', 'HEAD'], env)
            status = metadata(prefix + ['status', '--porcelain', '--untracked-files=normal'], env)
            found[identity] = {'path': str(checkout), 'head': head, 'status': status}
            assert head == pins[identity]['state']['revision'] and not status, found[identity]
    if require_complete:
        assert set(found) == set(pins), ('Incomplete resolved graph', sorted(found))
    return found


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


def run_owned(command, cwd, env, timeout=600, identify=process_identity):
    started = time.monotonic()
    child, initial, failure = None, None, None
    actions = []
    log = EV / 'resolve.log'
    try:
        with log.open('xb') as stream:
            child = subprocess.Popen(command, cwd=cwd, env=env, stdout=stream,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            initial = identify(child.pid)
            assert initial is not None and initial['pid'] == initial['pgid'] == child.pid and initial['ppid'] == os.getpid()
            save('PROCESS-resolve.json', {'at': utc(), 'phase': 'resolve', 'identity': initial,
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
        closure = {'at': utc(), 'phase': 'resolve', 'identity': initial,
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
        save('OWNED-PHASE-EXIT-resolve.json', closure)
    if failure:
        raise failure
    assert closure['ownedGroupClosed'], 'Owned process group closure was not established'
    return child.returncode, closure


def capacity(forecast, env):
    assert forecast['rootAgentID'] == ROOT_AGENT
    assert forecast['phase'] == 'sefaria2-strict-resolution'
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


def main():
    assert Path(__file__).resolve().parent == EV and EV.is_dir(), 'Root must stage this distinct attempt'
    assert not (EV / 'RESULT.json').exists() and not (EV / 'PROCESS-resolve.json').exists(), 'Preserve prior attempts'
    run_lock = (EV / '.run.lock').open('a')
    fcntl.flock(run_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    result = {'schema': 1, 'kind': 'NEW_STRICT_SWIFTPM_GRAPH_SETUP', 'sourceSHA': SOURCE_SHA,
              'providerSHA': PROVIDER_SHA, 'startedAt': utc(), 'outcome': 'FAILED',
              'nativeTestsRun': False, 'oldSession9EvidenceClaim': False, 'phase': 'preflight'}
    manifest = pins = plan = None
    env = os.environ.copy()
    env['DEVELOPER_DIR'] = '/Applications/Xcode.app/Contents/Developer'
    env['NOTEBOOK_UNIFIED_DOCUMENTS_ROOT'] = str(ROOT / 'original-b849')
    def interrupted(number, frame):
        raise InterruptedError('Owned resolver interrupted by signal ' + str(number))
    prior_handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        assert os.getuid() == 501
        assert metadata(['/bin/launchctl', 'managername'], env) == 'Aqua'
        assert metadata(['/bin/launchctl', 'manageruid'], env) == '501'
        result['hostname'] = metadata(['/bin/hostname'], env)
        result['runnerIdentity'] = process_identity(os.getpid())
        result['xcode'] = metadata(['/usr/bin/xcodebuild', '-version'], env)
        assert result['xcode'] == 'Xcode 27.0\nBuild version 27A266a'
        result['swift'] = metadata(['/usr/bin/swift', '--version'], env)
        assert not any(key.startswith(('PINKHA_', 'OTZARIA_')) or key == 'TORAH_INSPECTOR_KIT_ROOT' for key in env)
        manifest_path = ROOT / 'sefaria2-source-cache-stage-01/inputs/SOURCE-MANIFEST.json'
        assert sha(manifest_path) == MANIFEST_SHA
        manifest = json.loads(manifest_path.read_text())
        assert manifest['notebookSHA'] == SOURCE_SHA and manifest['providerSHA'] == PROVIDER_SHA
        assert len(manifest['files']) == len({row['path'] for row in manifest['files']}) == 594
        before = source_snapshot(ROOT, manifest)
        save('SOURCE-BEFORE.json', before)
        assert not before['mismatches'], 'Frozen source594 mismatch'
        baseline = ROOT / 'source/Packages/NotebookTorahIntegration/Package.resolved'
        assert sha(baseline) == LOCK_SHA
        pin_rows = json.loads(baseline.read_text())['pins']
        pins = {row['identity']: row for row in pin_rows}
        assert len(pin_rows) == len(pins) == 7
        save('ORIGINAL-PINS.json', {'lockSHA256': LOCK_SHA, 'pins': pin_rows})
        plan = json.loads(PLAN_PATH.read_text())
        assert all(plan[key] == value for key, value in PLAN_FIELDS.items()), 'Unexpected root storage plan'
        actual = json.loads(metadata(['/Users/m1/.local/bin/mac-storage', 'plan', '--workspace', str(ROOT / 'source'),
            '--project', 'NotebookTorahIntegration', '--profile', 'macOS-TorahSession15-Final-010da439',
            '--dependency-file', str(baseline)], env))
        assert actual == plan
        save('STORAGE-PLAN.json', plan)
        save('CACHE-BEFORE.json', cache_snapshot(plan, pins, env))
        save('CHECKOUTS-BEFORE.json', checkout_snapshot(plan, pins, env, False))
        forecast = json.loads((EV / 'PHASE-FORECAST.json').read_text())
        assert forecast['hostname'] == result['hostname']
        save('CAPACITY-PREFLIGHT.json', capacity(forecast, env))
        command = ['/usr/bin/swift', 'package', '--jobs', '2',
                   '--package-path', str(ROOT / 'source/Packages/NotebookTorahIntegration'),
                   '--scratch-path', plan['derived'], '--cache-path', plan['packages'],
                   '--disable-automatic-resolution', '--skip-update', 'resolve']
        result['phase'] = 'resolve'
        result['command'] = command
        result['normalSecurityDefaults'] = True
        rc, closure = run_owned(command, ROOT / 'source', env, 600)
        result['resolveExitCode'] = rc
        result['ownedPhaseClosure'] = closure
        assert rc == 0, 'Original strict SwiftPM resolution failed'
        result['phase'] = 'postflight'
        save('CHECKOUTS-AFTER.json', checkout_snapshot(plan, pins, env, True))
        save('CACHE-AFTER.json', cache_snapshot(plan, pins, env))
        assert sha(baseline) == LOCK_SHA
        assert {row['identity']: row for row in json.loads(baseline.read_text())['pins']} == pins
        result['graphQualified'] = True
    except BaseException as error:
        result['error'] = repr(error)
        (EV / 'EXCEPTION.txt').write_text(traceback.format_exc())
    finally:
        try:
            if manifest is not None:
                after = source_snapshot(ROOT, manifest)
                save('SOURCE-AFTER.json', after)
                result['sourceMismatches'] = after['mismatches']
                result['manifestUnchanged'] = sha(ROOT / 'sefaria2-source-cache-stage-01/inputs/SOURCE-MANIFEST.json') == MANIFEST_SHA
                result['originalLockUnchanged'] = sha(ROOT / 'source/Packages/NotebookTorahIntegration/Package.resolved') == LOCK_SHA
            if result.get('graphQualified') and not result.get('error') and result.get('sourceMismatches') == [] and result.get('manifestUnchanged') and result.get('originalLockUnchanged'):
                result['outcome'] = 'RESOLVED'
                result['phase'] = 'complete'
        except BaseException as postflight_error:
            result['postflightError'] = repr(postflight_error)
        result['endedAt'] = utc()
        save('RESULT.json', result)
        print(json.dumps(result), flush=True)
        for sig, handler in prior_handlers.items():
            signal.signal(sig, handler)
        run_lock.close()
    return 0 if result['outcome'] == 'RESOLVED' else 1


if __name__ == '__main__':
    sys.exit(main())
