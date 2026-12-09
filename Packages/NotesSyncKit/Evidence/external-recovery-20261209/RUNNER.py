from pathlib import Path
import json, subprocess, os, time, hashlib, signal, fcntl, shutil, re

root = Path('/Users/m1/builds/notebook-recovery-notes-external-f19b6fc7')
evidence = root / 'evidence-native-01'
source = root / 'source'
manifest = json.loads((root / 'inputs/SOURCE.json').read_text())
plan_record = json.loads((evidence / 'STORAGE-PLAN.json').read_text())
assert plan_record['exit'] == 0
plan = json.loads(plan_record['stdout'])
assert manifest['sourceSHA'] == '3cc84a82fa04c40cb7994dc7e70bfa0c493b6344'
assert not (evidence / 'PROCESS.json').exists()
assert not (evidence / 'RESULT.json').exists()
lock = (root / 'native-operation.lock').open('a')
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
budget = 2 * 1024**3
margin = 1024**3
assert shutil.disk_usage(root).free > budget + margin

def verify_source():
    checked, changed = [], []
    for row in manifest['files']:
        path = source / row['path']
        body = path.read_bytes()
        actual = {
            'path': row['path'], 'bytes': len(body),
            'mode': '100755' if path.stat().st_mode & 0o111 else '100644',
            'sha256': hashlib.sha256(body).hexdigest(),
            'gitBlob': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()
        }
        checked.append(actual)
        if actual != row:
            changed.append({'expected': row, 'actual': actual})
    return checked, changed

before, changes = verify_source()
assert not changes
expected = [class_name + '.' + method
            for class_name, methods in manifest['tests'].items() for method in methods]
assert len(expected) == len(set(expected)) == 49
for key in ['derived', 'packages']:
    directory = Path(plan[key])
    directory.mkdir(parents=True, exist_ok=True)
    (directory / '.storage-keep').write_text(
        'Notebook E native49; owner conv-f19b6fc77c8943949985c2d70c6f8cf0; preserve until root handoff.\n')
command = ['swift', 'test', '--jobs', '2',
           '--package-path', str(source / 'Packages/NotesSyncKit'),
           '--scratch-path', plan['derived'], '--cache-path', plan['packages'],
           '--disable-automatic-resolution', '--skip-update',
           '--filter', 'NotesSyncExternalDestinationTests|NotesSyncExternalCompatibilityTests|NotesSyncBatchTests|NotesSyncCancellationTests|NotesSyncEntryWindowTests']
run = {
    'sourceSHA': manifest['sourceSHA'], 'command': command,
    'startedAtUnix': time.time(), 'expectedTests': expected,
    'storagePlan': plan, 'incrementalBudgetBytes': budget, 'osMarginBytes': margin,
    'sourceFilesVerifiedBefore': len(before),
    'freeBytesBefore': shutil.disk_usage(root).free,
    'manualSwiftPMReason': 'Original mac-storage build invokes xcodebuild only. Original plan, explicit scope, byte budget and unique operation lock used for standalone SwiftPM.',
    'scope': 'Original NotesSyncKit component controls with fixture destination; no live native provider or production route.',
    'skippedUnchangedHeavyCases': ['NotesSyncLargeInventoryTests', 'NotesSyncStressVerificationTests'],
    'toolchain': {
        'xcode': subprocess.run(['xcodebuild', '-version'], capture_output=True, text=True, check=True).stdout,
        'swift': subprocess.run(['swift', '--version'], capture_output=True, text=True, check=True).stdout
    }
}
(evidence / 'RUN.json').write_text(json.dumps(run, indent=2) + '\n')
with (evidence / 'native.log').open('wb') as output:
    process = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
    (evidence / 'PROCESS.json').write_text(json.dumps({
        'pid': process.pid, 'startedAtUnix': time.time(), 'command': command
    }, indent=2) + '\n')
    timed_out = False
    try:
        code = process.wait(timeout=600)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        code = process.returncode

after, changes = verify_source()
(evidence / 'SOURCE-VERIFY-AFTER.json').write_text(json.dumps({
    'sourceSHA': manifest['sourceSHA'], 'verified': len(after),
    'changes': changes, 'checks': after
}, indent=2) + '\n')
raw = (evidence / 'native.log').read_bytes()
text = raw.decode(errors='replace')
cases = re.findall(r"Test Case '-\[NotesSyncKitTests\.(\w+) (test\w+)\]' (passed|failed) \(", text)
passed = [c + '.' + m for c, m, status in cases if status == 'passed']
failed = [c + '.' + m for c, m, status in cases if status == 'failed']
summary = [line for line in text.splitlines() if 'Executed ' in line or 'Test Suite' in line]
zero_summary = bool(re.search(r'Executed 49 tests?, with 0 failures', text))
discovered = []
for path in Path(plan['derived']).rglob('NotesSyncKitTests.swift'):
    if 'DiscoveredTests' in str(path):
        body = path.read_bytes()
        discovered.append({'path': str(path), 'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()})
        shutil.copy2(path, evidence / ('DISCOVERY-' + str(len(discovered)) + '.swift'))
checkout = Path(plan['derived']) / 'checkouts/SwiftSoup'
dependency = {'expectedRevision': '8397a860c6955924b584c50c5265c6aac0970015', 'checkout': str(checkout)}
if checkout.exists():
    observation = subprocess.run(['git', '-C', str(checkout), 'rev-parse', 'HEAD'], capture_output=True, text=True)
    dependency.update(exit=observation.returncode, actualRevision=observation.stdout.strip(), error=observation.stderr)
else:
    dependency.update(exit=None, actualRevision=None)
dependency['matches'] = dependency.get('actualRevision') == dependency['expectedRevision']
result = {
    'sourceSHA': manifest['sourceSHA'], 'exitCode': code, 'timedOut': timed_out,
    'durationSeconds': time.time() - run['startedAtUnix'],
    'expectedCount': len(expected), 'passedCount': len(passed), 'passedMethods': passed,
    'missingPasses': sorted(set(expected) - set(passed)), 'unexpectedPasses': sorted(set(passed) - set(expected)),
    'failedMethods': failed, 'zeroFailureSummaryObserved': zero_summary, 'summary': summary,
    'sourceFilesVerified': len(after), 'sourceChanges': changes, 'dependency': dependency,
    'discoveryFiles': discovered,
    'diagnostics': [line for line in text.splitlines() if 'error:' in line or ' failed ' in line],
    'logBytes': len(raw), 'logSHA256': hashlib.sha256(raw).hexdigest(),
    'freeBytesAfter': shutil.disk_usage(root).free
}
result['status'] = 'PASS' if (
    code == 0 and not timed_out and not failed and zero_summary
    and len(passed) == 49 and set(passed) == set(expected)
    and not changes and dependency['matches']
) else 'FAIL'
(evidence / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
raise SystemExit(0 if result['status'] == 'PASS' else 1)
