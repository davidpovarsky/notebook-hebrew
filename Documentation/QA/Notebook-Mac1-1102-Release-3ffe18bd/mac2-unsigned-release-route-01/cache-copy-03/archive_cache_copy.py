"""New cache-copy03 binding of dd931: restore an absent b6d root only to exact accepted copy02 rows."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime as dt,subprocess,signal,stat,fcntl,socket,resource,shutil
from finite_observer import bounded_timeout,memory_observation,terminate_owned
plan_path,admission_path=map(Path,sys.argv[1:3])
plan=json.loads(plan_path.read_bytes());ad=json.loads(admission_path.read_bytes())
now=lambda:dt.datetime.now(dt.timezone.utc).isoformat()
def digest(path, deadline=None):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            if deadline is not None:
                bounded_timeout(deadline, 1)
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()
def tree_manifest(base, deadline):
    rows = []
    if not base.exists():
        return rows
    for p in sorted(base.rglob("*")):
        bounded_timeout(deadline, 1)
        s = p.lstat()
        item = {"path":str(p.relative_to(base)), "mode":stat.S_IMODE(s.st_mode)}
        if stat.S_ISLNK(s.st_mode):
            item.update(kind="symlink",target=os.readlink(p))
            assert not os.path.isabs(item["target"]) and (p.parent / item["target"]).resolve().is_relative_to(base.resolve()), "External product/cache symlink"
        elif stat.S_ISREG(s.st_mode):
            item.update(kind="file",bytes=s.st_size,sha256=digest(p,deadline))
        elif stat.S_ISDIR(s.st_mode):
            item["kind"] = "directory"
        else:
            raise AssertionError("Unsupported product/cache entry")
        rows.append(item)
    return rows
def verify_source(deadline):
    assert digest(Path(plan["sourceManifestPath"]), deadline) == plan["sourceManifestSHA256"]
    m = json.loads(Path(plan["sourceManifestPath"]).read_text())
    assert m["sourceSHA"] == plan["sourceSHA"] and len(m["files"]) == 710
    bad = []
    for item in m["files"]:
        bounded_timeout(deadline, 1)
        p = src / item["path"]
        s = p.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_size != item["bytes"] or stat.S_IMODE(s.st_mode) != int(item["mode"][-3:], 8) or digest(p, deadline) != item["sha256"]:
            bad.append(item["path"])
    assert not bad, "Candidate source inputs changed: %r" % bad
    return {"manifestSHA256":plan["sourceManifestSHA256"],"files":710,"mismatches":bad,
            "sourceSHA":plan["sourceSHA"],"sourceMirrorHasGitIdentity":False}
def verify_pins(label, deadline):
    assert digest(src / plan["dependencyLockRelativePath"],deadline) == plan["dependencyLockSHA256"]
    rows = []
    checkout_root = Path(cache["sources"]) / "checkouts"
    for pin in plan["pins"]:
        p = checkout_root / Path(pin["path"]).name
        actual = probe(label+"-"+pin["identity"],["/usr/bin/git","-C",str(p),"rev-parse","HEAD"],4,deadline).decode().strip()
        assert actual == pin["HEAD"], "Pinned revision changed"
        dirty = probe(label+"-dirty-"+pin["identity"],["/usr/bin/git","-C",str(p),"status","--porcelain","--untracked-files=no"],5,deadline).decode()
        assert not dirty, "Dependency tracked content changed"
        alternate = p / ".git/objects/info/alternates"
        if alternate.exists():
            for line in alternate.read_text().splitlines():
                assert Path(line).resolve().is_relative_to(Path(cache["sources"])/"repositories"), "Dependency borrows a foreign repository"
        rows.append({"identity":pin["identity"],"revision":actual,"trackedDirty":False})
    return rows
assert plan["schema"]=="NotebookArchiveFivePinSourceCopy.v1"
assert plan["sourceSHA"]==ad["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert plan["owner"]==ad["owner"]=="/root/apple_notes_sync"
assert ad["rootAllocationConfirmed"] is True and ad["rootAdmissionReference"]
assert ad["role"]=="import" and ad["planSHA256"]==digest(plan_path)
assert digest(__file__)==plan["controllerSHA256"]
assert digest(Path(__file__).with_name("finite_observer.py"))==plan["observerSHA256"]
assert os.getuid()==501 and os.environ.get("HOME")=="/Users/m1"
assert socket.gethostname()==plan["hostname"]
current=dt.datetime.now(dt.timezone.utc);end=dt.datetime.fromisoformat(ad["absoluteDeadlineUTC"])
assert current<=dt.datetime.fromisoformat(ad["startByUTC"]) and 20<(end-current).total_seconds()<=120
hard_deadline=time.monotonic()+(end-current).total_seconds()
active_deadline=hard_deadline-20;work_deadline=active_deadline-10
src=Path(plan["sourcePath"]);donor=Path(plan["source"]);dest=Path(plan["destination"])
ev=Path(plan["evidenceRoot"]);cache=dict(plan["cachePlan"])
env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
groups=[];locks=[];probe_counter=0;started=time.monotonic();copy_started=False
result={"outcome":"FAILED","sourceSHA":plan["sourceSHA"],"owner":plan["owner"],"role":"import",
        "startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"groups":groups,
        "source":str(donor),"destination":str(dest),"lockPaths":[],
        "sourceUnchanged":False,"independentFileInodes":False,"alternateTargetsOwned":False,
        "cacheCopyStarted":False,"archiveDispatched":False,"resolverInvoked":False,
        "automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False}
def ordinary(path,kind="directory",owned=True):
    p=Path(path)
    for q in [p,*p.parents]:
        s=q.lstat();assert not stat.S_ISLNK(s.st_mode),"Symlink ancestor: "+str(q)
        if q!=p:assert stat.S_ISDIR(s.st_mode)
    s=p.lstat()
    assert (stat.S_ISDIR(s.st_mode) if kind=="directory" else stat.S_ISREG(s.st_mode))
    if owned:assert (s.st_uid,s.st_gid)==(501,20),"Wrong owner: "+str(p)
    return s
def write(path,value):
    bounded_timeout(active_deadline,1)
    b=(json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
    assert len(b)<plan["evidenceAllowanceBytes"]
    with Path(path).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    return hashlib.sha256(b).hexdigest()
ordinary(ev.parent)
assert not os.path.lexists(ev),"Old evidence requires reconciliation"
ev.mkdir(mode=0o700)
write(ev/"ADMISSION.json",ad);write(ev/"PLAN.json",plan)
def timeout_signal(signum,frame):
    raise TimeoutError("Original 100-second active copy window exhausted")
signal.signal(signal.SIGALRM,timeout_signal)
signal.setitimer(signal.ITIMER_REAL,max(.01,work_deadline-time.monotonic()))
def guard():
    bounded_timeout(work_deadline,1)
    assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=plan["ownRAMForecastBytes"],"Own RSS cap"
    effective=max(plan["operatingDiskMarginBytes"],ad["operatingDiskMarginBytes"])
    assert shutil.disk_usage(src).free>effective+ad["peerAdditionalBudgetBytes"],"Current OS and peer disk reserve"
def probe(label,argv,timeout=5,deadline=None):
    global probe_counter
    deadline=work_deadline if deadline is None else min(deadline,work_deadline)
    guard();probe_counter+=1;prefix=ev/("%03d-%s"%(probe_counter,label))
    with prefix.with_suffix(".stdout").open("xb") as out,prefix.with_suffix(".stderr").open("xb") as err:
        allowance=bounded_timeout(deadline,timeout)
        q=subprocess.Popen(argv,cwd=src,env=env,stdout=out,stderr=err,start_new_session=True)
        groups.append({"pid":q.pid,"pgid":q.pid})
        try:q.wait(timeout=allowance)
        except BaseException:
            terminate_owned(q,q.pid,min(active_deadline-2,deadline+8));raise
    assert q.returncode==0,(label,q.returncode)
    assert prefix.with_suffix(".stdout").stat().st_size<1024**2 and prefix.with_suffix(".stderr").stat().st_size<65536
    write(prefix.with_suffix(".json"),{"argv":argv,"pid":q.pid,"pgid":q.pid,"exitCode":q.returncode})
    return prefix.with_suffix(".stdout").read_bytes()
def receipt(binding):
    p=Path(binding["path"]);ordinary(p,"file")
    assert digest(p,work_deadline)==binding["sha256"]
    return json.loads(p.read_bytes())
def allocated(base):
    if not os.path.lexists(base):return 0
    seen=set();total=0
    for p in [base,*base.rglob("*")]:
        guard();s=p.lstat();k=(s.st_dev,s.st_ino)
        if k not in seen:seen.add(k);total+=s.st_blocks*512
    return total
def check_owners(base,rows):
    ordinary(base)
    for item in rows:
        guard();p=base/item["path"];s=p.lstat()
        assert (s.st_uid,s.st_gid)==(501,20),str(p)
        if item["kind"]=="file":assert stat.S_ISREG(s.st_mode)
def clean_all(checkout_root,label):
    for pin in plan["pins"]:
        p=checkout_root/Path(pin["path"]).name
        assert not probe(label+"-"+pin["identity"],["/usr/bin/git","-C",str(p),"status","--porcelain=v1","--untracked-files=all"],5).strip(),"Dirty pinned checkout"
def source_identity(label):
    assert probe(label+"-head",["/usr/bin/git","-C",str(src),"rev-parse","HEAD"],4).decode().strip()==plan["sourceSHA"]
    assert not probe(label+"-clean",["/usr/bin/git","-C",str(src),"status","--porcelain=v1","--untracked-files=all"],5).strip()
    m=verify_source(work_deadline);m["sourceMirrorHasGitIdentity"]=True
    return m
def immutable_copy(item):
    guard();a=donor/item["path"];b=dest/item["path"]
    assert not os.path.lexists(b);ordinary(b.parent)
    s=a.lstat();assert (s.st_uid,s.st_gid)==(501,20)
    if item["kind"]=="directory":b.mkdir(mode=0o700);return
    if item["kind"]=="symlink":
        assert not os.path.isabs(item["target"])
        assert (b.parent/item["target"]).resolve().is_relative_to(dest)
        os.symlink(item["target"],b);return
    assert item["kind"]=="file"
    infd=os.open(a,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        initial=os.fstat(infd);assert stat.S_ISREG(initial.st_mode) and (initial.st_dev,initial.st_ino,initial.st_size)==(s.st_dev,s.st_ino,item["bytes"])
        outfd=os.open(b,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            h=hashlib.sha256();n=0
            while True:
                guard();chunk=os.read(infd,1024*1024)
                if not chunk:break
                h.update(chunk);n+=len(chunk);view=memoryview(chunk)
                while view:guard();written=os.write(outfd,view);assert written>0;view=view[written:]
            assert n==item["bytes"] and h.hexdigest()==item["sha256"]
            final=os.fstat(infd)
            assert (final.st_dev,final.st_ino,final.st_size,final.st_mtime_ns)==(initial.st_dev,initial.st_ino,initial.st_size,initial.st_mtime_ns)
            os.fchmod(outfd,item["mode"]);os.fsync(outfd)
            target=os.fstat(outfd)
            assert (target.st_dev,target.st_ino)!=(initial.st_dev,initial.st_ino) and target.st_nlink==1
        finally:os.close(outfd)
    finally:os.close(infd)
try:
    for key in ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes","operatingDiskMarginBytes","operatingRAMMarginBytes"]:
        assert type(ad[key]) is int and ad[key]>=0
    assert ad["operatingDiskMarginBytes"]>=plan["operatingDiskMarginBytes"] and ad["operatingRAMMarginBytes"]>=plan["operatingRAMMarginBytes"]
    assert ad["currentPeerEvidenceReference"] and isinstance(ad["joinedProducerPIDs"],list)
    assert probe("manager",["/bin/launchctl","managername"],4).decode().strip()=="Aqua"
    fresh=memory_observation(deadline=min(work_deadline,time.monotonic()+6))
    hw=int(probe("physical-memory",["/usr/sbin/sysctl","-n","hw.memsize"],3))
    needdisk=plan["newDiskForecastBytes"]+ad["operatingDiskMarginBytes"]+ad["peerAdditionalBudgetBytes"]
    needram=plan["ownRAMForecastBytes"]+ad["operatingRAMMarginBytes"]+ad["peerAdditionalRAMBytes"]
    assert fresh["available"] and fresh["pressure"]<4
    assert shutil.disk_usage(src).free>needdisk and hw*fresh["freePercent"]/100>=needram
    census=probe("producer-census",["/bin/ps","-axo","pid=,comm="],3).decode().splitlines()
    producer_names={"xcodebuild","swift-frontend","swiftc","clang","xctest"}
    producers=[{"pid":int(x.split(None,1)[0]),"executable":x.split(None,1)[1]} for x in census if len(x.split(None,1))==2 and Path(x.split(None,1)[1]).name in producer_names]
    assert all(p["pid"] in ad["joinedProducerPIDs"] for p in producers),("Unjoined producer",producers)
    write(ev/"FRESH-ADMISSION.json",{"at":now(),"memory":fresh,"freeBytes":shutil.disk_usage(src).free,"requiredDiskBytes":needdisk,"requiredRAMBytes":needram,"producers":producers,"peerReference":ad["currentPeerEvidenceReference"]})
    for binding in [plan["sourceStageResult"],plan["sourceStageFull"],plan["archiveProfileRead"],plan["archiveProfileFull"],plan["archiveManagedPlan"],plan["donorManagedLease"],plan["priorCopyResult"],plan["priorCopyFull"]]:receipt(binding)
    sr=receipt(plan["sourceStageResult"]);sf=receipt(plan["sourceStageFull"])
    assert sr["outcome"]=="PASS" and sr["sourceSHA"]==plan["sourceSHA"]
    assert sf["outcome"]=="FULL_PHYSICAL_RETURN" and sf["resultSHA256"]==plan["sourceStageResult"]["sha256"]
    pf=receipt(plan["archiveProfileFull"]);assert pf["outcome"]=="FULL_PHYSICAL_RETURN" and pf["resultSHA256"]==plan["archiveProfileRead"]["sha256"]
    assert receipt(plan["archiveManagedPlan"])==plan["cachePlan"]
    prior=receipt(plan["priorCopyResult"]);prior_full=receipt(plan["priorCopyFull"])
    assert prior["outcome"]=="FAILED" and prior["sourceSHA"]==plan["sourceSHA"] and prior["source"]==str(donor) and prior["destination"]==str(dest)
    assert prior["cacheCopyStarted"] is False and prior["partialDestinationPreserved"] is False and prior["resolverInvoked"] is False and prior["archiveDispatched"] is False
    assert prior_full["outcome"]=="FULL_PHYSICAL_RETURN" and prior_full["resultSHA256"]==plan["priorCopyResult"]["sha256"]
    lease=receipt(plan["donorManagedLease"])
    assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["sources"]==str(donor) and lease["workspace"]==str(src)
    assert not os.path.lexists(plan["newManagedLeasePath"]) and not os.path.lexists(dest)
    ordinary(dest.parent);ordinary(donor);ordinary(src)
    for name in plan["locks"]:
        p=Path(name);ordinary(p,"file")
        f=p.open("rb");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f);result["lockPaths"].append(name)
    # Recheck protected proof/lease bytes after locks, before new cache creation.
    assert digest(Path(plan["donorManagedLease"]["path"]),work_deadline)==plan["donorManagedLease"]["sha256"]
    # The accepted copy02 table remains the destination byte/mode authority.
    baseline=plan["restorationBaseline"]
    old_copy=receipt(baseline["copyResult"]);old_full=receipt(baseline["copyPhysical"]);old_cache=receipt(baseline["cacheFiles"])
    assert old_copy["outcome"]=="PASS" and old_copy["sourceSHA"]==plan["sourceSHA"]
    assert old_copy["source"]==str(donor) and old_copy["destination"]==str(dest)
    assert old_copy["sourceUnchanged"] and old_copy["independentFileInodes"] and old_copy["alternateTargetsOwned"]
    assert old_copy["manifestPath"]==baseline["cacheFiles"]["path"] and old_copy["manifestSHA256"]==baseline["cacheFiles"]["sha256"]
    assert old_full["outcome"]=="FULL_PHYSICAL_RETURN" and old_full["resultSHA256"]==baseline["copyResult"]["sha256"]
    historical_rows=old_cache["destinationAfter"]
    assert old_cache["source"]==str(donor) and old_cache["destination"]==str(dest) and len(historical_rows)==old_copy["entryCount"]==1633
    absent=receipt(baseline["absentResult"]);absent_full=receipt(baseline["absentPhysical"]);absent_direct=receipt(baseline["absentDirect"])
    assert ad["acceptedAbsentRootReference"] and baseline["acceptedAbsence"]["jobID"]=="job_7fb7d513f250"
    assert absent["outcome"]=="READ_ONLY_CACHE_INVENTORY_COMPLETE" and absent["inspectionComplete"] is True
    assert absent["sourceSHA"]==plan["sourceSHA"] and absent["cacheRoot"]==str(dest) and absent["cacheRootAbsent"] is True
    assert absent["expectedRows"]==absent["missingCount"]==1633 and absent["actualRows"]==absent["extraCount"]==absent["changedCount"]==0
    assert absent["sourceWrites"]==absent["cacheWrites"]==0 and absent["expectedInventory"]["sha256"]==baseline["cacheFiles"]["sha256"]
    assert absent_full["outcome"]=="FULL_KNOWN_OPERATION_RETURN" and absent_full["resultSHA256"]==baseline["absentResult"]["sha256"] and absent_full["inspectionComplete"] is True
    assert absent_direct["outcome"]=="FULL" and absent_direct["physicalSHA256"]==baseline["absentPhysical"]["sha256"] and absent_direct["workerTerminal"]["result"]["sha256"]==baseline["absentResult"]["sha256"] and absent_direct["inspectionComplete"] is True
    result.update(restorationBaselineSHA256=baseline["cacheFiles"]["sha256"],acceptedAbsenceResultSHA256=baseline["absentResult"]["sha256"],historicalDestinationMatchedBeforeCopy=False,historicalDestinationMatchedAfterCopy=False,priorCopyEvidenceUnchanged=False)
    source_before=source_identity("source-before")
    assert digest(src/plan["dependencyLockRelativePath"],work_deadline)==plan["dependencyLockSHA256"]
    assert sorted(p.name for p in (donor/"checkouts").iterdir())==sorted(Path(p["path"]).name for p in plan["pins"])
    assert sorted(p.name for p in (donor/"repositories").iterdir())==sorted(plan["repositoryNames"])
    donor_before=tree_manifest(donor,work_deadline);check_owners(donor,donor_before)
    package=Path(cache["packages"])/"repositories";ordinary(package)
    package_before=tree_manifest(package,work_deadline)
    cache["sources"]=str(donor)
    pins_before=verify_pins("pins-before",work_deadline);clean_all(donor/"checkouts","all-clean-before")
    selected=[x for x in donor_before if x["path"].split("/",1)[0] in ("checkouts","repositories")]
    assert selected and {x["path"] for x in selected if "/" not in x["path"]}=={"checkouts","repositories"}
    expected=[dict(x) for x in selected];alternates=[]
    for checkout,repository in plan["alternateMap"].items():
        rel="checkouts/"+checkout+"/.git/objects/info/alternates";p=donor/rel
        ordinary(p,"file");old=p.read_bytes()
        assert old.decode().strip()==str(donor/"repositories"/repository/"objects") and len(old.decode().splitlines())==1
        new=(str(dest/"repositories"/repository/"objects")+"\n").encode()
        row=next(x for x in expected if x["path"]==rel)
        assert row["kind"]=="file" and row["sha256"]==hashlib.sha256(old).hexdigest()
        row.update(bytes=len(new),sha256=hashlib.sha256(new).hexdigest())
        alternates.append({"path":rel,"beforeSHA256":hashlib.sha256(old).hexdigest(),"afterSHA256":hashlib.sha256(new).hexdigest(),"originalMode":row["mode"],"newBytes":new.decode(),"target":str(dest/"repositories"/repository/"objects")})
    assert expected==historical_rows,"Current donor plus original five alternates differs from accepted copy02 destinationAfter"
    result["historicalDestinationMatchedBeforeCopy"]=True
    forecast=sum(max(4096,((x.get("bytes",0)+4095)//4096)*4096) for x in selected)+4096+plan["evidenceAllowanceBytes"]+131072
    assert forecast<=plan["newDiskForecastBytes"],"Measured copy plus evidence exceeds original128MiB"
    write(ev/"COPY-INTENT.json",{"at":now(),"source":str(donor),"destination":str(dest),"selectedEntries":len(selected),"forecastAllocatedBytes":forecast,"sourceBeforeSHA256":hashlib.sha256(json.dumps(donor_before,sort_keys=True).encode()).hexdigest(),"sourceIdentity":source_before,"pins":pins_before,"freshAbsentDestination":True})
    guard();assert not os.path.lexists(dest);dest.mkdir(mode=0o700);copy_started=True;result["cacheCopyStarted"]=True
    for item in selected:immutable_copy(item)
    for item in alternates:
        guard();p=dest/item["path"];ordinary(p,"file")
        assert digest(p,work_deadline)==item["beforeSHA256"]
        mode=p.stat().st_mode&0o7777
        try:
            os.chmod(p,mode|stat.S_IWUSR)
            fd=os.open(p,os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
            try:
                b=item["newBytes"].encode();n=os.write(fd,b);assert n==len(b);os.fsync(fd)
            finally:os.close(fd)
        finally:os.chmod(p,mode)
        assert mode==item["originalMode"] and digest(p,work_deadline)==item["afterSHA256"]
    for item in reversed(selected):
        if item["kind"]=="directory":guard();os.chmod(dest/item["path"],item["mode"])
    os.chmod(dest,stat.S_IMODE(donor.stat().st_mode))
    cache["sources"]=str(dest)
    pins_after=verify_pins("pins-after",work_deadline);clean_all(dest/"checkouts","all-clean-after")
    after=tree_manifest(dest,work_deadline);assert after==expected,"Cache content/mode delta exceeds five alternates"
    assert after==historical_rows,"Restored destination differs from accepted copy02 destinationAfter"
    result["historicalDestinationMatchedAfterCopy"]=True
    for item in after:
        guard()
        if item["kind"]=="file":
            a=(donor/item["path"]).lstat();b=(dest/item["path"]).lstat()
            assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino) and b.st_nlink==1
    assert tree_manifest(donor,work_deadline)==donor_before,"Donor cache changed"
    assert tree_manifest(package,work_deadline)==package_before,"Package cache changed"
    assert source_identity("source-after")==source_before
    assert digest(Path(plan["donorManagedLease"]["path"]),work_deadline)==plan["donorManagedLease"]["sha256"]
    assert not os.path.lexists(plan["newManagedLeasePath"])
    for key in ("copyResult","copyPhysical","cacheFiles","absentResult","absentPhysical","absentDirect"):
        binding=baseline[key];assert digest(Path(binding["path"]),work_deadline)==binding["sha256"],"Prior copy/absence receipt changed"
    result["priorCopyEvidenceUnchanged"]=True
    manifest={"source":str(donor),"sourceBefore":donor_before,"destination":str(dest),"destinationAfter":after,"alternateRebindings":[{k:v for k,v in x.items() if k!="newBytes"} for x in alternates]}
    mp=ev/"CACHE-FILES.json";mh=write(mp,manifest)
    allocated_now=allocated(dest)+allocated(ev)+allocated(plan_path.parent)
    assert allocated_now<=plan["newDiskForecastBytes"],"Actual copied allocation exceeds original128MiB"
    guard()
    result.update(outcome="PASS",manifestPath=str(mp),manifestSHA256=mh,sourceUnchanged=True,packageCacheUnchanged=True,
                  independentFileInodes=True,alternateTargetsOwned=True,pinsBefore=pins_before,pinsAfter=pins_after,
                  allocatedBytes=allocated_now,forecastAllocatedBytes=forecast,entryCount=len(after),copyOperation="Independent file bytes, then exactly five owned alternates")
except BaseException as exc:
    result.update(error=type(exc).__name__+": "+str(exc),partialDestinationPreserved=copy_started)
finally:
    signal.setitimer(signal.ITIMER_REAL,0)
    for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
    result.update(endedAt=now(),elapsedSeconds=time.monotonic()-started,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    # Failure is preserved; no deletion, chmod of donor, or automatic retry follows.
    rp=ev/"RESULT.json";h=write(rp,result)
    print(json.dumps({"phase":"TRANSIT_TERMINAL","outcome":result["outcome"],"path":str(rp),"sha256":h,"wireBytes":0,"wireSHA256":hashlib.sha256(b"").hexdigest()}),file=sys.stderr,flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
