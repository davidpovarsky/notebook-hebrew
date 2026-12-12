#!/usr/bin/env python3
"""Exact current0721 SDKExplicit read, narrowed from original3e45; no eligibility or retirement."""
import datetime as dt
import fcntl,hashlib,json,os,re,resource,signal,socket,stat,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750')
CANDIDATE=ROOT/"SDKExplicitPrecompiledModules"
BASE=Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03')
SOURCE="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
OWN_NEW=16*1024*1024
OWN_RSS=256*1024*1024
started=time.monotonic();active_deadline=started+40
locks=[];children=[];evidence=None;evidence_owned=False;plan_path=None
PROTECTED_ROOTS=[ROOT/"Build/Products",ROOT/"Build/ProfileData",ROOT/"Logs"]
PROTECTED_FILES={Path(p) for p in ['/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750/Build/Intermediates.noindex/NotebookKit.build/Debug-iphonesimulator/NotebookKitTests-p.build/Objects-normal/arm64/NotebookKitTests.LinkFileList', '/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750/Build/Intermediates.noindex/NotebookKit.build/Debug-iphonesimulator/NotebookKitTests-p.build/Objects-normal/x86_64/NotebookKitTests.LinkFileList']}
result={"schema":"NotebookCurrent0721ReadOnlyInventory.v1","producer":"explicit current-cache read-only derivative of fb8",
        "controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"INCOMPLETE","eligibility":"NOT_QUALIFIED",
        "deletionAuthorized":False,"archiveAuthorized":False,"protectedWrites":0,"retirementCompleted":False,
        "actualReclaimClaimed":False,"futureFitClaimed":False,"requiresExternalPhysicalClosure":True,
        "budgetsReleased":False,"locks":[],"candidates":[]}


def now():
    return dt.datetime.now(dt.timezone.utc)

def left():
    return active_deadline - time.monotonic()

def require_time(reserve=0):
    assert left() > reserve, "Original active deadline/reserved proof time exhausted"
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    assert peak <= OWN_RSS, "Own bounded helper RSS exceeded"

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            require_time()
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def metadata(p):
    """Reject lexical links, including every ancestor, without following a foreign tree."""
    p = Path(p)
    assert p.is_absolute() and ".." not in p.parts
    for q in reversed((p,) + tuple(p.parents)):
        s = os.lstat(q)
        assert not stat.S_ISLNK(s.st_mode), str(q)
    assert str(p.resolve()) == str(p), str(p)
    s = os.lstat(p)
    return {"path": str(p), "device": s.st_dev, "inode": s.st_ino,
            "uid": s.st_uid, "gid": s.st_gid, "mode": stat.S_IMODE(s.st_mode),
            "type": "directory" if stat.S_ISDIR(s.st_mode) else
                    "file" if stat.S_ISREG(s.st_mode) else "other",
            "logicalBytes": s.st_size, "allocatedBytes": s.st_blocks * 512,
            "mtimeNS": s.st_mtime_ns, "nlink": s.st_nlink}

def run(argv, timeout=3):
    require_time(1)
    limit = min(timeout, left() - 1)
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, start_new_session=True)
    children.append({"pid": p.pid, "pgid": p.pid, "argv": argv})
    try:
        out, err = p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(p.pid, sig)
            except ProcessLookupError:
                pass
            try:
                out, err = p.communicate(timeout=min(.25, max(.01, left())))
                break
            except subprocess.TimeoutExpired:
                continue
        raise RuntimeError("Owned bounded probe timed out; no further mutation")
    children[-1]["returncode"] = p.returncode
    return p.returncode, out, err

def resources():
    rc, out, err = run(["/usr/bin/memory_pressure", "-Q"])
    m = re.search(r"System-wide memory free percentage:\s*(\d+)%", out)
    assert rc == 0 and m, "Memory observation unavailable"
    rc, out, err = run(["/usr/sbin/sysctl", "-n", "hw.memsize"])
    assert rc == 0
    total = int(out)
    rc, out, err = run(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"])
    assert rc == 0
    pressure = int(out)
    v = os.statvfs("/Users/m1")
    return {"freeDiskBytes": v.f_bavail * v.f_frsize,
            "availableRAMBytes": total * int(m.group(1)) // 100, "pressure": pressure,
            "ownPeakRSSBytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}

def producer_census():
    rc, out, err = run(["/bin/ps", "-axo", "pid=,ppid=,pgid=,uid=,comm="])
    assert rc == 0
    rows = [s for s in out.splitlines()
            if any(t in s.lower() for t in ("xcodebuild", "swift-frontend", "xctest", "clang"))]
    assert not rows, {"unjoinedProducers": rows}
    return {"exit": rc, "matchingProducers": rows}

def no_handles():
    # The same original no-holder predicate, narrowed to the one exact owned SDK cache.
    rc, out, err = run(["/usr/sbin/lsof", "-n", "-P", "+D", str(CANDIDATE)], 4)
    assert rc == 1 and out == "" and err == "", "Live/unavailable owned-tree handles"
    return {"argv": ["/usr/sbin/lsof", "-n", "-P", "+D", str(CANDIDATE)],
            "exit": rc, "stdout": out, "stderr": err}

def source_check(source_root, manifest, selected_inodes):
    assert manifest["sourceSHA"] == SOURCE and len(manifest["files"]) == 710
    assert str(source_root).startswith("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/")
    assert source_root.name == "source" and not source_root.is_relative_to(ROOT)
    for e in manifest["files"]:
        require_time()
        p = source_root / e["path"]
        assert p.is_relative_to(source_root)
        a = metadata(p)
        assert a["type"] == "file" and a["uid"] == 501 and a["gid"] == 20
        assert a["logicalBytes"] == e["bytes"] and sha_file(p) == e["sha256"], str(p)
        assert (a["device"], a["inode"]) not in selected_inodes, "Source aliases selected cache file"
    return {"sourceSHA": SOURCE, "root": str(source_root), "filesExact": 710,
            "noSelectedCacheInodeAlias": True}

def source_and_modes(manifest, selected_inodes):
    checked = source_check(Path(P["currentSource"]["root"]), manifest, selected_inodes)
    for ent in manifest["files"]:
        require_time()
        actual = metadata(Path(P["currentSource"]["root"]) / ent["path"])
        assert actual["mode"] == int(ent["mode"], 8) & 0o7777, ent["path"]
    rc, head, err = run(["/usr/bin/git", "-C", P["currentSource"]["root"], "rev-parse", "HEAD"], 3)
    assert rc == 0 and head.strip() == SOURCE and err == ""
    rc, status, err = run(["/usr/bin/git", "-C", P["currentSource"]["root"], "status", "--porcelain", "--untracked-files=no"], 3)
    assert rc == 0 and status == "" and err == ""
    checked.update(modesExact=True, genuineGitHEAD=head.strip(), trackedClean=True)
    return checked

def bound_receipt(binding):
    require_time()
    p = Path(binding["path"])
    m = metadata(p)
    assert m["type"] == "file" and (m["uid"], m["gid"]) == (501, 20)
    raw = p.read_bytes()
    assert len(raw) <= OWN_NEW and sha_bytes(raw) == binding["sha256"]
    return json.loads(raw)

def pin_check():
    """Read the exact four copied pins used by completed current BFT02."""
    base = Path(P["currentPins"]["root"])
    assert str(base) == "/Users/m1/caches/managed/sources/0721da7b4bbcb2bb428dd750"
    rows = []
    for pin in P["currentPins"]["pins"]:
        require_time()
        path = base / pin["path"]
        m = metadata(path)
        assert m["type"] == "directory" and (m["uid"], m["gid"]) == (501, 20)
        rc, head, err = run(["/usr/bin/git", "-C", str(path), "rev-parse", "HEAD"], 3)
        assert rc == 0 and head.strip() == pin["HEAD"] and err == "", str(path)
        rc, status, err = run(["/usr/bin/git", "-C", str(path), "status", "--porcelain", "--untracked-files=all"], 3)
        assert rc == 0 and status == "" and err == "", str(path)
        alt = path / ".git/objects/info/alternates"
        a = metadata(alt)
        assert a["type"] == "file" and a["nlink"] == 1 and (a["uid"], a["gid"]) == (501, 20)
        target = base / "repositories" / P["currentPins"]["alternateMap"][path.name] / "objects"
        assert alt.read_text() == str(target) + "\n"
        assert not os.path.lexists(target / "info/alternates")
        rows.append({"path": str(path), "HEAD": head.strip(), "trackedAndUntrackedClean": True,
                     "alternates": a, "alternatesSHA256": sha_file(alt), "target": str(target)})
    assert len(rows) == 4
    return rows

def storage_budget(additional=0, terminal=False):
    require_time() if not terminal else None
    total = 8192
    for base in (plan_path.parent, evidence):
        if base is not None and base.exists():
            for p in base.iterdir():
                s = p.lstat()
                assert stat.S_ISREG(s.st_mode), "Unexpected evidence/control entry"
                total += s.st_blocks * 512
    limit = OWN_NEW - (0 if terminal else 1024 * 1024)
    assert total + ((additional + 4095) // 4096) * 4096 <= limit, "Original 16 MiB metadata budget"
    return total

def write_raw(name, raw, terminal=False):
    assert Path(name).name == name and name not in (".", "..")
    storage_budget(len(raw), terminal)
    p = evidence / name
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    return {"path": str(p), "bytes": len(raw), "sha256": sha_bytes(raw)}

def write_json(name, value):
    return write_raw(name, (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode())

def read_exact_file(binding, retain_name=None):
    require_time()
    p = Path(binding["path"]); before = metadata(p)
    assert before["type"] == "file" and before["logicalBytes"] <= binding.get("maxBytes", 1048576)
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        s = os.fstat(f.fileno())
        identity = (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_size,s.st_nlink,s.st_mtime_ns)
        expected = tuple(before[k] for k in ("device","inode","uid","gid","mode","logicalBytes","nlink","mtimeNS"))
        assert stat.S_ISREG(s.st_mode) and identity == expected
        raw = f.read(binding.get("maxBytes",1048576)+1)
        after = os.fstat(f.fileno())
        assert identity == (after.st_dev,after.st_ino,after.st_uid,after.st_gid,stat.S_IMODE(after.st_mode),after.st_size,after.st_nlink,after.st_mtime_ns)
    assert len(raw) == before["logicalBytes"] and metadata(p) == before
    assert sha_bytes(raw) == binding["sha256"], str(p)
    receipt = {"source":before,"sha256":binding["sha256"],"notExecuted":True}
    if retain_name is not None:receipt["retainedRaw"] = write_raw(retain_name,raw)
    return raw, receipt

def inventory_root(path, object_only):
    require_time()
    p=Path(path)
    assert p.is_relative_to(ROOT) and p not in PROTECTED_ROOTS
    if not os.path.lexists(p):
        return {"path":str(p),"present":False,"objectOnly":object_only,"directories":[],"files":[]}
    root=metadata(p)
    assert root["type"]=="directory" and (root["uid"],root["gid"])==(501,20)
    dirs=[];files=[]
    for dr,ds,fs in os.walk(p,followlinks=False):
        require_time(3)
        d=metadata(dr)
        assert d["type"]=="directory" and (d["uid"],d["gid"],d["device"])==(501,20,root["device"])
        dirs.append(d)
        for n in ds:
            m=metadata(Path(dr)/n);assert m["type"]=="directory" and m["device"]==root["device"]
        for n in fs:
            require_time(3)
            q=Path(dr)/n;m=metadata(q)
            assert m["type"]=="file" and (m["uid"],m["gid"],m["device"])==(501,20,root["device"])
            assert m["nlink"]==1,"Alias/hardlink requires separate assessment"
            candidate=(not object_only) or q.suffix==".o"
            assert not any(q==protected or q.is_relative_to(protected) for protected in PROTECTED_ROOTS)
            if q in PROTECTED_FILES:candidate=False
            m["candidateKind"]="object" if candidate and object_only else "typed-compiler-cache" if candidate else "protected-nonobject"
            files.append(m)
            assert len(files)+len(dirs)<=30000,"Bounded metadata member limit"
    files.sort(key=lambda x:x["path"]);dirs.sort(key=lambda x:x["path"])
    candidates=[x for x in files if x["candidateKind"]!="protected-nonobject"]
    return {"path":str(p),"present":True,"objectOnly":object_only,"root":root,
            "fileCount":len(files),"candidateFileCount":len(candidates),
            "candidateLogicalBytes":sum(x["logicalBytes"] for x in candidates),
            "candidateAllocatedBytesNotReclaim":sum(x["allocatedBytes"] for x in candidates),
            "allocatedDirectoryBytes":sum(x["allocatedBytes"] for x in dirs),
            "directories":dirs,"files":files}

def product_metadata(manifest, base_path):
    base=Path(base_path);assert str(base) in P["productRoots"]
    entries=manifest["entries"]
    assert len(entries)==260
    actual={str(p.relative_to(base)) for p in base.rglob("*")}
    assert actual=={x["path"] for x in entries if x["path"]!="."}
    rows=[]
    for ent in entries:
        require_time()
        p=base/ent["path"];m=metadata(p)
        assert (m["uid"],m["gid"])==(501,20) and m["type"]==ent["type"] and m["mode"]==ent["mode"]
        if m["type"]=="file":assert m["logicalBytes"]==ent["bytes"]
        else:assert m["type"]=="directory"
        rows.append(m)
    return rows


def protected_metadata():
    """Metadata stability of the already retained native evidence; no cache sibling scan."""
    root=Path(P["nativeEvidenceRoot"])
    assert root==BASE/"evidence/callback-native-mac1-02"
    rows=[];base=metadata(root)
    assert base["type"]=="directory" and (base["uid"],base["gid"])==(501,20)
    for dr,ds,fs in os.walk(root,followlinks=False):
        require_time(3)
        m=metadata(dr);assert m["type"]=="directory" and (m["uid"],m["gid"],m["device"])==(501,20,base["device"])
        rows.append(m)
        for n in ds:
            m=metadata(Path(dr)/n);assert m["type"]=="directory" and (m["uid"],m["gid"],m["device"])==(501,20,base["device"])
        for n in fs:
            require_time(3)
            m=metadata(Path(dr)/n);assert m["type"]=="file" and (m["uid"],m["gid"],m["device"])==(501,20,base["device"])
            rows.append(m)
        assert len(rows)<=4096
    rows.sort(key=lambda x:x["path"])
    assert len(rows)==167,"Actual retained native evidence membership changed"
    xc=metadata(root/"result.xcresult");assert xc["type"]=="directory"
    top=[]
    for value in P["protectedTopRoots"]:
        p=Path(value)
        assert p in (ROOT/"Build/ProfileData",ROOT/"Logs",BASE/"evidence/native35db-device-retirement-03/retained-device-logs")
        if os.path.lexists(p):
            m=metadata(p);assert m["type"]=="directory" and (m["uid"],m["gid"])==(501,20)
            top.append(m)
        else:
            assert p!=BASE/"evidence/native35db-device-retirement-03/retained-device-logs"
            top.append({"path":str(p),"present":False})
    return {"nativeEvidence":rows,"nativeEvidenceEntries":167,"xcresult":xc,"topRootMetadata":top}


try:
    assert len(sys.argv)==5
    inputs_path,plan_path,admission_path=map(Path,sys.argv[1:4])
    assert sha_file(admission_path)==sys.argv[4]
    A=json.loads(admission_path.read_bytes())
    assert sha_file(plan_path)==A["planSHA256"]
    P=json.loads(plan_path.read_bytes())
    assert P["schema"]=="NotebookCurrent0721ReadOnlyInventoryPlan.v1"
    assert P["helperSHA256"]==sha_file(__file__) and P["inputsSHA256"]==sha_file(inputs_path)
    assert json.loads(inputs_path.read_bytes())==P["inventoryScope"]
    assert P["inventoryScope"]["objectRoots"]==[] and P["inventoryScope"]["typedCacheRoots"]==[str(CANDIDATE)]
    assert A["rootConversation"]=="conv-3ffe18bd91cf4ed6903e9176b701739a"
    assert A["authorizedByRoot"] is True and A["authorizeReadOnlyQualification"] is True
    assert A["authorizeRetirement"] is False and A["authorizeArchive"] is False
    assert A["rootConfirmsNoCurrent0721Writer"] is True and A["currentConsumerEvidence"]
    assert A["currentPeerEvidence"] and A["rootAdmissionReference"]
    assert (P["wholeSeconds"],P["activeSeconds"],P["closureSeconds"])==(60,40,20)
    assert P["ownNewDiskBytes"]==OWN_NEW and P["ownRSSBytes"]==OWN_RSS
    assert A["osDiskReserveBytes"]>=4294967296 and A["osRAMReserveBytes"]>=2684354560
    assert type(A["peerNewDiskBytes"]) is int and A["peerNewDiskBytes"]>=536870912
    assert type(A["peerRAMBytes"]) is int and A["peerRAMBytes"]>=536870912
    assert 0<=(now()-dt.datetime.fromisoformat(A["atUTC"])).total_seconds()<=120
    assert now()<dt.datetime.fromisoformat(A["startByUTC"])
    remaining=(dt.datetime.fromisoformat(A["hardDeadlineUTC"])-now()).total_seconds()
    assert 20<remaining<=60
    active_deadline=min(active_deadline,time.monotonic()+remaining-20);require_time(25)
    assert os.getuid()==501 and os.getgid()==20 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
    assert run(["/bin/launchctl","print","gui/501"])[0]==0
    os.environ.update(GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
    result["entryResources"]=resources();r=result["entryResources"]
    assert r["pressure"]<4 and r["ownPeakRSSBytes"]<=OWN_RSS
    assert r["freeDiskBytes"]>=A["osDiskReserveBytes"]+A["peerNewDiskBytes"]+OWN_NEW
    assert r["availableRAMBytes"]>=A["osRAMReserveBytes"]+A["peerRAMBytes"]+OWN_RSS
    result["producerCensusBefore"]=producer_census()
    evidence=Path(P["evidenceRoot"])
    assert evidence==BASE/"evidence/current0721-sdkexplicit-readonly-01" and not os.path.lexists(evidence)
    par=metadata(evidence.parent);assert par["type"]=="directory" and (par["uid"],par["gid"])==(501,20)
    evidence.mkdir(mode=0o700);evidence_owned=True
    result.update(startedUTC=now().isoformat(),planSHA256=A["planSHA256"],admissionSHA256=sys.argv[4])
    for item in P["locks"]:
        p=Path(item["path"]);m=metadata(p)
        assert m["type"]=="file" and all(m[k]==item[k] for k in ("device","inode","uid","gid","mode"))
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            s=os.fstat(fd);assert (s.st_dev,s.st_ino)==(m["device"],m["inode"])
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException:os.close(fd);raise
        locks.append(fd);result["locks"].append(m)
    lease_raw,lease_receipt=read_exact_file(P["finishedLease"])
    lease=json.loads(lease_raw)
    assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["job_key"]=="0721da7b4bbcb2bb428dd750"
    assert lease["derived"]==str(ROOT) and lease["workspace"]==P["packageRoot"]
    result["finishedLeaseBefore"]=lease_receipt
    receipts={k:bound_receipt(v) for k,v in P["immutableReceipts"].items()}
    assert receipts["bftResult"]["outcome"]=="FAILED" and receipts["bftPhysical"]["physicalClosureConfirmed"] is True
    assert receipts["bftPhysical"]["resultSHA256"]==P["immutableReceipts"]["bftResult"]["sha256"]
    assert receipts["qualifierResult"]["outcome"]=="PASS" and receipts["qualifierResult"]["compilerRanThisPhase"] is False
    assert receipts["qualifierPhysical"]["physicalClosureConfirmed"] is True
    assert receipts["qualifierPhysical"]["resultSHA256"]==P["immutableReceipts"]["qualifierResult"]["sha256"]
    native=receipts["nativeResult"];nf=receipts["nativePhysical"]
    assert native["outcome"]=="PASS" and native["runtimeExecuted"] is True
    assert native["sourceMismatchesAfter"]==[] and native["appProductMismatchesAfter"]==[]
    ts=native["testSummary"]
    assert (ts["totalTestCount"],ts["passedTests"],ts["failedTests"],ts["skippedTests"],ts["expectedFailures"])==(2,2,0,0,0)
    assert nf["physicalClosureConfirmed"] is True and nf["resultSHA256"]==P["immutableReceipts"]["nativeResult"]["sha256"]
    assert nf["managedLease"]["sha256"]==P["finishedLease"]["sha256"]
    prior=receipts["lastCapacityResult"];pf=receipts["lastCapacityPhysical"]
    assert prior["outcome"]=="EXACT_COMPLETED_DEVICE_RETIRED" and prior["retirementCompleted"] is True
    assert prior["protectedRetentionVerified"] is True and prior["sourceFilesExact"]==710 and prior["nativeEvidenceEntriesRetained"]==167
    assert prior["finishedLeaseSHA256"]==P["finishedLease"]["sha256"]
    assert pf["physicalClosureConfirmed"] is True and pf["withinOriginalWholeDeadline"] is True
    assert pf["resultSHA256"]==P["immutableReceipts"]["lastCapacityResult"]["sha256"]
    source_manifest=receipts["sourceManifest"]
    assert len(source_manifest["files"])==710 and source_manifest["sourceSHA"]==SOURCE
    assert sha_file(P["buildLog"]["path"])==P["buildLog"]["sha256"]
    historical=P["historicalCandidate"]["root"]
    current_root=metadata(CANDIDATE)
    assert all(current_root[k]==historical[k] for k in ("path","type","device","inode","uid","gid","mode"))
    result["candidateRootIdentity"]=current_root
    result["historicalCandidateReference"]=P["historicalCandidate"]
    result["openHandlesBefore"]=no_handles()
    assert P["productRoots"]==[str(ROOT/"Build/Products"),str(BASE/"evidence/callback-qualification-mac1-02/preserved-products")]
    product_rows=[product_metadata(receipts["products"],base) for base in P["productRoots"]]
    protected_identities={(x["device"],x["inode"]) for rows in product_rows for x in rows if x["type"]=="file"}
    protected_other=protected_metadata()
    protected_before=[]
    for item in P["protectedExactFiles"]:
        raw,row=read_exact_file(item);protected_before.append(row)
    tool_raw,tool_receipt=read_exact_file(P["toolSource"],"MAC-STORAGE-SOURCE.py.raw")
    descriptor_raw,descriptor_receipt=read_exact_file(P["descriptor"],"NATIVE.xctestrun.raw")
    result["toolSource"]=tool_receipt;result["descriptor"]=descriptor_receipt
    result["sourceBefore"]=source_and_modes(source_manifest,set())
    result["pinsBefore"]=pin_check()
    seen=set();snapshots=[]
    for index,path in enumerate(P["inventoryScope"]["objectRoots"]+P["inventoryScope"]["typedCacheRoots"]):
        snap=inventory_root(path,index<len(P["inventoryScope"]["objectRoots"]))
        for row in snap["files"]:
            if row["candidateKind"]!="protected-nonobject":
                ident=(row["device"],row["inode"])
                assert ident not in seen and ident not in protected_identities
                seen.add(ident)
        snapshots.append(snap)
        assert len((json.dumps(snap,sort_keys=True,separators=(",",":"))+"\n").encode())<=1024*1024,"Single bounded candidate manifest"
        proof=write_json("CANDIDATE-%02d.json"%index,snap)
        result["candidates"].append({k:v for k,v in snap.items() if k not in ("files","directories")}|{"manifest":proof})
    for snap in snapshots:
        again=inventory_root(snap["path"],snap["objectOnly"])
        assert again==snap,"Current metadata changed during read"
    assert [product_metadata(receipts["products"],base) for base in P["productRoots"]]==product_rows
    assert protected_metadata()==protected_other
    for item,before in zip(P["protectedExactFiles"],protected_before):
        assert read_exact_file(item)[1]==before
    assert read_exact_file(P["toolSource"])[0]==tool_raw and read_exact_file(P["descriptor"])[0]==descriptor_raw
    assert read_exact_file(P["finishedLease"])[0]==lease_raw
    result["sourceAfter"]=source_and_modes(source_manifest,seen)
    assert result["sourceAfter"]==result["sourceBefore"]
    result["pinsAfter"]=pin_check();assert result["pinsAfter"]==result["pinsBefore"]
    result["openHandlesAfter"]=no_handles();result["producerCensusAfter"]=producer_census()
    require_time()
    result.update(outcome="READ_ONLY_CURRENT_INVENTORY_COMPLETE",eligibility="NOT_QUALIFIED",
                  candidateFiles=sum(x.get("candidateFileCount",0) for x in snapshots),
                  allocatedBytesNotReclaim=sum(x.get("candidateAllocatedBytesNotReclaim",0) for x in snapshots),
                  currentMetadataStable=True,finishedLeaseUnchanged=True,
                  protectedProductsMetadataStable=True,protectedProductsContentRehashed=False,
                  preservedProductsMetadataStable=True,native167MetadataStable=True,protectedTopRootMetadataStable=True,
                  protectedExactFilesStable=True,source710Exact=True,fourPinsUnchanged=True,
                  toolSourceRetrievedNotExecuted=True,xctestrunRetrievedNotExecuted=True)
except BaseException as ex:
    result["error"]={"type":type(ex).__name__,"message":str(ex)}
finally:
    for fd in reversed(locks):
        fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
    result.update(ownLocksReleased=True,children=children,endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-started)
    if evidence_owned:
        write_raw("RESULT.json",(json.dumps(result,indent=2,sort_keys=True)+"\n").encode(),terminal=True)
    print(json.dumps(result,sort_keys=True),flush=True)
sys.exit(0 if result["outcome"]=="READ_ONLY_CURRENT_INVENTORY_COMPLETE" else 1)
