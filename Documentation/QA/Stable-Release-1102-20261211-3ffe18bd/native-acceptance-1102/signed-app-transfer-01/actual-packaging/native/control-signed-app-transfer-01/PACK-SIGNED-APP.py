#!/usr/bin/env python3
"""NEW finite native-tar adapter for the already signed 1102 app; no app launch."""
import datetime, hashlib, json, os, pathlib, plistlib, posixpath, re, resource
import shutil, signal, socket, stat, subprocess, sys, tarfile, time

sys.dont_write_bytecode = True
PLAN_PATH = pathlib.Path(__file__).with_name('PACK-PLAN.json')
ADMISSION_PATH = pathlib.Path(__file__).with_name('PACK-ADMISSION.json')
SOURCE = '57f8ff693807700e6dc9f177a845c5f1ebc38a91'
HOST = 'b9c3396a-d75c-4700-870e-9cb7387c97ae'
BID = 'com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
TEAM = 'NA6HPWARQ2'
records = []
started = time.monotonic()
work_end = started + 150
whole_end = started + 180
evidence = None

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def remaining(cap, margin=4):
    left = min(cap, work_end - time.monotonic() - margin)
    if left <= 0:
        raise TimeoutError('No positive remaining original work budget')
    return left

def digest(path):
    h = hashlib.sha256()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as stream:
        assert stat.S_ISREG(os.fstat(stream.fileno()).st_mode)
        while True:
            remaining(1, 0)
            b = stream.read(1048576)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def load_bound(path, expected):
    path = pathlib.Path(path)
    assert digest(path) == expected, ('Receipt hash mismatch', str(path))
    with path.open('rb') as stream:
        return json.load(stream)

def save(name, value):
    b = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    p = evidence / name
    with p.open('xb') as stream:
        stream.write(b)
        stream.flush()
        os.fsync(stream.fileno())
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def own_stop(p):
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGTERM)
        try:
            p.wait(timeout=min(2, max(.01, whole_end-time.monotonic())))
        except subprocess.TimeoutExpired:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
            p.wait(timeout=min(2, max(.01, whole_end-time.monotonic())))

def command(argv, cap=6):
    timeout = remaining(cap)
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, start_new_session=True)
    rec = {'pid': p.pid, 'pgid': p.pid, 'tool': argv[0], 'startedAt': now()}
    records.append(rec)
    try:
        stdout, stderr = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        own_stop(p)
        rec.update(returncode=p.returncode, timedOut=True, endedAt=now())
        raise
    rec.update(returncode=p.returncode, endedAt=now())
    assert p.returncode == 0, (argv[0], p.returncode, stderr[-2000:])
    return stdout

def inventory(app):
    result, directories = {}, {}
    entries = [app] + sorted(app.rglob('*'))
    for path in entries:
        remaining(1, 0)
        info = path.lstat()
        assert info.st_uid == 501 and info.st_gid == 20, ('Owner', str(path))
        rel = '.' if path == app else path.relative_to(app).as_posix()
        if stat.S_ISLNK(info.st_mode):
            link = os.readlink(path)
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), link))
            assert not link.startswith('/') and resolved != '..' and not resolved.startswith('../')
            result[rel] = {'link': link}
        elif stat.S_ISREG(info.st_mode):
            result[rel] = {'sha256': digest(path), 'bytes': info.st_size,
                           'mode': stat.S_IMODE(info.st_mode)}
        else:
            assert stat.S_ISDIR(info.st_mode), ('Unsupported source member', rel)
            directories[rel] = stat.S_IMODE(info.st_mode)
    return result, directories

result = {'startedAt': now(), 'controllerPID': os.getpid(),
          'controllerPGID': os.getpgrp(), 'sourceSHA': SOURCE,
          'adapterKind': 'NEW_NATIVE_TAR_PACKAGING_ADAPTER',
          'outcome': 'FAILED_OR_UNCERTAIN', 'commands': records,
          'appLaunched': False, 'appRegistered': False, 'sourceWritesPerformed': False,
          'automaticTransfer': False}
try:
    assert socket.gethostname() == HOST and os.getuid() == 501
    plan = json.loads(PLAN_PATH.read_text())
    admission = json.loads(ADMISSION_PATH.read_text())
    assert plan['sourceSHA'] == SOURCE
    assert admission['rootGranted'] is True
    assert admission['planSHA256'] == digest(PLAN_PATH)
    assert admission['controllerSHA256'] == digest(pathlib.Path(__file__))
    assert admission['rootConversation'] == 'conv-3ffe18bd91cf4ed6903e9176b701739a'
    utc = datetime.datetime.now(datetime.timezone.utc)
    issued = datetime.datetime.fromisoformat(admission['issuedAtUTC'])
    start_by = datetime.datetime.fromisoformat(admission['startByUTC'])
    hard_stop = datetime.datetime.fromisoformat(admission['latestWholeStopUTC'])
    assert issued <= utc <= start_by and hard_stop > utc
    whole_end = min(whole_end, time.monotonic() + (hard_stop-utc).total_seconds())
    work_end = min(work_end, whole_end-30)
    assert admission['wholeSeconds'] == 180 and admission['workSeconds'] == 150
    assert admission['ownNewDiskBytes'] == 134217728
    assert admission['ownRAMBytes'] == 268435456
    assert admission['osDiskBytes'] >= 4294967296
    assert admission['osRAMBytes'] >= 2147483648
    assert admission['peerDiskBytes'] >= 0 and admission['peerRAMBytes'] >= 0
    assert admission['noUnreconciledWriter'] is True

    signed = load_bound(plan['signedResultPath'], plan['signedResultSHA256'])
    closed = load_bound(plan['signedFullPath'], plan['signedFullSHA256'])
    app = pathlib.Path(plan['signedAppPath'])
    assert signed['status'] == 'PASS' and signed['sourceSHA'] == SOURCE
    assert signed['version'] == '1.5.2/2026121102'
    assert signed['bundleIdentifier'] == BID and signed['outputApp'] == str(app)
    assert signed['expectedTeamIdentifier'] == TEAM and signed['appLaunched'] is False
    assert signed['entitlementsUnchanged'] and signed['appIntentsMetadataUnchanged']
    assert signed['sourceAppUnchanged']
    assert len(signed['identityChecks']) == 6
    assert all(x['team'] == TEAM and x['strictVerification'] for x in signed['identityChecks'])
    assert closed['outcome'] == 'FULL_RECORDED_SIGNER_RETURN'
    assert closed['helperResultSHA256'] == plan['signedResultSHA256']
    assert closed['allRecordedPIDsAbsentTwice'] and closed['allRecordedPrivateGroupsAbsentTwice']
    assert closed['appLaunched'] is False and closed['foreignSignals'] is False
    assert app.is_dir() and not app.is_symlink()
    expected = signed['outputInventory']
    before, directories = inventory(app)
    assert before == expected and len(before) == plan['signedMemberCount']
    assert sum(x.get('bytes', 0) for x in before.values()) == plan['signedRegularFileBytes']
    info = plistlib.loads((app/'Contents/Info.plist').read_bytes())
    assert info['CFBundleIdentifier'] == BID
    assert str(info['CFBundleVersion']) == '2026121102'
    assert str(info['CFBundleShortVersionString']) == '1.5.2'

    pressure = int(command(['/usr/sbin/sysctl', '-n', 'kern.memorystatus_vm_pressure_level']))
    mem = command(['/usr/bin/memory_pressure', '-Q'])
    percentage = int(re.search(r'free percentage:\s*(\d+)%', mem).group(1))
    total = int(command(['/usr/sbin/sysctl', '-n', 'hw.memsize']))
    free = shutil.disk_usage(app.parent).free
    assert pressure == 1
    assert free >= admission['osDiskBytes'] + admission['peerDiskBytes'] + admission['ownNewDiskBytes']
    assert total*percentage//100 >= admission['osRAMBytes'] + admission['peerRAMBytes'] + admission['ownRAMBytes']

    candidate = pathlib.Path(plan['packetRoot'])
    assert candidate.parent.is_dir() and not candidate.parent.is_symlink()
    assert candidate.parent.stat().st_uid == 501
    assert not os.path.lexists(candidate)
    remaining(1)
    candidate.mkdir(mode=0o700)
    evidence = candidate
    packet = evidence / plan['packetName']
    assert packet.name == 'notebook-qa-2026121102-57f8ff69.tar.gz'
    save('START.json', {'atUTC': now(), 'planSHA256': digest(PLAN_PATH),
         'admission': admission, 'controllerPID': os.getpid(), 'controllerPGID': os.getpgrp(),
         'sourceApp': str(app), 'signedResultSHA256': plan['signedResultSHA256'],
         'signedFullSHA256': plan['signedFullSHA256'], 'sourceMemberCount': len(before),
         'sourceDirectoryModes': directories, 'freeBytes': free,
         'estimatedAvailableRAMBytes': total*percentage//100, 'pressure': pressure,
         'noAppOrGUIAction': True})

    # A conservative restore estimate, not a claim of measured APFS reclamation.
    block = max(4096, os.statvfs(app).f_frsize)
    restored_estimate = sum(((x['bytes']+block-1)//block)*block
                            for x in before.values() if 'bytes' in x)
    restored_estimate += (len(directories)+sum('link' in x for x in before.values()))*block
    metadata_allowance = plan['receiptAndMetadataAllowanceBytes']
    assert metadata_allowance == 2097152
    packet_limit = admission['ownNewDiskBytes'] - restored_estimate - metadata_allowance
    assert packet_limit > 0

    with packet.open('xb'):
        pass
    packet_inode = packet.stat().st_ino
    tar_cap = remaining(30)
    argv = ['/usr/bin/tar', '-czpf', str(packet), '-C', str(app.parent), app.name]
    env = os.environ.copy()
    # Only the signed regular-file/symlink/mode inventory is the portable carrier.
    env['COPYFILE_DISABLE'] = '1'
    with (evidence/'tar.stdout').open('xb') as so, (evidence/'tar.stderr').open('xb') as se:
        p = subprocess.Popen(argv, stdout=so, stderr=se, env=env, start_new_session=True)
        record = {'pid': p.pid, 'pgid': p.pid, 'argv': argv, 'startedAt': now()}
        records.append(record)
        save('TAR-PROCESS.json', record)
        tar_end = time.monotonic() + tar_cap
        try:
            while p.poll() is None:
                if time.monotonic() >= tar_end:
                    raise TimeoutError('Native tar exceeded its bounded command')
                assert packet.stat().st_ino == packet_inode
                assert packet.stat().st_size <= packet_limit, 'Packet cannot fit original receiving envelope'
                assert (evidence/'tar.stderr').stat().st_size <= 65536
                time.sleep(.1)
        except BaseException:
            own_stop(p)
            raise
        finally:
            record.update(returncode=p.poll(), endedAt=now())
    assert p.returncode == 0
    assert packet.stat().st_ino == packet_inode
    assert packet.stat().st_size <= packet_limit
    assert inventory(app) == (before, directories), 'Signed source changed during packaging'

    archived, archived_dirs = {}, {}
    with tarfile.open(packet, 'r:gz') as archive:
        members = archive.getmembers()
        seen = set()
        for member in members:
            remaining(1, 0)
            name = posixpath.normpath(member.name)
            assert name not in seen, 'Duplicate archive path'
            seen.add(name)
            assert name == 'Notebook.app' or name.startswith('Notebook.app/')
            assert not name.startswith('/') and '..' not in name.split('/')
            rel = '.' if name == 'Notebook.app' else name[len('Notebook.app/'):]
            if member.issym():
                target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), member.linkname))
                assert not member.linkname.startswith('/') and target != '..' and not target.startswith('../')
                archived[rel] = {'link': member.linkname}
            elif member.isfile():
                h = hashlib.sha256()
                stream = archive.extractfile(member)
                while True:
                    remaining(1, 0)
                    chunk = stream.read(1048576)
                    if not chunk:
                        break
                    h.update(chunk)
                archived[rel] = {'sha256': h.hexdigest(), 'bytes': member.size,
                                 'mode': stat.S_IMODE(member.mode)}
            else:
                assert member.isdir(), 'Unsupported tar entry, including hard links'
                archived_dirs[rel] = stat.S_IMODE(member.mode)
    assert archived == before and archived_dirs == directories
    assert inventory(app) == (before, directories), 'Signed source changed during archive validation'
    packet_sha = digest(packet)
    packet_allocated = packet.stat().st_blocks*512
    projected_receiving = packet_allocated + restored_estimate + metadata_allowance
    assert projected_receiving <= admission['ownNewDiskBytes']
    save('PACKET-APP-MEMBERS.json', before)
    save('PACKET-DIRECTORY-MODES.json', directories)
    result.update(outcome='PASS', packetPath=str(packet), packetBytes=packet.stat().st_size,
        packetAllocatedBytes=packet_allocated, packetSHA256=packet_sha,
        tarMemberCount=len(members), signedMemberCount=len(before),
        regularFileBytes=sum(x.get('bytes',0) for x in before.values()),
        signedResultSHA256=plan['signedResultSHA256'], signedFullSHA256=plan['signedFullSHA256'],
        allSignedBytesSymlinksModesExact=True, sourceInventoryBeforeAfterExact=True,
        restoredAllocationConservativeEstimateBytes=restored_estimate,
        receiptAndMetadataAllowanceBytes=metadata_allowance,
        projectedMac1ReceivingNewBytes=projected_receiving,
        actualMac1RestoredAllocationBytes=None, actualMac1TransferResult=None)
except BaseException as exc:
    result['error'] = type(exc).__name__ + ': ' + str(exc)
finally:
    result.update(endedAt=now(), elapsedSeconds=time.monotonic()-started,
                  selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  physicalClosure='PENDING_INDEPENDENT')
    if evidence is not None and evidence.is_dir():
        result['receipt'] = save('RESULT.json', result)
    print(json.dumps(result, ensure_ascii=False))
sys.exit(0 if result['outcome'] == 'PASS' else 1)
