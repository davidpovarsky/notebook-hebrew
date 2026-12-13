"""NEW narrow packet endpoint; PARAMS is supplied by the admitted finite relay."""
import os,sys,json,pathlib,hashlib,time,signal,socket,stat,datetime
P=ROOT_FILL_PARAMS
assert os.getuid()==501 and P['role'] in ('send','receive')
assert socket.gethostname()==P['hostname']
if os.getpgrp()!=os.getpid():
    os.setsid()
def expired(*_):
    raise TimeoutError('Original stream work deadline reached')
signal.signal(signal.SIGALRM,expired)
left=P['workDeadlineEpoch']-time.time()
assert left>0
signal.setitimer(signal.ITIMER_REAL,left)
path=pathlib.Path(P['path'])
root=path.parent if P['role']=='send' else path.parent.parent
assert root.is_dir() and not root.is_symlink() and root.stat().st_uid==501
proof=root/('STREAM-SEND-01.json' if P['role']=='send' else 'STREAM-RECEIVE-01.json')
assert not os.path.lexists(proof)
record={'role':P['role'],'pid':os.getpid(),'pgid':os.getpgrp(),'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'path':str(path),'bytes':P['bytes'],'sha256':P['sha256'],'outcome':'FAILED_OR_UNCERTAIN','sourceWrites':False}
with proof.open('x') as f:json.dump(record,f);f.write('\n')
print(json.dumps({'phase':'STREAM_ENDPOINT','role':P['role'],'pid':os.getpid(),'pgid':os.getpgrp(),'proofPath':str(proof)}),file=sys.stderr,flush=True)
count=0
try:
    if P['role']=='send':
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd,'rb',buffering=0) as f:
            before=os.fstat(f.fileno())
            assert stat.S_ISREG(before.st_mode) and before.st_uid==501 and before.st_size==P['bytes']
            h=hashlib.sha256()
            while True:
                chunk=f.read(1048576)
                if not chunk:break
                h.update(chunk)
            assert h.hexdigest()==P['sha256']
            f.seek(0)
            h=hashlib.sha256()
            while True:
                chunk=f.read(1048576)
                if not chunk:break
                h.update(chunk);count+=len(chunk)
                view=memoryview(chunk)
                while view:
                    n=os.write(sys.stdout.fileno(),view);view=view[n:]
            after=os.fstat(f.fileno())
            assert count==P['bytes'] and h.hexdigest()==P['sha256']
            assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_mode)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode)
    else:
        assert path.parent.is_dir() and not path.parent.is_symlink() and path.parent.stat().st_uid==501
        assert not os.path.lexists(path)
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb',buffering=0) as f:
            print(json.dumps({'phase':'READY_FOR_EXACT_PACKET','bytes':P['bytes'],'pid':os.getpid(),'pgid':os.getpgrp()}),flush=True)
            h=hashlib.sha256()
            while True:
                chunk=os.read(sys.stdin.fileno(),min(1048576,P['bytes']-count+1))
                if not chunk:break
                count+=len(chunk);assert count<=P['bytes']
                h.update(chunk)
                view=memoryview(chunk)
                while view:
                    n=f.write(view);view=view[n:]
            f.flush();os.fsync(f.fileno())
        assert count==P['bytes'] and h.hexdigest()==P['sha256']
    record.update(outcome='PASS',actualBytes=count,actualSHA256=h.hexdigest())
except BaseException as exc:
    record.update(error=type(exc).__name__+': '+str(exc),actualBytes=count)
finally:
    record['endedAtUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    # Only this endpoint's newly created proof is finalized; packet/source is never retried.
    proof.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),file=sys.stderr,flush=True)
    if P['role']=='receive':
        print(json.dumps({'phase':'PACKET_RECEIVED','outcome':record['outcome'],'bytes':count,'sha256':record.get('actualSHA256')}),flush=True)
    signal.setitimer(signal.ITIMER_REAL,0)
sys.exit(0 if record['outcome']=='PASS' else 1)
