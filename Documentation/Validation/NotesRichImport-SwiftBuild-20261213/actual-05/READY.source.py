import sys
sys.dont_write_bytecode=True
import os,json,time,resource,hashlib,datetime,shutil,socket,grp,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-05')
NOW=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
started=time.time()
PEER_JOIN=json.loads("{\"sourceReviewCommit\":\"a21d1742d2a702e7742c02d21e9ca667a77bc6d0\",\"rootLatestNotice\":\"Root09:55; Shortcuts743f2e85 actual09:50:31; NadavDocs883dea7e actual09:52:31\",\"OS\":{\"ram\":1610612736,\"disk\":4294967296},\"ordinary\":{\"ram\":536870912,\"disk\":134217728},\"own\":{\"ram\":2415919104,\"newBytes\":1073741824},\"Shortcuts\":{\"ram\":2415919104,\"newBytes\":2164260864,\"status\":\"Actual original execution entered09:50:31; no return held\"},\"NadavDocs\":{\"ram\":536870912,\"newBytes\":268435456,\"status\":\"Distinct Docs baseline source phase entered09:52:31; no return held; original120s does not imply return\"},\"Yonatan\":{\"ram\":536870912,\"newBytes\":67108864,\"status\":\"Next serial proof archive forecast unentered; prior finalS .5/256 returned09:44:39\"},\"old902\":{\"ram\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"returned\":{\"NadavPrior\":\"Runtime1.5/1 and helper.25/4 returned09:35/09:40; distinct from Docs phase\",\"CoreAST\":\"Qualified prior return\",\"Transit\":\"Qualified prior return\",\"actual04\":\"Root accepted33-check exact prospective return09:40:15;125939712B retained\"},\"peerRAMBytes\":3758096384,\"peerDiskBytes\":2516582400,\"requiredRAM\":8321499136,\"requiredDisk\":8019509248,\"runtimeAdmitted\":false}")
raw=(ROOT/'PLAN.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d66fd1d9c482a909b818046e74149e310a1cd151226d373f89f629d0332c0183'
PLAN=json.loads(raw)
assert hashlib.sha256((ROOT/'CONTROL.py').read_bytes()).hexdigest()=='2194ef41664d06bde1d05473d2a43a6b31a42cf5a8f2f525d56806385dccc8ff'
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
assert mem>=8321499136 and disk>=8019509248,('Fresh conservative fit refused',mem,disk)
assert not (ROOT/'ADMISSION.json').exists(),'One-use admission already exists'
t=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
print(json.dumps(dict(outcome='READY_FRESH_FIT',at=NOW(),peerJoin=PEER_JOIN,pid=os.getpid(),pgid=os.getpgrp(),birthTicks=int(t[19]),memAvailable=mem,freeDisk=disk,requiredRAM=8321499136,requiredDisk=8019509248,administrative=row,children=0,filesWritten=0,unitOrTestStarted=False,elapsed=time.time()-started),sort_keys=True),flush=True)
