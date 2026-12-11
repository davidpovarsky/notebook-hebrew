#!/usr/bin/env python3
"""One admitted native read-only WebArchive byte-carrier run; no automatic retry."""
import datetime
import hashlib
import json
import os
import pathlib
import re
import signal
import socket
import stat
import subprocess
import time

BASE = pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
PREP = BASE / 'notes-evidence/shortcuts-webarchive-bytes-v1'
EVIDENCE = PREP / 'native-run01'
NAME = 'Notebook QA edd324e7 WebArchive bytes v1'
UUID = '0EDD7E1E-7881-45E5-90DC-F1896D923B6D'
SIGNED_SHA = 'c1c580f4f32c32bf94653e2fdc3a24598c8b0af6ef4bc97477e2d8864bed4ecc'
SOURCE_SHA = 'eada5becd0681b34db4fc0d59506044662b5b511ec1c75707604cfb96b89a9a2'
COMPILER_SOURCE = '174bddee87313445c3ce16e2e27af696bbe118f5'
COMPILER_BINARY = 'a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7'
PHASE = 'webarchive-bytes-v1-native-run01'
SECONDS = 60
ENVELOPE_SECONDS = 110
DISK_CAP = 8 * 1024 * 1024
RSS_CAP = 256 * 1024 * 1024
OUTPUT_CAP = 2 * 1024 * 1024
PRE = ['/bin/launchctl', 'asuser', '501', '/usr/bin/sudo', '-n', '-u', 'm1']
SCOPE_JXA = "var app=Application('Notes'); var fid='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p41'; var prefix='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/'; var wanted={'p43':'NBQ edd324e7 01 English table','p45':'NBQ edd324e7 02 עברית ותמונה','p46':'NBQ edd324e7 03 PDF'}; var f=app.folders.byId(fid); var folderName=f.name(); if(folderName!=='Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7')throw Error('Exact source folder mismatch'); var ids=f.notes.id(); if(ids.length!==3)throw Error('Whole source folder count changed'); var rows=[]; Object.keys(wanted).forEach(function(k){var nid=prefix+k;if(ids.indexOf(nid)<0)throw Error('Known source note absent');var title=f.notes.byId(nid).name();if(title!==wanted[k])throw Error('Source title changed');rows.push({id:nid,title:title});}); JSON.stringify({folderID:fid,folderName:folderName,wholeFolderCount:ids.length,notes:rows,bodyReads:0,mutations:0});"
native_deadline = None
envelope_deadline = None


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = EVIDENCE / name
    with path.open('x') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.chown(path, 501, 20)
    return {'path': str(path), 'sha256': digest(path)}


def signal_owned_group(pgid, sig):
    try:
        os.killpg(pgid, sig)
        return True
    except ProcessLookupError:
        return False


def call(argv, seconds=3):
    limits = [limit for limit in (native_deadline, envelope_deadline) if limit is not None]
    budget = min([seconds] + [max(0, limit-time.monotonic()-1.25) for limit in limits])
    if budget <= 0:
        return {'pid': None, 'exitCode': None, 'timedOut': False,
                'notLaunched': 'remaining deadline budget', 'stdout': '', 'stderr': ''}
    process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=budget)
    except subprocess.TimeoutExpired:
        timed_out = True
        signal_owned_group(process.pid, signal.SIGTERM)
        try:
            stdout, stderr = process.communicate(timeout=.5)
        except subprocess.TimeoutExpired:
            signal_owned_group(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=.5)
    return {'pid': process.pid, 'exitCode': process.returncode, 'timedOut': timed_out,
            'stdout': stdout, 'stderr': stderr}


def checked(argv, seconds=3):
    result = call(argv, seconds)
    assert result['exitCode'] == 0 and not result['timedOut'], result
    return result['stdout']


def processes():
    text = checked(['/bin/ps', '-axo', 'pid=,ppid=,pgid=,rss=,lstart=,args='])
    rows = []
    for line in text.splitlines():
        fields = line.strip().split(None, 9)
        if len(fields) != 10:
            continue
        rows.append({'pid': int(fields[0]), 'ppid': int(fields[1]),
                     'pgid': int(fields[2]), 'rssKiB': int(fields[3]),
                     'started': ' '.join(fields[4:9]), 'args': fields[9]})
    return rows


def native_run(row):
    return '/usr/bin/shortcuts run ' in row['args'] or 'BackgroundShortcutRunner' in row['args']


def scope():
    return json.loads(checked(PRE + ['/usr/bin/osascript', '-l', 'JavaScript', '-e', SCOPE_JXA], 8))


def main():
    global native_deadline, envelope_deadline
    envelope_started = time.monotonic()
    envelope_deadline = envelope_started + ENVELOPE_SECONDS
    assert socket.gethostname() == '109bcd84-6a7a-475f-9c53-0cf427912d04'
    assert os.getuid() == 0
    assert EVIDENCE.is_dir() and not EVIDENCE.is_symlink()
    admission = json.loads((EVIDENCE / 'PHASE-ADMISSION.json').read_text())
    assert admission['phase'] == PHASE and admission['authorizedByRoot'] is True
    assert admission['maxSeconds'] == SECONDS
    assert admission['maxEnvelopeSeconds'] == ENVELOPE_SECONDS
    assert admission['ownMaxNewDiskBytes'] == DISK_CAP
    assert admission['ownMaxRSSBytes'] == RSS_CAP
    assert admission['rootConversation'] == 'conv-3ffe18bd91cf4ed6903e9176b701739a'
    assert admission['nativeUUID'] == UUID and admission['signedSHA256'] == SIGNED_SHA
    assert admission['compilerCurrentlyAccepted'] is True
    assert admission['compilerSourceSHA'] == COMPILER_SOURCE
    assert admission['compilerBinarySHA256'] == COMPILER_BINARY
    assert admission['exclusiveNativeRunCustody'] is True
    assert digest(pathlib.Path(__file__)) == admission['runnerSHA256']
    age = (datetime.datetime.now(datetime.timezone.utc) -
           datetime.datetime.fromisoformat(admission['atUTC'])).total_seconds()
    assert 0 <= age <= 120, {'admissionAgeSeconds': age}
    assert not (EVIDENCE / 'ONE-RUN-INTENT.json').exists()
    for name in ['CLI-OUTPUT.txt', 'CLI-OUTPUT-RETAINED.txt', 'RUN-RESULT.json',
                 'RUN-STDOUT.txt', 'RUN-STDERR.txt', 'RUN-PROCESS.json']:
        assert not (EVIDENCE / name).exists(), name
    artifact = BASE / 'notes-fixtures/shortcuts-webarchive-bytes-v1' / (NAME + '.shortcut')
    source = artifact.with_suffix('.cherri')
    assert digest(artifact) == SIGNED_SHA and digest(source) == SOURCE_SHA
    gate = json.loads((PREP / 'NATIVE-GATE.json').read_text())
    assert digest(PREP / 'NATIVE-GATE.json') == admission['nativeGateSHA256']
    assert gate['nativeUUID'] == UUID and gate['signedSHA256'] == SIGNED_SHA
    assert gate['actionCount'] == 67 and gate['freshNativeTailQualified'] is True
    assert gate['original41ScopeActionsUnchanged'] is True
    assert gate['getFileOfTypeNativeInput'] == 'Repeat Item'
    assert gate['nativeFileType'] == 'com.apple.webarchive'
    assert gate['base64NativeInput'] == 'File of Type'
    assert gate['base64LineBreakMode'] == 'None'
    assert gate['nativeJoin'] == 'Carrier rows with New Lines'
    assert gate['nativeOutput'] == 'Combined Text'
    assert gate['noSaveFileOrNotesWriteOrNotebookAction'] is True
    assert digest(BASE / 'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PHYSICAL-CLOSURE.json') == '493021d78fa756f2b052c023a3a915917a9e0e1690fcd7c9becde521ba94311a'
    assert digest(BASE / 'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/NATIVE-CHILD-PHYSICAL-CLOSURE.json') == 'b93847125855482dd6b18767a2d4daa42628177f90b2ec04bc21eef1170eb317'
    identity = checked(PRE + ['/usr/bin/osascript', '-e',
        'tell application "Shortcuts Events" to return (name of shortcut id "' + UUID + '") & "|" & (action count of shortcut id "' + UUID + '")'])
    assert identity.strip() == NAME + '|67'
    baseline = processes()
    assert not [row for row in baseline if native_run(row)]
    before = scope()
    pressure = int(checked(['/usr/sbin/sysctl', '-n', 'kern.memorystatus_vm_pressure_level']))
    disk = int(checked(['/bin/df', '-k', '/System/Volumes/Data']).splitlines()[-1].split()[3]) * 1024
    memory = checked(['/usr/bin/memory_pressure', '-Q'])
    percent = int(re.search(r'free percentage:\s*(\d+)%', memory).group(1))
    physical = int(checked(['/usr/sbin/sysctl', '-n', 'hw.memsize']))
    observed = {'atUTC': now(), 'sourceScope': before, 'pressure': pressure,
                'freeDiskBytes': disk, 'estimatedFreeRAMBytes': physical * percent // 100,
                'admission': admission, 'nativeRunProcessesBefore': []}
    save('FRESH-ADMISSION-SCOPE.json', observed)
    assert pressure < 4
    assert disk >= admission['osDiskReserveBytes'] + admission['peerFutureNewDiskBytes'] + DISK_CAP
    assert physical * percent // 100 >= admission['osRAMReserveBytes'] + admission['peerFutureRAMBytes'] + RSS_CAP
    output = EVIDENCE / 'CLI-OUTPUT.txt'
    argv = PRE + ['/usr/bin/shortcuts', 'run', UUID, '--output-path', str(output),
                  '--output-type', 'public.plain-text']
    assert envelope_deadline-time.monotonic() >= SECONDS + 30, 'Preflight exceeded 20s; preserve 30s for postflight and closure'
    save('ONE-RUN-INTENT.json', {'atUTC': now(), 'phase': PHASE, 'nativeUUID': UUID,
         'argv': argv, 'maxDispatches': 1, 'activeSeconds': SECONDS,
         'maxEnvelopeSeconds': ENVELOPE_SECONDS,
         'preflightBudgetSeconds': 20, 'postflightAndClosureBudgetSeconds': 30,
         'outputCapBytes': OUTPUT_CAP, 'notesOrNotebookWrites': 0,
         'sourceIDBinding': 'Fixed genuine synthetic IDs, independently checked before and after',
         'acceptance': 'Native raw-byte diagnostic only; not shipping sync or app ACK acceptance',
         'noAutomaticRetry': True})
    started = time.monotonic()
    deadline = started + SECONDS
    native_deadline = deadline
    process = None
    reason = None
    error = None
    samples = []
    helpers = {}
    with (EVIDENCE / 'RUN-STDOUT.txt').open('xb') as stdout, (EVIDENCE / 'RUN-STDERR.txt').open('xb') as stderr:
        try:
            process = subprocess.Popen(argv, stdout=stdout, stderr=stderr, start_new_session=True)
            save('RUN-PROCESS.json', {'atUTC': now(), 'controllerPID': os.getpid(),
                 'controllerPGID': os.getpgrp(), 'cliPID': process.pid,
                 'cliPGID': os.getpgid(process.pid), 'argv': argv,
                 'deadlineUTC': (datetime.datetime.now(datetime.timezone.utc) +
                                 datetime.timedelta(seconds=SECONDS)).isoformat()})
            while process.poll() is None:
                if time.monotonic() >= deadline:
                    reason = 'TIMEOUT_UNCERTAIN'
                    break
                rows = processes()
                relevant = [r for r in rows if r['pid'] == os.getpid() or
                            r['pgid'] == process.pid or 'BackgroundShortcutRunner' in r['args']]
                for row in relevant:
                    helpers[(row['pid'], row['started'])] = row
                rss = sum(r['rssKiB'] for r in relevant) * 1024
                pressure = int(checked(['/usr/sbin/sysctl', '-n', 'kern.memorystatus_vm_pressure_level']))
                files = list(EVIDENCE.iterdir())
                assert all(p.is_file() and not p.is_symlink() for p in files), 'Unexpected output entity'
                disk_used = sum(p.stat().st_size for p in files)
                size = output.stat().st_size if output.exists() else 0
                samples.append({'atUTC': now(), 'seconds': round(time.monotonic()-started, 3),
                                'pressure': pressure, 'observedCombinedRSSBytes': rss,
                                'outputBytes': size, 'phaseBytes': disk_used, 'processes': relevant})
                if pressure >= 4:
                    reason = 'CRITICAL_PRESSURE_UNCERTAIN'
                    break
                if rss > RSS_CAP:
                    reason = 'OWN_OBSERVED_RSS_CAP_UNCERTAIN'
                    break
                if disk_used > DISK_CAP or size > OUTPUT_CAP:
                    reason = 'OWN_OUTPUT_OR_DISK_CAP_UNCERTAIN'
                    break
                if any((EVIDENCE / n).stat().st_size > 65536 for n in ['RUN-STDOUT.txt', 'RUN-STDERR.txt']):
                    reason = 'LOG_CAP_UNCERTAIN'
                    break
                time.sleep(min(.5, max(0, deadline-time.monotonic())))
        except Exception as exc:
            error = repr(exc)
            reason = 'OBSERVER_ERROR_UNCERTAIN'
        finally:
            if time.monotonic() >= deadline:
                reason = 'TIMEOUT_UNCERTAIN'
            if process is not None and process.poll() is None:
                signal_owned_group(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    signal_owned_group(process.pid, signal.SIGKILL)
                    process.wait(timeout=2)
    native_deadline = None
    native_elapsed = time.monotonic()-started
    custody = {'originalExists': output.exists(), 'originalUnmodified': True, 'retained': False}
    if output.exists():
        mode = output.lstat()
        if stat.S_ISREG(mode.st_mode) and not output.is_symlink() and mode.st_size <= OUTPUT_CAP:
            data = output.read_bytes()
            retained = EVIDENCE / 'CLI-OUTPUT-RETAINED.txt'
            with retained.open('xb') as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.chown(retained, 501, 20)
            custody.update({'retained': True, 'bytes': len(data), 'sha256': digest(output),
                            'retainedSHA256': digest(retained), 'copyEqual': data == retained.read_bytes()})
        else:
            custody['retentionRefused'] = 'Unexpected entity or output exceeds cap; original preserved'
    save('OUTPUT-CUSTODY.json', custody)
    postflight = call(PRE + ['/usr/bin/osascript', '-l', 'JavaScript', '-e', SCOPE_JXA], 8)
    after = None
    if postflight['exitCode'] == 0 and not postflight['timedOut']:
        try:
            after = json.loads(postflight['stdout'])
        except ValueError:
            pass
    save('SOURCE-SCOPE-AFTER.json', {'atUTC': now(), 'call': postflight,
                                  'scope': after, 'exactMetadataUnchanged': after == before})
    closure = []
    for index in range(2):
        try:
            rows = processes()
        except Exception as exc:
            closure.append({'atUTC': now(), 'observerError': repr(exc),
                            'nativeCLIGroupAndBackgroundRunnersAbsent': False})
            break
        remaining = [r for r in rows if (process is not None and r['pgid'] == process.pid) or native_run(r)]
        closure.append({'atUTC': now(), 'remainingNativeRunProcesses': remaining,
                        'nativeCLIGroupAndBackgroundRunnersAbsent': not remaining})
        if index == 0:
            time.sleep(.5)
    save('NATIVE-PROCESS-CLOSURE.json', {'snapshots': closure, 'signalsToForeignOrLaunchdOwnedProcesses': [],
                                      'controllerStillRunning': True,
                                      'independentControllerClosureRequiredAfterReturn': True})
    result = {'atUTC': now(), 'phase': PHASE, 'nativeUUID': UUID, 'dispatchCount': 1,
              'exitCode': process.returncode if process else None,
              'elapsedSecondsIncludingPostflight': round(time.monotonic()-started, 3),
              'nativePhaseSecondsIncludingOwnGroupCleanup': round(native_elapsed, 3),
              'totalEnvelopeSeconds': round(time.monotonic()-envelope_started, 3),
              'maxNativeSeconds': SECONDS, 'maxEnvelopeSeconds': ENVELOPE_SECONDS,
              'terminationReason': reason, 'observerError': error, 'samples': samples,
              'observedProcessIdentities': list(helpers.values()), 'custody': custody,
              'nativeProcessClosureObserved': all(r['nativeCLIGroupAndBackgroundRunnersAbsent'] for r in closure),
              'sourceMetadataUnchanged': after == before, 'notesOrNotebookWrites': 0,
              'noRetry': True, 'independentPhysicalClosureRequired': True,
              'rawWebArchiveAcceptance': 'Requires strict decoding, original plist/resource/fidelity inspection'}
    receipt = save('RUN-RESULT.json', result)
    print(json.dumps({'receipt': receipt, 'exitCode': result['exitCode'], 'reason': reason,
                      'sourceMetadataUnchanged': after == before, 'custody': custody}, ensure_ascii=False))


if __name__ == '__main__':
    main()
