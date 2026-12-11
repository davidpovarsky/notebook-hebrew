"""Reconcile prior completed copies and copy only absent exact pinned directories."""
from pathlib import Path
import datetime,fcntl,hashlib,json,os,resource,socket,stat,subprocess,time,traceback,signal
ROOT=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-stage-01")
FIRST=ROOT/"STAGE-RESULT.json";SOURCE=ROOT/"SOURCE-MANIFEST.json";OUT=ROOT/"CONTINUE-02.json"
assert not OUT.exists(),"Existing continuation result must be reconciled, never replayed"
assert hashlib.sha256(FIRST.read_bytes()).hexdigest()=="a026239596b3f0fb8e39c6a0d13fa0c3c73919a111ee137d96d7da9935abd4c3"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=="7d2ed70d02f3e3d7dde447265563c73aefe4c76be724523b7191e2d3ec495c39"
first=json.loads(FIRST.read_text());original=json.loads(SOURCE.read_text())
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
START=time.monotonic();DEADLINE=START+54
result={"state":"RECONCILING","owner":"/root/asana_quality_storage","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"initialResultSHA256":hashlib.sha256(FIRST.read_bytes()).hexdigest(),"initialSourceManifestSHA256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),"copies":[],"retainedPreviouslyVerifiedCount":len(first["completedCopies"]),"newDiskUpperBoundAcrossAllStagesBytes":134217728,"wallBoundSeconds":60,"ramForecastBytes":268435456,"compilerDispatched":False,"simulatorDispatched":False,"metadataRewrites":[]}
lock=None
def clock():
    r=DEADLINE-time.monotonic()
    if r<=0:raise TimeoutError("Continuation operation deadline exhausted")
    return r
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while True:
            clock();v=f.read(1024*1024)
            if not v:break
            h.update(v)
    return h.hexdigest()
def tree(base):
    a=[]
    for p in sorted([base]+list(base.rglob("*"))):
        clock();s=p.lstat();r={"path":str(p.relative_to(base)),"mode":oct(stat.S_IMODE(s.st_mode)),"inode":s.st_ino,"device":s.st_dev,"allocatedBytes":s.st_blocks*512}
        if stat.S_ISLNK(s.st_mode):r.update(kind="link",target=os.readlink(p))
        elif stat.S_ISREG(s.st_mode):r.update(kind="file",bytes=s.st_size,sha256=digest(p))
        elif stat.S_ISDIR(s.st_mode):r.update(kind="directory")
        else:raise RuntimeError("Unsupported source object")
        a.append(r)
    return a
def values(rows):return [{k:v for k,v in x.items() if k not in ["inode","device","allocatedBytes"]} for x in rows]
def save():OUT.write_text(json.dumps(result,indent=2)+"\n")
try:
    assert socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae" and os.getuid()==501
    assert len(original)==15 and first["sourceAllocatedBytes"]==67784704
    lock=Path(first["workspaceLock"]).open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    known={x["destination"] for x in first["completedCopies"]}
    assert len(known)==6 and first["metadataRewrites"]==[]
    result["controllerPID"]=os.getpid();save()
    for index,source in enumerate(original):
        target=Path(source["destination"]);origin=Path(source["source"])
        if str(target) in known:
            assert target.is_dir()
            continue
        if clock()<8:
            result.update(state="BOUNDED_CONTINUATION_REQUIRED",nextIndex=index)
            break
        existed=target.exists()
        if not existed:
            fresh=tree(origin)
            assert fresh==source["entries"],"Foreign source changed since frozen copy manifest"
            assert origin.stat().st_dev==target.parent.stat().st_dev
            p=subprocess.Popen(["/bin/cp","-cRp",str(origin),str(target)],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
            result["lastCopyDispatch"]={"source":str(origin),"destination":str(target),"pid":p.pid,"pgid":p.pid};save()
            try:
                stdout,stderr=p.communicate(timeout=min(6,clock()))
            except BaseException:
                if p.poll() is None:
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    try:p.wait(timeout=max(.01,min(1,DEADLINE-time.monotonic())))
                    except subprocess.TimeoutExpired:result["unobservedCopyClosure"]={"pid":p.pid,"pgid":p.pid}
                raise
            assert p.returncode==0,stderr.decode(errors="replace")
        copied=tree(target)
        assert values(copied)==values(source["entries"]),("Target differs from original",str(target))
        old={x["path"]:x for x in source["entries"]}
        assert all(x["inode"]!=old[x["path"]]["inode"] for x in copied if x["kind"]=="file")
        result["copies"].append({"index":index,"source":str(origin),"destination":str(target),"copied":not existed,"existingUnverifiedCopyReconciled":existed,"entryCount":len(copied),"bytesModesLinksMatched":True,"independentRegularFileInodes":True})
        save()
    else:result["state"]="ALL_FIFTEEN_COPIES_VERIFIED_METADATA_RELOCATION_PENDING"
except BaseException as exc:
    result.update(state="FAILED_RECONCILE_DO_NOT_REPLAY",error=str(exc),traceback=traceback.format_exc())
finally:
    if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-START,selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,childMaxRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    save()
    print(json.dumps({k:v for k,v in result.items() if k!="traceback"}))
