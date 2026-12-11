"""Stage only five exact Git pins into independent managed-cache paths; never compile."""
from pathlib import Path
import datetime,fcntl,hashlib,json,os,plistlib,resource,signal,socket,stat,subprocess,time,traceback
ROOT=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
OUT=ROOT/"recovery-3ffe18bd/ios-cache-stage-01"
ORIGIN=Path("/Users/m1/caches/managed/sources/91db0a2c7ff408daa5c8f9bd")
OLDPACK=Path("/Users/m1/caches/managed/packages/0d8553e3f611e977a72ded6a")
TARGET=Path("/Users/m1/caches/managed/sources/8e53126f8ff60a0ba4da64cf")
NEWPACK=Path("/Users/m1/caches/managed/packages/7395facf8adaf75d2e6598e8")
PINS=[
("iTorahShortcutsKit","iTorahShortcutsKit-66b07a33","927141c25475f99a0f2a5e1b4e2318005bc99fa1"),
("SwiftSoup","SwiftSoup-04d4e63a","8397a860c6955924b584c50c5265c6aac0970015"),
("elk-swift","elk-swift-c0e11bee","32f8042e3509a4819f00ff9cd46e829ec2b26da0"),
("SwiftMath","SwiftMath-843ed1ef","fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7"),
("beautiful-mermaid-swift","beautiful-mermaid-swift-b33dfee2","6a23a29e91af8f5b3e9fc09945332ca193bd69ec")]
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
START=time.monotonic();DEADLINE=START+54
LIMIT=128*1024**2
result={"owner":"/root/asana_quality_storage","sourceSHA":"f0b1de974750e5430bdfc747a3568e60aaba4f57","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"state":"NOT_STARTED","authorization":"Root bounded staging <=128MiB new / 0.25GiB RAM / 60s; exact five pins only; no compiler/simulator/foreign writes","copyMethod":"same-volume APFS cp -cRp, independent inodes","targets":[str(TARGET),str(NEWPACK)],"newDiskUpperBoundBytes":LIMIT,"ramForecastBytes":256*1024**2,"wallBoundSeconds":60,"productOrWorkspaceStateCopied":False,"completedCopies":[],"metadataRewrites":[]}
lock=None
def clock():
    remaining=DEADLINE-time.monotonic()
    if remaining<=0:raise TimeoutError("Staging operation deadline exhausted")
    return remaining
def run(argv,cap=4):
    seconds=min(cap,clock())
    p=subprocess.Popen(argv,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    try:out,err=p.communicate(timeout=seconds)
    except BaseException:
        if p.poll() is None:
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:p.wait(timeout=max(.01,min(1,DEADLINE-time.monotonic())))
            except subprocess.TimeoutExpired:result["childClosureUnobserved"]={"pid":p.pid,"pgid":p.pid}
        raise
    if p.returncode:raise RuntimeError("Command failed: "+repr(argv)+" "+err.decode(errors="replace")[:500])
    return out
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        while True:
            clock()
            block=f.read(1024*1024)
            if not block:break
            h.update(block)
    return h.hexdigest()
def tree(base):
    rows=[]
    for p in sorted([base]+list(base.rglob("*"))):
        clock();s=p.lstat()
        row={"path":str(p.relative_to(base)),"mode":oct(stat.S_IMODE(s.st_mode)),"device":s.st_dev,"inode":s.st_ino,"allocatedBytes":s.st_blocks*512}
        if stat.S_ISLNK(s.st_mode):row.update(kind="link",target=os.readlink(p))
        elif stat.S_ISREG(s.st_mode):row.update(kind="file",bytes=s.st_size,sha256=digest(p))
        elif stat.S_ISDIR(s.st_mode):row.update(kind="directory")
        else:raise RuntimeError("Unsupported source object: "+str(p))
        rows.append(row)
    return rows
def content(rows):
    return [{k:v for k,v in r.items() if k not in ["device","inode","allocatedBytes"]} for r in rows]
def write(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2)+"\n")
try:
    assert socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae" and os.getuid()==501
    assert not OUT.exists(),"Existing staging receipt must be reconciled, not replayed"
    assert not TARGET.exists() and not NEWPACK.exists(),"Never overwrite an existing managed cache"
    info=plistlib.loads(run(["/usr/sbin/diskutil","info","-plist","/System/Volumes/Data"]))
    assert info.get("FilesystemType","").lower()=="apfs",info.get("FilesystemType")
    devices={p.stat().st_dev for p in [ORIGIN,OLDPACK,TARGET.parent,NEWPACK.parent,ROOT]}
    assert len(devices)==1,"CoW source and targets must be on one APFS volume"
    s=os.statvfs("/System/Volumes/Data");available=s.f_bavail*s.f_frsize
    assert available>LIMIT+1024**3,"Tiny stage plus operating margin does not fit"
    result.update(filesystem="apfs",filesystemDevice=list(devices)[0],freeBytesBefore=available)
    lockpath=Path("/Users/m1/.local/state/mac-storage/locks/0a88dbf37cccf3e4ac500c5a.workspace.lock")
    lock=lockpath.open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    result["workspaceLock"]=str(lockpath)
    copies=[]
    for name,key,revision in PINS:
        checkout=ORIGIN/"checkouts"/name
        assert run(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).decode().strip()==revision
        assert not run(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"]).strip()
        for base in [ORIGIN,OLDPACK]:
            repository=base/"repositories"/key
            assert not (repository/"objects/info/alternates").exists(),"Bare origin has foreign alternates"
            run(["/usr/bin/git","--git-dir",str(repository),"cat-file","-e",revision+"^{commit}"])
        copies.extend([(checkout,TARGET/"checkouts"/name),(ORIGIN/"repositories"/key,TARGET/"repositories"/key),(OLDPACK/"repositories"/key,NEWPACK/"repositories"/key)])
    assert len(copies)==15
    before=[{"source":str(a),"destination":str(b),"entries":tree(a)} for a,b in copies]
    allocated=sum(r["allocatedBytes"] for item in before for r in item["entries"])
    logical=sum(r.get("bytes",0) for item in before for r in item["entries"])
    assert allocated==67784704,("Source allocated bytes changed; reconcile",allocated)
    assert allocated+8*1024**2<LIMIT and logical+8*1024**2<LIMIT
    result.update(selectedDirectoryCount=len(copies),selectedPins=[{"checkout":n,"repository":k,"revision":r} for n,k,r in PINS],sourceAllocatedBytes=allocated,sourceLogicalFileBytes=logical)
    OUT.mkdir(parents=True,exist_ok=False)
    Path(OUT/"cache_stage.py").write_bytes(Path(__file__).read_bytes())
    write("STAGE-START.json",result)
    write("SOURCE-MANIFEST.json",before)
    for index,(origin,target) in enumerate(copies):
        clock()
        target.parent.mkdir(parents=True,exist_ok=True)
        assert not target.exists()
        run(["/bin/cp","-cRp",str(origin),str(target)],cap=6)
        copied=tree(target)
        assert content(copied)==content(before[index]["entries"]),("Copy differs",str(target))
        original_by_path={r["path"]:r for r in before[index]["entries"]}
        assert all(r["inode"]!=original_by_path[r["path"]]["inode"] for r in copied if r["kind"]=="file"),"Clone unexpectedly aliases mutable inode"
        result["completedCopies"].append({"source":str(origin),"destination":str(target),"entryCount":len(copied),"independentRegularFileInodes":True,"exactBytesModesLinksBeforeMetadataRewrite":True})
    for name,key,revision in PINS:
        checkout=TARGET/"checkouts"/name
        alternate=checkout/".git/objects/info/alternates"
        expected=str(ORIGIN/"repositories"/key/"objects")
        assert alternate.read_text().strip()==expected
        old_sha=digest(alternate)
        alternate.write_text(str(TARGET/"repositories"/key/"objects")+"\n")
        result["metadataRewrites"].append({"path":str(alternate),"reason":"Replace old owned-by-peer alternate with isolated copied repository","beforeSHA256":old_sha,"afterSHA256":digest(alternate)})
        remote=run(["/usr/bin/git","-C",str(checkout),"config","--get","remote.origin.url"]).decode().strip()
        if remote.startswith(str(ORIGIN)+"/") or remote.startswith("file://"+str(ORIGIN)+"/"):
            config=checkout/".git/config";old_sha=digest(config)
            run(["/usr/bin/git","-C",str(checkout),"config","remote.origin.url",str(TARGET/"repositories"/key)])
            result["metadataRewrites"].append({"path":str(config),"reason":"Relocate only isolated checkout origin to its own copied bare repository","beforeSHA256":old_sha,"afterSHA256":digest(config)})
        assert run(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).decode().strip()==revision
        assert not run(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"]).strip()
    after_origin=[{"source":str(a),"destination":str(b),"entries":tree(a)} for a,b in copies]
    assert before==after_origin,"Foreign source data or metadata changed during observation"
    destination=[{"source":str(a),"destination":str(b),"entries":tree(b)} for a,b in copies]
    allowed={r["path"] for r in result["metadataRewrites"]}
    for original,copied in zip(before,destination):
        left={r["path"]:r for r in content(original["entries"])}
        right={r["path"]:r for r in content(copied["entries"])}
        assert left.keys()==right.keys()
        for relative in left:
            if str(Path(copied["destination"])/relative) not in allowed:
                assert left[relative]==right[relative],("Unexpected destination delta",relative)
    write("DESTINATION-MANIFEST.json",destination)
    assert not (TARGET/"workspace-state.json").exists()
    new_allocated=sum(r["allocatedBytes"] for item in destination for r in item["entries"])
    assert new_allocated+8*1024**2<LIMIT
    result.update(state="STAGED_VERIFIED",sourceUnchanged=True,newAllocatedFileAndDirectoryBytes=new_allocated,workspaceStateCopied=False,foreignCompiledProductsReused=False,compilerDispatched=False,simulatorDispatched=False)
except BaseException as exc:
    result.update(state="FAILED_RECONCILE_DO_NOT_REPLAY",error=str(exc),traceback=traceback.format_exc())
finally:
    if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-START,selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,childMaxRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    result["rssScope"]="Self process peak and maximum individual child; not an aggregate hard allocation cap"
    if OUT.exists():
        result["receiptFiles"]=[{"path":str(p),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(OUT.iterdir()) if p.is_file()]
        write("STAGE-RESULT.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="traceback"}))
