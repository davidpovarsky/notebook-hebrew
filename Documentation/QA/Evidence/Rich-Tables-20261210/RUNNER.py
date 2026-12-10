import pathlib, subprocess, json, os, hashlib, time, tarfile, io, fcntl, re, shutil, signal, traceback
root = pathlib.Path('/Users/m1/builds/notebook-rich-tables-d2f85ca0')
source = root / 'source'
plan = json.loads((root / 'STORAGE-PLAN.json').read_text())
env = dict(os.environ, DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer')
expected_host = '109bcd84-6a7a-475f-9c53-0cf427912d04'
assert subprocess.check_output(['hostname'], text=True).strip() == expected_host
lock = (root / 'operation.lock').open('w')
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
def write(name, value):
    (root / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
def verify(manifest):
    changes = []
    for item in manifest['files']:
        path = source / item['path']
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        mode = '100755' if path.is_file() and path.stat().st_mode & 0o111 else '100644'
        if actual != item['sha256'] or mode != item['mode']:
            changes.append({'path': item['path'], 'sha256': actual, 'mode': mode})
    if changes: raise RuntimeError('Source differs: ' + json.dumps(changes))
    return len(manifest['files'])
def phase(name, command, timeout):
    log = root / (name + '.log')
    started = time.time()
    with log.open('wb') as output:
        process = subprocess.Popen(command, env=env, cwd=source, stdout=output,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        write('PROCESS.json', {'phase': name, 'pid': process.pid, 'runnerPID': os.getpid(),
                              'startedAtUnix': started, 'command': command})
        timed_out = False
        try: code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGTERM)
            try: code = process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                code = process.wait(timeout=5)
    raw = log.read_bytes()
    result = {'phase': name, 'command': command, 'exitCode': code, 'timedOut': timed_out,
              'startedAtUnix': started, 'endedAtUnix': time.time(), 'durationSeconds': time.time()-started,
              'logBytes': len(raw), 'logSHA256': hashlib.sha256(raw).hexdigest()}
    write(name + '-RUN.json', result)
    return result, raw.decode('utf-8', errors='replace')
def methods(test_source):
    return re.findall(r'func (test\w+)\(', test_source)
def observed(log, class_name, names):
    result = {}
    for name in names:
        for line in log.splitlines():
            if 'Test Case ' in line and class_name in line and name in line:
                if "' passed " in line: result[name] = 'passed'
                if "' failed " in line: result[name] = 'failed'
    return result
def dependency():
    path = pathlib.Path(plan['derived']) / 'checkouts' / 'SwiftSoup'
    sha = subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(path), 'status', '--porcelain'], text=True)
    value = {'path': str(path), 'revision': sha, 'dirty': dirty,
             'matches': sha == '8397a860c6955924b584c50c5265c6aac0970015' and not dirty}
    assert value['matches'], value
    return value
started = time.time()
baseline = json.loads((root / 'baseline-source.json').read_text())
candidate = json.loads((root / 'candidate-source.json').read_text())
result = {'scope': 'Synthetic NotesRichImport component regression only; no Notes, Shortcut, UI, shared provider or release acceptance',
          'baselineSHA': baseline['sourceSHA'], 'candidateSHA': candidate['sourceSHA'],
          'runnerPID': os.getpid(), 'host': expected_host, 'startedAtUnix': started}
try:
    free = shutil.disk_usage('/System/Volumes/Data').free
    assert free > 3 * 1024**3, free
    result['freeBytesBefore'] = free
    result['incrementalBudgetBytes'] = 2 * 1024**3
    result['osMarginBytes'] = 1024**3
    result['baselineSourceFilesBefore'] = verify(baseline)
    result['toolchain'] = {name: subprocess.check_output(cmd, text=True, env=env).strip()
                           for name, cmd in [('xcode',['xcodebuild','-version']),('swift',['xcrun','swift','--version'])]}
    write('PREFLIGHT.json', result)
    package = source / 'Packages/NotesSyncKit'
    common = ['--package-path', str(package), '--scratch-path', plan['derived'], '--cache-path', plan['packages']]
    resolution, log = phase('resolve', ['xcrun','swift','package', *common, 'resolve'], 120)
    assert resolution['exitCode'] == 0 and not resolution['timedOut'], resolution
    result['dependency'] = dependency()
    result['baselineSourceFilesResolved'] = verify(baseline)
    table_source = (package / 'Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift').read_text()
    table_methods = methods(table_source)
    assert len(table_methods) == 4, table_methods
    cmd = ['xcrun','swift','test', *common, '--jobs','2','--disable-automatic-resolution','--skip-update',
           '--filter','NotesRichArchiveTableTests']
    run, log = phase('baseline', cmd, 300)
    actual = observed(log, 'NotesRichArchiveTableTests', table_methods)
    expected = {name: ('passed' if name == 'testMaximumSupportedTableRetainsEveryCellAndSourceArchive' else 'failed')
                for name in table_methods}
    baseline_result = dict(run, sourceSHA=baseline['sourceSHA'], methods=actual, expected=expected,
                           sourceFilesAfter=verify(baseline), dependencyAfter=dependency(),
                           reproduced=(actual == expected and run['exitCode'] != 0 and not run['timedOut']))
    write('BASELINE-RESULT.json', baseline_result)
    assert baseline_result['reproduced'], baseline_result
    raw = (root / 'candidate-source.tar.gz').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == candidate['archive']['sha256']
    parser = 'Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift'
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        member = archive.getmember(parser)
        assert member.isfile()
        (source / parser).write_bytes(archive.extractfile(member).read())
    result['candidateSourceFilesBefore'] = verify(candidate)
    cmd[-1] = 'NotesRichArchiveTests|NotesRichArchiveTableTests'
    run, log = phase('candidate', cmd, 240)
    original_methods = methods((package / 'Tests/NotesRichImportTests/NotesRichArchiveTests.swift').read_text())
    table_actual = observed(log,'NotesRichArchiveTableTests',table_methods)
    original_actual = observed(log,'NotesRichArchiveTests',original_methods)
    candidate_result = dict(run, sourceSHA=candidate['sourceSHA'], tableMethods=table_actual,
                            originalMethods=original_actual, sourceFilesAfter=verify(candidate),
                            dependencyAfter=dependency())
    candidate_result['passed'] = (run['exitCode'] == 0 and not run['timedOut']
                                 and len(table_actual) == 4 and len(original_actual) == 5
                                 and all(x == 'passed' for x in list(table_actual.values()) + list(original_actual.values())))
    write('CANDIDATE-RESULT.json',candidate_result)
    assert candidate_result['passed'], candidate_result
    result.update(status='PASS', baselineReproduced=baseline_result, candidate=candidate_result)
except BaseException as error:
    result.update(status='FAILED', error=str(error), traceback=traceback.format_exc())
finally:
    result['endedAtUnix'] = time.time()
    result['durationSeconds'] = time.time()-started
    result['freeBytesAfter'] = shutil.disk_usage('/System/Volumes/Data').free
    write('RESULT.json',result)
    print(json.dumps({'status':result['status'],'path':str(root/'RESULT.json'),'durationSeconds':result['durationSeconds']}),flush=True)
    fcntl.flock(lock, fcntl.LOCK_UN)
if result['status'] != 'PASS': raise SystemExit(1)
