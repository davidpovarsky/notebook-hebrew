import sys
sys.dont_write_bytecode=True
import os,json,time,resource,hashlib,datetime,shutil,socket,grp,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-03')
NOW=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
started=time.time()
raw=(ROOT/'PLAN.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='0d21209102fc04ccf41b57ca5c7d5878a683802555253277f30f3a7c134189d3'
PLAN=json.loads(raw)
assert hashlib.sha256((ROOT/'CONTROL.py').read_bytes()).hexdigest()=='5e3f1d31f2548d27dbd6f337f8c528ffbe6e7c4a33a4e6b85359c26a84344f84'
assert socket.gethostname()=='development-server' and os.getuid()==999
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

row=administrative_capacity()
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
fields=dict(x.split(':',1) for x in Path('/proc/meminfo').read_text().splitlines())
mem=int(fields['MemAvailable'].split()[0])*1024;disk=shutil.disk_usage(ROOT).free
assert mem>=9529458688 and disk>=7876902912,('Fresh conservative fit refused',mem,disk)
assert not (ROOT/'ADMISSION.json').exists(),'One-use admission already exists'
t=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
print(json.dumps(dict(outcome='READY_FRESH_FIT',at=NOW(),pid=os.getpid(),pgid=os.getpgrp(),birthTicks=int(t[19]),memAvailable=mem,freeDisk=disk,requiredRAM=9529458688,requiredDisk=7876902912,administrative=row,children=0,filesWritten=0,unitOrTestStarted=False,elapsed=time.time()-started),sort_keys=True),flush=True)
