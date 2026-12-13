"""Read-only qualification of the exact source/package trees preserved by failed restore05; no cache, package or artifact mutation."""
from pathlib import Path, PurePosixPath
import os,sys,json,hashlib,time,datetime as dt,subprocess,signal,stat,fcntl,socket,resource,shutil,tarfile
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
        "sourceArtifactMoveAttempted":False,"sourceArtifactFinalQualified":False,"sourceArtifactRelocationState":"PRIOR_PRESERVATION_VERIFICATION_ONLY",
        "packageRestoreStarted":False,"packageFilesCreated":0,"packageDirectoriesCreated":0,"existingPackageEntriesPreserved":False,
        "readOnlyQualification":True,"sourceWrites":0,"cacheWrites":0,"packageWrites":0,"priorRestoreOutcome":"FAILED"}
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
def cache_identity(base,rows):
    """Record current exact owned objects; no timestamps are modified."""
    identities=[]
    stable=("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","ctimeNS","birthTimeSeconds")
    for item in [{"path":".","kind":"directory"},*rows]:
        guard();path=base if item["path"]=="." else base/item["path"]
        value=artifact_metadata(ordinary(path,"file" if item["kind"]=="file" else "directory"))
        if item["kind"]=="file":assert value["nlink"]==1
        identities.append(dict(path=item["path"],kind=item["kind"],**{key:value[key] for key in stable}))
    return identities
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
def verify_retained_source_artifact(label):
    spec=plan["completedSourceArtifactPreservation"]
    assert ad["retainedArtifactVerificationAuthorized"] is True and ad["acceptedCompletedPreservationReference"]
    previous=receipt(spec["result"]);physical=receipt(spec["physical"])
    intent=receipt(spec["intent"]);preserved=receipt(spec["receipt"])
    assert previous["outcome"]=="FAILED" and previous["sourceSHA"]==plan["sourceSHA"]
    assert previous["cacheCopyStarted"] is False and previous["partialDestinationPreserved"] is False and previous["archiveDispatched"] is False
    assert previous["sourceArtifactMoveAttempted"] is True and previous["sourceArtifactPreserved"] is True
    assert previous["sourceArtifactRenameReturn"]==0 and previous["sourceArtifactRenameErrno"]==0
    assert physical["outcome"]=="FULL_PHYSICAL_RETURN" and physical["resultSHA256"]==spec["result"]["sha256"]
    assert previous["sourceArtifactMoveIntentSHA256"]==spec["intent"]["sha256"] and previous["sourceArtifactPreservationSHA256"]==spec["receipt"]["sha256"]
    assert preserved["intentSHA256"]==spec["intent"]["sha256"] and preserved["sourceAbsent"] is True and preserved["sameBytesInodeModeOwnerMtime"] is True
    assert preserved["renameReturn"]==0 and preserved["renameErrno"]==0 and preserved["origin"]==intent["origin"]=="UNKNOWN"
    path=Path(spec["path"]);source=src/"Tools/Localization/ui-he.json.zst"
    assert str(path)==previous["sourceArtifactDestination"]==preserved["destination"]==intent["destination"]
    assert str(source)==previous["sourceArtifactOriginal"]==preserved["source"]==intent["source"] and not os.path.lexists(source)
    assert spec["sha256"]==previous["sourceArtifactSHA256"]==preserved["sha256"]==intent["sha256"]
    before=artifact_metadata(ordinary(path,"file"))
    stable=("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","birthTimeSeconds")
    assert all(before[k]==preserved["after"][k]==previous["sourceArtifactAfter"][k] for k in stable)
    assert before["bytes"]==spec["bytes"] and before["nlink"]==1 and before["bytes"]<=4194304 and before["allocatedBytes"]<=4194304
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        opened=artifact_metadata(os.fstat(fd));assert all(opened[k]==before[k] for k in stable+("ctimeNS",))
        h=hashlib.sha256();count=0
        while True:
            guard();chunk=os.read(fd,1048576)
            if not chunk:break
            count+=len(chunk);assert count<=spec["bytes"];h.update(chunk)
        assert count==spec["bytes"] and h.hexdigest()==spec["sha256"]
        after=artifact_metadata(os.fstat(fd));leaf=artifact_metadata(ordinary(path,"file"))
        assert all(after[k]==before[k]==leaf[k] for k in stable+("ctimeNS",))
    finally:os.close(fd)
    record={"at":now(),"path":str(path),"before":before,"after":after,"sha256":spec["sha256"],
            "priorResultSHA256":spec["result"]["sha256"],"priorPreservationSHA256":spec["receipt"]["sha256"],
            "sourceAbsent":True,"origin":"UNKNOWN","payloadPublished":False,"relocationAttempted":False,"noFreedDiskClaim":True}
    write(ev/("RETAINED-SOURCE-ARTIFACT-"+label+".json"),record)
    return record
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
    free_disk=shutil.disk_usage(src).free
    resource_observation={"fresh":fresh,"physicalRAMBytes":hw,"freeDiskBytes":free_disk,"requiredRAMBytes":needram,"requiredDiskBytes":needdisk}
    assert fresh["available"] and fresh["pressure"]<4,("Fresh resource availability/pressure guard",resource_observation)
    assert free_disk>needdisk and hw*fresh["freePercent"]/100>=needram,("Fresh combined disk/RAM fit guard",resource_observation)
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
    assert not os.path.lexists(plan["newManagedLeasePath"]);ordinary(dest)
    assert stat.S_IMODE(dest.lstat().st_mode)==0o755
    ordinary(dest.parent);ordinary(src)
    assert ad["preservedCacheQualificationAuthorized"] is True and ad["acceptedCompletedRestoreFailureReference"]
    assert ad["newCacheArtifactAuthorized"] is False and ad["packageCacheRestorationAuthorized"] is False
    assert ad["acceptedPriorCopyFailureReference"]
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
    # Bind the genuine written-but-unqualified05 state; its FAILED result is never changed.
    previous_spec=plan["priorWrittenRestore"]
    previous_result=receipt(previous_spec["result"]);previous_full=receipt(previous_spec["physical"])
    previous_intent=receipt(previous_spec["intent"]);previous_package=receipt(previous_spec["packageBefore"])
    previous_artifact=receipt(previous_spec["artifactBefore"])
    assert previous_result["outcome"]=="FAILED" and previous_result["error"]=="AssertionError: Archive materialization differs beyond original five alternates"
    assert previous_result["cacheCopyStarted"] is True and previous_result["packageRestoreStarted"] is True and previous_result["partialDestinationPreserved"] is True
    assert previous_result["packageFilesCreated"]==110 and previous_result["packageDirectoriesCreated"]==47
    assert previous_result["resolverInvoked"] is False and previous_result["archiveDispatched"] is False and previous_result["sourceArtifactMoveAttempted"] is False
    assert previous_result["sourceSHA"]==plan["sourceSHA"] and previous_result["destination"]==str(dest) and previous_result["source"]==str(packet)
    assert previous_full["outcome"]=="FULL_PHYSICAL_RETURN" and previous_full["resultSHA256"]==previous_spec["result"]["sha256"]
    assert previous_intent["destination"]==str(dest) and previous_intent["freshAbsentDestination"] is True
    assert previous_intent["packetSHA256"]==plan["packet"]["sha256"] and previous_intent["originalArchiveManifestSHA256"]==plan["packet"]["manifestSHA256"]
    assert previous_intent["productFileCount"]==1077 and previous_intent["productBytes"]==20976482 and previous_intent["samePinnedCheckoutProducts"] is True
    assert previous_package["root"]==previous_intent["packageRoot"]==cache["packages"]
    assert previous_package["rootExisted"] is previous_intent["packageRootExisted"] is False
    assert previous_package["rows"]==[] and previous_package["allocatedBytes"]==previous_intent["packageExistingRowsPreserved"]==0
    assert previous_package["mutationPerformed"] is False and len(previous_intent["packageMissingRows"])==155
    result.update(priorWrittenRestoreResultSHA256=previous_spec["result"]["sha256"],priorCopyIntentSHA256=previous_spec["intent"]["sha256"],priorWrittenRestoreUnchanged=False)
    # Recheck protected proof/lease bytes after locks, before qualification.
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
    assert ad["packageCacheRestorationAuthorized"] is False
    retained_before=verify_retained_source_artifact("BEFORE")
    assert retained_before["sha256"]==previous_artifact["sha256"] and previous_artifact["relocationAttempted"] is False
    assert all(retained_before["after"][key]==previous_artifact["after"][key] for key in ("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","birthTimeSeconds"))
    source_before=source_identity("source-before")
    assert source_before==previous_intent["sourceIdentity"]
    assert digest(src/plan["dependencyLockRelativePath"],work_deadline)==plan["dependencyLockSHA256"]
    toolchain=plan["toolchainVersionPlist"]
    ordinary(toolchain["path"],"file",owned=False)
    assert digest(Path(toolchain["path"]),work_deadline)==toolchain["sha256"]
    package_root=Path(cache["packages"]);package=package_root/"repositories"
    ordinary(package_root.parent);ordinary(package_root);ordinary(package)
    assert stat.S_IMODE(package_root.lstat().st_mode)==stat.S_IMODE(package.lstat().st_mode)==0o755
    package_root_existed=previous_package["rootExisted"]
    package_before=previous_package["rows"];package_before_map={x["path"]:x for x in package_before}
    package_before_allocated=previous_package["allocatedBytes"]
    assert not package_root_existed and package_before==[] and package_before_allocated==0
    # Original 54-second cache work cap, clipped to the existing absolute parent window.
    work_deadline=min(work_deadline,time.monotonic()+plan["originalExtraction"]["maximumActiveSeconds"])
    signal.setitimer(signal.ITIMER_REAL,max(.01,work_deadline-time.monotonic()))
    packet_stat=ordinary(packet,"file")
    assert packet_stat.st_size==plan["packet"]["bytes"] and packet_stat.st_nlink==1
    packet_before=packet_state(packet_stat)
    fd=os.open(packet,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as packet_handle:
        assert packet_state(os.fstat(packet_handle.fileno()))==packet_before==previous_intent["packet"]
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
            package_prefix=plan["packageRestoration"]["archivePrefix"]
            assert package_prefix=="packages/7395facf8adaf75d2e6598e8/"
            package_selected=[dict(x,path=x["path"][len(package_prefix):],mode=int(x["mode"],8)) for x in original_rows if x["path"].startswith(package_prefix)]
            assert len(package_selected)==155 and sum(x["kind"]=="file" for x in package_selected)==110
            assert sum(x["kind"]=="directory" for x in package_selected)==45 and sum(x.get("bytes",0) for x in package_selected)==21472824
            package_selected_map={x["path"]:x for x in package_selected};assert len(package_selected_map)==155
            package_repositories={"repositories/"+x for x in plan["repositoryNames"]}
            assert {x[len(package_prefix):] for x in original["selectedDirectories"] if x.startswith(package_prefix)}==package_repositories
            package_missing=[x for x in package_selected if x["path"] not in package_before_map]
            assert package_missing==previous_intent["packageMissingRows"]
            package_repositories_missing="repositories" not in package_before_map
            package_expected_map=dict(package_before_map)
            if package_repositories_missing:package_expected_map["repositories"]={"path":"repositories","kind":"directory","mode":0o755}
            package_expected_map.update({x["path"]:x for x in package_missing})
            package_expected=sorted(package_expected_map.values(),key=lambda x:PurePosixPath(x["path"]))
            product_rows=[x for x in historical_rows if x["kind"]=="file" and x["path"].startswith("checkouts/") and "/.git/" not in x["path"]]
            assert len(product_rows)==1077 and sum(x["bytes"] for x in product_rows)==20976482
            assert all(selected_map.get(x["path"])==x for x in product_rows),"Pinned checkout product/resource bytes differ from accepted historical source"
            raw_expected=selected+[{"path":"checkouts","kind":"directory","mode":0o755},{"path":"repositories","kind":"directory","mode":0o755}]
            raw_expected.sort(key=lambda x:PurePosixPath(x["path"]));expected=[dict(x) for x in raw_expected];alternates=[]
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
            source_forecast=sum(max(4096,((x.get("bytes",0)+4095)//4096)*4096) for x in expected)+4096
            package_forecast=package_before_allocated+sum(max(4096,((x.get("bytes",0)+4095)//4096)*4096) for x in package_missing)
            package_forecast+=4096*int(not package_root_existed)+4096*int(package_repositories_missing)
            forecast=source_forecast+package_forecast+packet_stat.st_blocks*512+plan["evidenceAllowanceBytes"]+131072+retained_before["after"]["allocatedBytes"]
            assert plan["newDiskForecastBytes"]==167772160 and forecast<=plan["newDiskForecastBytes"],"Both caches, packet, retained artifact and evidence exceed explicit160MiB"
            assert forecast==previous_intent["forecastAllocatedBytes"]
            assert not os.path.lexists(plan["newManagedLeasePath"])
            source_live_before=tree_manifest(dest,work_deadline);package_live_before=tree_manifest(package_root,work_deadline)
            before_hash=write(ev/"CACHE-BEFORE.json",{"at":now(),"sourceRoot":str(dest),"sourceRows":source_live_before,"packageRoot":str(package_root),"packageRows":package_live_before})
            expected_hash=write(ev/"EXPECTED-CACHE-FILES.json",{"sourceRows":expected,"packageRows":package_expected,"ordering":"original POSIX Path component order","archiveManifestSHA256":plan["packet"]["manifestSHA256"]})
            result.update(cacheBeforeSHA256=before_hash,expectedCacheFilesSHA256=expected_hash)
            assert source_live_before==expected,"Preserved source tree differs from exact archive plus original five alternates"
            assert package_live_before==package_expected,"Preserved package tree differs from exact prior missing entries and retained siblings"
            source_identity_before=cache_identity(dest,source_live_before);package_identity_before=cache_identity(package_root,package_live_before)
            before_identity_hash=write(ev/"CACHE-IDENTITIES-BEFORE.json",{"source":source_identity_before,"package":package_identity_before})
            result["cacheIdentitiesBeforeSHA256"]=before_identity_hash
            inodes={(x["device"],x["inode"]) for x in source_identity_before if x["kind"]=="file"}
            package_start_inodes={(x["device"],x["inode"]) for x in package_identity_before if x["kind"]=="file"}
            assert len(inodes)==1313 and len(package_start_inodes)==110 and not inodes.intersection(package_start_inodes)
            assert (packet_stat.st_dev,packet_stat.st_ino) not in inodes|package_start_inodes
            retained_allocation=allocated(dest)+allocated(package_root)+packet_stat.st_blocks*512+retained_before["after"]["allocatedBytes"]+plan["evidenceAllowanceBytes"]+131072
            assert retained_allocation<=plan["newDiskForecastBytes"],"Retained caches, packet, artifact and evidence exceed explicit160MiB"
            write(ev/"QUALIFICATION-INTENT.json",{"at":now(),"operationKind":plan["operationKind"],"priorResultSHA256":previous_spec["result"]["sha256"],
                  "priorCopyIntentSHA256":previous_spec["intent"]["sha256"],"beforeSHA256":before_hash,"expectedSHA256":expected_hash,"beforeIdentitiesSHA256":before_identity_hash,
                  "sourceRoot":str(dest),"packageRoot":str(package_root),"sourceIdentity":source_before,"retainedAllocationWithEvidenceAllowance":retained_allocation,
                  "sourceWrites":0,"cacheWrites":0,"packageWrites":0,"artifactMoves":0,"noAutomaticRepair":True})
        cache["sources"]=str(dest)
        pins_after=verify_pins("pins-after",work_deadline);clean_all(dest/"checkouts","all-clean-after")
        for pin in original["pins"]:
            bare=dest/"repositories"/pin["repository"];ordinary(bare)
            assert not os.path.lexists(bare/"objects/info/alternates"),"Foreign bare-object alternate"
            probe("commit-"+pin["checkout"],["/usr/bin/git","--git-dir",str(bare),"cat-file","-e",pin["revision"]+"^{commit}"],5)
            probe("connectivity-"+pin["checkout"],["/usr/bin/git","--git-dir",str(bare),"fsck","--no-reflogs","--connectivity-only"],5)
            package_bare=package/pin["repository"];ordinary(package_bare)
            assert not os.path.lexists(package_bare/"objects/info/alternates"),"Package repository borrows external objects"
            probe("package-commit-"+pin["checkout"],["/usr/bin/git","--git-dir",str(package_bare),"cat-file","-e",pin["revision"]+"^{commit}"],5)
            probe("package-connectivity-"+pin["checkout"],["/usr/bin/git","--git-dir",str(package_bare),"fsck","--no-reflogs","--connectivity-only"],5)
        after=tree_manifest(dest,work_deadline);package_after=tree_manifest(package_root,work_deadline)
        after_hash=write(ev/"CACHE-AFTER.json",{"at":now(),"sourceRoot":str(dest),"sourceRows":after,"packageRoot":str(package_root),"packageRows":package_after})
        result["cacheAfterSHA256"]=after_hash
        assert after==expected==source_live_before,"Preserved source tree changed or differs beyond original five alternates"
        check_owners(dest,after)
        final_inodes=set()
        for item in after:
            if item["kind"]=="file":
                guard();s=(dest/item["path"]).lstat();key=(s.st_dev,s.st_ino)
                assert s.st_nlink==1 and key in inodes and key not in final_inodes;final_inodes.add(key)
        assert len(final_inodes)==1313
        hash_packet_handle(packet_handle)
        assert packet_state(os.fstat(packet_handle.fileno()))==packet_before==packet_state(ordinary(packet,"file"))
    assert package_after==package_expected==package_live_before,"Package tree changed or differs beyond exact prior missing archive entries"
    assert all(next(x for x in package_after if x["path"]==old["path"])==old for old in package_before)
    check_owners(package_root,package_after)
    package_inodes=set()
    for item in package_selected:
        if item["kind"]=="file":
            guard();current=ordinary(package_root/item["path"],"file");key=(current.st_dev,current.st_ino)
            assert current.st_nlink==1 and key not in package_inodes and key not in final_inodes and key!=(packet_stat.st_dev,packet_stat.st_ino)
            package_inodes.add(key)
    assert len(package_inodes)==110 and package_inodes==package_start_inodes
    source_identity_after=cache_identity(dest,after);package_identity_after=cache_identity(package_root,package_after)
    after_identity_hash=write(ev/"CACHE-IDENTITIES-AFTER.json",{"source":source_identity_after,"package":package_identity_after})
    result["cacheIdentitiesAfterSHA256"]=after_identity_hash
    assert source_identity_after==source_identity_before and package_identity_after==package_identity_before,"Preserved cache identity changed during read-only qualification"
    write(ev/"PACKAGE-AFTER.json",{"at":now(),"root":str(package_root),"rows":package_after,"existingRowsPreserved":True,
          "exactArchivedPackageRows":155,"fivePinnedRepositoriesConnected":True})
    assert source_identity("source-after")==source_before
    assert digest(Path(toolchain["path"]),work_deadline)==toolchain["sha256"]
    assert digest(Path(plan["donorManagedLease"]["path"]),work_deadline)==plan["donorManagedLease"]["sha256"]
    assert not os.path.lexists(plan["newManagedLeasePath"])
    for binding in [plan[k] for k in ("sourceStageResult","sourceStageFull","archiveProfileRead","archiveProfileFull","archiveManagedPlan","priorCopyResult","priorCopyFull")]+[baseline[k] for k in ("copyResult","copyPhysical","cacheFiles","absentResult","absentPhysical","absentDirect")]+[plan["failedCopy03"][k] for k in ("result","physical")]+[prior_restore[k] for k in ("result","physical","soleUntrackedStatus")]:
        assert digest(Path(binding["path"]),work_deadline)==binding["sha256"],"Prior source/copy/absence receipt changed"
    for key in ("result","physical","intent","packageBefore","artifactBefore"):
        binding=previous_spec[key];assert digest(Path(binding["path"]),work_deadline)==binding["sha256"],"Prior05 evidence changed"
    result.update(priorCopyEvidenceUnchanged=True,priorWrittenRestoreUnchanged=True)
    retained_after=verify_retained_source_artifact("AFTER")
    assert all(retained_after["after"][k]==retained_before["after"][k] for k in ("device","inode","bytes","mode","uid","gid","nlink","mtimeNS","birthTimeSeconds"))
    result.update(sourceArtifactFinalQualified=True,retainedSourceArtifact=retained_after,existingPackageEntriesPreserved=True)
    manifest={"schema":"NotebookVerifiedRetainedArchiveCache.v1","source":str(packet),"sourcePacketSHA256":plan["packet"]["sha256"],
              "sourceArchiveManifestSHA256":plan["packet"]["manifestSHA256"],"sourceBefore":raw_expected,
              "destination":str(dest),"destinationAfter":after,"alternateRebindings":[{k:v for k,v in x.items() if k!="newBytes"} for x in alternates],
              "historicalBaselineSHA256":baseline["cacheFiles"]["sha256"],"oldByteBaselineRecreated":False,
              "samePinnedCheckoutProductFiles":1077,"samePinnedCheckoutProductBytes":20976482,"gitMetadataOrigin":"Exact retained archive with only original five alternate path rebindings",
              "packageRoot":str(package_root),"packageBefore":package_live_before,"packageAfter":package_after,"archivedPackageRows":package_selected,
              "existingPackageRowsPreserved":True,"packageMissingRowsRestoredByPrior05":package_missing,"originalRestorePackageBefore":package_before,"full15RootPacketQualified":True,
              "qualificationKind":"READ_ONLY_PRESERVED_RESTORE05","priorFailedRestoreResultSHA256":previous_spec["result"]["sha256"],"priorCopyIntentSHA256":previous_spec["intent"]["sha256"],
              "cacheBeforeSHA256":before_hash,"cacheAfterSHA256":after_hash,"identitiesBeforeSHA256":before_identity_hash,"identitiesAfterSHA256":after_identity_hash,
              "cacheWrites":0,"packageWrites":0,"rowOrdering":"original POSIX Path component order"}
    mp=ev/"CACHE-FILES.json";mh=write(mp,manifest)
    allocated_now=allocated(dest)+allocated(package_root)+allocated(ev)+allocated(plan_path.parent)+packet.stat().st_blocks*512+Path(retained_after["path"]).stat().st_blocks*512
    assert allocated_now<=plan["newDiskForecastBytes"],"Both caches, packet, retained artifact and metadata exceed explicit160MiB"
    guard()
    result.update(outcome="PASS",manifestPath=str(mp),manifestSHA256=mh,sourceUnchanged=True,sourcePacketUnchanged=True,packageCacheUnchanged=True,
                  packageCacheQualified=True,packageRoot=str(package_root),packageEntryCount=len(package_after),packageArchivedEntries=155,packageConnectivityVerified=True,
                  independentFileInodes=True,alternateTargetsOwned=True,pinsAfter=pins_after,connectivityVerified=True,
                  allocatedBytes=allocated_now,forecastAllocatedBytes=forecast,entryCount=len(after),samePinnedCheckoutProductFiles=1077,
                  samePinnedCheckoutProductBytes=20976482,sourceArchiveManifestSHA256=plan["packet"]["manifestSHA256"],
                  packetBefore=packet_before,packetAfter=packet_before,
                  sourceUnchangedScope="Frozen710 tracked inputs, Git HEAD/pins, archive packet and prior preserved artifact verified in place",copyOperation="READ_ONLY qualification of preserved05 trees against exact archive and original five source alternate rebindings")

except BaseException as exc:
    frames=[];trace=exc.__traceback__
    while trace is not None and len(frames)<8:
        frames.append({"file":trace.tb_frame.f_code.co_filename[-256:],"line":trace.tb_lineno,"function":trace.tb_frame.f_code.co_name[:128]})
        trace=trace.tb_next
    result.update(error=type(exc).__name__+": "+str(exc),priorPartialStateUnmodifiedByThisWorker=True,
                  failureTraceback=frames,failureTracebackTruncated=trace is not None)
finally:
    signal.setitimer(signal.ITIMER_REAL,0)
    for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
    result.update(endedAt=now(),elapsedSeconds=time.monotonic()-started,peakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    # Failure is preserved; no deletion, chmod of donor, or automatic retry follows.
    rp=ev/"RESULT.json";h=write(rp,result)
    print(json.dumps({"phase":"TRANSIT_TERMINAL","outcome":result["outcome"],"path":str(rp),"sha256":h,"wireBytes":0,"wireSHA256":hashlib.sha256(b"").hexdigest()}),file=sys.stderr,flush=True)
sys.exit(0 if result["outcome"]=="PASS" else 1)
