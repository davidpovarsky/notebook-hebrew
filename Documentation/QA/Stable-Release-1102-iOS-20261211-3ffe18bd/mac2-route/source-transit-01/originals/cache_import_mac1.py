"""Import the exact five-pin transfer packet into absent, owned Mac1 cache keys."""
from pathlib import Path,PurePosixPath
import datetime,fcntl,hashlib,json,os,resource,socket,stat,subprocess,tarfile,time,traceback
ROOT=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-import-01")
PACKET=ROOT/"five-pins15.tar.gz";OUT=ROOT/"IMPORT-RESULT.json";BASE=Path("/Users/m1/caches/managed")
SOURCES=BASE/"sources/8e53126f8ff60a0ba4da64cf";PACKAGES=BASE/"packages/7395facf8adaf75d2e6598e8"
assert not OUT.exists() and not (ROOT/"IMPORT-START.json").exists(),"Existing import must be reconciled, never replayed"
assert not SOURCES.exists() and not PACKAGES.exists(),"Never overwrite existing managed keys"
START=time.monotonic();DEADLINE=START+54
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0")
result={"state":"NOT_STARTED","owner":"/root/asana_quality_storage","startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"host":socket.gethostname(),"targets":[str(SOURCES),str(PACKAGES)],"packetSHA256":"a43ec6ec3db11c1319426292cdd47c072fc1e9802953b4a11f183815b5da2ce3","sourceSHA":"f0b1de974750e5430bdfc747a3568e60aaba4f57","expectedSelectedDirectoryCount":15,"expectedPinnedDependencies":5,"newDiskUpperBoundBytes":134217728,"ramForecastBytes":268435456,"wallBoundSeconds":60,"importedFiles":0,"importedDirectories":0,"compilerDispatched":False,"simulatorDispatched":False,"archiveClaimed":False}
lock=None
def clock():
    left=DEADLINE-time.monotonic()
    if left<=0:raise TimeoutError("Import deadline exhausted")
    return left
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while True:
            clock();b=f.read(1024*1024)
            if not b:break
            h.update(b)
    return h.hexdigest()
def run(argv):
    p=subprocess.run(argv,env=ENV,capture_output=True,timeout=min(5,clock()))
    assert p.returncode==0,(argv,p.stderr.decode(errors="replace")[:400])
    return p.stdout
try:
    assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==501
    assert PACKET.stat().st_size==53221539 and digest(PACKET)==result["packetSHA256"]
    lockpath=Path("/Users/m1/.local/state/mac-storage/locks/0a88dbf37cccf3e4ac500c5a.workspace.lock")
    lock=lockpath.open("a+");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    result.update(controllerPID=os.getpid(),workspaceLock=str(lockpath))
    (ROOT/"IMPORT-START.json").write_text(json.dumps(result,indent=2)+"\n")
    with tarfile.open(PACKET,"r:gz") as tar:
        members=tar.getmembers();by_name={m.name:m for m in members};assert len(by_name)==len(members)
        info=tar.extractfile(by_name["CACHE-TRANSFER-MANIFEST.json"]).read()
        assert hashlib.sha256(info).hexdigest()=="463987371b0749c93a961867243f0d6fc40ab94d27077a331828f18e002e1265"
        manifest=json.loads(info);expected={x["path"]:x for x in manifest["entries"]}
        assert set(by_name)==set(expected)|{"CACHE-TRANSFER-MANIFEST.json"}
        assert len(expected)==1743 and len(manifest["selectedDirectories"])==15 and len(manifest["pins"])==5
        roots=("sources/8e53126f8ff60a0ba4da64cf/","packages/7395facf8adaf75d2e6598e8/")
        for name,item in expected.items():
            pure=PurePosixPath(name);member=by_name[name]
            assert not pure.is_absolute() and ".." not in pure.parts and name.startswith(roots)
            assert member.mode==int(item["mode"],8)
            assert item["kind"] in ("directory","file"),"No unexpected symlink/hardlink in this qualified transfer"
            assert (member.isdir() if item["kind"]=="directory" else member.isfile())
            if item["kind"]=="file":assert member.size==item["bytes"]
        (ROOT/"CACHE-TRANSFER-MANIFEST.json").write_bytes(info)
        for name,item in expected.items():
            clock();target=BASE/name
            assert target.is_relative_to(SOURCES) or target.is_relative_to(PACKAGES)
            if item["kind"]=="directory":
                target.mkdir(parents=True,exist_ok=True);result["importedDirectories"]+=1
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                h=hashlib.sha256();count=0
                with tar.extractfile(by_name[name]) as incoming,target.open("xb") as out:
                    while True:
                        clock();b=incoming.read(1024*1024)
                        if not b:break
                        out.write(b);h.update(b);count+=len(b)
                assert count==item["bytes"] and h.hexdigest()==item["sha256"],("Imported file differs",name)
                target.chmod(int(item["mode"],8));result["importedFiles"]+=1
        for name,item in sorted(expected.items(),key=lambda x:len(x[0]),reverse=True):
            if item["kind"]=="directory":(BASE/name).chmod(int(item["mode"],8))
    result["pins"]=[]
    for pin in manifest["pins"]:
        checkout=SOURCES/"checkouts"/pin["checkout"]
        assert run(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).decode().strip()==pin["revision"]
        assert not run(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=no"]).strip()
        assert (checkout/".git/objects/info/alternates").read_text().strip()==str(SOURCES/"repositories"/pin["repository"]/"objects")
        for root in [SOURCES,PACKAGES]:
            bare=root/"repositories"/pin["repository"]
            assert not (bare/"objects/info/alternates").exists()
            run(["/usr/bin/git","--git-dir",str(bare),"cat-file","-e",pin["revision"]+"^{commit}"])
            run(["/usr/bin/git","--git-dir",str(bare),"fsck","--no-reflogs","--connectivity-only"])
        result["pins"].append({k:pin[k] for k in ["checkout","repository","revision"]})
    assert not (SOURCES/"workspace-state.json").exists()
    allocated=sum((BASE/name).lstat().st_blocks*512 for name in expected)
    assert allocated+PACKET.stat().st_size+8*1024**2<134217728
    result.update(state="IMPORTED_VERIFIED_INDEPENDENT_FIVE_PINS",allocatedCacheBytes=allocated,totalPacketAndCacheBytes=allocated+PACKET.stat().st_size,manifestSHA256=hashlib.sha256(info).hexdigest(),all1743EntryBytesAndModesVerified=True,noPeerObjectDependency=True,workspaceStateCopied=False,compiledProductsCopied=False)
except BaseException as exc:
    result.update(state="FAILED_RECONCILE_DO_NOT_REPLAY",error=str(exc),traceback=traceback.format_exc())
finally:
    if lock:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-START,selfPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,childMaxRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    OUT.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="traceback"}))
