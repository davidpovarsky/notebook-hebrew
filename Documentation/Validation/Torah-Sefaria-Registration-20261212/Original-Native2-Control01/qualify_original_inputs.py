#!/usr/bin/env python3
"""One bounded read of the original Session15/Workspace14 inputs and caches.
No resolve, compiler, restore, source/cache mutation or native acceptance.
--close independently binds the original two-sample/normal-lock return protocol.
"""
from pathlib import Path
import datetime, fcntl, hashlib, json, os, re, signal, stat, subprocess, sys, time

ROOT = Path("/Users/m1/builds/notebook-torah-final-010da439")
E = ROOT / "sefaria2-known-inputs-qualification-01"
LOCKS = [Path("/Users/m1/.local/state/mac-storage/locks") / n for n in (
    "d23e592e545e6b56021efaf3.workspace.lock",
    "531d350288f23d256d9f2e49.packages.lock")]
BASELINE = ROOT / "source/Packages/NotebookTorahIntegration/Package.resolved"
LOCK_SHA = "b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189"
MANIFEST = ROOT / "native-workspace14-b0f404c/SOURCE-MANIFEST-b0f404c.json"
MANIFEST_SHA = "e89cf191d2ac132065211ec1495c7912012114adb6db44099a562f4f479b1309"
PINS = [{"identity":"beautiful-mermaid-swift","kind":"remoteSourceControl","location":"https://github.com/lukilabs/beautiful-mermaid-swift","state":{"revision":"6a23a29e91af8f5b3e9fc09945332ca193bd69ec","version":"1.0.4"}},{"identity":"elk-swift","kind":"remoteSourceControl","location":"https://github.com/lukilabs/elk-swift","state":{"revision":"32f8042e3509a4819f00ff9cd46e829ec2b26da0","version":"1.0.2"}},{"identity":"maktabah","kind":"remoteSourceControl","location":"https://github.com/davidpovarsky/Maktabah.git","state":{"revision":"a2a44d34d312fa2eb229a6b4e003ed88b068faad"}},{"identity":"swiftmath","kind":"remoteSourceControl","location":"https://github.com/mgriebling/SwiftMath","state":{"revision":"fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7","version":"1.7.3"}},{"identity":"swiftsoup","kind":"remoteSourceControl","location":"https://github.com/scinfu/SwiftSoup.git","state":{"revision":"8397a860c6955924b584c50c5265c6aac0970015","version":"2.14.4"}},{"identity":"torahinspectorkit","kind":"remoteSourceControl","location":"https://github.com/davidpovarsky/TorahInspectorKit.git","state":{"revision":"fc4b0aca347e6ad9f9172231b3f06d0fba184fea"}},{"identity":"zstd","kind":"remoteSourceControl","location":"https://github.com/facebook/zstd.git","state":{"revision":"f8745da6ff1ad1e7bab384bd1f9d742439278e99","version":"1.5.7"}}]
NAMES = {"maktabah":"Maktabah","swiftmath":"SwiftMath","swiftsoup":"SwiftSoup",
         "torahinspectorkit":"TorahInspectorKit","beautiful-mermaid-swift":"beautiful-mermaid-swift",
         "elk-swift":"elk-swift","zstd":"zstd"}
REPOS = {"maktabah":"Maktabah-7323c00d","swiftmath":"SwiftMath-843ed1ef",
         "swiftsoup":"SwiftSoup-04d4e63a","torahinspectorkit":"TorahInspectorKit-776a6c0e",
         "beautiful-mermaid-swift":"beautiful-mermaid-swift-b33dfee2",
         "elk-swift":"elk-swift-c0e11bee","zstd":"zstd-bc97cb5e"}
CACHE = Path("/Users/m1/caches/managed")
GIB = 1024 ** 3
DEADLINE_EPOCH = float(sys.argv[-1])
deadline = time.monotonic() + max(0, DEADLINE_EPOCH - time.time())
assert 0 < deadline - time.monotonic() <= 61
assert os.getuid() == 501

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name, value):
    path = E / name
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")

def metadata(path):
    path = Path(path)
    try:
        s = path.lstat()
    except FileNotFoundError:
        return {"path":str(path),"exists":False}
    return {"path":str(path),"exists":True,"mode":stat.S_IMODE(s.st_mode),
            "uid":s.st_uid,"gid":s.st_gid,"dev":s.st_dev,"ino":s.st_ino,
            "bytes":s.st_size,"allocatedBytes":s.st_blocks * 512,
            "symlink":stat.S_ISLNK(s.st_mode),"directory":stat.S_ISDIR(s.st_mode)}

def acquire():
    held = []
    try:
        for p in LOCKS:
            assert p.is_file() and not p.is_symlink(), str(p)
            f = p.open("rb")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BaseException:
                f.close()
                raise
            held.append(f)
        return held
    except BaseException:
        for f in reversed(held):
            f.close()
        raise

def close_worker():
    record = {"state":"CLOSURE_NOT_PROVEN","startedAt":now(),"samples":[]}
    held = []
    try:
        result = json.loads((E / "RESULT.json").read_bytes())
        entry = json.loads((E / "ENTRY.json").read_bytes())
        assert sha(__file__) == entry["scriptSHA256"]
        assert result["pid"] == entry["pid"] > 1
        assert result["pgid"] == entry["pgid"] == entry["pid"]
        assert result["normalLocksReleased"] is True
        assert result["allStartedChildrenReaped"] is True
        pids, groups = {entry["pid"]}, {entry["pgid"]}
        processes = sorted(E.glob("PROCESS-*.json"))
        assert len(processes) == len(result["commands"])
        for p in processes:
            started = json.loads(p.read_bytes())
            ended = json.loads((E / p.name.replace("PROCESS-","EXIT-")).read_bytes())
            assert started["pid"] > 1 and started["pgid"] == started["pid"]
            assert ended["pid"] == started["pid"] and ended["childReaped"] is True
            assert isinstance(ended["returncode"], int)
            pids.add(started["pid"]); groups.add(started["pgid"])
        assert len(list(E.glob("EXIT-*.json"))) == len(processes)
        held = acquire()
        assert [metadata(p) for p in LOCKS] == entry["lockMetadata"]
        for i in range(2):
            assert deadline - time.monotonic() > 3
            ps = subprocess.run(["/bin/ps","-axo","pid=,pgid="],
                                capture_output=True,text=True,timeout=2)
            assert ps.returncode == 0
            matching = []
            for line in ps.stdout.splitlines():
                a, b = map(int,line.split())
                if a in pids or b in groups:
                    matching.append({"pid":a,"pgid":b})
            record["samples"].append({"at":now(),"matched":matching})
            assert not matching
            if i == 0:
                time.sleep(1)
        current = {p:sha(p) if Path(p).is_file() and not Path(p).is_symlink() else None
                   for p in result.get("protectedHashes",{})}
        record["protectedFilesUnchanged"] = current == result.get("protectedHashes",{})
        assert record["protectedFilesUnchanged"]
        record.update(state="PHYSICALLY_CLOSED",resultSHA256=sha(E/"RESULT.json"),
                      qualificationStatus=result["status"],pids=sorted(pids),
                      processGroups=sorted(groups),allNormalLocksAvailable=True,
                      nextPhaseAllocation=0,freeBytes=os.statvfs("/System/Volumes/Data").f_bavail *
                          os.statvfs("/System/Volumes/Data").f_frsize)
    except BaseException as error:
        record["error"] = repr(error)
    finally:
        for f in reversed(held):
            f.close()
        record["normalLocksReleased"] = True
        record["endedAt"] = now()
        save("PHYSICAL-CLOSURE.json",record)
        print(json.dumps(record),flush=True)
    return 0 if record["state"] == "PHYSICALLY_CLOSED" else 1

if "--close" in sys.argv:
    raise SystemExit(close_worker())

if os.getpgrp() != os.getpid():
    os.setsid()
assert os.getpgrp() == os.getpid()
E.mkdir(exist_ok=True)
assert not (E / "ENTRY.json").exists() and not (E / "RESULT.json").exists()
entry = {"pid":os.getpid(),"pgid":os.getpgrp(),"at":now(),
         "scriptSHA256":sha(__file__),"deadlineEpoch":DEADLINE_EPOCH,
         "lockMetadata":[metadata(p) for p in LOCKS]}
save("ENTRY.json",entry)
print(json.dumps({"entry":entry,"RAMGiB":0.25,"NEWBytes":32 * 1024 ** 2}),flush=True)
result = {"status":"QUALIFICATION_FAILED","pid":os.getpid(),"pgid":os.getpgrp(),
          "startedAt":entry["at"],"commands":[],"protectedHashes":{},"cachePaths":[]}
held = []
active_deadline = deadline - 35
env = os.environ.copy()
env["GIT_OPTIONAL_LOCKS"] = "0"
env["GIT_NO_LAZY_FETCH"] = "1"

def run_read(argv, maximum=3):
    remaining = active_deadline - time.monotonic()
    assert remaining > 0.25, "Bounded read phase exhausted; no additional command admitted"
    index = len(result["commands"])
    child = subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                             env=env,start_new_session=True)
    item = {"index":index,"pid":child.pid,"pgid":child.pid,"argv":argv,"at":now()}
    result["commands"].append(item)
    save("PROCESS-%02d.json" % index,item)
    try:
        out, err = child.communicate(timeout=min(maximum,remaining))
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM)
        try:
            out, err = child.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL)
            out, err = child.communicate(timeout=10)
        item["timedOut"] = True
    item["returncode"] = child.returncode
    item["childReaped"] = child.returncode is not None
    save("EXIT-%02d.json" % index,{"pid":child.pid,"returncode":child.returncode,
         "childReaped":item["childReaped"],"timedOut":item.get("timedOut",False)})
    item["stdoutSHA256"] = hashlib.sha256(out).hexdigest()
    item["stderrSHA256"] = hashlib.sha256(err).hexdigest()
    assert not item.get("timedOut"), "Owned read command timed out"
    return child.returncode, out.decode("utf-8",errors="replace"), err.decode("utf-8",errors="replace")

try:
    held = acquire()
    peer = json.loads((E/"PEER-JOIN.json").read_bytes())
    assert sha(E/"PEER-JOIN.json") == sys.argv[1]
    assert 0 <= time.time() - peer["observedAtEpoch"] < 180
    assert peer["ownRAMGiB"] == 0.25 and peer["ownNEWBytes"] == 32 * 1024 ** 2
    assert peer["osDiskGiB"] >= 4 and peer["osRAMGiB"] >= 2.5
    assert peer["ordinaryDiskGiB"] >= 0.5 and peer["ordinaryRAMGiB"] >= 0.5
    assert all(x["RAMGiB"] >= 0 and x["NEWBytes"] >= 0 and x["receipt"]
               for x in peer["actualPeers"])
    st = os.statvfs("/System/Volumes/Data")
    free = st.f_bavail * st.f_frsize
    disk_required = ((peer["osDiskGiB"] + peer["ordinaryDiskGiB"]) * GIB +
                     peer["ownNEWBytes"] + sum(x["NEWBytes"] for x in peer["actualPeers"]))
    assert free >= disk_required, ("disk",free,disk_required)
    rc, pressure, _ = run_read(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"])
    assert rc == 0 and pressure.strip() == "1"
    rc, vm, _ = run_read(["/usr/bin/vm_stat"])
    assert rc == 0
    page = int(re.search(r"page size of (\d+) bytes",vm).group(1))
    pages = {m.group(1):int(m.group(2)) for m in re.finditer(r"(?m)^([^:]+):\s+(\d+)\.",vm)}
    available = page * sum(pages[k] for k in ("Pages free","Pages inactive","Pages speculative"))
    ram_required = max(3.5,peer["osRAMGiB"] + peer["ordinaryRAMGiB"] + 0.25 +
                       sum(x["RAMGiB"] for x in peer["actualPeers"])) * GIB
    result["capacity"] = {"freeBytes":free,"diskRequiredBytes":int(disk_required),
                          "availableRAMBytes":available,"RAMRequiredBytes":int(ram_required),
                          "peerSHA256":sha(E/"PEER-JOIN.json"),"pressure":1}
    assert available >= ram_required
    result["originalRoots"] = [metadata(p) for p in (ROOT,ROOT/"source",ROOT/"original-b849",BASELINE,MANIFEST,ROOT/"SOURCE-MANIFEST.json")]
    assert sha(BASELINE) == LOCK_SHA and sha(MANIFEST) == MANIFEST_SHA
    manifest = json.loads(MANIFEST.read_bytes())
    assert manifest["notebookSHA"] == "b0f404cc318483f82bdd37d5e1dde0b2c30464f8"
    assert len(manifest["files"]) == 591
    for p in (BASELINE,MANIFEST,ROOT/"SOURCE-MANIFEST.json"):
        if p.is_file() and not p.is_symlink():
            result["protectedHashes"][str(p)] = sha(p)
    mismatches = []
    for row in manifest["files"]:
        assert time.monotonic() < active_deadline
        p = ROOT / row["path"]
        if row["gitMode"] == "120000":
            okay = p.is_symlink() and p.resolve().is_relative_to(ROOT)
            body = os.readlink(p).encode() if p.is_symlink() else b""
        else:
            okay = p.is_file() and not p.is_symlink() and (p.stat().st_mode & 0o777) == int(row["gitMode"][-3:],8)
            body = p.read_bytes() if p.is_file() and not p.is_symlink() else b""
        blob = hashlib.sha1(("blob " + str(len(body)) + "\0").encode()+body).hexdigest()
        if not okay or hashlib.sha256(body).hexdigest() != row["sha256"] or blob != row["gitBlob"]:
            mismatches.append(row["path"])
    result["historicalSource"] = {"manifestSHA256":MANIFEST_SHA,"inputs":591,"mismatches":mismatches}
    rc, value, _ = run_read(["/Users/m1/.local/bin/mac-storage","plan",
        "--workspace",str(ROOT/"source"),"--project","NotebookTorahIntegration",
        "--profile","macOS-TorahSession15-Final-010da439","--dependency-file",str(BASELINE)])
    assert rc == 0
    plan = json.loads(value)
    result["plan"] = plan
    assert plan == {'workspace': '/Users/m1/builds/notebook-torah-final-010da439/source', 'workspace_lock_key': 'd23e592e545e6b56021efaf3.workspace.lock', 'project': 'NotebookTorahIntegration', 'profile': 'macOS-TorahSession15-Final-010da439', 'job_key': '5bb556151acc996a1d3c3da6', 'package_key': '531d350288f23d256d9f2e49', 'derived': '/Users/m1/caches/managed/derived/5bb556151acc996a1d3c3da6', 'sources': '/Users/m1/caches/managed/sources/5bb556151acc996a1d3c3da6', 'packages': '/Users/m1/caches/managed/packages/531d350288f23d256d9f2e49'}
    assert plan["job_key"] == "5bb556151acc996a1d3c3da6" and plan["package_key"] == "531d350288f23d256d9f2e49"
    assert plan["workspace_lock_key"] == LOCKS[0].name and plan["workspace"] == str(ROOT/"source")
    roots = [(CACHE/"derived/5bb556151acc996a1d3c3da6/checkouts",NAMES,"checkout"),
             (CACHE/"sources/5bb556151acc996a1d3c3da6/checkouts",NAMES,"checkout"),
             (CACHE/"sources/fddd7ec0c358609bbf733708/checkouts",NAMES,"checkout"),
             (CACHE/"packages/531d350288f23d256d9f2e49/repositories",REPOS,"bare")]
    result["cacheRoots"] = [metadata(p) for p,_,_ in roots]
    for folder,names,kind in roots:
        for pin in PINS:
            path = folder / names[pin["identity"]]
            row = metadata(path)
            row.update(identity=pin["identity"],kind=kind,expectedRevision=pin["state"]["revision"])
            result["cachePaths"].append(row)
            if not row["exists"]:
                continue
            assert row["directory"] and not row["symlink"] and row["uid"] == 501
            rc, heads, _ = run_read(["/usr/bin/git","--no-optional-locks","-C",str(path),
                                    "rev-parse","HEAD",pin["state"]["revision"]+"^{commit}"])
            row["objectReadExit"] = rc
            row["heads"] = heads.splitlines()
            row["requiredObjectPresent"] = rc == 0 and row["heads"][-1:] == [pin["state"]["revision"]]
            row["headMatchesPin"] = rc == 0 and row["heads"][:1] == [pin["state"]["revision"]]
            rc, origin, _ = run_read(["/usr/bin/git","--no-optional-locks","-C",str(path),
                                     "config","--get","remote.origin.url"])
            row["originReadExit"] = rc
            row["originMatchesExactly"] = rc == 0 and origin.strip() == pin["location"]
            row["originSHA256"] = hashlib.sha256(origin.encode()).hexdigest()
            row["cleanCheckout"] = "NOT_CHECKED_BY_THIS_METADATA_READ"
            if kind == "bare":
                packs = path / "objects/pack"
                row["packFiles"] = []
                if packs.is_dir() and not packs.is_symlink():
                    names_in_pack = sorted(packs.iterdir())
                    assert len(names_in_pack) <= 100
                    row["packFiles"] = [metadata(p) for p in names_in_pack if p.is_file() and not p.is_symlink()]
    result["status"] = "EXACT_INPUT_READ_COMPLETE"
    result["sourceStageQualified"] = not mismatches
except BaseException as error:
    result["error"] = repr(error)
finally:
    for f in reversed(held):
        f.close()
    result["normalLocksReleased"] = True
    result["allStartedChildrenReaped"] = all(x.get("childReaped") is True for x in result["commands"])
    result["endedAt"] = now()
    result["freeBytesAfter"] = os.statvfs("/System/Volumes/Data").f_bavail * os.statvfs("/System/Volumes/Data").f_frsize
    save("RESULT.json",result)
    print(json.dumps({"status":result["status"],"error":result.get("error"),"resultSHA256":sha(E/"RESULT.json"),
                      "pid":result["pid"],"pgid":result["pgid"],"normalLocksReleased":True}),flush=True)
raise SystemExit(0 if result["status"] == "EXACT_INPUT_READ_COMPLETE" else 1)
