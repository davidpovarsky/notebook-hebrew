import sys
sys.dont_write_bytecode = True
import os, json, time, datetime, hashlib, stat, resource, socket, subprocess, select, signal, ctypes, re, shutil, traceback, errno, grp
from pathlib import Path

ROOT = Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-05')
PRIOR_ROOT = Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-04')
WORK_ROOT = Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-03')
WORK = Path('/mnt/development/projects/notebook-rich-import-layout-fidelity-20261213-3ffe18bd')
OLD = Path('/mnt/development/projects/evidence/notebook-rich-import-linux-compile43-3ffe18bd')
RUNTIME = Path('/mnt/development/projects/otz-maya-v2-6302672b/swift633-runtime02')
BIN = RUNTIME / 'expanded/swift-6.3.3-RELEASE-ubuntu24.04/usr/bin'
UNIT = 'notebook-richimport-tests43-3ffe18bd-05.service'
SOURCE = 'e289b8a83c7f02bd208ae63bbf2ab3eab20eb883'
PIN = '8397a860c6955924b584c50c5265c6aac0970015'
CAP = 1073741824
LOG_CAP = 16 * 1024 * 1024
RESERVE = 2 * 1024 * 1024
NOW = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
AD = json.loads((ROOT / 'ADMISSION.json').read_bytes())
assert AD.get('admitted') is True, 'Runtime admission is false or unset'
END = AD['deadlineEpoch']
ACTIVE = AD['activeEpoch']
PLAN = json.loads((ROOT / 'PLAN.json').read_bytes())
ROLE = sys.argv[1]
assert AD['sourceCommit'] == SOURCE and AD['authority'] == 'ROOT-GCP-NOTESRICHIMPORT-INTEGRATED11-05'
assert isinstance(AD['rootBroadcastReceipt'],str) and AD['rootBroadcastReceipt']
assert abs(END-AD['admittedEpoch']-600)<0.001 and abs(ACTIVE-AD['admittedEpoch']-540)<0.001
assert AD['ownRAMBytes']==2415919104 and AD['newBytesCap']==CAP
assert AD['OSRAMBytes']>=1610612736 and AD['OSDiskBytes']>=4294967296
assert AD['ordinaryRAMBytes']>=536870912 and AD['ordinaryDiskBytes']>=134217728
assert AD['peerRAMBytes']>=2550136832 and AD['peerDiskBytes']>=2231369728
KNOWN = {}
COMMANDS = []
ACCOUNTING_RESCANS = []

def emit(obj):
    print(json.dumps(obj, sort_keys=True), flush=True)

def left(work=True):
    value = (ACTIVE if work else END) - time.time()
    assert value > 0, 'Fixed deadline exhausted'
    return value

def ident(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def leaf(path, expected=None, maximum=None, raw=False):
    p = Path(path)
    s = os.lstat(p)
    assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    if maximum is not None:
        assert s.st_size <= maximum
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
    h = hashlib.sha256()
    chunks = []
    try:
        assert ident(os.fstat(fd)) == ident(s)
        while True:
            left(False)
            b = os.read(fd, 65536)
            if not b:
                break
            h.update(b)
            if raw:
                chunks.append(b)
        assert ident(os.fstat(fd)) == ident(s) == ident(os.lstat(p))
    finally:
        os.close(fd)
    row = {'path':str(p), 'device':s.st_dev, 'inode':s.st_ino, 'mode':stat.S_IMODE(s.st_mode), 'uid':s.st_uid, 'gid':s.st_gid, 'nlink':s.st_nlink, 'bytes':s.st_size, 'mtimeNS':str(s.st_mtime_ns), 'ctimeNS':str(s.st_ctime_ns), 'sha256':h.hexdigest()}
    if expected is not None:
        assert row['sha256'] == expected, 'Exact file hash mismatch: ' + str(p)
    return (row, b''.join(chunks)) if raw else row

def footprint():
    cutoff = time.monotonic() + min(1.0, max(0.0, END - time.time()))
    mutable = WORK_ROOT / 'build/out'
    def check_time():
        assert time.monotonic() < cutoff and time.time() < END, 'Complete allocation accounting deadline exhausted'
    def walk_error(error):
        raise error
    for attempt in range(1, 4):
        total = 0
        try:
            check_time()
            for owned_root in (ROOT, WORK_ROOT, PRIOR_ROOT):
                for path, dirs, names in os.walk(owned_root, followlinks=False, onerror=walk_error):
                    check_time()
                    total += os.lstat(path).st_blocks * 512
                    for name in names + dirs:
                        check_time()
                        s = os.lstat(Path(path) / name)
                        if not stat.S_ISDIR(s.st_mode):
                            total += s.st_blocks * 512
            check_time()
            return total
        except FileNotFoundError as error:
            missing = Path(error.filename) if isinstance(error.filename, str) else None
            if error.errno != errno.ENOENT or missing is None or not missing.is_absolute():
                raise
            try:
                relative = missing.relative_to(mutable)
            except ValueError:
                raise error
            if '..' in relative.parts:
                raise error
            event = {'event':'ACCOUNTING_RESCAN','role':ROLE,'at':NOW(),'attempt':attempt,'errno':error.errno,'path':str(missing),'partialBytesDiscarded':total,'completePassRequired':True,'accountingIsSampledNotAtomic':True}
            assert len(ACCOUNTING_RESCANS) < 32 and len((json.dumps(event, sort_keys=True)+'\n').encode()) <= 1024, 'Allocation accounting retry metadata bound exhausted'
            ACCOUNTING_RESCANS.append(event)
            if ROLE != 'observer':
                emit(event)
            if attempt == 3 or time.monotonic() >= cutoff or time.time() >= END:
                raise RuntimeError('Complete allocation accounting unavailable after bounded transient disappearance') from error
    raise RuntimeError('Complete allocation accounting unavailable')

def save(name, data):
    assert '/' not in name and len(data) <= LOG_CAP
    assert footprint() + len(data) < CAP - RESERVE, 'Combined NEW cap'
    p = ROOT / name
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        view = memoryview(data)
        while view:
            n = os.write(fd, view)
            view = view[n:]
        os.fsync(fd)
    finally:
        os.close(fd)
    fd = os.open(ROOT, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return hashlib.sha256(data).hexdigest()

def record(name, obj):
    return save(name, (json.dumps(obj, sort_keys=True, indent=2) + '\n').encode())

def proc(pid):
    p = Path('/proc') / str(pid)
    s = (p / 'stat').read_text()
    t = s.rsplit(')', 1)[1].split()
    status = (p / 'status').read_text()
    fields = dict(x.split(':', 1) for x in status.splitlines() if ':' in x)
    row = {'pid':pid, 'ppid':int(t[1]), 'pgid':int(t[2]), 'state':t[0], 'birthTicks':int(t[19]), 'uid':int(fields['Uid'].split()[0]), 'threads':int(fields['Threads']), 'cgroup':(p / 'cgroup').read_text().strip(), 'rssBytes':int((p / 'statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE')}
    assert int((p / 'stat').read_text().rsplit(')', 1)[1].split()[19]) == row['birthTicks'], 'Process identity raced'
    return row

def cgroup_match(value, path):
    expected = '0::' + path
    return value == expected or value.startswith(expected + '/') or value == expected + ' (deleted)' or value.startswith(expected + '/ (deleted)')

def scoped_proc(cg, known=None, lineage=False):
    rows = []
    errors = []
    for name in os.listdir('/proc'):
        if not name.isdigit():
            continue
        try:
            s = os.stat('/proc/' + name)
            membership = Path('/proc', name, 'cgroup').read_text().strip()
            if not lineage and not (cg is not None and cgroup_match(membership, cg)) and s.st_uid != 999 and int(name) not in (known or {}):
                continue
            r = proc(int(name))
            rows.append(r)
        except (FileNotFoundError, ProcessLookupError):
            continue
        except BaseException as e:
            errors.append({'pid':name, 'error':type(e).__name__ + ':' + str(e)})
    assert not errors, 'Incomplete owned-scope /proc observation: ' + str(errors[:5])
    selected = {r['pid']:r for r in rows if (cg is not None and cgroup_match(r['cgroup'], cg)) or (r['pid'] in (known or {}) and r['birthTicks'] == known[r['pid']]['birthTicks'])}
    if lineage:
        wanted = {os.getpid()} | set(selected)
        while True:
            extra = {r['pid'] for r in rows if r['ppid'] in wanted}
            if extra <= wanted:
                break
            wanted |= extra
        selected.update({r['pid']:r for r in rows if r['pid'] in wanted and r['pid'] != os.getpid()})
    return sorted(selected.values(), key=lambda x:x['pid'])

def subreaper():
    libc = ctypes.CDLL(None, use_errno=True)
    assert libc.prctl(36, 1, 0, 0, 0) == 0, 'PR_SET_CHILD_SUBREAPER refused'
    value = ctypes.c_int()
    assert libc.prctl(37, ctypes.byref(value), 0, 0, 0) == 0 and value.value == 1

def reap_all(deadline):
    reaped = []
    while time.time() < deadline:
        try:
            w = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
        except ChildProcessError:
            return {'ECHILD':True, 'reaped':reaped, 'at':NOW()}
        if w is None:
            time.sleep(.05)
            continue
        try:
            r = proc(w.si_pid)
        except (FileNotFoundError, ProcessLookupError):
            r = {'pid':w.si_pid, 'identityUnavailable':True}
        pid, status = os.waitpid(w.si_pid, os.WNOHANG)
        assert pid == w.si_pid
        reaped.append({'identity':r, 'waitStatus':status, 'at':NOW()})
    return {'ECHILD':False, 'reaped':reaped, 'at':NOW()}

def memory_available():
    fields = dict(x.split(':', 1) for x in Path('/proc/meminfo').read_text().splitlines())
    return int(fields['MemAvailable'].split()[0]) * 1024

def administrative_capacity():
    limits = {k:list(resource.getrlimit(getattr(resource,k))) for k in ['RLIMIT_NPROC','RLIMIT_NOFILE','RLIMIT_AS','RLIMIT_STACK']}
    assert limits == PLAN['parentLimits'], 'Inherited administrative limits changed'
    group = grp.getgrgid(1003)
    assert 1003 in os.getgroups() or os.getgid() == 1003, 'Existing service group is not in caller membership'
    counts = {'uidTasks':0, 'hostTasks':0, 'processes':0, 'vanished':0}
    for name in os.listdir('/proc'):
        if not name.isdigit():
            continue
        try:
            fields = dict(x.split(':',1) for x in Path('/proc',name,'status').read_text().splitlines() if ':' in x)
            threads = int(fields['Threads'])
            counts['hostTasks'] += threads
            counts['processes'] += 1
            if int(fields['Uid'].split()[0]) == 999:
                counts['uidTasks'] += threads
        except (FileNotFoundError,ProcessLookupError):
            counts['vanished'] += 1
    counts['threadsMax'] = int(Path('/proc/sys/kernel/threads-max').read_text())
    counts['pidMax'] = int(Path('/proc/sys/kernel/pid_max').read_text())
    assert limits['RLIMIT_NPROC'][0] == -1 or counts['uidTasks'] + 272 <= limits['RLIMIT_NPROC'][0], 'Existing UID task limit cannot fit'
    assert counts['hostTasks'] + 272 < min(counts['threadsMax'],counts['pidMax']), 'Existing kernel task capacity cannot fit'
    assert limits['RLIMIT_AS'][0] == -1 or limits['RLIMIT_AS'][0] >= 2147483648, 'Existing address-space limit cannot fit'
    assert limits['RLIMIT_NOFILE'][0] >= 256, 'Existing descriptor limit cannot fit'
    membership = Path('/proc/self/cgroup').read_text().strip()
    assert membership.startswith('0::/')
    base = Path('/sys/fs/cgroup' + membership.split('::',1)[1])
    parents = []
    while True:
        row = {'path':str(base)}
        for name in ['pids.max','pids.current','memory.max','memory.current']:
            p = base / name
            if p.exists():
                row[name] = p.read_text().strip()
        assert row.get('pids.max','max') == 'max' or int(row['pids.current']) + 272 <= int(row['pids.max']), 'Existing parent task ceiling cannot fit'
        assert row.get('memory.max','max') == 'max' or int(row['memory.current']) + 2415919104 <= int(row['memory.max']), 'Existing parent memory ceiling cannot fit'
        parents.append(row)
        if str(base) == '/sys/fs/cgroup':
            break
        base = base.parent
    return {'at':NOW(),'callerUID':os.getuid(),'callerGID':os.getgid(),'callerGroups':os.getgroups(),'serviceGroup':{'id':group.gr_gid,'name':group.gr_name},'limits':limits,'counts':counts,'parentCgroups':parents,'serviceTasksMax':256,'outsideTaskReserve':16,'pass':True}

def assert_capacity(initial=False):
    own = AD['ownRAMBytes'] if initial else 0
    remaining = CAP if initial else max(0, CAP - footprint())
    mem = memory_available()
    disk = shutil.disk_usage(ROOT).free
    required_ram = AD['OSRAMBytes'] + AD['ordinaryRAMBytes'] + AD['peerRAMBytes'] + own
    required_disk = AD['OSDiskBytes'] + AD['ordinaryDiskBytes'] + AD['peerDiskBytes'] + remaining
    row = {'at':NOW(), 'memAvailable':mem, 'freeDisk':disk, 'requiredRAM':required_ram, 'requiredDisk':required_disk}
    assert mem >= required_ram and disk >= required_disk, 'Original fresh capacity refusal: ' + json.dumps(row, sort_keys=True)
    return row

def outside_memory(cg):
    known = {k:v for k,v in KNOWN.items() if cg is None or not cgroup_match(v.get('cgroup',''),cg)}
    rows = scoped_proc(None,known,True)
    rows = [r for r in rows if cg is None or not cgroup_match(r['cgroup'],cg)]
    rows.append(proc(os.getpid()))
    total = sum(r['rssBytes'] for r in rows)
    assert total <= 268435456, 'Own controller/observer RSS allowance exceeded: '+str(total)
    return {'rssBytes':total,'processes':rows,'samplingIsNotHistoricalPeak':True}

def cg_values(cg):
    p = Path('/sys/fs/cgroup' + cg)
    if not p.exists():
        return {'exists':False}
    values = {'exists':True, 'inode':os.stat(p).st_ino}
    for f in ['cgroup.events', 'cgroup.procs', 'memory.current', 'memory.peak', 'memory.max', 'memory.events', 'pids.current', 'pids.max']:
        values[f] = (p / f).read_text()
    return values

def stop_child(p):
    for sig, interval in [(signal.SIGTERM, 1), (signal.SIGKILL, 1)]:
        if p.poll() is not None:
            return
        try:
            os.killpg(p.pid, sig)
        except ProcessLookupError:
            pass
        try:
            p.wait(timeout=max(.01, min(interval, END - time.time())))
        except subprocess.TimeoutExpired:
            pass

def run(name, argv, seconds=10, env=None, accept=(0,), work=True, monitor=None):
    assert left(work) > .1
    command_end = min(ACTIVE if work else END, time.time() + seconds)
    rec = {'name':name, 'argv':argv, 'startedAt':NOW(), 'natural':False}
    record(name + '-INTENT.json', rec)
    logs = [os.open(ROOT / (name + suffix), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600) for suffix in ['-stdout.log','-stderr.log']]
    try:
        p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True, cwd=ROOT, env=env)
    except BaseException as e:
        for fd in logs:
            os.fsync(fd); os.close(fd)
        rec.update(endedAt=NOW(), childStarted=False, error=type(e).__name__+': '+str(e), stdoutBytes=0, stderrBytes=0)
        COMMANDS.append(rec); record(name+'-RESULT.json',rec)
        raise
    try:
        identity = proc(p.pid)
    except (FileNotFoundError, ProcessLookupError):
        identity = {'pid':p.pid, 'pgid':p.pid, 'birthUnavailable':True}
    if 'birthTicks' in identity:
        KNOWN[p.pid] = identity
    rec.update(pid=p.pid, pgid=p.pid, identity=identity)
    if ROLE != 'observer':
        emit({'event':'CHILD_ENTRY', 'role':ROLE, 'name':name, 'pid':p.pid, 'pgid':p.pid, 'at':NOW()})
    out = bytearray()
    err = bytearray()
    streams = {p.stdout.fileno():(out,logs[0]), p.stderr.fileno():(err,logs[1])}
    for pipe in [p.stdout, p.stderr]:
        os.set_blocking(pipe.fileno(), False)
    try:
        while streams or p.poll() is None:
            allowance = min(.1, command_end - time.time())
            assert allowance > 0, name + ': fixed command deadline'
            if monitor is not None:
                monitor()
            rd, _, _ = select.select(list(streams), [], [], allowance)
            for fd in rd:
                b = os.read(fd, 32768)
                if b:
                    buf, log_fd = streams[fd]
                    view = memoryview(b)
                    while view:
                        n = os.write(log_fd, view)
                        view = view[n:]
                    buf.extend(b)
                    assert len(out) + len(err) <= LOG_CAP, 'Complete output cap exceeded; collected raw prefix retained'
                else:
                    del streams[fd]
        rec.update(exitCode=p.returncode, natural=True)
    finally:
        if p.poll() is None:
            stop_child(p)
        # Drain already available tail bytes after an owned stop without waiting on descendants.
        for fd,(buf,log_fd) in list(streams.items()):
            while len(out) + len(err) <= LOG_CAP:
                try:
                    b = os.read(fd,32768)
                except BlockingIOError:
                    break
                if not b:
                    del streams[fd]
                    break
                view = memoryview(b)
                while view:
                    n = os.write(log_fd,view); view = view[n:]
                buf.extend(b)
        for fd in logs:
            os.fsync(fd)
            os.close(fd)
        p.stdout.close(); p.stderr.close()
        rec.setdefault('exitCode', p.poll())
        rec.update(endedAt=NOW(), stdoutBytes=len(out), stderrBytes=len(err), outputComplete=not streams and len(out)+len(err)<=LOG_CAP)
        rec['stdoutSHA256'] = hashlib.sha256(out).hexdigest()
        rec['stderrSHA256'] = hashlib.sha256(err).hexdigest()
        COMMANDS.append(rec)
        record(name + '-RESULT.json', rec)
        if ROLE != 'observer':
            emit({'event':'CHILD_RETURN', 'role':ROLE, 'name':name, 'pid':p.pid, 'exit':p.poll(), 'natural':rec['natural'], 'at':NOW()})
    assert rec['outputComplete'], name + ': output incomplete'
    assert p.returncode in accept, name + ': exit ' + str(p.returncode) + ': ' + err.decode(errors='replace')[-3000:]
    return bytes(out), bytes(err)

def git_args(path):
    return ['git', '--no-optional-locks', '-c', 'gc.auto=0', '-c', 'core.preloadIndex=false', '-C', str(path)]

def source_check(package, canonical=False):
    for row in PLAN['sourceFiles']:
        p = WORK / row['path'] if canonical else package / row['relative']
        r = leaf(p, row['sha256'], row['bytes'])
        expected_mode = row['canonicalMode'] if canonical else (0o755 if row['mode'] == '100755' else 0o644)
        assert r['bytes'] == row['bytes'] and r['mode'] == expected_mode
    return {'files':len(PLAN['sourceFiles']), 'unchanged':True}

def runtime_check():
    out = {}
    for name, expected, size in [('RESULT.json','4fdd1329c224b4c340d0b67d7d88a3365a05447a216b540badaf2bfe7edb7f3b',9581),('ROOT-CLOSURE.json','9b130cb6af48736da0db67b15e06c96b16c3589a12cca7c13e14e9c553b41a06',861)]:
        out[name] = leaf(RUNTIME / name, expected, size)
    for name, expected in [('swift-driver','4cf63a7ca8a5ea0ffe881db4735f517eb1e11de6d420bb2e17d50a48318e2bea'),('swift-package','1383375aab25d305f0a0f4caba4a1d9437fa4afe7b9d8c55ac5b0d5c6ceeeabc')]:
        out[name] = leaf(BIN / name, expected, 536870912)
    assert os.readlink(BIN / 'swift') == 'swift-driver' and os.readlink(BIN / 'swift-test') == 'swift-package'
    p = BIN / 'swiftc'; s = os.lstat(p)
    assert stat.S_ISLNK(s.st_mode) and os.readlink(p) == 'swift-driver' and os.path.realpath(p) == str(BIN / 'swift-driver')
    out['swiftc'] = {'path':str(p),'link':{'device':s.st_dev,'inode':s.st_ino,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'nlink':s.st_nlink,'bytes':s.st_size,'mtimeNS':str(s.st_mtime_ns),'ctimeNS':str(s.st_ctime_ns)},'linkTarget':'swift-driver','resolvedPath':str(BIN / 'swift-driver'),'target':out['swift-driver']}
    assert ident(os.lstat(p)) == ident(s) and out['swiftc'] == PLAN['runtime']['swiftExecIdentity'], 'Configured Swift compiler identity changed'
    return out

def copy_regular_tree(src, dst):
    rows = []
    assert src.is_dir() and not src.is_symlink() and not os.path.lexists(dst)
    dst.mkdir(mode=0o700)
    for base, dirs, names in os.walk(src, followlinks=False):
        left()
        rel = Path(base).relative_to(src)
        for name in sorted(dirs):
            s = os.lstat(Path(base) / name)
            assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode)
            (dst / rel / name).mkdir(mode=stat.S_IMODE(s.st_mode) | 0o700)
        for name in sorted(names):
            p = Path(base) / name
            before = leaf(p, maximum=268435456)
            q = dst / rel / name
            assert footprint() + before['bytes'] < CAP - RESERVE
            f = os.open(q, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, before['mode'] | 0o600)
            source_fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
            try:
                while True:
                    left()
                    b = os.read(source_fd, 65536)
                    if not b:
                        break
                    view = memoryview(b)
                    while view:
                        n = os.write(f, view)
                        view = view[n:]
                os.fsync(f)
            finally:
                os.close(source_fd)
                os.close(f)
            assert leaf(p) == before
            assert leaf(q)['sha256'] == before['sha256']
            rows.append({'relative':str(q.relative_to(dst)), 'original':before, 'copy':leaf(q)})
    return rows

def prior_evidence_check():
    groups = [('03', WORK_ROOT, PLAN['continuation']['priorEvidenceFiles']), ('04', PRIOR_ROOT, PLAN['continuation']['prior04EvidenceFiles'])]
    result = {}
    for label, root, rows in groups:
        names = {row['path'] for row in rows}
        assert len(names) == len(rows) and all('/' not in name and name not in ('.','..') for name in names)
        actual = set()
        for entry in os.scandir(root):
            s = os.lstat(entry.path)
            if not stat.S_ISDIR(s.st_mode):
                assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode), 'Prior evidence contains an unexpected leaf type'
                actual.add(entry.name)
        assert actual == names, 'Prior' + label + ' evidence membership changed'
        result[label] = [leaf(root / row['path'], row['sha256'], row['bytes']) for row in rows]
    return result

def stage_integrated_sources(package, result):
    transition = PLAN['sourceTransition']
    old_rows = {row['relative']:row for row in transition['oldSourceFiles']}
    new_rows = {row['relative']:row for row in PLAN['sourceFiles']}
    changed = transition['changedRelativePaths']
    assert len(old_rows) == len(new_rows) == 35 and set(old_rows) == set(new_rows)
    assert len(changed) == 3 and set(changed) == {name for name in old_rows if old_rows[name]['sha256'] != new_rows[name]['sha256']}
    before = {}
    for name, row in old_rows.items():
        meta = leaf(package/name, row['sha256'], row['bytes'])
        assert meta['bytes'] == row['bytes'] and meta['mode'] == (0o755 if row['mode'] == '100755' else 0o644)
        before[name] = meta
    pending = []
    for index, name in enumerate(changed):
        old_meta, old_raw = leaf(package/name, old_rows[name]['sha256'], old_rows[name]['bytes'], True)
        assert old_meta == before[name] and old_meta['uid'] == 999 and old_meta['gid'] == 1003 and old_meta['nlink'] == 1
        new_meta, new_raw = leaf(WORK/new_rows[name]['path'], new_rows[name]['sha256'], new_rows[name]['bytes'], True)
        assert new_meta['bytes'] == new_rows[name]['bytes'] and new_meta['mode'] == new_rows[name]['canonicalMode']
        backup_name = 'SOURCE43-BACKUP-' + str(index) + '.swift'
        backup_sha = save(backup_name, old_raw)
        assert backup_sha == old_meta['sha256']
        temporary = 'INTEGRATED-SOURCE-' + str(index) + '.new'
        save(temporary, new_raw)
        fd = os.open(ROOT/temporary, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            os.fchmod(fd, 0o644)
            os.fsync(fd)
        finally:
            os.close(fd)
        pending.append({'relative':name, 'before':old_meta, 'expectedSHA256':new_meta['sha256'], 'expectedBytes':new_meta['bytes'], 'backup':backup_name, 'backupSHA256':backup_sha, 'temporary':temporary})
    result['sourceTransitionBackups'] = [{'path':row['backup'], 'sha256':row['backupSHA256'], 'bytes':row['before']['bytes']} for row in pending]
    record('SOURCE-UPDATE-INTENT.json', {'fromCommit':transition['oldSourceCommit'], 'toCommit':SOURCE, 'files':pending, 'other32InputsUnchanged':True, 'automaticRetryOrRollback':False})
    root_fd = os.open(ROOT, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for index, row in enumerate(pending):
            parts = Path(row['relative']).parts
            assert parts and all(p not in ('..','.') for p in parts) and not Path(row['relative']).is_absolute()
            parent_fd = os.open(package, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                for part in parts[:-1]:
                    fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
                    os.close(parent_fd); parent_fd = fd
                    assert os.fstat(parent_fd).st_uid == 999
                assert os.fstat(parent_fd).st_dev == os.fstat(root_fd).st_dev
                assert leaf(package/row['relative']) == row['before'], 'Staged source changed before exact replacement'
                result['stagedSourceUpdateStarted'] = True
                os.replace(row['temporary'], parts[-1], src_dir_fd=root_fd, dst_dir_fd=parent_fd)
                result['stagedSourceFilesUpdated'] += 1
                os.fsync(parent_fd); os.fsync(root_fd)
                after = leaf(package/row['relative'], row['expectedSHA256'], row['expectedBytes'])
                assert after['bytes'] == row['expectedBytes'] and after['mode'] == 0o644 and after['uid'] == 999 and after['gid'] == 1003 and after['nlink'] == 1
                record('SOURCE-UPDATE-' + str(index) + '.json', {'relative':row['relative'], 'before':row['before'], 'after':after, 'backup':row['backup'], 'at':NOW()})
            finally:
                os.close(parent_fd)
    finally:
        os.close(root_fd)
    source_check(package, True); source_check(package)
    result['stagedSourceTransitionComplete'] = True
    record('SOURCE-UPDATE-COMPLETE.json', {'sourceCommit':SOURCE, 'filesUpdated':3, 'other32InputsUnchanged':True, 'oldInputsRetained':result['sourceTransitionBackups']})

def worker():
    subreaper()
    assert os.getuid() == 999 and os.getgid() == 1003
    me = proc(os.getpid())
    cg = me['cgroup'].split('::', 1)[1]
    assert cg == '/system.slice/' + UNIT, 'Unexpected service cgroup'
    first = cg_values(cg)
    assert first['memory.max'].strip() == '2147483648' and first['pids.max'].strip() == '256'
    entry = {'at':NOW(), 'process':me, 'cgroup':cg, 'cgroupValues':first, 'beforeFirstChild':True, 'subreaper':True, 'limits':{k:list(resource.getrlimit(getattr(resource,k))) for k in ['RLIMIT_NPROC','RLIMIT_NOFILE','RLIMIT_AS','RLIMIT_STACK']}}
    record('WORKER-ENTRY.json', entry)
    save('WORKER-ENTRY.ready',b'')
    while not (ROOT / 'UNIT-ADMITTED.ready').exists():
        assert left() > 30, 'No unit admission before finite work cutoff'
        time.sleep(.05)
    admitted = json.loads((ROOT / 'UNIT-ADMITTED.json').read_bytes())
    assert admitted['cgroup'] == cg and admitted['workerPID'] == os.getpid() and admitted['controllerSHA256'] == AD['controllerSHA256']
    result = {'schema':'NotebookRichImportIntegratedElevenTests.v1','outcome':'FAILED','tests':'NOT_RUN','testsDispatched':False,'sourceCommit':SOURCE,'testProduct':'NotesRichImportTests','canonicalSourceEdited':False,'stagedSourceFilesUpdated':0,'stagedSourceUpdateStarted':False,'MacCalls':0,'dependencyAcquisitionAllowed':False,'startedAt':NOW(),'cgroup':cg}
    package = WORK_ROOT / 'source/NotesSyncKit'
    env = os.environ.copy()
    env.update({'TMPDIR':str(ROOT/'tmp'),'XDG_CACHE_HOME':str(WORK_ROOT/'spm-cache'),'CLANG_MODULE_CACHE_PATH':str(WORK_ROOT/'module-cache'),'SWIFTPM_MODULECACHE_OVERRIDE':str(WORK_ROOT/'module-cache'),'GIT_OPTIONAL_LOCKS':'0','GIT_ALLOW_PROTOCOL':'file','PYTHONDONTWRITEBYTECODE':'1','SWIFT_EXEC':str(BIN/'swiftc')})
    result['swiftExecConfiguredPath'] = env['SWIFT_EXEC']
    runtime_before = None
    prior_evidence = None
    family = {}
    monitor_at = 0.0
    history = (ROOT / 'SERVICE-FAMILY.jsonl').open('xb', buffering=0)
    def monitor():
        nonlocal monitor_at
        if time.monotonic() < monitor_at:
            return
        rows = scoped_proc(cg)
        for row in rows:
            family[(row['pid'],row['birthTicks'])] = row
        event = {'at':NOW(),'processes':rows,'cgroup':cg_values(cg)}
        b = (json.dumps(event,sort_keys=True)+'\n').encode()
        assert history.tell() + len(b) < 8 * 1024 * 1024, 'Family record bound'
        history.write(b)
        assert footprint() < CAP - RESERVE
        assert_capacity(False)
        monitor_at = time.monotonic() + .25
    try:
        record('WORKER-CAPACITY.json', assert_capacity(True))
        runtime_before = runtime_check()
        record('RUNTIME-BEFORE.json', runtime_before)
        result['swiftExecIdentity'] = runtime_before['swiftc']
        for path in [WORK_ROOT, PRIOR_ROOT, WORK_ROOT/'source', package, WORK_ROOT/'build', WORK_ROOT/'spm-cache', WORK_ROOT/'config', WORK_ROOT/'security', WORK_ROOT/'module-cache']:
            st = os.lstat(path)
            assert stat.S_ISDIR(st.st_mode) and st.st_uid == 999 and not stat.S_ISLNK(st.st_mode), 'Unsafe retained work directory'
        prior_evidence = prior_evidence_check()
        record('PRIOR-EVIDENCE-BEFORE.json', prior_evidence)
        reuse = PLAN['continuation']
        build_before = {'pif':leaf(WORK_ROOT/reuse['pif']['relative'],reuse['pif']['sha256'],reuse['pif']['bytes']),'testLibrary':leaf(WORK_ROOT/reuse['testLibrary']['relative'],reuse['testLibrary']['sha256'],reuse['testLibrary']['bytes']),'runner':leaf(WORK_ROOT/reuse['runner']['relative'],reuse['runner']['sha256'],reuse['runner']['bytes'])}
        record('RETAINED-BUILD-BEFORE.json', build_before)
        result['retainedWorkRoot'] = str(WORK_ROOT)
        result['combinedAllocationIncludesFullRetainedWork'] = True
        a,_=run('worker-001-source-head',git_args(WORK)+['rev-parse','HEAD'],5,env,monitor=monitor)
        assert a.decode().strip()==SOURCE
        a,_=run('worker-002-source-clean',git_args(WORK)+['status','--porcelain=v1','--untracked-files=all'],5,env,monitor=monitor)
        assert a==b''
        source_check(package,True)
        stage_integrated_sources(package, result)
        olddep=OLD/'build/checkouts/SwiftSoup'
        a,_=run('worker-003-retained-dependency-head',git_args(olddep)+['rev-parse','HEAD'],5,env,monitor=monitor)
        assert a.decode().strip()==PIN
        a,_=run('worker-004-retained-dependency-clean',git_args(olddep)+['status','--porcelain=v1','--untracked-files=all'],5,env,monitor=monitor)
        assert a==b''
        leaf(olddep/'Package.swift','4490fa0b80195045fbea15b1d903b37deb622e179a3b0025fb04e6c99b7cff29',761)
        repos=OLD/'spm-cache/repositories'
        entries=list(repos.iterdir());assert len(entries)==1 and entries[0].name.lower().startswith('swiftsoup-')
        for e in entries:assert e.is_dir() and not e.is_symlink()
        _,cache_raw=leaf(WORK_ROOT/'REUSED-DEPENDENCY-CACHE.json',maximum=LOG_CAP,raw=True)
        cache_rows=json.loads(cache_raw)
        for row in cache_rows:assert leaf(Path(row['original']['path']))==row['original']
        record('REUSED-DEPENDENCY-CACHE.json',cache_rows)
        opts=['--package-path',str(package),'--scratch-path',str(WORK_ROOT/'build'),'--cache-path',str(WORK_ROOT/'spm-cache'),'--config-path',str(WORK_ROOT/'config'),'--security-path',str(WORK_ROOT/'security'),'--manifest-cache','local','--force-resolved-versions','--skip-update']
        deps=list((WORK_ROOT/'build/checkouts').iterdir());assert len(deps)==1 and deps[0].name.lower()=='swiftsoup'
        dep=deps[0]
        a,_=run('worker-006-dependency-head',git_args(dep)+['rev-parse','HEAD'],5,env,monitor=monitor);assert a.decode().strip()==PIN
        a,_=run('worker-007-dependency-clean',git_args(dep)+['status','--porcelain=v1','--untracked-files=all'],5,env,monitor=monitor);assert a==b''
        leaf(dep/'Package.swift','4490fa0b80195045fbea15b1d903b37deb622e179a3b0025fb04e6c99b7cff29',761)
        source_check(package)
        record('DEPENDENCY-BEFORE.json',{'revision':PIN,'path':str(dep),'clean':True,'remoteProtocolsDisabled':True})
        prepare=[str(BIN/'swift'),'build','--build-system','swiftbuild','--target','NotesRichImportTests-test-runner']+opts+['--jobs','2','--enable-xctest','--disable-swift-testing']
        run('worker-007a-build-original-runner',prepare,max(1,left()-20),env,monitor=monitor)
        runner=leaf(WORK_ROOT/'build/out/Products/Debug-linux/NotesRichImportTests-test-runner',maximum=268435456)
        assert runner['uid']==999 and runner['mode'] & 0o100, 'Original runner is not an owned executable'
        record('RETAINED-BUILD-AFTER.json',{'runner':runner,'pif':leaf(WORK_ROOT/reuse['pif']['relative'],maximum=16777216),'testLibrary':leaf(WORK_ROOT/reuse['testLibrary']['relative'],maximum=268435456),'target':'NotesRichImportTests-test-runner'})
        result['originalRunnerPrepared']=True
        args=[str(BIN/'swift'),'test','--build-system','swiftbuild','--skip-build','--test-product','NotesRichImportTests']+opts+['--jobs','2','--enable-xctest','--disable-swift-testing']
        for selector in PLAN['selectors']:
            args+=['--filter','^'+re.escape(selector)+'$']
        result['testsDispatched']=True
        out,err=run('worker-008-eleven-integrated-tests',args,max(1,left()-20),env,monitor=monitor)
        text=out.decode('utf-8')+'\n'+err.decode('utf-8')
        observed=[]
        for label,event in re.findall(r"Test Case '([^']+)' (started|passed|failed|skipped)",text):
            observed.append({'label':label,'event':event})
        selected=[]
        for selector in PLAN['selectors']:
            target,tail=selector.split('.',1);cls,method=tail.split('/',1)
            labels={cls+'.'+method,target+'.'+cls+'.'+method}
            events=[r['event']for r in observed if r['label']in labels]
            assert events.count('started')==1 and events.count('passed')==1 and len(events)==2, 'Original method not exactly once PASS: '+selector+':'+str(events)
            selected.append({'selector':selector,'started':1,'passed':1,'failed':0})
        assert len(observed)==22 and len(selected)==11 and re.search(r'Executed 11 tests?, with 0 failures',text), 'Exact eleven-test execution summary missing or extra tests'
        record('ELEVEN-TEST-RESULTS.json',{'selectors':selected,'rawEvents':observed,'count':11,'failures':0})
        source_check(package,True);source_check(package)
        a,_=run('worker-009-dependency-head-after',git_args(dep)+['rev-parse','HEAD'],5,env,monitor=monitor);assert a.decode().strip()==PIN
        a,_=run('worker-010-dependency-clean-after',git_args(dep)+['status','--porcelain=v1','--untracked-files=all'],5,env,monitor=monitor);assert a==b''
        a,_=run('worker-011-source-clean-after',git_args(WORK)+['status','--porcelain=v1','--untracked-files=all'],5,env,monitor=monitor);assert a==b''
        assert runtime_check()==runtime_before
        for row in cache_rows:assert leaf(Path(row['original']['path']))==row['original']
        result.update(outcome='ELEVEN_INTEGRATED_REGRESSIONS_PASS',tests='PASS',testsExecuted=11,testFailures=0,sourceUnchanged=True,dependencyRevision=PIN,dependencyClean=True,runtimeUnchanged=True,retainedCacheUnchanged=True)
    except BaseException as e:
        result.update(error=type(e).__name__+': '+str(e)[:6000],traceback=traceback.format_exc(limit=8)[-8000:])
    finally:
        if prior_evidence is not None:
            try:
                prior_after=prior_evidence_check()
                record('PRIOR-EVIDENCE-AFTER.json',prior_after)
                assert prior_after==prior_evidence, 'Prior03/04 evidence identity or bytes changed'
                result['priorEvidenceUnchanged']=True
            except BaseException as preservation_error:
                result.update(outcome='FAILED',priorEvidenceUnchanged=False,priorEvidencePreservationError=type(preservation_error).__name__+': '+str(preservation_error)[:2000])
                if not result.get('error'):result['error']=result['priorEvidencePreservationError']
        if result.get('sourceTransitionBackups'):
            try:
                for backup in result['sourceTransitionBackups']:
                    leaf(ROOT/backup['path'],backup['sha256'],backup['bytes'])
                result['oldStagedSourceBackupsPreserved']=True
            except BaseException as backup_error:
                result.update(outcome='FAILED',oldStagedSourceBackupsPreserved=False,sourceBackupError=type(backup_error).__name__+': '+str(backup_error)[:2000])
                if not result.get('error'):result['error']=result['sourceBackupError']
        history.close()
        reaping=reap_all(min(END-15,time.time()+8))
        final_cgroup=cg_values(cg)
        events=dict(x.split() for x in final_cgroup['memory.events'].splitlines())
        if any(int(events.get(k,'0')) for k in ['oom','oom_kill','oom_group_kill']):
            result.update(outcome='FAILED',error='Owned service reported an OOM event; original test output retained')
        result.update(endedAt=NOW(),commands=COMMANDS,observedFamily=list(family.values()),familyLedgerIsSampled=True,reaping=reaping,finalCgroup=final_cgroup,allocatedBytes=footprint())
        result['workerClosureReady']=reaping['ECHILD']
        record('RESULT.worker.json',result)
        emit({'event':'WORKER_TERMINAL','outcome':result['outcome'],'error':result.get('error'),'at':NOW(),'reaping':reaping['ECHILD']})
    return 0 if result['outcome']=='ELEVEN_INTEGRATED_REGRESSIONS_PASS' and result['workerClosureReady'] else 1

def parse_show(data):
    return dict(x.split('=',1) for x in data.decode().splitlines() if '=' in x)

def duration_us(value):
    factors={'us':1,'ms':1000,'s':1000000,'min':60000000,'h':3600000000,'d':86400000000}
    parts=re.findall(r'(\d+(?:\.\d+)?)\s*(us|ms|min|s|h|d)',value)
    assert parts and ''.join(re.sub(r'\s+','',x+y)for x,y in parts)==re.sub(r'\s+','',value),'Unrecognized duration '+value
    return round(sum(float(n)*factors[u]for n,u in parts))

def show_unit(name,work=True):
    keys=['LoadState','Type','User','Group','MemoryMax','RuntimeMaxUSec','TimeoutStopUSec','KillMode','RemainAfterExit','Delegate','Restart','TasksMax','ActiveState','SubState','MainPID','ExecMainPID','ExecMainCode','ExecMainStatus','Result','ControlGroup','InvocationID','WorkingDirectory','ExecStart','LimitNPROC','LimitNPROCSoft','LimitNOFILE','LimitNOFILESoft','LimitAS','LimitASSoft','LimitSTACK','LimitSTACKSoft']
    a,b=run(name,['sudo','-n','/usr/bin/systemctl','show',UNIT,'--no-pager']+['--property='+k for k in keys],5,accept=(0,1),work=work)
    assert not b or b.decode().strip().startswith('Unit ')
    return parse_show(a)

def observer():
    subreaper()
    req=json.loads((ROOT/'PHYSICAL-REQUEST.json').read_bytes())
    cg=req['cgroup'];known={int(k):v for k,v in req['known'].items()}
    samples=[]
    for i in range(2):
        assert END-time.time() > (12 if i==0 else 6)
        unit=show_unit('physical-unit-sample-'+str(i+1),False)
        assert unit.get('LoadState')=='not-found' or unit.get('InvocationID')==req['unitInvocationID'],'Unit invocation identity changed'
        assert unit.get('LoadState')=='not-found' or unit.get('ActiveState') in ('inactive','failed') or (unit.get('ActiveState')=='active' and unit.get('SubState')=='exited'), 'Own unit is not terminal'
        assert unit.get('ControlGroup','') in ('',cg), 'Exact unit cgroup changed'
        values=cg_values(cg)
        if values['exists']:
            assert values['inode']==req['cgroupInode'],'Owned cgroup identity changed'
        matches=scoped_proc(cg,known)
        populated=None
        if values['exists']:
            populated=dict(x.split()for x in values['cgroup.events'].splitlines())['populated']
            assert populated in ('0','1')
        samples.append({'at':NOW(),'unitProperties':unit,'cgroupValues':values,'exactUnitAndKnownIdentities':matches,'liveEmpty':not values['exists'] or populated=='0' and not values['cgroup.procs'].strip()})
        if i==0:time.sleep(5)
    full=all(s['liveEmpty'] and not s['exactUnitAndKnownIdentities']for s in samples)
    reaping=reap_all(min(END-2,time.time()+1))
    full=full and reaping['ECHILD']
    obj={'schema':'NotebookRichImportCgroupPhysical.v1','outcome':'FULL_TEST_SERVICE_FAMILY_RETURN'if full else'HANDOFF_REQUIRED','samples':samples,'unit':UNIT,'cgroup':cg,'workerResultSHA256':req['workerResultSHA256'],'ownCommands':COMMANDS,'ownReaping':reaping,'accountingRescans':ACCOUNTING_RESCANS,'allocationAccountingIsSampled':True,'testsAcceptanceSeparate':True,'providerNaturalTerminalRequired':True,'observedAt':NOW()}
    emit(obj)
    return 0 if full else 1

def controller():
    assert os.getuid()==999 and socket.gethostname()=='development-server'
    inherited={k:list(resource.getrlimit(getattr(resource,k)))for k in ['RLIMIT_NPROC','RLIMIT_NOFILE','RLIMIT_AS','RLIMIT_STACK']}
    assert inherited==PLAN['parentLimits'], 'Parent administrative limits changed'
    subreaper()
    result={'schema':'NotebookRichImportIntegratedElevenTestController.v1','outcome':'FAILED','tests':'NOT_RUN','sourceCommit':SOURCE,'unit':UNIT,'serviceDispatched':False,'startedAt':NOW(),'workerResult':None}
    cg=None;cg_inode=None;unit_id=None;created=False;worker_result=None;terminal=None;full=False;physical=None
    emit({'event':'ENTRY','process':proc(os.getpid()),'at':NOW(),'deadline':END,'active':ACTIVE,'forecast':AD})
    try:
        record('FRESH-ADMINISTRATIVE-CAPACITY.json',administrative_capacity())
        resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        record('FRESH-ENTRY-CAPACITY.json',assert_capacity(True))
        # The preparatory read is immutable provenance; the same limits/capacity were rechecked above.
        from_preflight=json.loads((ROOT/'PREFLIGHT.json').read_bytes())
        assert from_preflight['taskCapacityPass']
        unit_before=show_unit('outer-001-unit-before')
        assert unit_before['LoadState']=='not-found','Unique unit already exists'
        for d in ['tmp','module-cache','spm-cache','config','security','source']:
            (ROOT/d).mkdir(mode=0o700)
        for name in ['SERVICE.stdout.log','SERVICE.stderr.log']:
            save(name,b'')
        runtime_seconds=int(min(540,left()-15));assert runtime_seconds>45
        props=['Type=exec','User=999','Group=1003','MemoryMax=2147483648','RuntimeMaxSec='+str(runtime_seconds)+'s','TimeoutStopSec=10s','KillMode=control-group','RemainAfterExit=yes','Delegate=no','Restart=no','TasksMax=256','WorkingDirectory='+str(ROOT),'LimitCORE=0','StandardOutput=append:'+str(ROOT/'SERVICE.stdout.log'),'StandardError=append:'+str(ROOT/'SERVICE.stderr.log')]
        for k,v in PLAN['parentLimits'].items():
            name={'RLIMIT_NPROC':'LimitNPROC','RLIMIT_NOFILE':'LimitNOFILE','RLIMIT_AS':'LimitAS','RLIMIT_STACK':'LimitSTACK'}[k]
            fmt=lambda x:'infinity'if x==resource.RLIM_INFINITY else str(x)
            props.append(name+'='+fmt(v[0])+':'+fmt(v[1]))
        argv=['sudo','-n','/usr/bin/systemd-run','--quiet','--unit='+UNIT]+['--property='+p for p in props]+['/usr/bin/python3','-B',str(ROOT/'CONTROL.py'),'worker']
        record('UNIT-CREATE-INTENT.json',{'argv':argv,'runtimeSeconds':runtime_seconds,'at':NOW(),'originalParentLimits':PLAN['parentLimits']})
        created=True
        run('outer-002-unit-create',argv,10)
        result['serviceDispatched']=True
        s=show_unit('outer-003-unit-properties')
        assert s['LoadState']=='loaded' and s['Type']=='exec' and s['User']=='999' and s['Group']=='1003'
        assert s['WorkingDirectory']==str(ROOT) and str(ROOT/'CONTROL.py')+' worker' in s['ExecStart'],'Exact own unit command differs'
        assert re.fullmatch('[0-9a-f]{32}',s['InvocationID'])
        unit_id=s['InvocationID']
        assert s['MemoryMax']=='2147483648' and duration_us(s['RuntimeMaxUSec'])==runtime_seconds*1000000 and duration_us(s['TimeoutStopUSec'])==10000000
        assert s['KillMode']=='control-group' and s['RemainAfterExit']=='yes' and s['Delegate']=='no' and s['Restart']=='no' and s['TasksMax']=='256'
        assert s['ActiveState']=='active' and s['SubState']=='running'
        cg=s['ControlGroup'];assert cg=='/system.slice/'+UNIT
        wait_end=min(ACTIVE,time.time()+10)
        while not (ROOT/'WORKER-ENTRY.ready').exists():
            assert time.time()<wait_end,'Worker entry not published'
            time.sleep(.05)
        worker_entry=json.loads((ROOT/'WORKER-ENTRY.json').read_bytes())
        cg_inode=worker_entry['cgroupValues']['inode']
        assert cg_values(cg)['inode']==cg_inode
        assert worker_entry['cgroup']==cg and worker_entry['beforeFirstChild'] and worker_entry['limits']==PLAN['parentLimits']
        assert int(s['MainPID'])==worker_entry['process']['pid']
        KNOWN[worker_entry['process']['pid']]=worker_entry['process']
        record('UNIT-PROPERTIES-VERIFIED.json',s)
        record('UNIT-ADMITTED.json',{'at':NOW(),'cgroup':cg,'workerPID':worker_entry['process']['pid'],'controllerSHA256':AD['controllerSHA256']})
        save('UNIT-ADMITTED.ready',b'')
        emit({'event':'SERVICE_ADMITTED','at':NOW(),'unit':UNIT,'cgroup':cg,'worker':worker_entry['process'],'runtimeSeconds':runtime_seconds})
        tick=0;family={};history=(ROOT/'OUTSIDE-FAMILY.jsonl').open('xb',buffering=0)
        try:
            while True:
                assert left()>0
                rows=scoped_proc(cg)
                for r in rows:family[(r['pid'],r['birthTicks'])]=r;KNOWN[r['pid']]=r
                values=cg_values(cg)
                b=(json.dumps({'at':NOW(),'processes':rows,'cgroup':values,'outsideMemory':outside_memory(cg)},sort_keys=True)+'\n').encode()
                assert history.tell()+len(b)<8*1024*1024
                history.write(b)
                assert footprint()<CAP-RESERVE
                assert all((ROOT/n).stat().st_size<=LOG_CAP for n in ['SERVICE.stdout.log','SERVICE.stderr.log'])
                assert_capacity(False)
                if (ROOT/'RESULT.worker.json').exists() and not rows:
                    break
                if tick and tick%16==0:
                    current=show_unit('outer-progress-unit-'+str(tick))
                    assert current.get('InvocationID')==unit_id,'Owned unit invocation changed'
                    if current.get('ActiveState') in ('failed','inactive') or current.get('SubState')=='exited':
                        assert (ROOT/'RESULT.worker.json').exists(),'Service terminated before publishing worker result'
                if tick%40==0:emit({'event':'PROGRESS','at':NOW(),'serviceProcesses':len(rows),'allocatedBytes':footprint(),'memory':values.get('memory.current')})
                tick+=1;time.sleep(.25)
        finally:history.close()
        terminal=show_unit('outer-004-unit-terminal',False)
        assert terminal.get('InvocationID')==unit_id
        assert terminal['ActiveState']=='active' and terminal['SubState']=='exited' or terminal['ActiveState']=='failed', 'No actual service terminal'
        worker_meta,worker_raw=leaf(ROOT/'RESULT.worker.json',maximum=LOG_CAP,raw=True)
        worker_result=json.loads(worker_raw)
        record('RESULT.worker.custody.json',worker_meta)
        result['workerResult']=worker_result
        result['tests']=worker_result['tests']
        result['observedFamily']=list(family.values())
        result['familyLedgerIsSampled']=True
        record('UNIT-TERMINAL.json',terminal)
        assert int(terminal['ExecMainCode'])==1,'Service main was not naturally exited'
        assert int(terminal['ExecMainStatus']) in (0,1)
        result['serviceExitCode']=int(terminal['ExecMainStatus'])
    except BaseException as e:
        result.update(error=type(e).__name__+': '+str(e)[:6000],traceback=traceback.format_exc(limit=8)[-8000:])
    finally:
        if created and (worker_result is None or terminal is None):
            try:
                s=show_unit('outer-failure-unit-state',False)
                assert unit_id is not None and s.get('InvocationID')==unit_id,'Cannot stop an unqualified unit identity'
                if s.get('ControlGroup'):
                    cg=s['ControlGroup'];assert cg=='/system.slice/'+UNIT
                    values=cg_values(cg)
                    if values['exists']:cg_inode=values['inode']
                if s.get('LoadState')=='loaded':run('outer-failure-stop-own-unit',['sudo','-n','/usr/bin/systemctl','stop',UNIT],min(12,left(False)-8),work=False)
            except BaseException as e:result['stopError']=type(e).__name__+': '+str(e)
    try:
        if cg is not None:
            wm=leaf(ROOT/'RESULT.worker.json',maximum=LOG_CAP) if (ROOT/'RESULT.worker.json').exists() else None
            record('PHYSICAL-REQUEST.json',{'cgroup':cg,'cgroupInode':cg_inode,'unitInvocationID':unit_id,'known':KNOWN,'workerResultSHA256':wm['sha256']if wm else None,'deadline':END})
            raw,err=run('outer-005-independent-physical',['/usr/bin/python3','-B',str(ROOT/'CONTROL.py'),'observer'],min(22,left(False)-22),work=False,monitor=lambda:outside_memory(cg))
            physical=json.loads(raw);assert not err and physical['outcome']=='FULL_TEST_SERVICE_FAMILY_RETURN'
            save('PHYSICAL.raw.json',raw)
            s=show_unit('outer-006-own-unit-before-stop',False)
            assert s.get('LoadState')=='not-found' or s.get('InvocationID')==unit_id
            if s.get('LoadState')=='loaded':run('outer-007-stop-empty-own-unit',['sudo','-n','/usr/bin/systemctl','stop',UNIT],10,work=False)
            after=show_unit('outer-008-own-unit-after-stop',False)
            assert after.get('LoadState')=='not-found' or after.get('ActiveState') in ('inactive','failed')
            reaping=reap_all(min(END-2,time.time()+3))
            assert reaping['ECHILD'],'Unreaped outer children'
            remaining=scoped_proc(cg,KNOWN,True)
            assert not remaining,'Owned scope remained after unit stop'
            full=True
            record('UNIT-AFTER-STOP.json',{'properties':after,'remaining':remaining,'reaping':reaping,'at':NOW()})
        else:
            reaping=reap_all(min(END-2,time.time()+3));assert reaping['ECHILD']
            assert not scoped_proc(None,KNOWN,True)
            physical={'outcome':'HANDOFF_REQUIRED' if created else 'FULL_PRE_SERVICE_RETURN','serviceWasCreated':None if created else False,'serviceCreationAttempted':created,'reaping':reaping,'at':NOW()}
            full=not created
    except BaseException as e:
        result['physicalError']=type(e).__name__+': '+str(e)[:4000]
    result.update(endedAt=NOW(),commands=COMMANDS,knownProcessIdentities=list(KNOWN.values()),physicalFull=full,allocatedBytes=footprint())
    passed=full and worker_result is not None and worker_result['outcome']=='ELEVEN_INTEGRATED_REGRESSIONS_PASS' and result.get('serviceExitCode')==0
    if passed:result['outcome']='ELEVEN_INTEGRATED_REGRESSIONS_PASS'
    result_sha=record('RESULT.json',result)
    closure={'schema':'NotebookRichImportIntegratedElevenTestClosure.v1','outcome':'FULL_SERVICE_AND_CONTROLLER_CHILD_RETURN'if full else'HANDOFF_REQUIRED','physical':physical,'unit':UNIT,'resultSHA256':result_sha,'providerNaturalTerminalRequired':True,'controllerPID':os.getpid(),'retainedBytesNotFreed':True,'allocatedBytes':footprint(),'at':NOW()}
    closure_sha=record('PHYSICAL-CLOSURE.json',closure)
    emit({'event':'TERMINAL','outcome':result['outcome'],'tests':result['tests'],'resultSHA256':result_sha,'closureSHA256':closure_sha,'closure':closure['outcome'],'allocatedBytes':footprint(),'error':result.get('error') or (worker_result or {}).get('error'),'at':NOW()})
    return 0 if passed else 1

assert socket.gethostname()=='development-server' and time.time()<END
assert leaf(ROOT/'CONTROL.py',AD['controllerSHA256'])['uid']==999
leaf(ROOT/'PLAN.json',AD['planSHA256'])
leaf(ROOT/'PREFLIGHT.json',AD['preflightSHA256'])
if ROLE=='worker':sys.exit(worker())
if ROLE=='observer':sys.exit(observer())
assert ROLE=='controller'
sys.exit(controller())
