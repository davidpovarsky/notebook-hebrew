#!/usr/bin/env python3
"""Original finite native-tar adapter, explicitly rebound to the complete unsigned 1102 Archive."""
import datetime, hashlib, json, os, pathlib, plistlib, posixpath, re, resource
import shutil, signal, socket, stat, subprocess, sys, tarfile, time

sys.dont_write_bytecode = True
PLAN_PATH = pathlib.Path(__file__).with_name('PACK-PLAN.json')
ADMISSION_PATH = pathlib.Path(__file__).with_name('PACK-ADMISSION.json')
SOURCE = '57f8ff693807700e6dc9f177a845c5f1ebc38a91'
HOST = 'b9c3396a-d75c-4700-870e-9cb7387c97ae'
ARCHIVE_SOURCE_PATH = "/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/archives/57f8ff693807/NotebookUnsigned.xcarchive"
SHIPPING_PRODUCTS = [{"bundleID":"com.davidpovarsky.NotebookHebrew","path":"Products/Applications/Notebook.app","target":"Notebook"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Widgets","path":"Products/Applications/Notebook.app/PlugIns/NotebookWidgets.appex","target":"NotebookWidgets"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Share","path":"Products/Applications/Notebook.app/PlugIns/NotebookShare.appex","target":"NotebookShare"},{"bundleID":"com.davidpovarsky.NotebookHebrew.QuickLook","path":"Products/Applications/Notebook.app/PlugIns/NotebookQuickLook.appex","target":"NotebookQuickLook"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Thumbnail","path":"Products/Applications/Notebook.app/PlugIns/NotebookThumbnail.appex","target":"NotebookThumbnail"}]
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
            result[rel] = {'link': link, 'mode': stat.S_IMODE(info.st_mode)}
        elif stat.S_ISREG(info.st_mode):
            result[rel] = {'sha256': digest(path), 'bytes': info.st_size,
                           'mode': stat.S_IMODE(info.st_mode)}
        else:
            assert stat.S_ISDIR(info.st_mode), ('Unsupported source member', rel)
            directories[rel] = stat.S_IMODE(info.st_mode)
    return result, directories

def archive_views(manifest, root_mode):
    assert manifest['sourceSHA'] == SOURCE
    assert manifest['archive'] == ARCHIVE_SOURCE_PATH
    rows = manifest['entries']
    assert isinstance(rows, list) and rows
    members, dirs, kinds = {}, {'.': root_mode}, {}
    for x in rows:
        rel = x['path']
        assert isinstance(rel, str) and rel not in ('', '.') and not rel.startswith('/')
        assert posixpath.normpath(rel) == rel and '..' not in rel.split('/')
        assert rel not in kinds and type(x['mode']) is int and 0 <= x['mode'] <= 0o7777
        kinds[rel] = x['kind']
        if x['kind'] == 'file':
            assert set(x) == {'path', 'mode', 'kind', 'bytes', 'sha256'}
            assert type(x['bytes']) is int and x['bytes'] >= 0
            assert re.fullmatch('[0-9a-f]{64}', x['sha256'])
            members[rel] = {k: x[k] for k in ('sha256', 'bytes', 'mode')}
        elif x['kind'] == 'directory':
            assert set(x) == {'path', 'mode', 'kind'}
            dirs[rel] = x['mode']
        else:
            assert x['kind'] == 'symlink' and set(x) == {'path', 'mode', 'kind', 'target'}
            link = x['target']
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), link))
            assert isinstance(link, str) and not link.startswith('/')
            assert resolved != '..' and not resolved.startswith('../')
            members[rel] = {'link': link, 'mode': x['mode']}
    for rel in kinds:
        parent = posixpath.dirname(rel)
        while parent:
            assert kinds.get(parent) == 'directory', ('Non-directory archive ancestor', rel)
            parent = posixpath.dirname(parent)
    assert kinds.get('Info.plist') == 'file'
    return members, dirs

def check_archive_provenance(ar, closed, manifest, products, hashes):
    assert ar['outcome'] == 'PASS_UNSIGNED_ARCHIVE_CUSTODY'
    assert ar['sourceSHA'] == SOURCE and ar['archivePath'] == ARCHIVE_SOURCE_PATH
    assert ar['actualShippingProducts'] == 5 and ar['archiveDispatched'] is True
    assert all(ar[k] is False for k in ('signed', 'exported', 'uploaded'))
    assert ar['archiveFilesSHA256'] == hashes['ARCHIVE-FILES.json']
    assert ar['productReceiptSHA256'] == hashes['ACTUAL-FIVE-PRODUCTS.json']
    assert closed['schema'] == 'NotebookUnsignedArchiveExternalPhysicalClosure.v1'
    assert closed['scopePhysicallyClosed'] is True
    assert closed['resultSHA256'] == hashes['ARCHIVE-RESULT.json']
    assert closed['retainedArchivePath'] == ARCHIVE_SOURCE_PATH
    assert closed['providerTerminalExitCode'] == 0
    assert closed['originalUnsignedArchivePreserved'] is True
    assert all(closed[k] is False for k in ('signed', 'exported', 'uploaded'))
    assert len(closed['samples']) == 2
    for sample in closed['samples']:
        assert sample['closed'] and sample['workspaceLockFree']
        assert sample['managedLease']['state'] == 'finished' and sample['managedLease']['exit_code'] == 0
        assert all(x['absent'] for k in ('pids', 'groups') for x in sample[k])
    assert len(products) == 5
    assert [{k: p[k] for k in ('bundleID', 'path', 'target')} for p in products] == SHIPPING_PRODUCTS
    for p in products:
        assert p['version'] == '1.5.2' and p['build'] == '2026121102'
        assert p['platform'] == 'iPhoneOS' and 'arm64' in p['architectures'].split()
        assert re.fullmatch('[0-9a-f]{64}', p['infoSHA256'])
        assert re.fullmatch('[0-9a-f]{64}', p['executableSHA256'])
    assert manifest['sourceSHA'] == SOURCE and manifest['archive'] == ARCHIVE_SOURCE_PATH

result = {'startedAt': now(), 'controllerPID': os.getpid(),
          'controllerPGID': os.getpgrp(), 'sourceSHA': SOURCE,
          'adapterKind': 'ORIGINAL_NATIVE_TAR_ADAPTED_TO_UNSIGNED_ARCHIVE',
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
    assert admission['receiverBudgetBytes'] == plan['receiverBudgetBytes'] == 268435456
    assert admission['ownRAMBytes'] == 268435456
    assert admission['osDiskBytes'] >= 4294967296
    assert admission['osRAMBytes'] >= 2147483648
    assert admission['peerDiskBytes'] >= 0 and admission['peerRAMBytes'] >= 0
    assert admission['noUnreconciledWriter'] is True

    assert plan['owner'] == '/root/apple_notes_sync'
    assert plan['archivePath'] == ARCHIVE_SOURCE_PATH
    proof_paths = {
        'ARCHIVE-RESULT.json': (plan['archiveResultPath'], plan['archiveResultSHA256']),
        'ARCHIVE-PHYSICAL-CLOSURE.json': (plan['archiveFullPath'], plan['archiveFullSHA256']),
        'ARCHIVE-FILES.json': (plan['archiveFilesPath'], plan['archiveFilesSHA256']),
        'ACTUAL-FIVE-PRODUCTS.json': (plan['productsPath'], plan['productReceiptSHA256'])}
    proof_raw, proofs = {}, {}
    for name, (path, expected_hash) in proof_paths.items():
        assert isinstance(expected_hash, str) and re.fullmatch('[0-9a-f]{64}', expected_hash)
        p = pathlib.Path(path)
        assert p.lstat().st_uid == 501 and p.stat().st_size <= 2097152
        proofs[name] = load_bound(p, expected_hash)
        raw = p.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected_hash
        proof_raw[name] = raw
    assert sum(map(len, proof_raw.values())) <= 2097152
    proof_hashes = {name: item[1] for name, item in proof_paths.items()}
    check_archive_provenance(proofs['ARCHIVE-RESULT.json'],
        proofs['ARCHIVE-PHYSICAL-CLOSURE.json'], proofs['ARCHIVE-FILES.json'],
        proofs['ACTUAL-FIVE-PRODUCTS.json'], proof_hashes)
    app = pathlib.Path(ARCHIVE_SOURCE_PATH)
    assert app.is_dir() and not app.is_symlink() and app.name == 'NotebookUnsigned.xcarchive'
    before, directories = inventory(app)
    expected, expected_dirs = archive_views(proofs['ARCHIVE-FILES.json'], directories['.'])
    assert (before, directories) == (expected, expected_dirs)
    for item in proofs['ACTUAL-FIVE-PRODUCTS.json']:
        product = app / item['path']
        info_path = product / 'Info.plist'
        assert digest(info_path) == item['infoSHA256']
        info = plistlib.loads(info_path.read_bytes())
        assert info['CFBundleIdentifier'] == item['bundleID']
        assert info['CFBundleVersion'] == '2026121102' and info['CFBundleShortVersionString'] == '1.5.2'
        assert info['CFBundleSupportedPlatforms'] == ['iPhoneOS']
        assert digest(product / info['CFBundleExecutable']) == item['executableSHA256']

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
    assert packet.name == 'notebook-unsigned-2026121102-57f8ff69.tar.gz'
    for name, raw in proof_raw.items():
        fd = os.open(evidence/name, os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    save('START.json', {'atUTC': now(), 'planSHA256': digest(PLAN_PATH),
         'admission': admission, 'controllerPID': os.getpid(), 'controllerPGID': os.getpgrp(),
         'sourceArchive': str(app), 'archiveResultSHA256': plan['archiveResultSHA256'],
         'archiveFullSHA256': plan['archiveFullSHA256'], 'sourceMemberCount': len(before),
         'sourceDirectoryModes': directories, 'freeBytes': free,
         'estimatedAvailableRAMBytes': total*percentage//100, 'pressure': pressure,
         'noAppOrGUIAction': True})

    # A conservative restore estimate, not a claim of measured APFS reclamation.
    block = max(4096, os.statvfs(app).f_frsize)
    restored_estimate = sum(((x['bytes']+block-1)//block)*block
                            for x in before.values() if 'bytes' in x)
    restored_estimate += (len(directories)+sum('link' in x for x in before.values()))*block
    restored_estimate += sum(((len(raw)+block-1)//block)*block for raw in proof_raw.values())
    metadata_allowance = plan['receiptAndMetadataAllowanceBytes']
    assert metadata_allowance == 2097152
    packet_limit = min(admission['ownNewDiskBytes'] - metadata_allowance,
                       admission['receiverBudgetBytes'] - restored_estimate - metadata_allowance)
    assert packet_limit > 0

    with packet.open('xb'):
        pass
    packet_inode = packet.stat().st_ino
    tar_cap = remaining(30)
    argv = ['/usr/bin/tar', '-czpf', str(packet), '-C', str(app.parent), app.name,
            '-C', str(evidence)] + list(proof_raw)
    env = os.environ.copy()
    # Preserve the complete unsigned Archive and its exact producer receipts; no source tree or credentials.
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
    assert inventory(app) == (before, directories), 'Unsigned Archive changed during packaging'

    archived, archived_dirs, archived_proofs = {}, {}, {}
    with tarfile.open(packet, 'r:gz') as archive:
        members = archive.getmembers()
        seen = set()
        for member in members:
            remaining(1, 0)
            name = posixpath.normpath(member.name)
            assert name not in seen, 'Duplicate archive path'
            seen.add(name)
            if name in proof_raw:
                assert member.isfile() and not member.islnk() and member.mode == 0o600
                stream = archive.extractfile(member)
                raw = stream.read(2097153)
                assert raw == proof_raw[name] and len(raw) == member.size
                archived_proofs[name] = hashlib.sha256(raw).hexdigest()
                continue
            assert name == app.name or name.startswith(app.name + '/')
            assert not name.startswith('/') and '..' not in name.split('/')
            rel = '.' if name == app.name else name[len(app.name)+1:]
            if member.issym():
                target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), member.linkname))
                assert not member.linkname.startswith('/') and target != '..' and not target.startswith('../')
                archived[rel] = {'link': member.linkname, 'mode': stat.S_IMODE(member.mode)}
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
    assert archived == before and archived_dirs == directories and archived_proofs == proof_hashes
    assert all(digest(path) == expected_hash for path, expected_hash in proof_paths.values())
    assert inventory(app) == (before, directories), 'Unsigned Archive changed during archive validation'
    packet_sha = digest(packet)
    packet_allocated = packet.stat().st_blocks*512
    projected_receiving = packet_allocated + restored_estimate + metadata_allowance
    assert packet_allocated + metadata_allowance <= admission['ownNewDiskBytes']
    assert projected_receiving <= admission['receiverBudgetBytes']
    save('PACKET-ARCHIVE-MEMBERS.json', before)
    save('PACKET-DIRECTORY-MODES.json', directories)
    result.update(outcome='PASS', packetPath=str(packet), packetBytes=packet.stat().st_size,
        packetAllocatedBytes=packet_allocated, packetSHA256=packet_sha,
        tarMemberCount=len(members), archiveMemberCount=len(before), archiveEntryCount=len(proofs['ARCHIVE-FILES.json']['entries']),
        archiveRootMode=directories['.'], archivePath=str(app),
        regularFileBytes=sum(x.get('bytes',0) for x in before.values()),
        archiveResultSHA256=plan['archiveResultSHA256'], archiveFullSHA256=plan['archiveFullSHA256'],
        archiveFilesSHA256=plan['archiveFilesSHA256'], productReceiptSHA256=plan['productReceiptSHA256'],
        allUnsignedArchiveBytesSymlinksModesExact=True, sourceInventoryBeforeAfterExact=True,
        restoredAllocationConservativeEstimateBytes=restored_estimate,
        receiptAndMetadataAllowanceBytes=metadata_allowance,
        sourcePacketBudgetBytes=admission['ownNewDiskBytes'], receiverBudgetBytes=admission['receiverBudgetBytes'],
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
