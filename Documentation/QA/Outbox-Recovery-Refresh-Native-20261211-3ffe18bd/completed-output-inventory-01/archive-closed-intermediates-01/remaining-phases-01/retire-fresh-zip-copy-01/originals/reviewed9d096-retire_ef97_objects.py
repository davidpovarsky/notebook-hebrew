#!/usr/bin/env python3
"""Object-only derivative of prepared036f; neither this nor036f is the missing 11:57 executable."""
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import socket
import stat
import subprocess
import sys
import time

sys.dont_write_bytecode = True

ROOT = Path("/Users/m1/caches/managed/derived/ef97e46173f1b841d8f5e040")
SOURCE = "57f8ff693807700e6dc9f177a845c5f1ebc38a91"
INVENTORY_SHA = "9996df4f55ef3353eb2f9ffb5ab40c19e36df878dc72d0ded2445f8eae700087"
PRODUCTS_SHA = "81907ef7a4880e934d04c041c5849e27190ef09bdfd4cc93c4783caea71915bf"
SOURCE_MANIFEST_SHA = "731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007"
AUDIT_SHA = "b4e8078237a4a72b23f4a058ce5c11e04a97e1faa2fb5e7c45917fb56541e99d"
AUDIT_CLOSURE_SHA = "7ab0e518d94f97a197ed9a8fe6653605efa2ef87d0d25a738c796f372daf22d9"
LEASE = Path("/Users/m1/.local/state/mac-storage/leases/ef97e46173f1b841d8f5e040.json")
LEASE_SHA = "b6ba4d754f9f532cfd00d9f4d2faa3f4ba014b1ace29f18e0c97cfcc730938bf"
LOCKS = [
    (Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock"), 143041510),
    (Path("/Users/m1/.local/state/mac-storage/locks/9aa15dc172618ae274839644.workspace.lock"), 147588118),
]
CHILDREN = ["Index.noindex", "SDKExplicitPrecompiledModules", "ModuleCache.noindex",
            "SDKStatCaches.noindex", "CompilationCache.noindex"]
PRESERVED_PRODUCTS = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/"
                          "ios-callback-bft-07-qualification-01/preserved-products")
OWN_NEW = 16 * 1024 * 1024
OWN_RSS = 256 * 1024 * 1024
started = time.monotonic()
active_deadline = started + 40
locks = []
children = []
journal = None
evidence = None
evidence_owned = False
result = {"schema": "NotebookEf97ObjectOnlyRetirement.v1", "producer": "explicit object-only derivative of prepared 036f",
          "controllerPID": os.getpid(), "controllerPGID": os.getpgrp(),
          "outcome": "REFUSED", "deletedFiles": 0, "deletedDirectories": 0,
          "deletionAuthorized": True, "archiveAuthorized": False, "deletionStarted": False,
          "retirementCompleted": False, "protectedWrites": 0, "excludedCacheWrites": 0,
          "encryptedCustodyClaimed": False, "actualReclaimClaimed": False,
          "futureOperationFitClaimed": False, "requiresExternalPhysicalClosure": True,
          "budgetsReleased": False, "protectedRetentionVerified": False,
          "optionalA58Authorized": False, "locks": []}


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
    # The original recorded +D scope is this one owned ef97 tree, never a foreign tree.
    rc, out, err = run(["/usr/sbin/lsof", "-n", "-P", "+D", str(ROOT)], 4)
    assert rc == 1 and out == "" and err == "", "Live/unavailable owned-tree handles"
    return {"argv": ["/usr/sbin/lsof", "-n", "-P", "+D", str(ROOT)],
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
    """Protect all current nonselected files; the3894 named records are a required subset."""
    objects = {o["path"] for c in inv["candidates"] for o in c["objectFiles"]}
    named = {p for c in inv["candidates"][5:] for p in c["preserveMetadataFiles"]}
    assert len(objects) == 1872 and len(named) == 3894
    assert sum(c["files"] for c in inv["candidates"][5:]) == 10451
    found = set()
    root_counts = []
    for c in inv["candidates"][5:]:
        q = Path(c["path"])
        assert "Objects-normal" in q.parts and q.is_relative_to(ROOT)
        root_found = set()
        current_count = 0
        for dr, dirs, files in os.walk(q, followlinks=False):
            require_time()
            for name in dirs:
                m = metadata(Path(dr) / name)
                assert m["type"] == "directory" and m["uid"] == 501 and m["gid"] == 20
            for name in files:
                p = str(Path(dr) / name)
                m = metadata(p)
                assert m["type"] == "file" and m["uid"] == 501 and m["gid"] == 20
                current_count += 1
                if p not in objects:
                    root_found.add(p)
        expected_count = c["files"] - (len(c["objectFiles"]) if selected_absent else 0)
        assert current_count == expected_count, {
            "root": str(q), "expectedFileCount": expected_count,
            "actualFileCount": current_count, "selectedAbsentPhase": selected_absent}
        root_named = set(c["preserveMetadataFiles"])
        assert root_named <= root_found, {
            "root": str(q), "missingHistoricallyNamedMetadataCount": len(root_named - root_found),
            "firstMissingNamedPaths": sorted(root_named - root_found)[:5]}
        assert not (found & root_found), "Overlapping protected roots"
        found.update(root_found)
        root_counts.append({"path": str(q), "historicalTotalFileCount": c["files"],
                            "currentTotalFileCount": current_count,
                            "selectedObjectCount": len(c["objectFiles"]),
                            "historicallyNamedMetadataCount": len(root_named),
                            "currentProtectedNonselectedCount": len(root_found),
                            "additionalCurrentProtectedCount": len(root_found - root_named)})
    assert len(found) == 8579 and named <= found
    assert sum(x["currentTotalFileCount"] for x in root_counts) == (8579 if selected_absent else 10451)
    rows = []
    for p in sorted(found):
        require_time()
        a = metadata(p)
        a["sha256"] = sha_file(p)
        rows.append(a)
    result["nonObjectMembershipAfter" if selected_absent else "nonObjectMembershipBefore"] = {
        "historicalTotalFileCount": 10451, "historicallyNamedMetadataCount": 3894,
        "currentProtectedNonselectedCount": 8579, "additionalCurrentProtectedCount": 4685,
        "additionalCurrentNamesHistoricallyAuthenticated": False,
        "selectedAbsentPhase": selected_absent, "roots": root_counts}
    return rows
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
    """Only the exact recorded .o leaves are eligible; five cache roots stay local and unselected."""
    assert len(inv["candidates"]) == 16
    assert [Path(c["path"]).name for c in inv["candidates"][:5]] == CHILDREN
    cache_roots, files = [], []
    for c in inv["candidates"][:5]:
        p = Path(c["path"])
        assert p == ROOT / p.name
        a = metadata(p)
        assert a["type"] == "directory"
        assert all(a[k] == c[k] for k in ("device", "inode", "uid", "gid"))
        cache_roots.append(a)
    objects = [o for c in inv["candidates"] for o in c["objectFiles"]]
    assert len(objects) == 1872
    assert sum(o["allocatedBytes"] for o in objects) == 543199232
    assert sum(o["logicalBytes"] for o in objects) == 539377952
    for o in objects:
        require_time()
        p = Path(o["path"])
        assert p.is_relative_to(ROOT / "Build/Intermediates.noindex")
        assert "Objects-normal" in p.parts and p.suffix == ".o"
        files.append(same_file(p, o))
    assert len(files) == 1872 and sum(f["allocatedBytes"] for f in files) == 543199232
    assert len({f["path"] for f in files}) == len(files)
    assert len({(f["device"], f["inode"]) for f in files}) == len(files)
    return cache_roots, files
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
    """Read the same five pinned checkouts recorded by the qualified source stage."""
    base = Path(P["currentPins"]["root"])
    assert str(base) == "/Users/m1/caches/managed/sources/a91c58bffefd76a0164b27c3"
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
    assert len(rows) == 5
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


try:
    assert len(sys.argv) == 5, "worker INPUTS.json PLAN.json ADMISSION.json ADMISSION_SHA256"
    inputs_path, plan_path, admission_path = map(Path, sys.argv[1:4])
    assert sha_file(admission_path) == sys.argv[4]
    A = json.loads(admission_path.read_text())
    assert sha_file(plan_path) == A["planSHA256"]
    P = json.loads(plan_path.read_text())
    assert P["schema"] == "NotebookEf97ObjectOnlyRetirementPlan.v1"
    assert A["rootConversation"] == "conv-3ffe18bd91cf4ed6903e9176b701739a"
    assert A["authorizedByRoot"] is True and A["authorizeExactEf97Retirement"] is True
    assert A["authorizeRetirement"] is True and A["authorizeArchive"] is False
    assert A["rootConfirmsNoCurrentOrFutureEf97Consumer"] is True and A["currentConsumerEvidence"]
    assert A["optionalA58Authorized"] is False and P["selection"]["cacheRootsAuthorized"] is False
    assert P["helperSHA256"] == sha_file(Path(__file__))
    assert P["inputsSHA256"] == sha_file(inputs_path)
    assert P["priorAudit"]["resultSHA256"] == AUDIT_SHA
    assert P["priorAudit"]["physicalSHA256"] == AUDIT_CLOSURE_SHA
    assert (P["wholeSeconds"], P["activeSeconds"], P["closureSeconds"]) == (60, 40, 20)
    assert P["ownNewDiskBytes"] == OWN_NEW and P["ownRSSBytes"] == OWN_RSS
    assert A["osDiskReserveBytes"] >= 4 * 1073741824 and A["osRAMReserveBytes"] >= 2684354560
    assert type(A["peerNewDiskBytes"]) is int and A["peerNewDiskBytes"] >= 536870912
    assert type(A["peerRAMBytes"]) is int and A["peerRAMBytes"] >= 536870912
    assert A["currentPeerEvidence"] and A["rootAdmissionReference"]
    assert 0 <= (now() - dt.datetime.fromisoformat(A["atUTC"])).total_seconds() <= 120
    assert now() < dt.datetime.fromisoformat(A["startByUTC"])
    hard = dt.datetime.fromisoformat(A["hardDeadlineUTC"])
    remaining = (hard - now()).total_seconds()
    assert 20 < remaining <= 60
    active_deadline = min(active_deadline, time.monotonic() + remaining - 20)
    require_time(25)
    assert os.getuid() == 501 and os.getgid() == 20
    assert socket.gethostname() == "109bcd84-6a7a-475f-9c53-0cf427912d04"
    assert run(["/bin/launchctl", "print", "gui/501"])[0] == 0
    os.environ.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    D = json.loads(inputs_path.read_text())
    for key, expected in [("inventoryJSON", INVENTORY_SHA), ("productsJSON", PRODUCTS_SHA),
                          ("sourceManifestJSON", SOURCE_MANIFEST_SHA)]:
        assert sha_bytes(D[key].encode()) == expected, key
    inv = json.loads(D["inventoryJSON"])
    products = json.loads(D["productsJSON"])
    source_manifest = json.loads(D["sourceManifestJSON"])
    assert inv["root"] == str(ROOT) and inv["leaseSHA256"] == LEASE_SHA
    assert len(products["entries"]) == 260
    assert sum(len(c["preserveMetadataFiles"]) for c in inv["candidates"][5:]) == 3894
    for key, digest in [("qualificationClosureJSON", "e5ad4faee82db582e7fd7f534c852cef570942cb1dd84210f35dc12a72677ec6"),
                        ("nativeClosureJSON", "a3ac1e2c0069c650fa6ebb4b55c094c30197f36ffb3407c033784e3bc0254dcc")]:
        assert sha_bytes(D[key].encode()) == digest and json.loads(D[key])["physicalClosureConfirmed"] is True
    result["entryResources"] = resources()
    r = result["entryResources"]
    assert r["pressure"] < 4 and r["ownPeakRSSBytes"] <= OWN_RSS
    assert r["availableRAMBytes"] >= A["osRAMReserveBytes"] + A["peerRAMBytes"] + OWN_RSS
    assert r["freeDiskBytes"] >= A["osDiskReserveBytes"] + A["peerNewDiskBytes"] + OWN_NEW
    result["producerCensusBefore"] = producer_census()
    evidence = Path(P["evidenceRoot"])
    assert evidence == Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/ef97-object-only-retirement-02")
    assert not os.path.lexists(evidence)
    parent = metadata(evidence.parent)
    assert parent["type"] == "directory" and (parent["uid"], parent["gid"]) == (501, 20)
    evidence.mkdir(mode=0o700)
    evidence_owned = True
    journal = (evidence / "PATH-OUTCOMES.jsonl").open("x")
    result.update(startedUTC=now().isoformat(), planSHA256=A["planSHA256"],
                  admissionSHA256=sys.argv[4], sourceManifestSHA256=SOURCE_MANIFEST_SHA,
                  decision="Root-requested exact reproducible-object retirement; no future build/sign/native fit claim")
    for p, inode in LOCKS:
        s = metadata(p)
        assert s["type"] == "file" and s["inode"] == inode
        assert s["device"] == 16777232 and s["uid"] == 501 and s["gid"] == 20
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            held = os.fstat(fd)
            assert (held.st_dev, held.st_ino) == (s["device"], s["inode"])
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            os.close(fd)
            raise
        locks.append(fd)
        result["locks"].append(s)
    lease_bytes = LEASE.read_bytes()
    assert sha_bytes(lease_bytes) == LEASE_SHA and json.loads(lease_bytes) == inv["lease"]
    assert inv["lease"]["state"] == "finished" and inv["lease"]["exit_code"] == 0
    result["leaseSHA256"] = LEASE_SHA
    stage = bound_receipt(P["currentSource"]["result"])
    full = bound_receipt(P["currentSource"]["physical"])
    assert stage["outcome"] == "PASS" and stage["sourceSHA"] == stage["genuineGitHEAD"] == SOURCE
    assert stage["trackedClean"] is True and stage["inputCount"] == 710
    assert stage["sourceManifestSHA256"] == SOURCE_MANIFEST_SHA
    assert full["sourceSHA"] == SOURCE and full["resultSHA256"] == P["currentSource"]["result"]["sha256"]
    assert full["outcome"] == "FULL_PHYSICAL_RETURN"
    result["currentSourcePredecessor"] = P["currentSource"]
    for label in ("priorFailedRead", "priorCandidateDiagnostic"):
        prior = bound_receipt(P[label]["result"])
        closed = bound_receipt(P[label]["physical"])
        assert prior["outcome"] == "INCOMPLETE" and prior["eligibility"] == "NOT_QUALIFIED"
        assert closed["physicalClosureConfirmed"] is True
        assert closed["resultSHA256"] == P[label]["result"]["sha256"]
    prior = bound_receipt(P["priorObjectOnlyRefusal"]["result"])
    closed = bound_receipt(P["priorObjectOnlyRefusal"]["physical"])
    assert prior["outcome"] == "REFUSED" and prior["deletedFiles"] == prior["deletedDirectories"] == 0
    assert prior["deletionStarted"] is False and prior["retirementCompleted"] is False
    assert closed["physicalClosureConfirmed"] is True and closed["retirementCompleted"] is False
    assert closed["resultSHA256"] == P["priorObjectOnlyRefusal"]["result"]["sha256"]
    result["openHandlesBefore"] = no_handles()
    cache_roots_before, files = candidate_snapshot(inv)
    selected_inodes = {(f["device"], f["inode"]) for f in files}
    result["excludedCacheRootsBefore"] = cache_roots_before
    result["selectedFiles"] = len(files)
    result["selectedAllocatedBytesNotReclaim"] = sum(f["allocatedBytes"] for f in files)
    result["selectedMetadataSHA256"] = sha_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    protected_before = metadata_check(inv)
    assert len(protected_before) == 8579
    result["protectedNonObjectFiles"] = len(protected_before)
    result["historicallyNamedProtectedFiles"] = 3894
    result["additionalCurrentProtectedFiles"] = 4685
    result["productsBefore"] = [product_check(ROOT / "Build/Products", products),
                                product_check(PRESERVED_PRODUCTS, products)]
    result["sourceBefore"] = source_and_modes(source_manifest, selected_inodes)
    result["pinsBefore"] = pin_check()
    result["preservationBefore"] = write_json("PRESERVATION-BEFORE.json", protected_before)
    # Original stopped-ownership and every selected identity check immediately before the first unlink.
    assert LEASE.read_bytes() == lease_bytes
    result["producerCensusAtMutation"] = producer_census()
    result["openHandlesAtMutation"] = no_handles()
    for f in files:
        require_time(12)
        same_file(f["path"], f)
    checkpoint("EXACT-SELECTION-INTENT", {"fileCount": len(files),
                "directoryCount": 0, "allocatedBytesNotReclaim": 543199232,
                "excludedCacheRoots": CHILDREN, "selectedMetadataSHA256": result["selectedMetadataSHA256"],
                "preservation": result["preservationBefore"]}, True)
    result["deletionStarted"] = True
    for i, f in enumerate(files):
        require_time(12)
        unlink_exact(f)
        result["deletedFiles"] += 1
        checkpoint("FILE-UNLINKED", {"path": f["path"], "inode": f["inode"]},
                   durable=(i % 64 == 63))
    # No directory removal: all five cache trees and every Objects-normal directory remain local.
    os.fsync(journal.fileno())
    protected_after = metadata_check(inv, selected_absent=True)
    assert protected_after == protected_before, "Non-.o retention changed"
    result["productsAfter"] = [product_check(ROOT / "Build/Products", products),
                               product_check(PRESERVED_PRODUCTS, products)]
    assert result["productsAfter"] == result["productsBefore"]
    result["sourceAfter"] = source_and_modes(source_manifest, selected_inodes)
    assert result["sourceAfter"] == result["sourceBefore"]
    result["pinsAfter"] = pin_check()
    assert result["pinsAfter"] == result["pinsBefore"]
    assert LEASE.read_bytes() == lease_bytes
    assert all(not os.path.lexists(f["path"]) for f in files)
    result["excludedCacheRootsAfter"] = [metadata(ROOT / name) for name in CHILDREN]
    assert result["excludedCacheRootsAfter"] == cache_roots_before, "Excluded cache roots changed"
    result["producerCensusAfter"] = producer_census()
    result["openHandlesAfter"] = no_handles()
    require_time()
    result.update(outcome="EXACT_OBJECT_ONLY_SCOPE_RETIRED", retirementCompleted=True,
                  protectedRetentionVerified=True, finishedLeaseUnchanged=True,
                  selectedFilesAbsent=1872, selectedDirectories=0, excludedCacheRootsRetained=5)
    result["finalResources"] = resources()
    result["actualVolumeDeltaBytes"] = result["finalResources"]["freeDiskBytes"] - r["freeDiskBytes"]
    result["actualVolumeDeltaIsExclusiveReclaim"] = False
except BaseException as ex:
    result["error"] = {"type": type(ex).__name__, "message": str(ex)}
    result["retirementCompleted"] = False
    if result["deletedFiles"] or result["deletionStarted"]:
        result["outcome"] = "PARTIAL_REQUIRES_ROOT_RECONCILIATION"
finally:
    if journal is not None:
        journal.flush()
        os.fsync(journal.fileno())
        journal.close()
    for fd in reversed(locks):
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    result.update(ownLocksReleased=True, children=children, endedUTC=now().isoformat(),
                  elapsedSeconds=time.monotonic() - started)
    if evidence_owned:
        p = evidence / "RESULT.json"
        with p.open("x") as f:
            json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
    print(json.dumps(result, ensure_ascii=False, sort_keys=True), flush=True)
sys.exit(0 if result["outcome"] == "EXACT_OBJECT_ONLY_SCOPE_RETIRED" and result["retirementCompleted"] else 1)
