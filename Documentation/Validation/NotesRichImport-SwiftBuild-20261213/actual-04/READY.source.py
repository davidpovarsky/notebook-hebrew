import sys
sys.dont_write_bytecode=True
import os,json,time,resource,hashlib,datetime,shutil,socket,grp,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-04')
NOW=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
started=time.time()
PEER_JOIN=json.loads("{\"sourceReviewCommit\":\"f9cd1a7704e8b92d7bb6f35baab0aed8b97ac7bc\",\"metadataErratumCommit\":\"c8d7fac9c2dea8a066908d9173bc4fd8b387b253\",\"rootLatestNotice\":\"Shortcuts de3520a870e8473b9109a83496222e80 at09:16:44; Nadav e4468fe1 at09:14:38\",\"OS\":{\"ram\":1610612736,\"disk\":4294967296},\"ordinary\":{\"ram\":536870912,\"disk\":134217728},\"own\":{\"ram\":2415919104,\"newBytes\":1073741824},\"Nadav\":{\"ram\":1610612736,\"newBytes\":1073741824,\"status\":\"Finite source copy notice retained pending real return\"},\"Shortcuts\":{\"ram\":2147483648,\"newBytes\":2147483648,\"status\":\"Conservative serial max; actual TS source256MiB/80MiB notice, later2GiB/2GiB phase unentered\"},\"Yonatan\":{\"ram\":536870912,\"newBytes\":67108864,\"status\":\"Separate forecast retained\"},\"old902\":{\"ram\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"returned\":{\"CoreAST\":\"de8f215c09:13:51\",\"Transit\":\"9437974d09:11:16\",\"oldNadav\":\"Prior scopes returned; not double charged\"},\"requiredRAM\":9126805504,\"requiredDisk\":8808038400,\"runtimeAdmitted\":false}")
raw=(ROOT/'PLAN.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8e198feb114c27cc9713b0ac3380a5e9cac29f66a78dd1416088af8ca687f189'
PLAN=json.loads(raw)
assert hashlib.sha256((ROOT/'CONTROL.py').read_bytes()).hexdigest()=='dc4e6ac2d9659b352ef416603aba84883fa324fde7eaff16c8d9a494b39769ae'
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
assert mem>=9126805504 and disk>=8808038400,('Fresh conservative fit refused',mem,disk)
assert not (ROOT/'ADMISSION.json').exists(),'One-use admission already exists'
t=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
print(json.dumps(dict(outcome='READY_FRESH_FIT',at=NOW(),peerJoin=PEER_JOIN,pid=os.getpid(),pgid=os.getpgrp(),birthTicks=int(t[19]),memAvailable=mem,freeDisk=disk,requiredRAM=9126805504,requiredDisk=8808038400,administrative=row,children=0,filesWritten=0,unitOrTestStarted=False,elapsed=time.time()-started),sort_keys=True),flush=True)
