import base64,datetime,fcntl,hashlib,json,os,pathlib,plistlib,re,signal,socket,stat,subprocess,sys,time
AD=ROOT_FILL_FRESH_ADMISSION
CFG=ROOT_FILL_EXECUTION_BINDING
FILES=ROOT_FILL_SMALL_FILES
B=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7")
N=pathlib.Path(CFG["stageRoot"]);I=pathlib.Path(CFG["inputRoot"]);E=pathlib.Path(CFG["stageEvidencePath"])
ledger=pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7")
managed=pathlib.Path("/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes")
plan=CFG["protectedExistingCohort"]
start=time.monotonic();remaining=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()-time.time()
whole=start+remaining;end=whole-20;children=[]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def call(a,cap=4):
    budget=min(cap,end-time.monotonic()-1)
    assert budget>0,"Stage active deadline"
    p=subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append({"pid":p.pid,"pgid":p.pid})
    try:o,e=p.communicate(timeout=budget)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGTERM)
        try:o,e=p.communicate(timeout=min(1,max(.1,whole-time.monotonic())))
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);o,e=p.communicate(timeout=1)
        raise RuntimeError("Owned stage child timed out")
    assert p.returncode==0,(a[0],p.returncode,e[:300])
    return o
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
    data=(json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode()
    with (E/n).open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
    os.chown(E/n,501,20)
    return {"path":str(E/n),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def snapshot():
    out={}
    for n,expected in plan["protectedState"].items():
        p=ledger/n;assert not p.is_symlink() and h(p)==expected,n;out[n]=expected
    current=[]
    for p in sorted(managed.rglob("*")):
        assert not p.is_symlink(),str(p)
        if p.is_file():current.append({"name":str(p.relative_to(managed)),"bytes":p.stat().st_size,"sha256":h(p)})
    assert current==plan["managedFiles"],"Managed files changed"
    for v in plan["protectedLocalFiles"]:
        p=B/"library"
        for part in pathlib.PurePosixPath(v["name"]).parts:p=p/part;assert not p.is_symlink()
        assert p.stat().st_size==v["bytes"] and h(p)==v["sha256"]
    assert all(not os.path.lexists(ledger/n) for n in ["pending.json","entry-window.json"])
    pre=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
    pref=plistlib.loads(call(pre+["/usr/bin/defaults","export","com.davidpovarsky.NotebookHebrew.QA.d2f85ca0","-"]).encode())
    config={"configuration":json.loads(pref["AppleNotesSync.configuration.v1"]),"direction":pref["AppleNotesSync.direction.v2"],"batchSize":pref["AppleNotesSync.batchSize.v2"]}
    assert config==plan["configuration"]
    return {"protectedState":out,"managedFiles":current,"protectedLocalFiles":plan["protectedLocalFiles"],"configuration":config}
pid=os.getpid();pgid=os.getpgrp();entry=now();fd=None;actual=[]
ad_sha=hashlib.sha256(json.dumps(AD,sort_keys=True,separators=(",",":")).encode()).hexdigest()
print(json.dumps({"phase":"ROOT_STAGE_ENTRY","at":entry,"rootPID":pid,"rootPGID":pgid,"admissionCanonicalSHA256":ad_sha,"nativeAppLaunches":0,"nativeNotesCalls":0}),flush=True)
result={"outcome":"FAILED","atUTC":entry,"controllerPID":pid,"controllerPGID":pgid,"admissionCanonicalSHA256":ad_sha,"files":actual,"namespaceCreated":False,"nativeAppLaunches":0,"nativeNotesCalls":0,"syntaxCalls":0,"physicalIndependentClosureRequired":True}
try:
    assert socket.gethostname()==CFG["hostname"]=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
    assert AD["rootAllocationConfirmed"] is True and AD["owner"]==CFG["owner"]=="/root/apple_notes_sync"
    assert AD["executionBindingSHA256"]==CFG["_sha256"] and AD["sourceSHA"]==CFG["sourceSHA"]
    assert AD["phase"]=="rich-input-file-stage" and AD["rootAdmissionReference"] and AD["peerJoinReference"]
    assert isinstance(AD["peerScopes"],list) and AD["GCPPeerScopeReference"]
    assert 20<remaining<=120 and datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(AD["startByUTC"])
    assert CFG["stage"]=={"wholeSeconds":120,"activeSeconds":100,"closureReserveSeconds":20,"newDiskForecastBytes":33554432,"ownRAMForecastBytes":268435456,"operatingDiskMarginBytes":4294967296,"operatingRAMMarginBytes":2684354560}
    assert type(AD["peerAdditionalBudgetBytes"]) is int and AD["peerAdditionalBudgetBytes"]>=536870912
    assert type(AD["peerAdditionalRAMBytes"]) is int and AD["peerAdditionalRAMBytes"]>=536870912
    assert set(FILES)==set(CFG["inputFiles"]) and len(FILES)==30 and sum(v["bytes"] for v in FILES.values())==42161
    decoded={}
    for n,v in FILES.items():
        rel=pathlib.PurePosixPath(n);assert not rel.is_absolute() and rel.as_posix()==n and all(x not in ("",".","..") for x in rel.parts)
        b=base64.b64decode(v["base64"],validate=True);expected=CFG["inputFiles"][n]
        assert len(b)==v["bytes"]==expected["bytes"] and hashlib.sha256(b).hexdigest()==expected["sha256"]
        decoded[n]=b
    assert I==N/"inputs" and E==N/"file-stage-01"
    assert not os.path.lexists(N) and not N.parent.is_symlink() and N.parent.stat().st_uid==501 and N.parent.stat().st_gid==20
    assert all(not p.is_symlink() for p in (N.parent,*N.parent.parents))
    assert os.stat("/dev/console").st_uid==501
    for proof in CFG["originalStageReceipts"]:
        assert h(pathlib.Path(proof["path"]))==proof["sha256"],"Original stage receipt changed"
    pct=int(re.search(r"free percentage:\s*(\d+)%",call(["/usr/bin/memory_pressure","-Q"])).group(1))
    total=int(call(["/usr/sbin/sysctl","-n","hw.memsize"]))
    free=int(call(["/bin/df","-k","/System/Volumes/Data"]).splitlines()[-1].split()[3])*1024
    pressure=int(call(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
    rows=[]
    for line in call(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
        x=line.strip().split(None,4)
        if len(x)==5 and any(k in x[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(x)
    assert not rows,{"unexpectedProducerRows":rows}
    needDisk=4294967296+AD["peerAdditionalBudgetBytes"]+33554432
    needRAM=2684354560+AD["peerAdditionalRAMBytes"]+268435456
    assert pressure==1 and free>=needDisk and total*pct//100>=needRAM,{"free":free,"needDisk":needDisk,"freeRAM":total*pct//100,"needRAM":needRAM,"pressure":pressure}
    fd=os.open(ledger/"sync.lock",os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    before=snapshot()
    assert time.monotonic()<end
    N.mkdir(mode=0o755);os.chown(N,501,20);result["namespaceCreated"]=True
    for p in (I,E):p.mkdir(mode=0o755);os.chown(p,501,20)
    admission={"atUTC":entry,"phase":"rich-input-file-stage","request":AD,"admissionCanonicalSHA256":ad_sha,"capacity":{"freeDiskBytes":free,"estimatedFreeRAMBytes":total*pct//100,"pressure":pressure,"needDiskBytes":needDisk,"needRAMBytes":needRAM},"producerRows":rows,"controllerPID":pid,"controllerPGID":pgid,"nativeAppLaunches":0,"nativeNotesCalls":0,"syntaxCalls":0}
    save("FILE-STAGE-ADMISSION.json",admission)
    for n,b in decoded.items():
        assert time.monotonic()<end
        p=I/n
        for parent in reversed(p.parents):
            if parent==I or not parent.is_relative_to(I):continue
            if not os.path.lexists(parent):parent.mkdir(mode=0o755);os.chown(parent,501,20)
            assert parent.is_dir() and not parent.is_symlink() and parent.stat().st_uid==501 and parent.stat().st_gid==20
        with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.chmod(p,0o644);os.chown(p,501,20)
        s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==501 and s.st_gid==20 and not p.is_symlink() and h(p)==CFG["inputFiles"][n]["sha256"]
        actual.append({"name":n,"bytes":s.st_size,"sha256":h(p),"uid":s.st_uid,"gid":s.st_gid,"mode":oct(s.st_mode&0o777)})
    after=snapshot();assert before==after
    allocated=sum(p.lstat().st_blocks*512 for p in N.rglob("*"));assert allocated<=33554432 and time.monotonic()<end
    result.update(outcome="PASS_RICH_INPUT_STAGE",fileCount=len(actual),payloadBytes=42161,protectedBefore=before,protectedAfter=after,unchanged=True,allocatedBytes=allocated)
except Exception as ex:
    result.update(error=type(ex).__name__+": "+str(ex)[:2000],partialStagePreserved=result["namespaceCreated"],protectedRetentionVerified=False)
finally:
    if fd is not None:os.close(fd)
result.update(atUTC=now(),children=children,elapsedSeconds=time.monotonic()-start,phaseDeadlineUTC=AD["absoluteDeadlineUTC"])
raw=(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode()
assert len(raw)<=65536
receipt=save("FILE-STAGE-RESULT.json",result) if E.is_dir() else None
print(json.dumps({"phase":"STAGE_TERMINAL","outcome":result["outcome"],"entryUTC":entry,"rootPID":pid,"rootPGID":pgid,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"rawResultBase64":base64.b64encode(raw).decode(),"receipt":receipt,"elapsedSeconds":result["elapsedSeconds"],"nativeAppLaunches":0,"nativeNotesCalls":0}),flush=True)
sys.exit(0 if result["outcome"]=="PASS_RICH_INPUT_STAGE" else 1)
