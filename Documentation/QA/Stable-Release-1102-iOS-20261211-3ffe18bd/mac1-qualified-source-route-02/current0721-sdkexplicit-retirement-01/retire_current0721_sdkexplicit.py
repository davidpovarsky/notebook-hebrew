#!/usr/bin/env python3
"""Exact267 current SDK module-leaf derivative of original036f via500678; no directories or other roots."""
import datetime as dt
import fcntl,hashlib,json,os,re,resource,signal,socket,stat,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path("/Users/m1/caches/managed/derived/0721da7b4bbcb2bb428dd750")
BASE=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
CACHE_ROOT=ROOT/"SDKExplicitPrecompiledModules"
SOURCE="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
INVENTORY_SHA="ea0a5bbf6e7719ae60670251f70be2a0a2abb3f2079fea16051b01a760f592ec"
PRODUCTS_SHA="74890416edbf080a3d8331cfd4f564c53eba70ff863411c133adfe61149adf8d"
SOURCE_MANIFEST_SHA="731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007"
LEASE=Path("/Users/m1/.local/state/mac-storage/leases/0721da7b4bbcb2bb428dd750.json")
LEASE_SHA="f645f32d1639d05c60efa37c17b6d3f0f31074764c7d3c084914a38af5c5daa8"
PRESERVED_PRODUCTS=BASE/"evidence/callback-qualification-mac1-02/preserved-products"
OWN_NEW=16*1024*1024;OWN_RSS=256*1024*1024
started=time.monotonic();active_deadline=started+40
locks=[];children=[];journal=None;evidence=None;evidence_owned=False;plan_path=None
result={"schema":"NotebookCurrent0721SDKRetirement.v1","producer":"exact SDK267 derivative of reviewed500678 and036f",
        "controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"REFUSED",
        "deletedFiles":0,"deletedDirectories":0,"deletionAuthorized":True,"archiveAuthorized":False,
        "deletionStarted":False,"retirementCompleted":False,"protectedWrites":0,"excludedCacheWrites":0,
        "encryptedCustodyClaimed":False,"actualReclaimClaimed":False,"futureOperationFitClaimed":False,
        "requiresExternalPhysicalClosure":True,"budgetsReleased":False,"protectedRetentionVerified":False,"locks":[]}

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


def same_file(p, expected):
    a = metadata(p)
    keys = ("device", "inode", "uid", "gid", "mode", "logicalBytes", "mtimeNS")
    assert a["type"] == "file" and a["nlink"] == 1
    assert all(a[k] == expected[k] for k in keys), str(p)
    return a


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
    # The original no-holder predicate is confined to the one exact SDK cache.
    rc, out, err = run(["/usr/sbin/lsof", "-n", "-P", "+D", str(CACHE_ROOT)], 4)
    assert rc == 1 and out == "" and err == "", "Live/unavailable owned-tree handles"
    return {"argv": ["/usr/sbin/lsof", "-n", "-P", "+D", str(CACHE_ROOT)],
            "exit": rc, "stdout": out, "stderr": err}


def write_json(name, value):
    require_time()
    p = evidence / name
    with p.open("x") as f:
        json.dump(value, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    assert p.stat().st_size <= OWN_NEW
    return {"path": str(p), "sha256": sha_file(p)}


def checkpoint(kind, data, durable=False):
    row = {"atUTC": now().isoformat(), "kind": kind, **data}
    journal.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    journal.flush()
    if durable:
        os.fsync(journal.fileno())
    assert journal.tell() < OWN_NEW // 2


def product_check(base, manifest):
    expected = manifest["entries"]
    actual = {str(p.relative_to(base)) for p in base.rglob("*")}
    assert actual == {e["path"] for e in expected if e["path"] != "."}
    checked = []
    for ent in expected:
        require_time()
        p = base / ent["path"]
        a = metadata(p)
        assert a["uid"] == 501 and a["gid"] == 20
        assert a["type"] == ent["type"] and a["mode"] == ent["mode"], str(p)
        if ent["type"] == "file":
            assert a["logicalBytes"] == ent["bytes"] and sha_file(p) == ent["sha256"], str(p)
        else:
            assert ent["type"] == "directory", "Unexpected original product entry type"
        checked.append(ent["path"])
    return {"path": str(base), "manifestSHA256": PRODUCTS_SHA,
            "entriesChecked": len(checked), "allBytesModesAndPathsExact": True}


def metadata_check(inv, selected_absent=False):
    """Exact267 current typed-cache members; retain the root and reject every unselected member."""
    target=Path(P["selection"]["root"])
    assert target==CACHE_ROOT and inv["path"]==str(target) and inv["objectOnly"] is False
    expected={x["path"]:x for x in inv["files"]}
    assert len(expected)==len(inv["files"])==267
    assert all(x["candidateKind"]=="typed-compiler-cache" for x in expected.values())
    found=set();dirs={}
    for dr,ds,fs in os.walk(target,followlinks=False):
        require_time()
        d=metadata(dr)
        assert d["type"]=="directory" and (d["uid"],d["gid"],d["device"])==(501,20,inv["root"]["device"])
        dirs[str(dr)]=d
        for n in ds:
            m=metadata(Path(dr)/n)
            assert m["type"]=="directory" and (m["uid"],m["gid"],m["device"])==(501,20,inv["root"]["device"])
        for n in fs:
            p=str(Path(dr)/n);m=metadata(p)
            assert m["type"]=="file" and (m["uid"],m["gid"],m["device"],m["nlink"])==(501,20,inv["root"]["device"],1)
            assert p in expected,"New SDK cache member; preserve and stop"
            found.add(p)
    assert found==(set() if selected_absent else set(expected)),"Missing/new exact SDK cache member"
    assert set(dirs)=={d["path"] for d in inv["directories"]}=={str(target)}
    for old in inv["directories"]:
        cur=dirs[old["path"]]
        assert all(cur[k]==old[k] for k in ("device","inode","uid","gid","mode","type"))
    result["typedCacheMembershipAfter" if selected_absent else "typedCacheMembershipBefore"]={
        "inventorySHA256":INVENTORY_SHA,"currentOriginalFileCount":267,
        "selectedFiles":267,"protectedNonselectedFiles":0,"currentFileCount":len(found),
        "selectedAbsentPhase":selected_absent,"directoriesPreserved":len(dirs)}
    return []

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


def candidate_snapshot(inv):
    """Only the267 exact direct SDK cache files:266 .pcm and the known empty timestamp."""
    assert inv["path"]==str(CACHE_ROOT) and inv["present"] is True and inv["objectOnly"] is False
    assert inv["fileCount"]==inv["candidateFileCount"]==267
    assert inv["candidateAllocatedBytesNotReclaim"]==211652608 and inv["candidateLogicalBytes"]==211071456
    assert len(inv["directories"])==1 and inv["directories"][0]==inv["root"]
    assert metadata(CACHE_ROOT)==inv["root"],"Exact SDK root changed since completed read"
    assert P["excludedRootMetadata"]==[],"No sibling inventory or historical-root rebinding"
    rows=inv["files"];assert len(rows)==267 and all(x["candidateKind"]=="typed-compiler-cache" for x in rows)
    assert sum(x["allocatedBytes"] for x in rows)==211652608 and sum(x["logicalBytes"] for x in rows)==211071456
    files=[];pcm=0;stamp=0
    for old in rows:
        p=Path(old["path"]);assert p.parent==CACHE_ROOT
        if p.suffix==".pcm":pcm+=1
        else:
            assert p.name=="modules.timestamp" and old["logicalBytes"]==0
            stamp+=1
        a=same_file(p,old)
        assert a["allocatedBytes"]==old["allocatedBytes"] and (a["uid"],a["gid"])==(501,20)
        files.append(a)
    assert (pcm,stamp)==(266,1)
    assert len({x["path"] for x in files})==len({(x["device"],x["inode"]) for x in files})==267
    return [],files

def unlink_exact(row):
    p = Path(row["path"])
    same_file(p, row)
    parent = metadata(p.parent)
    assert parent["type"] == "directory"
    fd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        assert (s.st_dev, s.st_ino) == (parent["device"], parent["inode"])
        os.unlink(p.name, dir_fd=fd)
    finally:
        os.close(fd)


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



def storage_budget(additional=0, terminal=False):
    if not terminal: require_time()
    total = 8192
    for base in (plan_path.parent, evidence):
        if base is not None and base.exists():
            for p in base.iterdir():
                s = p.lstat()
                assert stat.S_ISREG(s.st_mode), "Unexpected evidence/control entry"
                total += s.st_blocks * 512
    limit = OWN_NEW - (0 if terminal else 1024*1024)
    assert total + ((additional+4095)//4096)*4096 <= limit, "Original16MiB metadata cap"
    return total

def preserved_root_identities():
    rows = []
    for path in P["protectedTopRoots"]:
        p = Path(path)
        if not os.path.lexists(p):
            rows.append({"path":str(p),"present":False}); continue
        m = metadata(p)
        assert m["type"] == "directory" and (m["uid"],m["gid"]) == (501,20)
        rows.append({"present":True,**m})
    return rows

def exact_protected_inputs():
    rows = []
    for b in P["protectedExactFiles"]+[P["descriptor"],P["toolSource"]]:
        p=Path(b["path"]);a=metadata(p)
        assert a["type"]=="file" and (a["uid"],a["gid"])==(501,20)
        digest=sha_file(p)
        assert digest==b["sha256"] and metadata(p)==a
        rows.append({**a,"sha256":digest})
    return rows

def protected_native_snapshot():
    """Retain all167 native entries by bytes and metadata; no cache sibling scan."""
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
            digest=sha_file(Path(dr)/n)
            assert metadata(Path(dr)/n)==m,"Native evidence changed during hashing"
            rows.append({**m,"sha256":digest})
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
    assert P["schema"]=="NotebookCurrent0721SDKRetirementPlan.v1"
    assert P["helperSHA256"]==sha_file(__file__) and P["inputsSHA256"]==sha_file(inputs_path)
    assert json.loads(inputs_path.read_bytes())==P["selection"]
    assert A["rootConversation"]=="conv-3ffe18bd91cf4ed6903e9176b701739a"
    assert A["authorizedByRoot"] is True and A["authorizeExactCurrent0721Retirement"] is True
    assert A["authorizeRetirement"] is True and A["authorizeArchive"] is False
    assert A["rootConfirmsNoCurrent0721Writer"] is True and A["rootConfirmsNoSelectedCacheConsumer"] is True
    assert A["currentConsumerEvidence"] and A["currentPeerEvidence"] and A["rootAdmissionReference"]
    assert P["selection"]["cacheRootsAuthorized"] is False and P["selection"]["directoryRemovalAuthorized"] is False
    assert P["selection"]["typedCacheLeafFilesAuthorized"] is True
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
    assert evidence==BASE/"evidence/current0721-sdkexplicit-retirement-01" and not os.path.lexists(evidence)
    par=metadata(evidence.parent);assert par["type"]=="directory" and (par["uid"],par["gid"])==(501,20)
    evidence.mkdir(mode=0o700);evidence_owned=True
    journal=(evidence/"PATH-OUTCOMES.jsonl").open("x")
    result.update(startedUTC=now().isoformat(),planSHA256=A["planSHA256"],admissionSHA256=sys.argv[4],
                  sourceManifestSHA256=SOURCE_MANIFEST_SHA,decision="Exact267 completed SDK compiler-cache files only; directory retained; no future-fit claim")
    for item in P["locks"]:
        p=Path(item["path"]);m=metadata(p)
        assert m["type"]=="file" and all(m[k]==item[k] for k in ("device","inode","uid","gid","mode"))
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            s=os.fstat(fd);assert (s.st_dev,s.st_ino)==(m["device"],m["inode"])
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException:os.close(fd);raise
        locks.append(fd);result["locks"].append(m)
    lease_bytes=LEASE.read_bytes()
    assert sha_bytes(lease_bytes)==LEASE_SHA
    lease=json.loads(lease_bytes)
    assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["job_key"]=="0721da7b4bbcb2bb428dd750"
    assert lease["derived"]==str(ROOT) and lease["workspace"]==P["packageRoot"] and lease["ephemeral"] is False
    result["leaseSHA256"]=LEASE_SHA
    receipts={k:bound_receipt(v) for k,v in P["immutableReceipts"].items()}
    assert receipts["bftResult"]["outcome"]=="FAILED" and receipts["bftPhysical"]["physicalClosureConfirmed"] is True
    assert receipts["bftPhysical"]["resultSHA256"]==P["immutableReceipts"]["bftResult"]["sha256"]
    assert receipts["qualifierResult"]["outcome"]=="PASS" and receipts["qualifierResult"]["compilerRanThisPhase"] is False
    assert receipts["qualifierPhysical"]["physicalClosureConfirmed"] is True
    assert receipts["qualifierPhysical"]["resultSHA256"]==P["immutableReceipts"]["qualifierResult"]["sha256"]
    stage=receipts["currentSourceResult"];full=receipts["currentSourcePhysical"]
    assert stage["outcome"]=="PASS" and stage["sourceSHA"]==stage["genuineGitHEAD"]==SOURCE
    assert stage["trackedClean"] is True and stage["inputCount"]==710 and stage["sourceManifestSHA256"]==SOURCE_MANIFEST_SHA
    assert full["resultSHA256"]==P["immutableReceipts"]["currentSourceResult"]["sha256"] and full["outcome"]=="FULL_PHYSICAL_RETURN"
    prior=receipts["priorCurrentRead"];closed=receipts["priorCurrentReadPhysical"]
    assert prior["outcome"]=="READ_ONLY_CURRENT_INVENTORY_COMPLETE" and prior["protectedWrites"]==0
    assert prior["eligibility"]=="NOT_QUALIFIED" and prior["retirementCompleted"] is False
    assert closed["physicalClosureConfirmed"] is True and closed["status"]=="PHYSICALLY_CLOSED"
    assert closed["withinOriginalWholeDeadline"] is True and closed["readOnlyInventoryComplete"] is True
    assert closed["candidateMetadataCustodyComplete"] is True
    assert closed["providerNaturalTerminal"] is True and closed["resultSHA256"]==P["immutableReceipts"]["priorCurrentRead"]["sha256"]
    assert closed["finishedLeaseSHA256"]==LEASE_SHA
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
    inv=bound_receipt(P["candidateManifest"])
    assert P["candidateManifest"]["sha256"]==INVENTORY_SHA
    matches=[c for c in receipts["priorCurrentRead"]["candidates"] if c["manifest"]["sha256"]==INVENTORY_SHA]
    assert len(matches)==1 and matches[0]["path"]==str(CACHE_ROOT) and matches[0]["candidateFileCount"]==267
    products=receipts["products"];source_manifest=receipts["sourceManifest"]
    assert len(products["entries"])==260 and len(source_manifest["files"])==710
    result["openHandlesBefore"]=no_handles()
    excluded_before,files=candidate_snapshot(inv)
    selected_inodes={(f["device"],f["inode"]) for f in files}
    result["excludedRootIdentitiesBefore"]=excluded_before
    result["selectedFiles"]=len(files)
    result["selectedAllocatedBytesNotReclaim"]=sum(f["allocatedBytes"] for f in files)
    result["selectedMetadataSHA256"]=sha_bytes(json.dumps(files,sort_keys=True,separators=(",",":")).encode())
    protected_before=metadata_check(inv);assert protected_before==[]
    result["protectedNonselectedFiles"]=0
    native_before=protected_native_snapshot()
    result["productsBefore"]=[product_check(ROOT/"Build/Products",products),product_check(PRESERVED_PRODUCTS,products)]
    top_before=preserved_root_identities();exact_before=exact_protected_inputs()
    result["sourceBefore"]=source_and_modes(source_manifest,selected_inodes);result["pinsBefore"]=pin_check()
    storage_budget(len(json.dumps(protected_before,indent=2,sort_keys=True).encode())+4096)
    result["preservationBefore"]=write_json("PRESERVATION-BEFORE.json",protected_before)
    storage_budget(len(json.dumps(native_before,indent=2,sort_keys=True).encode())+4096)
    result["nativePreservationBefore"]=write_json("NATIVE-PRESERVATION-BEFORE.json",native_before)
    assert LEASE.read_bytes()==lease_bytes
    result["producerCensusAtMutation"]=producer_census();result["openHandlesAtMutation"]=no_handles()
    for f in files:
        require_time(12);assert same_file(f["path"],f)==f
    checkpoint("EXACT-SELECTION-INTENT",{"fileCount":267,"directoryCount":0,
        "allocatedBytesNotReclaim":211652608,"selectedMetadataSHA256":result["selectedMetadataSHA256"],
        "preservation":result["preservationBefore"],"candidateManifestSHA256":INVENTORY_SHA},True)
    result["deletionStarted"]=True
    for i,f in enumerate(files):
        require_time(12)
        if i%64==0:storage_budget(32768)
        unlink_exact(f);result["deletedFiles"]+=1
        checkpoint("FILE-UNLINKED",{"path":f["path"],"inode":f["inode"]},durable=(i%64==63))
    os.fsync(journal.fileno())
    protected_after=metadata_check(inv,selected_absent=True)
    assert protected_after==protected_before,"Unexpected protected SDK members"
    native_after=protected_native_snapshot()
    assert native_after==native_before,"Protected native evidence bytes/metadata changed"
    result["native167RetentionVerified"]=True
    result["nativePreservationAfterSHA256"]=sha_bytes((json.dumps(native_after,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
    assert result["nativePreservationAfterSHA256"]==result["nativePreservationBefore"]["sha256"]
    result["productsAfter"]=[product_check(ROOT/"Build/Products",products),product_check(PRESERVED_PRODUCTS,products)]
    assert result["productsAfter"]==result["productsBefore"]
    assert preserved_root_identities()==top_before and exact_protected_inputs()==exact_before
    result["protectedExactFilesStable"]=True;result["protectedTopRootsStable"]=True
    result["sourceAfter"]=source_and_modes(source_manifest,selected_inodes)
    assert result["sourceAfter"]==result["sourceBefore"]
    result["pinsAfter"]=pin_check();assert result["pinsAfter"]==result["pinsBefore"]
    assert LEASE.read_bytes()==lease_bytes and all(not os.path.lexists(f["path"]) for f in files)
    result["excludedRootIdentitiesAfter"]=[metadata(x["path"]) for x in P["excludedRootMetadata"]]
    assert result["excludedRootIdentitiesAfter"]==excluded_before
    result["producerCensusAfter"]=producer_census();result["openHandlesAfter"]=no_handles()
    require_time()
    result.update(outcome="EXACT_CURRENT_TYPED_CACHE_FILES_RETIRED",retirementCompleted=True,
                  protectedRetentionVerified=True,finishedLeaseUnchanged=True,
                  selectedFilesAbsent=267,selectedDirectories=0,excludedGeneratedRootsRetained=len(excluded_before))
    result["finalResources"]=resources()
    result["actualVolumeDeltaBytes"]=result["finalResources"]["freeDiskBytes"]-r["freeDiskBytes"]
    result["actualVolumeDeltaIsExclusiveReclaim"]=False
except BaseException as ex:
    result["error"]={"type":type(ex).__name__,"message":str(ex)}
    result["retirementCompleted"]=False
    if result["deletedFiles"] or result["deletionStarted"]:result["outcome"]="PARTIAL_REQUIRES_ROOT_RECONCILIATION"
finally:
    if journal is not None:
        journal.flush();os.fsync(journal.fileno());journal.close()
    for fd in reversed(locks):fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
    result.update(ownLocksReleased=True,children=children,endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-started)
    if evidence_owned:
        raw=(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
        storage_budget(len(raw),terminal=True)
        with (evidence/"RESULT.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if result["outcome"]=="EXACT_CURRENT_TYPED_CACHE_FILES_RETIRED" and result["retirementCompleted"] else 1)
