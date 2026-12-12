#!/usr/bin/env python3
"""New p69 binding of exact original14f09 native carrier runner; source only until admitted."""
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
import sys
from pathlib import Path
sys.dont_write_bytecode = True
PLAN = ROOT_FILL_P69_CARRIER_PLAN
assert PLAN['runtimeAdmission'] is True and isinstance(PLAN['rootAuthority'], str) and PLAN['rootAuthority']

BASE = pathlib.Path(PLAN['cohortRoot'])
PREP = pathlib.Path(PLAN['controlRoot'])
EVIDENCE = pathlib.Path(PLAN['evidenceRoot'])
NAME = PLAN['nativeName']
UUID = PLAN['nativeUUID']
SIGNED_SHA = PLAN['signedSHA256']
SOURCE_SHA = PLAN['sourceSHA256']
COMPILER_SOURCE = '174bddee87313445c3ce16e2e27af696bbe118f5'
COMPILER_BINARY = 'a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7'
PHASE = PLAN['phase']
SECONDS = 60
ENVELOPE_SECONDS = 110
DISK_CAP = 8 * 1024 * 1024
RSS_CAP = 256 * 1024 * 1024
OUTPUT_CAP = 2 * 1024 * 1024
PRE = ['/bin/launchctl', 'asuser', '501', '/usr/bin/sudo', '-n', '-u', 'm1']
SCOPE_JXA = "var b=Application('com.apple.Notes'); var aid=\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICAccount/p6\"; var fid=\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p68\"; var nid=\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p69\"; var a=b.accounts.byId(aid); if(a.id()!==aid)throw Error('Exact account mismatch'); var f=a.folders.byId(fid); var folderName=f.name(); if(f.id()!==fid||folderName!==\"NSQ-20261210-283615b0-6031-4a7d-b555-bb2f9fc22b2c\")throw Error('Exact source folder mismatch'); var ids=f.notes.id(); if(ids.length!==1||ids[0]!==nid)throw Error('Exact one-note membership mismatch'); var n=f.notes.byId(nid); var title=n.name(); if(n.id()!==nid||title!==\"עשיר / Rich\")throw Error('Exact source title mismatch'); var body=n.body(); if(typeof body!=='string')throw Error('Body is not a string'); JSON.stringify({accountID:aid,folderID:fid,folderName:folderName,wholeFolderCount:ids.length,notes:[{id:nid,title:title}],bodyReads:1,mutations:0,bodyUTF8:body});"
native_deadline = None
envelope_deadline = None
CALL_RECORDS = []
NATIVE_PROCESS_RECORD = None


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = EVIDENCE / name
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    assert len(raw) <= DISK_CAP
    total = 0
    for root in (PREP, EVIDENCE):
        if root.exists():
            mode = root.lstat()
            assert stat.S_ISDIR(mode.st_mode) and not root.is_symlink()
            total += mode.st_blocks * 512
            for leaf in root.iterdir():
                item = leaf.lstat()
                assert stat.S_ISREG(item.st_mode) and not leaf.is_symlink() and item.st_nlink == 1
                total += item.st_blocks * 512
    assert total + ((len(raw)+4095)//4096)*4096 <= DISK_CAP, 'Original aggregate new-disk cap'
    with path.open('xb') as handle:
        handle.write(raw)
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
    assert len(CALL_RECORDS) < 512, 'Bounded original metadata-call inventory exhausted'
    process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    row = {'sequence': len(CALL_RECORDS)+1, 'pid': process.pid, 'pgid': process.pid,
           'atUTC': now(), 'executable': argv[0], 'timeoutSeconds': budget}
    CALL_RECORDS.append(row)
    print(json.dumps({'phase': 'OWNED_CALL_ENTRY', 'record': row}), flush=True)
    timed_out = False
    stdout = stderr = ''
    try:
        save('CALL-PROCESS-%03d.json' % row['sequence'], row)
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
    finally:
        if process.poll() is None:
            signal_owned_group(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=.5)
            except subprocess.TimeoutExpired:
                signal_owned_group(process.pid, signal.SIGKILL)
                process.wait(timeout=.5)
        print(json.dumps({'phase': 'OWNED_CALL_TERMINAL', 'pid': process.pid,
                          'pgid': process.pid, 'exitCode': process.poll(),
                          'timedOut': timed_out, 'atUTC': now()}), flush=True)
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


def scope_value(value, label):
    body = value.pop('bodyUTF8').encode('utf-8')
    observed = {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(),
                'encoding': 'UTF-8', 'normalization': 'NONE'}
    save('SOURCE-BODY-' + label + '.json', observed)
    assert observed == PLAN['expectedBody'], 'Original p69 body changed'
    expected = PLAN['sourceIdentity']
    assert value == {'accountID': expected['accountID'], 'folderID': expected['folderID'],
                     'folderName': expected['folderName'], 'wholeFolderCount': 1,
                     'notes': [{'id': expected['noteID'], 'title': expected['title']}],
                     'bodyReads': 1, 'mutations': 0}
    return value


def scope():
    value = json.loads(checked(PRE + ['/usr/bin/osascript', '-l', 'JavaScript', '-e', SCOPE_JXA], 8))
    return scope_value(value, 'BEFORE')




def read_raw(path,limit):
    p=Path(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)


def preservation():
    inputs = pathlib.Path(PLAN['inputRoot'])
    assert inputs.is_dir() and not inputs.is_symlink()
    names = []
    for path in inputs.rglob('*'):
        assert not path.is_symlink()
        if path.is_file():
            names.append(str(path.relative_to(inputs)))
        else:
            assert path.is_dir()
    assert sorted(names) == sorted(PLAN['originalInputFiles'])
    for name, item in PLAN['originalInputFiles'].items():
        raw = read_raw(inputs / name, 131072)
        assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
    journal = pathlib.Path(PLAN['journal'])
    assert journal.is_dir() and not journal.is_symlink()
    assert sorted(path.name for path in journal.iterdir()) == sorted(PLAN['priorJournalFiles'])
    for name, item in PLAN['priorJournalFiles'].items():
        raw = read_raw(journal / name, 131072)
        assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
    for item in PLAN['preservedOperationPlans']:
        raw = read_raw(item['path'], 131072)
        assert hashlib.sha256(raw).hexdigest() == item['sha256']
        if 'bytes' in item:
            assert len(raw) == item['bytes']
    return {'originalInputFiles': PLAN['originalInputFiles'],
            'priorJournalFiles': PLAN['priorJournalFiles'],
            'preservedOperationPlans': PLAN['preservedOperationPlans'],
            'canonicalCreateSuccessAdopted': False}


def imported_gate(admission):
    item = PLAN['actualImport']
    assert PLAN['runtimeAdmission'] is True and PLAN['rootAuthority'] == admission['rootAuthority']
    assert isinstance(UUID, str) and UUID and UUID == item['assignedUUID']
    assert item['uniqueNameAnd41Actions'] is True and isinstance(item['publicationCommit'], str)
    assert len(item['publicationCommit']) == 40
    def exact(pathkey, hashkey):
        raw = read_raw(item[pathkey], 131072)
        assert hashlib.sha256(raw).hexdigest() == item[hashkey]
        return json.loads(raw)
    result = exact('operatorResultPath', 'operatorResultSHA256')
    physical = exact('physicalResultPath', 'physicalResultSHA256')
    aggregate = exact('aggregateResultPath', 'aggregateResultSHA256')
    raw_provider = item['providerRaw']
    assert isinstance(raw_provider, str) and len(raw_provider.encode()) <= 131072
    assert hashlib.sha256(raw_provider.encode()).hexdigest() == item['providerSHA256']
    provider = json.loads(raw_provider)
    assert result['mode'] == 'add' and result['outcome'] == 'IMPORTED_EXACT_NAME_AND_ACTION_COUNT'
    assert result['nativeImported'] is True and result['signedSHA256'] == SIGNED_SHA
    assert result['nativeShortcut'] == {'id': UUID, 'name': NAME, 'actionCount': 41}
    assert result['workflowRuns'] == 0 and result['addDispatchAttempts'] == 1
    assert result['protectedPreservationVerified'] is True and result['originalInputsAndJournalUnchanged'] is True
    assert physical['outcome'] == 'FULL_IMPORT_HELPER_RETURN' and physical['payloadQualified'] is True
    assert physical['workerResultSHA256'] == item['operatorResultSHA256']
    assert aggregate['outcome'] == 'FULL_RECORDED_CHILD_RETURN'
    assert aggregate['workerNaturalExit'] == 0 and aggregate['independentPhysicalNaturalExit'] == 0
    assert aggregate['payloadOutcome'] == 'IMPORTED_EXACT_NAME_AND_ACTION_COUNT'
    assert aggregate['macPhysicalSHA256'] == item['physicalResultSHA256']
    assert aggregate['payloadPhysicalQualified'] is True and aggregate['withinOriginalWholeDeadline'] is True
    assert provider['ok'] is True and provider['job']['status'] == 'succeeded'
    assert provider['job']['exit_code'] == 0 and provider['job']['error'] is None
    assert provider['job']['output_truncated'] is False
    output = provider['job']['output']
    assert isinstance(output, str) and len(output.encode()) <= 131072
    terminals = []
    for line in output.splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict) and record.get('phase') == 'DIRECT_PROVIDER_TERMINAL':
            terminals.append(record)
    assert len(terminals) == 1
    terminal = terminals[0]
    assert terminal['mode'] == 'add' and terminal['status'] == 'PASS'
    assert terminal['resourceScopeClosed'] is True and terminal['physicalPersistedOnMac'] is True
    assert terminal['physicalSHA256'] == item['aggregateResultSHA256']
    assert terminal['macPhysicalSHA256'] == item['physicalResultSHA256']
    assert terminal['workerResultSHA256'] == item['operatorResultSHA256']
    assert terminal['nativeShortcut'] == result['nativeShortcut']
    assert terminal['noWorkflowRun'] is True and terminal['NotesCalls'] == terminal['NotebookActions'] == 0
    # These are accepted compiled-source/artifact and actual import identity bindings.
    # They are not a new full native editor-graph or export acceptance claim.
    return {'nativeUUID': UUID, 'name': NAME, 'actionCount': 41,
            'signedSHA256': SIGNED_SHA, 'sourceSHA256': SOURCE_SHA,
            'nativeGraphInspectionAccepted': False,
            'compiledGraphAndExactArtifactBound': True}


def main():
    global native_deadline, envelope_deadline, NATIVE_PROCESS_RECORD
    envelope_started = time.monotonic()
    envelope_deadline = envelope_started + ENVELOPE_SECONDS
    assert PLAN['runtimeAdmission'] is True and isinstance(UUID, str) and UUID
    assert socket.gethostname() == '109bcd84-6a7a-475f-9c53-0cf427912d04'
    assert os.getuid() == 0
    assert EVIDENCE.is_dir() and not EVIDENCE.is_symlink()
    save('RUNNER-ENTRY.json', {'atUTC': now(), 'pid': os.getpid(), 'pgid': os.getpgrp(),
                             'phase': PHASE, 'maximumNativeDispatches': 1})
    admission = json.loads((EVIDENCE / 'PHASE-ADMISSION.json').read_text())
    assert admission['planSHA256'] == hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    absolute_end = datetime.datetime.fromisoformat(admission['absoluteDeadlineUTC']).timestamp()
    created = datetime.datetime.fromisoformat(admission['atUTC']).timestamp()
    assert absolute_end-created == ENVELOPE_SECONDS and 0 < absolute_end-time.time() <= ENVELOPE_SECONDS
    envelope_deadline = min(envelope_deadline, time.monotonic()+absolute_end-time.time())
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
    assert type(admission['providerPID']) is int and admission['providerPID']>1
    assert digest(pathlib.Path(__file__)) == admission['runnerSHA256']
    age = (datetime.datetime.now(datetime.timezone.utc) -
           datetime.datetime.fromisoformat(admission['atUTC'])).total_seconds()
    assert 0 <= age <= 120, {'admissionAgeSeconds': age}
    assert not (EVIDENCE / 'ONE-RUN-INTENT.json').exists()
    for name in ['CLI-OUTPUT.txt', 'CLI-OUTPUT-RETAINED.txt', 'RUN-RESULT.json',
                 'RUN-STDOUT.txt', 'RUN-STDERR.txt', 'RUN-PROCESS.json']:
        assert not (EVIDENCE / name).exists(), name
    artifact = pathlib.Path(PLAN['actualImport']['signedArtifactPath'])
    source = PREP / PLAN['sourceFilename']
    artifact_bytes = read_raw(artifact, PLAN['signedBytes'])
    source_bytes = read_raw(source, PLAN['sourceBytes'])
    assert len(artifact_bytes) == PLAN['signedBytes'] and hashlib.sha256(artifact_bytes).hexdigest() == SIGNED_SHA
    assert len(source_bytes) == PLAN['sourceBytes'] and hashlib.sha256(source_bytes).hexdigest() == SOURCE_SHA
    gate = imported_gate(admission)
    save('ACTUAL-IMPORT-GATE.json', gate)
    preserved_before = preservation()
    save('PRESERVATION-BEFORE.json', preserved_before)
    identity_code = "var a=Application('Shortcuts Events').shortcuts.whose({name:{_equals:"+json.dumps(NAME)+"}})();JSON.stringify(a.map(function(s){return {id:s.id(),name:s.name(),actionCount:s.actionCount()};}));"
    identity = json.loads(checked(PRE + ['/usr/bin/osascript', '-l', 'JavaScript', '-e', identity_code], 4))
    assert identity == [{'id': UUID, 'name': NAME, 'actionCount': 41}]
    save('NATIVE-IDENTITY-BEFORE.json', {'atUTC': now(), 'nativeShortcuts': identity,
         'source': 'Unchanged accepted import native() identity query', 'workflowRuns': 0})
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
            NATIVE_PROCESS_RECORD = {'pid': process.pid, 'pgid': process.pid,
                                     'controllerPID': os.getpid(), 'atUTC': now()}
            print(json.dumps({'phase': 'NATIVE_CLI_ENTRY', **NATIVE_PROCESS_RECORD}), flush=True)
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
                already = {r['pid'] for r in relevant}
                extra = {admission['providerPID']} | {r['pid'] for r in CALL_RECORDS}
                rss += sum(r['rssKiB'] for r in rows if r['pid'] in extra and r['pid'] not in already) * 1024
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
            after = scope_value(json.loads(postflight['stdout']), 'AFTER')
        except (ValueError, AssertionError, TypeError, KeyError) as exc:
            postflight['scopeError'] = type(exc).__name__ + ': ' + str(exc)[:1000]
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
    preserved_after = preservation()
    save('PRESERVATION-AFTER.json', preserved_after)
    assert preserved_after == preserved_before
    assert read_raw(artifact, PLAN['signedBytes']) == artifact_bytes
    assert read_raw(source, PLAN['sourceBytes']) == source_bytes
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
              'ownedMetadataCalls': CALL_RECORDS,
              'nativeProcessClosureObserved': all(r['nativeCLIGroupAndBackgroundRunnersAbsent'] for r in closure),
              'sourceMetadataUnchanged': after == before, 'notesOrNotebookWrites': 0,
              'originalInputsAndJournalUnchanged': preserved_after == preserved_before,
              'sourceBodyUnchanged': after == before and (EVIDENCE / 'SOURCE-BODY-AFTER.json').exists(),
              'canonicalCreateSuccessAdopted': False, 'richFidelityAccepted': False,
              'noRetry': True, 'independentPhysicalClosureRequired': True,
              'rawWebArchiveAcceptance': 'Requires strict decoding, original plist/resource/fidelity inspection'}
    receipt = save('RUN-RESULT.json', result)
    print(json.dumps({'receipt': receipt, 'exitCode': result['exitCode'], 'reason': reason,
                      'sourceMetadataUnchanged': after == before, 'custody': custody}, ensure_ascii=False))


if __name__ == '__main__':
    completed = False
    failure = None
    try:
        main()
        completed = True
    except BaseException as exc:
        failure = {'type': type(exc).__name__, 'message': str(exc)[:1000]}
    finally:
        terminal = {'schema': 'NotebookP69CarrierWorkerTerminal.v1', 'atUTC': now(),
                    'controllerPID': os.getpid(), 'controllerPGID': os.getpgrp(),
                    'scriptCompleted': completed, 'failure': failure,
                    'ownedMetadataCalls': CALL_RECORDS, 'nativeProcess': NATIVE_PROCESS_RECORD,
                    'completeRecordedInventory': True, 'automaticRetry': False}
        try:
            receipt = save('RUNNER-TERMINAL.json', terminal)
            print(json.dumps({'phase': 'RUNNER_TERMINAL', 'receipt': receipt,
                              'terminal': terminal}, ensure_ascii=False), flush=True)
        except BaseException as exc:
            print(json.dumps({'phase': 'RUNNER_TERMINAL_UNPERSISTED', 'terminal': terminal,
                              'persistenceErrorType': type(exc).__name__}), flush=True)
            completed = False
    sys.exit(0 if completed else 1)
