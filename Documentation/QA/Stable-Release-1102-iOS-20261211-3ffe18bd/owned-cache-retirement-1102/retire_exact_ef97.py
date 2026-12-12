#!/usr/bin/env python3
"""New, exact ef97 retirement helper. This is not the missing 11:57 executable."""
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
SIGNER_FREE_FLOOR = 8791261184
BUILD_NEW_FORECAST = 3556769792
NEED_BEFORE_BUILD = SIGNER_FREE_FLOOR + BUILD_NEW_FORECAST
OWN_NEW = 16 * 1024 * 1024
OWN_RSS = 256 * 1024 * 1024
started = time.monotonic()
active_deadline = started + 40
locks = []
children = []
journal = None
evidence = None
evidence_owned = False
result = {"schema": "NotebookExactEf97Retirement1102.v1", "producer": "new helper",
          "controllerPID": os.getpid(), "controllerPGID": os.getpgrp(),
          "outcome": "REFUSED", "deletedFiles": 0, "deletedDirectories": 0,
          "requiresExternalPhysicalClosure": True, "budgetsReleased": False,
          "protectedRetentionVerified": False, "optionalA58Authorized": False}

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

def metadata_check(inv):
    """All current non-.o files in the 11 exact Objects-normal roots are protected."""
    objects = {o["path"] for c in inv["candidates"] for o in c["objectFiles"]}
    expected = {p for c in inv["candidates"][5:] for p in c["preserveMetadataFiles"]}
    found = set()
    for c in inv["candidates"][5:]:
        q = Path(c["path"])
        assert "Objects-normal" in q.parts and q.is_relative_to(ROOT)
        for dr, dirs, files in os.walk(q, followlinks=False):
            require_time()
            for name in dirs:
                m = metadata(Path(dr) / name)
                assert m["type"] == "directory" and m["uid"] == 501 and m["gid"] == 20
            for name in files:
                p = str(Path(dr) / name)
                m = metadata(p)
                assert m["type"] == "file" and m["uid"] == 501 and m["gid"] == 20
                if p not in objects:
                    found.add(p)
    assert found == expected, "New/missing non-.o metadata; preserve and stop"
    rows = []
    for p in sorted(found):
        require_time()
        a = metadata(p)
        a["sha256"] = sha_file(p)
        rows.append(a)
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
    assert len(inv["candidates"]) == 16
    assert [Path(c["path"]).name for c in inv["candidates"][:5]] == CHILDREN
    dirs, files = [], []
    for c in inv["candidates"][:5]:
        p = Path(c["path"])
        assert p == ROOT / p.name
        a = metadata(p)
        assert a["type"] == "directory"
        assert all(a[k] == c[k] for k in ("device", "inode", "uid", "gid"))
        count, logical, allocated, newest = 0, 0, 0, 0
        for dr, ds, fs in os.walk(p, followlinks=False):
            require_time()
            d = metadata(dr)
            assert d["type"] == "directory" and d["uid"] == 501 and d["gid"] == 20
            assert d["device"] == c["device"]
            dirs.append(d)
            for n in ds:
                m = metadata(Path(dr) / n)
                assert m["type"] == "directory"
            for n in fs:
                m = metadata(Path(dr) / n)
                assert m["type"] == "file" and m["nlink"] == 1
                assert m["uid"] == 501 and m["gid"] == 20 and m["device"] == c["device"]
                files.append(m)
                count += 1; logical += m["logicalBytes"]; allocated += m["allocatedBytes"]
                newest = max(newest, m["mtimeNS"])
        assert (count, logical, allocated, newest) == (
            c["files"], c["logicalBytes"], c["allocatedFileBytes"], c["newestMtimeNS"])
    objects = [o for c in inv["candidates"] for o in c["objectFiles"]]
    assert len(objects) == 1872
    for o in objects:
        p = Path(o["path"])
        assert p.is_relative_to(ROOT / "Build/Intermediates.noindex")
        assert "Objects-normal" in p.parts and p.suffix == ".o"
        files.append(same_file(p, o))
    assert len(files) == 9816 and sum(f["allocatedBytes"] for f in files) == 920354816
    assert len({f["path"] for f in files}) == len(files)
    return dirs, files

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

try:
    assert len(sys.argv) == 4, "helper INPUTS.json ADMISSION.json ADMISSION_SHA256"
    inputs_path, admission_path = Path(sys.argv[1]), Path(sys.argv[2])
    assert sha_file(admission_path) == sys.argv[3]
    A = json.loads(admission_path.read_text())
    assert A["rootConversation"] == "conv-3ffe18bd91cf4ed6903e9176b701739a"
    assert A["authorizedByRoot"] is True and A["authorizeExactEf97Retirement"] is True
    assert A["helperSHA256"] == sha_file(Path(__file__))
    assert A["inputsSHA256"] == sha_file(inputs_path)
    assert A["auditSHA256"] == AUDIT_SHA and A["auditPhysicalClosureSHA256"] == AUDIT_CLOSURE_SHA
    assert A["rootConfirmsNoCurrentOrFutureEf97Consumer"] is True
    assert A["optionalA58Authorized"] is False
    assert (A["maxWholeSeconds"], A["activeSeconds"], A["closureSeconds"]) == (60, 40, 20)
    assert A["ownNewDiskBytes"] == OWN_NEW and A["ownRSSBytes"] == OWN_RSS
    assert A["osDiskReserveBytes"] >= 4 * 1073741824
    assert A["osRAMReserveBytes"] >= 2684354560
    assert 0 <= (now() - dt.datetime.fromisoformat(A["atUTC"])).total_seconds() <= 120
    assert now() < dt.datetime.fromisoformat(A["startByUTC"])
    hard = dt.datetime.fromisoformat(A["hardDeadlineUTC"])
    active_deadline = min(active_deadline, time.monotonic() + (hard - now()).total_seconds() - 20)
    require_time(25)
    assert os.getuid() == 501 and os.getgid() == 20
    assert socket.gethostname() == "109bcd84-6a7a-475f-9c53-0cf427912d04"
    assert run(["/bin/launchctl", "print", "gui/501"])[0] == 0
    D = json.loads(inputs_path.read_text())
    for key, expected in [("inventoryJSON", INVENTORY_SHA), ("productsJSON", PRODUCTS_SHA),
                          ("sourceManifestJSON", SOURCE_MANIFEST_SHA)]:
        assert sha_bytes(D[key].encode()) == expected, key
    inv = json.loads(D["inventoryJSON"])
    products = json.loads(D["productsJSON"])
    source_manifest = json.loads(D["sourceManifestJSON"])
    for key, digest in [("qualificationClosureJSON", "e5ad4faee82db582e7fd7f534c852cef570942cb1dd84210f35dc12a72677ec6"),
                        ("nativeClosureJSON", "a3ac1e2c0069c650fa6ebb4b55c094c30197f36ffb3407c033784e3bc0254dcc")]:
        assert sha_bytes(D[key].encode()) == digest and json.loads(D[key])["physicalClosureConfirmed"] is True
    evidence = Path(A["evidenceRoot"])
    assert str(evidence).startswith("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/")
    assert evidence.name == "owned-ef97-retirement-01" and not os.path.lexists(evidence)
    parent_meta = metadata(evidence.parent)
    assert parent_meta["uid"] == 501 and parent_meta["gid"] == 20
    evidence.mkdir(mode=0o700)
    evidence_owned = True
    journal = (evidence / "PATH-OUTCOMES.jsonl").open("x")
    result["startedUTC"] = now().isoformat()
    result["sourceManifestSHA256"] = SOURCE_MANIFEST_SHA
    result["needMetric"] = {"signerLiteralFloor": SIGNER_FREE_FLOOR,
                            "nextMacBuildMaxNewForecast": BUILD_NEW_FORECAST,
                            "requiredFreeBeforeBuild": NEED_BEFORE_BUILD,
                            "historicalSkipThresholdNotUsed": True}
    result["entryResources"] = resources()
    r = result["entryResources"]
    assert r["pressure"] < 4 and r["ownPeakRSSBytes"] <= OWN_RSS
    assert r["availableRAMBytes"] >= A["osRAMReserveBytes"] + A["peerRAMBytes"] + OWN_RSS
    assert r["freeDiskBytes"] >= A["osDiskReserveBytes"] + A["peerNewDiskBytes"] + OWN_NEW
    result["producerCensus"] = producer_census()
    if r["freeDiskBytes"] >= NEED_BEFORE_BUILD:
        result["outcome"] = "SKIPPED_NEW_BUILD_AND_SIGN_NEED_ALREADY_MET"
    else:
        for p, inode in LOCKS:
            s = metadata(p)
            assert s["type"] == "file" and s["inode"] == inode
            assert s["device"] == 16777232 and s["uid"] == 501 and s["gid"] == 20
            fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            locks.append(fd)
        assert sha_file(LEASE) == LEASE_SHA
        result["leaseSHA256"] = LEASE_SHA
        result["openHandlesBefore"] = no_handles()
        dirs, files = candidate_snapshot(inv)
        protected_before = metadata_check(inv)
        result["protectedNonObjectFiles"] = len(protected_before)
        result["productsBefore"] = [
            product_check(ROOT / "Build/Products", products),
            product_check(PRESERVED_PRODUCTS, products)]
        result["currentSource710"] = source_check(
            Path(A["currentQualifiedSourceRoot"]), source_manifest,
            {(f["device"], f["inode"]) for f in files})
        stage_bytes = Path(A["currentSourceStageResultPath"]).read_bytes()
        assert sha_bytes(stage_bytes) == A["currentSourceStageResultSHA256"]
        stage = json.loads(stage_bytes)
        assert stage["outcome"] == "PASS" and stage["sourceSHA"] == stage["genuineGitHEAD"] == SOURCE
        assert stage["trackedClean"] is True and stage["inputCount"] == 710
        assert stage["sourceManifestSHA256"] == SOURCE_MANIFEST_SHA
        full_bytes = Path(A["currentSourceFullPhysicalPath"]).read_bytes()
        assert sha_bytes(full_bytes) == A["currentSourceFullPhysicalSHA256"]
        full = json.loads(full_bytes)
        assert full["sourceSHA"] == SOURCE and full["resultSHA256"] == A["currentSourceStageResultSHA256"]
        assert (full.get("physicalClosureConfirmed") is True
                or full.get("outcome") == "FULL_PHYSICAL_RETURN"
                or (full.get("outcome") == "PASS"
                    and full.get("phase") == "SOURCE_STAGE03_FULL_PHYSICAL_RETURN")), "Source physical closure is not FULL"
        result["sourcePassAndFullPhysical"] = {
            "resultSHA256": A["currentSourceStageResultSHA256"],
            "physicalSHA256": A["currentSourceFullPhysicalSHA256"],
            "sourceSHA": SOURCE, "genuine710SourcePassAndFullBound": True}
        result["preservationBefore"] = write_json("PRESERVATION-BEFORE.json", protected_before)
        # Recheck every selected stat and the stopped ownership immediately before the first unlink.
        assert sha_file(LEASE) == LEASE_SHA
        result["producerCensusAtMutation"] = producer_census()
        result["openHandlesAtMutation"] = no_handles()
        for f in files:
            require_time(12)
            same_file(f["path"], f)
        checkpoint("EXACT-SELECTION-INTENT", {"fileCount": len(files),
                    "directoryCount": len(dirs), "allocatedBytesNotReclaim": 920354816,
                    "preservation": result["preservationBefore"]}, True)
        for i, f in enumerate(files):
            require_time(12)
            unlink_exact(f)
            result["deletedFiles"] += 1
            checkpoint("FILE-UNLINKED", {"path": f["path"], "inode": f["inode"]},
                       durable=(i % 64 == 63))
        # Remove only the now-empty five selected cache trees; never an Objects-normal directory.
        for d in sorted(dirs, key=lambda x: len(Path(x["path"]).parts), reverse=True):
            require_time(12)
            p = Path(d["path"])
            a = metadata(p)
            assert a["type"] == "directory" and all(a[k] == d[k] for k in ("device", "inode", "uid", "gid"))
            parent = metadata(p.parent)
            fd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                s = os.fstat(fd)
                assert (s.st_dev, s.st_ino) == (parent["device"], parent["inode"])
                os.rmdir(p.name, dir_fd=fd)
            finally:
                os.close(fd)
            result["deletedDirectories"] += 1
            checkpoint("EMPTY-SELECTED-DIRECTORY-REMOVED", {"path": str(p), "inode": d["inode"]})
        os.fsync(journal.fileno())
        protected_after = metadata_check(inv)
        assert protected_after == protected_before, "Non-.o retention changed"
        result["productsAfter"] = [
            product_check(ROOT / "Build/Products", products),
            product_check(PRESERVED_PRODUCTS, products)]
        assert sha_file(LEASE) == LEASE_SHA
        assert all(not os.path.lexists(f["path"]) for f in files)
        assert all(not os.path.lexists(ROOT / n) for n in CHILDREN)
        result["protectedRetentionVerified"] = True
        result["outcome"] = "EXACT_PRIMARY_SCOPE_RETIRED"
    result["finalResources"] = resources()
    result["actualVolumeDeltaBytes"] = result["finalResources"]["freeDiskBytes"] - r["freeDiskBytes"]
    result["newBuildAndSignNeedMet"] = result["finalResources"]["freeDiskBytes"] >= NEED_BEFORE_BUILD
except BaseException as ex:
    result["error"] = {"type": type(ex).__name__, "message": str(ex)}
    if result["deletedFiles"] or result["deletedDirectories"]:
        result["outcome"] = "PARTIAL_REQUIRES_ROOT_RECONCILIATION"
finally:
    if journal is not None:
        journal.flush()
        os.fsync(journal.fileno())
        journal.close()
    for fd in reversed(locks):
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    result["ownLocksReleased"] = True
    result["children"] = children
    result["endedUTC"] = now().isoformat()
    result["elapsedSeconds"] = time.monotonic() - started
    if evidence_owned:
        p = evidence / "RESULT.json"
        with p.open("x") as f:
            json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
    print(json.dumps(result, ensure_ascii=False, sort_keys=True), flush=True)
sys.exit(0 if result["outcome"] in ("EXACT_PRIMARY_SCOPE_RETIRED",
                                  "SKIPPED_NEW_BUILD_AND_SIGN_NEED_ALREADY_MET") else 1)
