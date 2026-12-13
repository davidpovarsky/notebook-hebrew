import os,json,time,stat,errno,hashlib,ast,tempfile,resource,signal,datetime,shutil,types
from pathlib import Path
SRC="ACCOUNTING_RESCANS = []\n\ndef footprint():\n    cutoff = time.monotonic() + min(1.0, max(0.0, END - time.time()))\n    mutable = ROOT / 'build/out'\n    def check_time():\n        assert time.monotonic() < cutoff and time.time() < END, 'Complete allocation accounting deadline exhausted'\n    def walk_error(error):\n        raise error\n    for attempt in range(1, 4):\n        total = 0\n        try:\n            check_time()\n            for path, dirs, names in os.walk(ROOT, followlinks=False, onerror=walk_error):\n                check_time()\n                total += os.lstat(path).st_blocks * 512\n                for name in names + dirs:\n                    check_time()\n                    s = os.lstat(Path(path) / name)\n                    if not stat.S_ISDIR(s.st_mode):\n                        total += s.st_blocks * 512\n            check_time()\n            return total\n        except FileNotFoundError as error:\n            missing = Path(error.filename) if isinstance(error.filename, str) else None\n            if error.errno != errno.ENOENT or missing is None or not missing.is_absolute():\n                raise\n            try:\n                relative = missing.relative_to(mutable)\n            except ValueError:\n                raise error\n            if '..' in relative.parts:\n                raise error\n            event = {'event':'ACCOUNTING_RESCAN','role':ROLE,'at':NOW(),'attempt':attempt,'errno':error.errno,'path':str(missing),'partialBytesDiscarded':total,'completePassRequired':True,'accountingIsSampledNotAtomic':True}\n            assert len(ACCOUNTING_RESCANS) < 32 and len((json.dumps(event, sort_keys=True)+'\\n').encode()) <= 1024, 'Allocation accounting retry metadata bound exhausted'\n            ACCOUNTING_RESCANS.append(event)\n            if ROLE != 'observer':\n                emit(event)\n            if attempt == 3 or time.monotonic() >= cutoff or time.time() >= END:\n                raise RuntimeError('Complete allocation accounting unavailable after bounded transient disappearance') from error\n    raise RuntimeError('Complete allocation accounting unavailable')\n"
assert hashlib.sha256(SRC.encode()).hexdigest()=='c63f4bb38685e2fbd0a473a6e233e77ba13b17418a958a394a3e44b5a36279a8'
assert os.getuid()==999
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
resource.setrlimit(resource.RLIMIT_CPU,(2,3))
resource.setrlimit(resource.RLIMIT_NPROC,(0,0))
resource.setrlimit(resource.RLIMIT_FSIZE,(262144,262144))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
signal.alarm(5)
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
phase_end=time.time()+5
tree=ast.parse(SRC)
assert len(tree.body)==2 and isinstance(tree.body[0],ast.Assign) and isinstance(tree.body[1],ast.FunctionDef) and tree.body[1].name=='footprint'
code=compile(tree,'<exact-accounting-c63f4bb3>','exec')
base=Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd')
mem=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
disk=shutil.disk_usage(base).free
assert mem>=7247757312 and disk>=7876902912, 'Fresh source-check capacity refusal'
proc=Path('/proc/self/stat').read_text()
birth=int(proc[proc.rindex(')')+2:].split()[19])
def usage(root):
    total=0
    for p,ds,fs in os.walk(root,followlinks=False,onerror=lambda e:(_ for _ in ()).throw(e)):
        total+=os.lstat(p).st_blocks*512
        for n in fs+ds:
            s=os.lstat(Path(p)/n)
            if not stat.S_ISDIR(s.st_mode):total+=s.st_blocks*512
    return total
results=[]
peak_alloc=0
assert shutil.disk_usage('/tmp').free>=68157440, 'Private temporary source-check space refusal'
print(json.dumps({'event':'SOURCECHECK_ENTRY','pid':os.getpid(),'pgid':os.getpgrp(),'birthTicks':birth,'uid':os.getuid(),'functionSHA256':'c63f4bb38685e2fbd0a473a6e233e77ba13b17418a958a394a3e44b5a36279a8','privateFixtureBase':'/tmp','childrenAllowed':0}),flush=True)
with tempfile.TemporaryDirectory(prefix='notebook-accounting03-source-',dir='/tmp') as top:
    top=Path(top)
    for label,kind,role in [('complete_restart','once','controller'),('observer_single_json','once','observer'),('immutable_ENOENT_fatal','outside','controller'),('EACCES_fatal','denied','controller'),('retry_exhaustion_fatal','persistent','controller')]:
        root=top/label
        out=root/'build/out'
        out.mkdir(parents=True)
        (root/'source').mkdir()
        (root/'stable.dat').write_bytes(b's'*4096)
        target=(root/'source/immutable.tmp') if kind=='outside' else out/'transient.swiftdeps.tmp'
        target.write_bytes(b't'*4096)
        seen={'targetCalls':0}
        emitted=[]
        def checked_lstat(path):
            p=Path(path)
            if p==target:
                seen['targetCalls']+=1
                if kind=='once' and seen['targetCalls']==1:
                    target.unlink()
                    (out/'completed.swiftdeps').write_bytes(b'c'*8192)
                    raise FileNotFoundError(errno.ENOENT,'controlled vanished entry',str(target))
                if kind=='outside':
                    target.unlink()
                    raise FileNotFoundError(errno.ENOENT,'controlled immutable entry refusal',str(target))
                if kind=='denied':
                    raise PermissionError(errno.EACCES,'controlled permission refusal',str(target))
                if kind=='persistent':
                    raise FileNotFoundError(errno.ENOENT,'controlled persistent disappearance',str(target))
            return os.lstat(path)
        proxy=types.SimpleNamespace(walk=os.walk,lstat=checked_lstat)
        ns={'os':proxy,'json':json,'time':time,'stat':stat,'errno':errno,'Path':Path,'ROOT':root,'END':phase_end,'ROLE':role,'NOW':lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(),'emit':emitted.append}
        exec(code,ns)
        count=None
        error=None
        try:count=ns['footprint']()
        except Exception as exc:error=exc
        events=ns['ACCOUNTING_RESCANS']
        if kind=='once':
            assert error is None and count==usage(root) and len(events)==1
            assert events[0]['partialBytesDiscarded']>0 and events[0]['completePassRequired'] is True
            assert len(emitted)==(0 if role=='observer' else 1)
        elif kind=='outside':
            assert isinstance(error,FileNotFoundError) and error.errno==errno.ENOENT and seen['targetCalls']==1 and not events and count is None
        elif kind=='denied':
            assert isinstance(error,PermissionError) and error.errno==errno.EACCES and seen['targetCalls']==1 and not events and count is None
        else:
            assert isinstance(error,RuntimeError) and 'bounded transient disappearance' in str(error) and seen['targetCalls']==3 and len(events)==3 and count is None
        peak_alloc=max(peak_alloc,usage(top))
        assert peak_alloc<1048576
        results.append({'case':label,'pass':True,'returnedAllocatedBytes':count,'expectedError':type(error).__name__ if error else None,'accountingRescans':len(events),'emittedEvents':len(emitted),'targetLstats':seen['targetCalls']})
    retained_path=str(top)
assert not Path(retained_path).exists()
signal.alarm(0)
print(json.dumps({'schema':'NotebookAccountingSourceFaultCheck.v1','sourceCommit':'5622a787b6281f0fbfcd3b7f6bd4c7715cd4e878','functionSHA256':'c63f4bb38685e2fbd0a473a6e233e77ba13b17418a958a394a3e44b5a36279a8','startedAt':started,'endedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'process':{'pid':os.getpid(),'pgid':os.getpgrp(),'birthTicks':birth,'uid':os.getuid()},'limits':{'wallSeconds':5,'addressSpaceBytes':134217728,'newBytesCap':1048576,'NPROC':0},'freshCapacity':{'availableRAM':mem,'freeDisk':disk,'requiredRAM':7247757312,'requiredDisk':7876902912},'cases':results,'peakOwnedAllocatedBytes':peak_alloc,'retainedTemporaryBytes':0,'maxRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,'childrenSpawned':0,'serviceOrCompilerExecuted':False,'productTestsExecuted':0,'ownTemporaryCleanup':True},sort_keys=True))
