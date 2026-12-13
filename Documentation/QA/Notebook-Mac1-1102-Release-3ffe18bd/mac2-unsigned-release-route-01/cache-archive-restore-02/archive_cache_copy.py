"""New verified b6d cache artifact from the retained original five-pin archive; old copy02 bytes stay historical."""
from pathlib import Path, PurePosixPath
import os,sys,json,hashlib,time,datetime as dt,subprocess,signal,stat,fcntl,socket,resource,shutil,tarfile,ctypes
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
src=Path(plan["sourcePath"]);donor=Path(plan["source"]);dest=Path(plan["destination"]);packet=Path(plan["packet"]["path"])
ev=Path(plan["evidenceRoot"]);cache=dict(plan["cachePlan"])
env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
groups=[];locks=[];probe_counter=0;started=time.monotonic();copy_started=False
result={"outcome":"FAILED","sourceSHA":plan["sourceSHA"],"owner":plan["owner"],"role":"import",
        "startedAt":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"groups":groups,
        "source":str(packet),"originalDonor":str(donor),"destination":str(dest),"lockPaths":[],
        "artifactKind":"NEW_VERIFIED_ARCHIVE_CACHE","oldByteBaselineRecreated":False,"sourcePacketUnchanged":False,
        "sourceUnchanged":False,"independentFileInodes":False,"alternateTargetsOwned":False,
        "cacheCopyStarted":False,"archiveDispatched":False,"resolverInvoked":False,
        "automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False,
        "sourceArtifactMoveAttempted":False,"sourceArtifactPreserved":False,"sourceArtifactFinalQualified":False,"sourceArtifactRelocationState":"NOT_DISPATCHED"}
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
def packet_state(s):
    return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),
            "uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns,"ctimeNS":s.st_ctime_ns}
def hash_packet_handle(handle):
    handle.seek(0);h=hashlib.sha256();count=0
    while True:
        guard();chunk=handle.read(1024*1024)
        if not chunk:break
        count+=len(chunk);assert count<=plan["packet"]["bytes"];h.update(chunk)
    assert count==plan["packet"]["bytes"] and h.hexdigest()==plan["packet"]["sha256"]
    return h.hexdigest()

def artifact_metadata(s):
    return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),
            "uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"allocatedBytes":s.st_blocks*512,
            "atimeNS":str(s.st_atime_ns),"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns),
            "birthTimeSeconds":repr(getattr(s,"st_birthtime",None))}
def preserve_source_artifact():
    spec=plan["sourceArtifactPreservation"];relative=spec["relativePath"]
    assert ad["sourceArtifactPreservationAuthorized"] is True and ad["acceptedPriorRestoreFailureReference"]
    assert relative=="Tools/Localization/ui-he.json.zst" and spec["preservedName"]=="preserved-ui-he.json.zst"
    assert probe("hygiene-head",["/usr/bin/git","-C",str(src),"rev-parse","HEAD"],4).decode().strip()==plan["sourceSHA"]
    expected_status=("?? "+relative+"\n").encode()
    assert probe("hygiene-status",["/usr/bin/git","-C",str(src),"status","--porcelain=v1","--untracked-files=all"],5)==expected_status
    before_source=verify_source(work_deadline)
    lockpath=src/plan["dependencyLockRelativePath"]
    assert digest(lockpath,work_deadline)==plan["dependencyLockSHA256"]
    resolved=json.loads(lockpath.read_bytes())
    assert sorted((x["identity"],x["state"]["revision"]) for x in resolved["pins"])==sorted((x["identity"],x["HEAD"]) for x in plan["pins"])
    source=src/relative;target=ev/spec["preservedName"];original=ordinary(source,"file")
    assert original.st_nlink==1 and 0<original.st_size<=spec["maximumBytes"] and original.st_blocks*512<=spec["maximumAllocatedBytes"]
    assert not os.path.lexists(target)
    before=artifact_metadata(original);source_parent_before=artifact_metadata(ordinary(source.parent));evidence_parent_before=artifact_metadata(ordinary(ev))
    assert original.st_dev==ev.stat().st_dev,"Preservation must remain on the same filesystem"
    assert plan["allocationProposal"]["combinedForecastBytes"]+original.st_blocks*512<=plan["newDiskForecastBytes"]
    fds=[]
    stable=("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","birthTimeSeconds")
    def same(a,b,keys=stable):
        return all(a[k]==b[k] for k in keys)
    def hash_owned(fd):
        os.lseek(fd,0,os.SEEK_SET);h=hashlib.sha256();count=0
        while True:
            guard();chunk=os.read(fd,1048576)
            if not chunk:break
            count+=len(chunk);assert count<=spec["maximumBytes"];h.update(chunk)
        assert count==before["bytes"];return h.hexdigest()
    try:
        source_dir=os.open(source.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);fds.append(source_dir)
        evidence_parent_dir=os.open(ev.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);fds.append(evidence_parent_dir)
        evidence_dir=os.open(ev,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);fds.append(evidence_dir)
        fd=os.open(source.name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=source_dir);fds.append(fd)
        assert same(before,artifact_metadata(os.fstat(fd))) and os.fstat(fd).st_ctime_ns==original.st_ctime_ns
        assert os.fstat(source_dir).st_ino==source.parent.lstat().st_ino and os.fstat(evidence_dir).st_ino==ev.lstat().st_ino
        content_sha=hash_owned(fd)
        assert same(before,artifact_metadata(os.fstat(fd))) and os.fstat(fd).st_ctime_ns==original.st_ctime_ns
        assert probe("hygiene-status-before-move",["/usr/bin/git","-C",str(src),"status","--porcelain=v1","--untracked-files=all"],5)==expected_status
        assert same(before,artifact_metadata(os.stat(source.name,dir_fd=source_dir,follow_symlinks=False)))
        lib=ctypes.CDLL("/usr/lib/libSystem.B.dylib",use_errno=True)
        lib.renameatx_np.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
        lib.renameatx_np.restype=ctypes.c_int
        intent={"at":now(),"source":str(source),"destination":str(target),"before":before,"sha256":content_sha,
                "sourceParentBefore":source_parent_before,"evidenceParentBefore":evidence_parent_before,
                "frozen710Before":before_source,"exactSoleUntrackedStatus":expected_status.decode(),"origin":"UNKNOWN",
                "operation":"renameatx_np(RENAME_EXCL=4)","noOverwrite":True,"sameFilesystem":True,"automaticRetry":False}
        intent_sha=write(ev/"SOURCE-ARTIFACT-MOVE-INTENT.json",intent)
        os.fsync(evidence_dir);os.fsync(evidence_parent_dir)
        result.update(sourceArtifactMoveAttempted=True,sourceArtifactPreserved=False,sourceArtifactRelocationState="DISPATCHED_RECONCILE_ON_FAILURE",
                      sourceArtifactMoveIntentSHA256=intent_sha,sourceArtifactOriginal=str(source),sourceArtifactDestination=str(target),
                      sourceArtifactSHA256=content_sha,sourceArtifactBefore=before)
        guard();ctypes.set_errno(0)
        rc=lib.renameatx_np(source_dir,os.fsencode(source.name),evidence_dir,os.fsencode(target.name),4);rename_errno=ctypes.get_errno()
        result.update(sourceArtifactRenameReturn=rc,sourceArtifactRenameErrno=rename_errno)
        assert rc==0,("Exclusive artifact preservation failed",rc,rename_errno)
        assert not os.path.lexists(source)
        moved=ordinary(target,"file");after=artifact_metadata(moved)
        assert same(before,after) and same(before,artifact_metadata(os.fstat(fd))) and hash_owned(fd)==content_sha
        assert same(after,artifact_metadata(os.stat(target.name,dir_fd=evidence_dir,follow_symlinks=False)))
        os.fsync(source_dir);os.fsync(evidence_dir)
        after=artifact_metadata(ordinary(target,"file"))
        record={**intent,"at":now(),"intentSHA256":intent_sha,"after":after,"sourceParentAfter":artifact_metadata(ordinary(source.parent)),
                "evidenceParentAfter":artifact_metadata(ordinary(ev)),"sourceAbsent":True,"sameBytesInodeModeOwnerMtime":True,
                "ctimeAndAtimeRecordedNotFabricated":True,"origin":"UNKNOWN","renameReturn":rc,"renameErrno":rename_errno}
        record_sha=write(ev/"SOURCE-ARTIFACT-PRESERVED.json",record)
        result.update(sourceArtifactPreserved=True,sourceArtifactRelocationState="PRESERVED_NO_AUTOMATIC_RETRY",sourceArtifactAfter=after,
                      sourceArtifactPreservationSHA256=record_sha,sourceArtifactAllocatedBytes=after["allocatedBytes"])
    finally:
        for fd in reversed(fds):os.close(fd)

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
    ordinary(dest.parent);ordinary(src)
    assert ad["newCacheArtifactAuthorized"] is True and ad["acceptedPriorCopyFailureReference"]
    failed=receipt(plan["failedCopy03"]["result"]);failed_full=receipt(plan["failedCopy03"]["physical"])
    assert failed["outcome"]=="FAILED" and failed["source"]==str(donor) and failed["destination"]==str(dest)
    assert failed["cacheCopyStarted"] is False and failed["partialDestinationPreserved"] is False
    assert failed["resolverInvoked"] is False and failed["archiveDispatched"] is False
    assert failed_full["outcome"]=="FULL_PHYSICAL_RETURN" and failed_full["resultSHA256"]==plan["failedCopy03"]["result"]["sha256"]
    prior_restore=plan["priorRestoreFailure"]
    failed_restore=receipt(prior_restore["result"]);failed_restore_full=receipt(prior_restore["physical"])
    assert failed_restore["outcome"]=="FAILED" and failed_restore["sourceSHA"]==plan["sourceSHA"]
    assert failed_restore["source"]==str(packet) and failed_restore["destination"]==str(dest)
    assert failed_restore["cacheCopyStarted"] is False and failed_restore["partialDestinationPreserved"] is False and failed_restore["archiveDispatched"] is False
    assert failed_restore_full["outcome"]=="FULL_PHYSICAL_RETURN" and failed_restore_full["resultSHA256"]==prior_restore["result"]["sha256"]
    old_status=Path(prior_restore["soleUntrackedStatus"]["path"]);ordinary(old_status,"file")
    assert digest(old_status,work_deadline)==prior_restore["soleUntrackedStatus"]["sha256"] and old_status.read_bytes()==b"?? Tools/Localization/ui-he.json.zst\n"
    for name in plan["locks"]:
        p=Path(name);ordinary(p,"file")
        f=p.open("rb");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f);result["lockPaths"].append(name)
    # Recheck protected proof/lease bytes after locks, before new cache creation.
    assert digest(Path(plan["donorManagedLease"]["path"]),work_deadline)==plan["donorManagedLease"]["sha256"]
    # Old copy02 remains immutable provenance; only its pinned checkout product rows must be identical.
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
    result.update(historicalBaselineSHA256=baseline["cacheFiles"]["sha256"],acceptedAbsenceResultSHA256=baseline["absentResult"]["sha256"],
                  priorCopyEvidenceUnchanged=False,oldByteBaselineRequiredForNewArtifact=False)
    preserve_source_artifact()
    source_before=source_identity("source-before")
    assert digest(src/plan["dependencyLockRelativePath"],work_deadline)==plan["dependencyLockSHA256"]
    toolchain=plan["toolchainVersionPlist"]
    ordinary(toolchain["path"],"file",owned=False)
    assert digest(Path(toolchain["path"]),work_deadline)==toolchain["sha256"]
    package=Path(cache["packages"])/"repositories";ordinary(package)
    package_before=tree_manifest(package,work_deadline)
    # Original 54-second cache work cap, clipped to the existing absolute parent window.
    work_deadline=min(work_deadline,time.monotonic()+plan["originalExtraction"]["maximumActiveSeconds"])
    signal.setitimer(signal.ITIMER_REAL,max(.01,work_deadline-time.monotonic()))
    packet_stat=ordinary(packet,"file")
    assert packet_stat.st_size==plan["packet"]["bytes"] and packet_stat.st_nlink==1
    packet_before=packet_state(packet_stat)
    fd=os.open(packet,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as packet_handle:
        assert packet_state(os.fstat(packet_handle.fileno()))==packet_before
        hash_packet_handle(packet_handle);packet_handle.seek(0)
        with tarfile.open(fileobj=packet_handle,mode="r:gz") as tar:
            members=tar.getmembers();by_name={m.name:m for m in members}
            assert len(by_name)==len(members)==plan["packet"]["archiveEntries"]+1
            info=tar.extractfile(by_name["CACHE-TRANSFER-MANIFEST.json"]).read(1048577)
            assert len(info)<=1048576 and hashlib.sha256(info).hexdigest()==plan["packet"]["manifestSHA256"]
            original=json.loads(info);original_rows=original["entries"]
            original_map={x["path"]:x for x in original_rows}
            assert len(original_map)==len(original_rows)==1743 and len(original["selectedDirectories"])==15 and len(original["pins"])==5
            assert set(by_name)==set(original_map)|{"CACHE-TRANSFER-MANIFEST.json"}
            oldprefix=plan["packet"]["originalSourcePrefix"]
            prefixes=(oldprefix,"packages/7395facf8adaf75d2e6598e8/")
            for name,item in original_map.items():
                guard();pure=PurePosixPath(name);member=by_name[name]
                assert not pure.is_absolute() and ".." not in pure.parts and name.startswith(prefixes)
                assert item["kind"] in ("directory","file") and member.mode==int(item["mode"],8)
                assert member.isdir() if item["kind"]=="directory" else member.isfile()
                if item["kind"]=="file":assert member.size==item["bytes"]
            selected=[dict(x,path=x["path"][len(oldprefix):],mode=int(x["mode"],8)) for x in original_rows if x["path"].startswith(oldprefix)]
            selected_roots=[x for x in original["selectedDirectories"] if x.startswith(oldprefix)]
            assert len(selected_roots)==10 and len(selected)==plan["packet"]["selectedEntries"]==1588
            assert sum(x["kind"]=="file" for x in selected)==plan["packet"]["selectedFiles"]==1313
            assert sum(x["kind"]=="directory" for x in selected)==plan["packet"]["selectedDirectories"]==275
            assert sum(x.get("bytes",0) for x in selected)==plan["packet"]["selectedLogicalBytes"]==42764760
            assert sorted((p["checkout"],p["revision"]) for p in original["pins"])==sorted((Path(p["path"]).name,p["HEAD"]) for p in plan["pins"])
            assert sorted(p["repository"] for p in original["pins"])==sorted(plan["repositoryNames"])
            assert all(plan["alternateMap"][p["checkout"]]==p["repository"] for p in original["pins"])
            selected_map={x["path"]:x for x in selected};assert len(selected_map)==len(selected)
            product_rows=[x for x in historical_rows if x["kind"]=="file" and x["path"].startswith("checkouts/") and "/.git/" not in x["path"]]
            assert len(product_rows)==1077 and sum(x["bytes"] for x in product_rows)==20976482
            assert all(selected_map.get(x["path"])==x for x in product_rows),"Pinned checkout product/resource bytes differ from accepted historical source"
            raw_expected=selected+[{"path":"checkouts","kind":"directory","mode":0o755},{"path":"repositories","kind":"directory","mode":0o755}]
            raw_expected.sort(key=lambda x:x["path"]);expected=[dict(x) for x in raw_expected];alternates=[]
            assert len(expected)==plan["packet"]["newDestinationEntries"]==1590
            for pin in original["pins"]:
                rel="checkouts/"+pin["checkout"]+"/.git/objects/info/alternates"
                before=(pin["alternate"]+"\n").encode()
                after=(str(dest/"repositories"/pin["repository"]/"objects")+"\n").encode()
                row=next(x for x in expected if x["path"]==rel)
                assert row["kind"]=="file" and row["mode"]==0o444 and row["bytes"]==len(before) and row["sha256"]==hashlib.sha256(before).hexdigest()
                row.update(bytes=len(after),sha256=hashlib.sha256(after).hexdigest())
                alternates.append({"path":rel,"beforeSHA256":hashlib.sha256(before).hexdigest(),"afterSHA256":hashlib.sha256(after).hexdigest(),
                                   "originalMode":0o444,"newBytes":after.decode(),"target":str(dest/"repositories"/pin["repository"]/"objects")})
            forecast=sum(max(4096,((x.get("bytes",0)+4095)//4096)*4096) for x in expected)+4096+plan["packet"]["bytes"]+plan["evidenceAllowanceBytes"]+131072+result["sourceArtifactAllocatedBytes"]
            assert forecast<=plan["newDiskForecastBytes"],"Archive, restored cache and evidence exceed original128MiB"
            write(ev/"COPY-INTENT.json",{"at":now(),"operationKind":plan["operationKind"],"packet":packet_before,"packetSHA256":plan["packet"]["sha256"],
                  "originalArchiveManifestSHA256":plan["packet"]["manifestSHA256"],"destination":str(dest),"selectedEntries":len(selected),
                  "forecastAllocatedBytes":forecast,"sourceIdentity":source_before,"productFileCount":len(product_rows),"productBytes":20976482,
                  "samePinnedCheckoutProducts":True,"historicalBaselineSHA256":baseline["cacheFiles"]["sha256"],
                  "oldByteBaselineRecreated":False,"freshAbsentDestination":True})
            guard();assert not os.path.lexists(dest);dest.mkdir(mode=0o700);copy_started=True;result["cacheCopyStarted"]=True
            for rootname in ("checkouts","repositories"):(dest/rootname).mkdir(mode=0o700)
            inodes=set()
            for item in selected:
                guard();target=dest/item["path"];assert not os.path.lexists(target)
                ordinary(target.parent)
                if item["kind"]=="directory":
                    target.mkdir(mode=0o700);continue
                outfd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
                try:
                    h=hashlib.sha256();count=0
                    with tar.extractfile(by_name[oldprefix+item["path"]]) as incoming:
                        while True:
                            guard();chunk=incoming.read(1048576)
                            if not chunk:break
                            count+=len(chunk);assert count<=item["bytes"];h.update(chunk);view=memoryview(chunk)
                            while view:guard();n=os.write(outfd,view);assert n>0;view=view[n:]
                    assert count==item["bytes"] and h.hexdigest()==item["sha256"]
                    os.fchmod(outfd,item["mode"]);os.fsync(outfd);s=os.fstat(outfd);key=(s.st_dev,s.st_ino)
                    assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and s.st_nlink==1
                    assert key not in inodes and key!=(packet_stat.st_dev,packet_stat.st_ino);inodes.add(key)
                finally:os.close(outfd)
            # Original five owned absolute-alternate rewrites; no config/ref/index rewrite.
            for item in alternates:
                guard();p=dest/item["path"];s=ordinary(p,"file")
                assert digest(p,work_deadline)==item["beforeSHA256"]
                mode=stat.S_IMODE(s.st_mode)
                try:
                    os.chmod(p,mode|stat.S_IWUSR)
                    outfd=os.open(p,os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
                    try:
                        b=item["newBytes"].encode();n=os.write(outfd,b);assert n==len(b);os.fsync(outfd)
                    finally:os.close(outfd)
                finally:os.chmod(p,mode)
                assert mode==item["originalMode"] and digest(p,work_deadline)==item["afterSHA256"] and p.lstat().st_ino==s.st_ino
            for item in sorted(expected,key=lambda x:len(PurePosixPath(x["path"]).parts),reverse=True):
                if item["kind"]=="directory":guard();os.chmod(dest/item["path"],item["mode"])
            os.chmod(dest,0o755)
        cache["sources"]=str(dest)
        pins_after=verify_pins("pins-after",work_deadline);clean_all(dest/"checkouts","all-clean-after")
        for pin in original["pins"]:
            bare=dest/"repositories"/pin["repository"];ordinary(bare)
            assert not os.path.lexists(bare/"objects/info/alternates"),"Foreign bare-object alternate"
            probe("commit-"+pin["checkout"],["/usr/bin/git","--git-dir",str(bare),"cat-file","-e",pin["revision"]+"^{commit}"],5)
            probe("connectivity-"+pin["checkout"],["/usr/bin/git","--git-dir",str(bare),"fsck","--no-reflogs","--connectivity-only"],5)
        after=tree_manifest(dest,work_deadline);assert after==expected,"Archive materialization differs beyond original five alternates"
        check_owners(dest,after)
        final_inodes=set()
        for item in after:
            if item["kind"]=="file":
                guard();s=(dest/item["path"]).lstat();key=(s.st_dev,s.st_ino)
                assert s.st_nlink==1 and key in inodes and key not in final_inodes;final_inodes.add(key)
        assert len(final_inodes)==1313
        hash_packet_handle(packet_handle)
        assert packet_state(os.fstat(packet_handle.fileno()))==packet_before==packet_state(ordinary(packet,"file"))
    assert tree_manifest(package,work_deadline)==package_before,"Package cache changed"
    assert source_identity("source-after")==source_before
    assert digest(Path(toolchain["path"]),work_deadline)==toolchain["sha256"]
    assert digest(Path(plan["donorManagedLease"]["path"]),work_deadline)==plan["donorManagedLease"]["sha256"]
    assert not os.path.lexists(plan["newManagedLeasePath"])
    for binding in [plan[k] for k in ("sourceStageResult","sourceStageFull","archiveProfileRead","archiveProfileFull","archiveManagedPlan","priorCopyResult","priorCopyFull")]+[baseline[k] for k in ("copyResult","copyPhysical","cacheFiles","absentResult","absentPhysical","absentDirect")]+[plan["failedCopy03"][k] for k in ("result","physical")]+[prior_restore[k] for k in ("result","physical","soleUntrackedStatus")]:
        assert digest(Path(binding["path"]),work_deadline)==binding["sha256"],"Prior source/copy/absence receipt changed"
    result["priorCopyEvidenceUnchanged"]=True
    preserved=ev/plan["sourceArtifactPreservation"]["preservedName"]
    final_artifact=artifact_metadata(ordinary(preserved,"file"))
    assert all(final_artifact[k]==result["sourceArtifactBefore"][k] for k in ("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","birthTimeSeconds"))
    assert digest(preserved,work_deadline)==result["sourceArtifactSHA256"] and not os.path.lexists(src/plan["sourceArtifactPreservation"]["relativePath"])
    result.update(sourceArtifactFinalQualified=True,sourceArtifactFinal=artifact_metadata(ordinary(preserved,"file")))
    manifest={"schema":"NotebookVerifiedRetainedArchiveCache.v1","source":str(packet),"sourcePacketSHA256":plan["packet"]["sha256"],
              "sourceArchiveManifestSHA256":plan["packet"]["manifestSHA256"],"sourceBefore":raw_expected,
              "destination":str(dest),"destinationAfter":after,"alternateRebindings":[{k:v for k,v in x.items() if k!="newBytes"} for x in alternates],
              "historicalBaselineSHA256":baseline["cacheFiles"]["sha256"],"oldByteBaselineRecreated":False,
              "samePinnedCheckoutProductFiles":1077,"samePinnedCheckoutProductBytes":20976482,"gitMetadataOrigin":"Exact retained archive with only original five alternate path rebindings"}
    mp=ev/"CACHE-FILES.json";mh=write(mp,manifest)
    allocated_now=allocated(dest)+allocated(ev)+allocated(plan_path.parent)+packet.stat().st_blocks*512
    assert allocated_now<=plan["newDiskForecastBytes"],"Archive, restored cache and metadata exceed original128MiB"
    guard()
    result.update(outcome="PASS",manifestPath=str(mp),manifestSHA256=mh,sourceUnchanged=True,sourcePacketUnchanged=True,packageCacheUnchanged=True,
                  independentFileInodes=True,alternateTargetsOwned=True,pinsAfter=pins_after,connectivityVerified=True,
                  allocatedBytes=allocated_now,forecastAllocatedBytes=forecast,entryCount=len(after),samePinnedCheckoutProductFiles=1077,
                  samePinnedCheckoutProductBytes=20976482,sourceArchiveManifestSHA256=plan["packet"]["manifestSHA256"],
                  packetBefore=packet_before,packetAfter=packet_before,
                  sourceUnchangedScope="Frozen710 tracked inputs, Git HEAD/pins and archive packet; sole untracked artifact preserved by same-inode move",copyOperation="NEW artifact: exclusive retained archive extraction, then original five owned alternate rebindings")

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
