"""Complete only owned cache metadata relocation and verify all 15 isolated copies."""
from pathlib import Path
import datetime,fcntl,hashlib,json,os,resource,socket,stat,subprocess,time,traceback
ROOT=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-stage-01")
FIRST=ROOT/"STAGE-RESULT.json";MANIFEST=ROOT/"SOURCE-MANIFEST.json";CONT=ROOT/"CONTINUE-02.json";OUT=ROOT/"CACHE-READY-02.json"
assert not OUT.exists(),"Existing finalization must be reconciled, not replayed"
assert hashlib.sha256(FIRST.read_bytes()).hexdigest()=="a026239596b3f0fb8e39c6a0d13fa0c3c73919a111ee137d96d7da9935abd4c3"
assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest()=="7d2ed70d02f3e3d7dde447265563c73aefe4c76be724523b7191e2d3ec495c39"
assert hashlib.sha256((ROOT/"CACHE-READY.json").read_bytes()).hexdigest()=="eb5979e4d2a1755e333117a250a43c58cd19d354c84c1fb48b0bd0aad2c218bf"
assert json.loads((ROOT/"CACHE-READY.json").read_text())["rewrites"]==[]
first=json.loads(FIRST.read_text());continuation=json.loads(CONT.read_text());original=json.loads(MANIFEST.read_text())
assert continuation["state"]=="ALL_FIFTEEN_COPIES_VERIFIED_METADATA_RELOCATION_PENDING"
assert len(continuation["copies"])+len(first["completedCopies"])==15
SRC=Path(first["targets"][0]);PACK=Path(first["targets"][1]);OLD=Path("/Users/m1/caches/managed/sources/91db0a2c7ff408daa5c8f9bd")
START=time.monotonic();DEADLINE=START+54;ENV=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0")
result={"state":"METADATA_RELOCATION_PENDING","owner":"/root/asana_quality_storage","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceSHA":first["sourceSHA"],"originalResultSHA256":hashlib.sha256(FIRST.read_bytes()).hexdigest(),"continuationSHA256":hashlib.sha256(CONT.read_bytes()).hexdigest(),"sourceManifestSHA256":hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),"targets":[str(SRC),str(PACK)],"rewrites":[],"pins":[],"originalFailureRetained":True,"newDiskUpperBoundAcrossAllStagesBytes":134217728,"ramForecastBytes":268435456,"wallBoundSeconds":60,"compilerDispatched":False,"simulatorDispatched":False}
lock=None
def clock():
    r=DEADLINE-time.monotonic()
    if r<=0:raise TimeoutError("Finalization deadline exhausted")
    return r
def run(argv):
    p=subprocess.run(argv,env=ENV,capture_output=True,timeout=min(5,clock()))
    assert p.returncode==0,(argv,p.stderr.decode(errors="replace")[:500])
    return p.stdout
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while True:
            clock();b=f.read(1024*1024)
            if not b:break
            h.update(b)
    return h.hexdigest()
def tree(base):
    rows=[]
    for p in sorted([base]+list(base.rglob("*"))):
        clock();s=p.lstat();r={"path":str(p.relative_to(base)),"mode":oct(stat.S_IMODE(s.st_mode)),"inode":s.st_ino,"device":s.st_dev,"allocatedBytes":s.st_blocks*512}
        if stat.S_ISLNK(s.st_mode):r.update(kind="link",target=os.readlink(p))
        elif stat.S_ISREG(s.st_mode):r.update(kind="file",bytes=s.st_size,sha256=digest(p))
        elif stat.S_ISDIR(s.st_mode):r.update(kind="directory")
        else:raise RuntimeError("Unsupported file")
        rows.append(r)
    return rows
def stable(row):return {k:v for k,v in row.items() if k not in ["inode","device","allocatedBytes"]}
def save():OUT.write_text(json.dumps(result,indent=2)+"\n")
try:
    assert socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae" and os.getuid()==501
    lock=Path(first["workspaceLock"]).open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    result["controllerPID"]=os.getpid();save()
    for pin in first["selectedPins"]:
        name=pin["checkout"];key=pin["repository"];revision=pin["revision"]
        checkout=SRC/"checkouts"/name;alternate=checkout/".git/objects/info/alternates"
        assert alternate.read_text().strip()==str(OLD/"repositories"/key/"objects")
        old=digest(alternate);previous_mode=stat.S_IMODE(alternate.stat().st_mode)
        assert alternate.resolve().is_relative_to(SRC)
        try:
            alternate.chmod(previous_mode|0o200)
            alternate.write_text(str(SRC/"repositories"/key/"objects")+"\n")
        finally:alternate.chmod(previous_mode)
        result["rewrites"].append({"path":str(alternate),"beforeSHA256":old,"afterSHA256":digest(alternate),"reason":"Owned clone uses owned bare objects"});save()
        remote=run(["/usr/bin/git","-C",str(checkout),"config","--get","remote.origin.url"]).decode().strip()
        if remote.startswith(str(OLD)+"/") or remote.startswith("file://"+str(OLD)+"/"):
            config=checkout/".git/config";old=digest(config);previous_mode=stat.S_IMODE(config.stat().st_mode)
            try:run(["/usr/bin/git","-C",str(checkout),"config","remote.origin.url",str(SRC/"repositories"/key)])
            finally:config.chmod(previous_mode)
            result["rewrites"].append({"path":str(config),"beforeSHA256":old,"afterSHA256":digest(config),"reason":"Owned clone origin uses owned repository"});save()
        assert run(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).decode().strip()==revision
        assert not run(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"]).strip()
        for base in [SRC,PACK]:
            bare=base/"repositories"/key
            assert not (bare/"objects/info/alternates").exists()
            assert not [x for x in (bare/"objects").rglob("*") if x.is_symlink()]
            run(["/usr/bin/git","--git-dir",str(bare),"cat-file","-e",revision+"^{commit}"])
            run(["/usr/bin/git","--git-dir",str(bare),"fsck","--no-reflogs","--connectivity-only"])
        result["pins"].append({**pin,"trackedClean":True,"isolatedObjectsConnected":True,"alternate":str(SRC/"repositories"/key/"objects")})
    allowed={x["path"] for x in result["rewrites"]};destination=[]
    for item in original:
        current_source=tree(Path(item["source"]))
        assert current_source==item["entries"],"Peer origin changed since initial manifest"
        copied=tree(Path(item["destination"]));a={x["path"]:x for x in item["entries"]};b={x["path"]:x for x in copied}
        assert a.keys()==b.keys()
        for relative in a:
            if str(Path(item["destination"])/relative) not in allowed:
                assert stable(a[relative])==stable(b[relative]),("Unexpected destination difference",relative)
            if b[relative]["kind"]=="file":assert a[relative]["inode"]!=b[relative]["inode"]
        destination.append({"source":item["source"],"destination":item["destination"],"entries":copied})
    path=ROOT/"DESTINATION-MANIFEST.json";path.write_text(json.dumps(destination,indent=2)+"\n")
    new_bytes=sum(x["allocatedBytes"] for item in destination for x in item["entries"])
    assert new_bytes+8*1024**2<134217728
    assert not (SRC/"workspace-state.json").exists()
    assert not (SRC/"artifacts").exists() and not (SRC/"prebuilts").exists()
    result.update(state="STAGED_VERIFIED_INDEPENDENT_FIVE_PINS",sourceUnchanged=True,exactPinnedDirectoryCount=15,newAllocatedFileAndDirectoryBytes=new_bytes,destinationManifestSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),noPeerObjectDependency=True,workspaceStateCopied=False,foreignCompiledProductsReused=False)
except BaseException as exc:
    result.update(state="FAILED_RECONCILE_DO_NOT_REPLAY",error=str(exc),traceback=traceback.format_exc())
finally:
    if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-START,selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,childMaxRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    save()
    print(json.dumps({k:v for k,v in result.items() if k!="traceback"}))
