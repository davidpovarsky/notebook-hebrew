#!/usr/bin/env python3
"""One bounded read of the original Session15/Workspace14 inputs and caches.
Original source stage and conditional owned checkout handoff; no resolve/compiler/native test.
--close independently binds the original two-sample/normal-lock return protocol.
"""
from pathlib import Path
import datetime, fcntl, hashlib, json, os, re, signal, stat, subprocess, sys, time, tarfile

ROOT = Path("/Users/m1/builds/notebook-torah-final-010da439")
E = ROOT / "sefaria2-source-cache-stage-01"
LOCKS = [Path("/Users/m1/.local/state/mac-storage/locks") / n for n in (
    "d23e592e545e6b56021efaf3.workspace.lock",
    "531d350288f23d256d9f2e49.packages.lock")]
LOCKS.insert(0, ROOT / "native-operation.lock")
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
assert 0 < deadline - time.monotonic() <= 121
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


def verify():
    changed = []
    for row in manifest["files"]:
        p = root / row["path"]
        if row["gitMode"] == "120000":
            okay = p.is_symlink() and p.resolve().is_relative_to(root)
            body = os.readlink(p).encode() if p.is_symlink() else b""
        else:
            okay = p.is_file() and not p.is_symlink() and \
                (p.stat().st_mode & 0o777) == int(row["gitMode"][-3:], 8)
            body = p.read_bytes() if p.is_file() and not p.is_symlink() else b""
        blob = hashlib.sha1(("blob " + str(len(body)) + "\0").encode() + body).hexdigest()
        if not okay or hashlib.sha256(body).hexdigest() != row["sha256"] or blob != row["gitBlob"]:
            changed.append(row["path"])
    return changed



# Current source and original cache route. All live writes are reversible renames;
# this adapter neither generates a SwiftPM state/lock nor launches a resolver.
I = E / "inputs"
STAGE = E / "source-packet"
SOURCE_BACKUP = E / "source-before-b0f404c"
REMNANT_BACKUP = E / "original5bb-checkouts-remnant"
DONOR = CACHE / "sources/fddd7ec0c358609bbf733708/checkouts"
DEST = CACHE / "derived/5bb556151acc996a1d3c3da6/checkouts"
STATE = DEST.parent / "workspace-state.json"
CURRENT_MANIFEST_SHA = "b25138c192c4a7b6174edbc6f776914e13f6744026f74dab07bc86554b1f28f1"
PACKET_SHA = "bc195ef24bc3df635097de0d2c7a55e98ad2211524c2b1359e909b6ebad8105d"
SOURCE_SHA = "5c08d365419bbd25ba9ca5c65edaff0907f5f422"
LEASE_ROOT = Path("/Users/m1/.local/state/mac-storage/leases")
moves = []

def original_verify_at(base, rows):
    global root, manifest
    root = base
    manifest = {"files": rows}
    return verify()

def safe_directory(path):
    item = metadata(path)
    assert item["exists"] and item["directory"] and not item["symlink"], item
    assert item["uid"] == 501, item
    assert Path(path).resolve() == Path(path), str(path)
    return item

def protected(path):
    path = Path(path)
    assert path.is_file() and not path.is_symlink(), str(path)
    result["protectedHashes"][str(path)] = sha(path)
    return json.loads(path.read_bytes())

def git(path, *args, maximum=5):
    rc, out, err = run_read(["/usr/bin/git", "--no-optional-locks", "-C", str(path), *args], maximum)
    assert rc == 0, (str(path), args, rc, err)
    return out.strip()

def current_lease(job, expected_plan, required):
    path = LEASE_ROOT / (job + ".json")
    if not path.exists():
        assert not required, ("Missing original managed lease", str(path))
        return {"path":str(path), "exists":False,
                "meaning":"Original manual SwiftPM route has no fabricated managed lease"}
    value = protected(path)
    assert value.get("state") == "finished" and isinstance(value.get("exit_code"), int), value
    assert all(value.get(k) == v for k,v in expected_plan.items()), (str(path), value)
    return {"path":str(path), "exists":True, "sha256":sha(path), "value":value}

def no_holders(path):
    rc, out, err = run_read(["/usr/sbin/lsof", "-nP", "-Fp", "+D", str(path)], 8)
    assert rc == 1 and not out.strip() and not err.strip(), ("Open or unqualified handles",str(path),rc,out,err)
    return {"path":str(path), "exitCode":rc, "stdout":"","stderr":""}

def state_qualification(current_manifest):
    assert metadata(STATE)["uid"] == 501, str(STATE)
    value = protected(STATE)
    assert isinstance(value.get("version"), int)
    dependencies = value["object"]["dependencies"]
    assert isinstance(dependencies,list)
    expected = {p["identity"]:p for p in PINS}
    remote = {}
    local = []
    manifest_paths = {str(ROOT / r["path"]) for r in current_manifest["files"]}
    for item in dependencies:
        reference = item["packageRef"]
        identity = reference["identity"].lower()
        if reference["kind"] == "remoteSourceControl":
            assert identity in expected and identity not in remote, item
            pin = expected[identity]
            assert reference["location"] == pin["location"], item
            assert item["state"]["name"] == "sourceControlCheckout", item
            checkout_state = item["state"]["checkoutState"]
            assert set(checkout_state) <= {"revision","version","branch"}
            assert checkout_state.get("revision") == pin["state"]["revision"], item
            assert all(checkout_state.get(k) == pin["state"].get(k) for k in ("version","branch")), item
            assert item["subpath"] == NAMES[identity], item
            remote[identity] = item
        else:
            assert reference["kind"] == "fileSystem" and item["state"]["name"] == "fileSystem", item
            location = Path(reference["location"])
            assert location.is_absolute() and str(location / "Package.swift") in manifest_paths, item
            assert location.is_relative_to(ROOT/"source") or location.is_relative_to(ROOT/"original-b849"), item
            local.append(item)
    assert set(remote) == set(expected), sorted(remote)
    return {"path":str(STATE),"sha256":sha(STATE),"version":value["version"],
            "remote":remote,"local":local,
            "provenance":"Existing original5bb file, preserved byte-for-byte; no historical hash or regenerated state is asserted"}

def canonical_objects(path, identity, destination):
    # Reject linked worktrees or an explicit old checkout worktree binding.
    # Ordinary independent .git object stores and their existing alternates are
    # allowed only if every reference retains its same actual object directory.
    gd = path / ".git"
    safe_directory(gd)
    assert not (gd/"commondir").exists(), "Linked worktree requires its original resolver"
    rc, out, err = run_read(["/usr/bin/git","--no-optional-locks","-C",str(path),
                             "config","--get","core.worktree"])
    assert rc == 1 and not out.strip() and not err.strip(), ("Explicit worktree binding",str(path))
    objects = gd/"objects"
    safe_directory(objects)
    alt = objects/"info/alternates"
    links = []
    if alt.exists():
        assert alt.is_file() and not alt.is_symlink()
        content = alt.read_bytes()
        lines = content.decode("utf-8").splitlines()
        assert all(line and "\0" not in line for line in lines)
        for line in lines:
            raw = Path(line)
            old = raw if raw.is_absolute() else objects/raw
            new = raw if raw.is_absolute() else destination/".git/objects"/raw
            old_resolved = old.resolve(strict=True)
            # Relative links whose meaning changes across managed roots refuse.
            if old_resolved.is_relative_to(path):
                expected_after = destination/old_resolved.relative_to(path)
                assert new.resolve(strict=False) == expected_after
            else:
                allowed = [CACHE/"sources/fddd7ec0c358609bbf733708/repositories"/REPOS[identity]/"objects",
                           CACHE/"packages/531d350288f23d256d9f2e49/repositories"/REPOS[identity]/"objects"]
                assert old_resolved in allowed, (line,str(old_resolved))
                assert new.resolve(strict=True) == old_resolved
            links.append({"value":line,"objectDirectory":str(old_resolved),
                          "dev":old_resolved.stat().st_dev,"ino":old_resolved.stat().st_ino})
        result["protectedHashes"][str(alt)] = sha(alt)
    return {"gitDirectory":metadata(gd),"objects":metadata(objects),"alternates":links}

def checkout_qualification(folder, destination, current_manifest):
    assert set(p.name for p in folder.iterdir()) == set(NAMES.values()), "Unexpected donor membership"
    rows = []
    for pin in PINS:
        assert time.monotonic() < active_deadline
        identity = pin["identity"]
        checkout = folder/NAMES[identity]
        item = safe_directory(checkout)
        assert git(checkout,"rev-parse","HEAD") == pin["state"]["revision"]
        assert git(checkout,"rev-parse",pin["state"]["revision"]+"^{commit}") == pin["state"]["revision"]
        assert not git(checkout,"status","--porcelain","--untracked-files=normal",maximum=20), identity
        expected_repo = CACHE/"sources/fddd7ec0c358609bbf733708/repositories"/REPOS[identity]
        assert git(checkout,"config","--get","remote.origin.url") == str(expected_repo)
        safe_directory(expected_repo)
        assert git(expected_repo,"rev-parse",pin["state"]["revision"]+"^{commit}") == pin["state"]["revision"]
        assert git(expected_repo,"config","--get","remote.origin.url") == pin["location"]
        for name in ["HEAD","config"]:
            p = expected_repo/name
            assert p.is_file() and not p.is_symlink()
            result["protectedHashes"][str(p)] = sha(p)
        item.update(identity=identity,revision=pin["state"]["revision"],origin=str(expected_repo),
                    links=canonical_objects(checkout,identity,destination/NAMES[identity]))
        rows.append(item)
    return rows

def rename_owned(source, destination):
    assert time.monotonic() < active_deadline
    assert not destination.exists() and not destination.is_symlink()
    before = safe_directory(source)
    assert source.stat().st_dev == destination.parent.stat().st_dev
    move={"from":str(source),"to":str(destination),"dev":before["dev"],"ino":before["ino"]}
    save("MOVE-INTENT-%02d.json" % len(moves),move)
    source.rename(destination)
    moves.append(move)
    save("MOVE-DONE-%02d.json" % (len(moves)-1),move)
    after = metadata(destination)
    assert (before["dev"],before["ino"]) == (after["dev"],after["ino"])

def mapped_old_rows(old):
    rows=[]
    for r in old["files"]:
        row=dict(r)
        if row["path"].startswith("source/"):
            row["path"]=str(SOURCE_BACKUP.relative_to(ROOT)/row["path"][len("source/"):])
        rows.append(row)
    return rows

def verify_stage_result(record):
    old = json.loads(MANIFEST.read_bytes())
    current = json.loads((I/"SOURCE-MANIFEST.json").read_bytes())
    assert sha(MANIFEST) == MANIFEST_SHA and sha(I/"SOURCE-MANIFEST.json") == CURRENT_MANIFEST_SHA
    if record.get("sourceStaged") is True:
        assert not original_verify_at(ROOT,current["files"])
        assert not original_verify_at(ROOT,mapped_old_rows(old))
        assert metadata(SOURCE_BACKUP)["ino"] == record["sourceBefore"]["ino"]
    else:
        assert not original_verify_at(ROOT,old["files"])
    if record.get("cacheHandedOff") is True:
        assert not DONOR.exists() and metadata(DEST)["ino"] == record["donorBefore"]["ino"]
        assert metadata(REMNANT_BACKUP)["ino"] == record["remnantBefore"]["ino"]
        assert sha(STATE) == record["stateQualification"]["sha256"]
        for row in record["donorCheckouts"]:
            actual=metadata(DEST/NAMES[row["identity"]])
            assert (actual["dev"],actual["ino"]) == (row["dev"],row["ino"])
    return True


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
        record["stagePostconditionsVerified"] = verify_stage_result(result)
        record["sourceStaged"] = result.get("sourceStaged",False)
        record["cacheHandedOff"] = result.get("cacheHandedOff",False)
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
print(json.dumps({"entry":entry,"RAMGiB":0.5,"NEWBytes":64 * 1024 ** 2}),flush=True)
result = {"status":"SOURCE_STAGE_FAILED","pid":os.getpid(),"pgid":os.getpgrp(),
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
    held=acquire()
    peer=json.loads((E/"PEER-JOIN.json").read_bytes())
    assert sha(E/"PEER-JOIN.json") == sys.argv[1]
    assert 0 <= time.time()-peer["observedAtEpoch"] < 180
    assert peer["ownRAMGiB"] == 0.5 and peer["ownNEWBytes"] == 64*1024**2
    assert peer["osDiskGiB"] >= 4 and peer["osRAMGiB"] >= 2.5
    assert peer["ordinaryDiskGiB"] >= 0.5 and peer["ordinaryRAMGiB"] >= 0.5
    assert all(x["RAMGiB"] >= 0 and x["NEWBytes"] >= 0 and x["receipt"] for x in peer["actualPeers"])
    assert deadline-time.monotonic() > 65
    st=os.statvfs("/System/Volumes/Data")
    free=st.f_bavail*st.f_frsize
    need=(peer["osDiskGiB"]+peer["ordinaryDiskGiB"])*GIB+peer["ownNEWBytes"]+sum(x["NEWBytes"] for x in peer["actualPeers"])
    assert free >= need,("disk",free,need)
    rc,pressure,_=run_read(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"])
    assert rc == 0 and pressure.strip() == "1"
    rc,vm,_=run_read(["/usr/bin/vm_stat"])
    assert rc == 0
    page=int(re.search(r"page size of (\d+) bytes",vm).group(1))
    pages={m.group(1):int(m.group(2)) for m in re.finditer(r"(?m)^([^:]+):\s+(\d+)\.",vm)}
    available=page*sum(pages[k] for k in ("Pages free","Pages inactive","Pages speculative"))
    ram=(peer["osRAMGiB"]+peer["ordinaryRAMGiB"]+peer["ownRAMGiB"]+sum(x["RAMGiB"] for x in peer["actualPeers"]))*GIB
    result["capacity"]={"freeBytes":free,"diskRequiredBytes":int(need),"availableRAMBytes":available,
                        "RAMRequiredBytes":int(ram),"pressure":1,"peerSHA256":sha(E/"PEER-JOIN.json")}
    assert available >= ram
    assert sha(BASELINE)==LOCK_SHA and sha(MANIFEST)==MANIFEST_SHA
    assert sha(I/"SOURCE-MANIFEST.json")==CURRENT_MANIFEST_SHA and sha(I/"SOURCE-5c08.tar.gz")==PACKET_SHA
    old=json.loads(MANIFEST.read_bytes())
    current=json.loads((I/"SOURCE-MANIFEST.json").read_bytes())
    assert old["notebookSHA"]=="b0f404cc318483f82bdd37d5e1dde0b2c30464f8" and len(old["files"])==591
    assert current["notebookSHA"]==SOURCE_SHA and len(current["files"])==594
    assert current["providerSHA"]==old["providerSHA"]=="b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599"
    assert not original_verify_at(ROOT,old["files"])
    for p in [BASELINE,MANIFEST,ROOT/"SOURCE-MANIFEST.json"]:
        assert p.is_file() and not p.is_symlink()
        result["protectedHashes"][str(p)]=sha(p)
    provider_fields=("path","gitMode","gitBlob","bytes","sha256")
    assert {r["path"]:{k:r[k] for k in provider_fields} for r in old["files"] if r["path"].startswith("original-b849/")}=={
        r["path"]:{k:r[k] for k in provider_fields} for r in current["files"] if r["path"].startswith("original-b849/")}
    for helper,expected_hash in [
        ("/Users/m1/.local/bin/mac-storage","7c44295da9f650a6cebbc9fa155c2583592bf8b5da4aaf6a76301e47c4af8530"),
        ("/Users/m1/.local/share/mac-storage/mac_storage.py","612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9")]:
        assert sha(helper)==expected_hash
        result["protectedHashes"][helper]=expected_hash
    plan=json.loads((I/"STORAGE-PLAN.json").read_bytes())
    assert sha(I/"STORAGE-PLAN.json")=="49403c3bafddb3be2846f70abc3e1a5c60c818f3c03f3b1735793ec58d41ce31"
    rc,out,_=run_read(["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(ROOT/"source"),
        "--project","NotebookTorahIntegration","--profile","macOS-TorahSession15-Final-010da439",
        "--dependency-file",str(BASELINE)],20)
    assert rc==0 and json.loads(out)==plan
    result["plan"]=plan
    fddd_plan=json.loads((I/"ORIGINAL-FDDD-PLAN.json").read_bytes())
    assert sha(I/"ORIGINAL-FDDD-PLAN.json")=="26011ecfd522925fd73a178e2b9aa30545844d2b29eed829ab174226da1404c2"
    assert fddd_plan["job_key"]=="fddd7ec0c358609bbf733708"
    assert fddd_plan["workspace"]==plan["workspace"] and fddd_plan["package_key"]==plan["package_key"]
    result["leases"]=[current_lease(plan["job_key"],plan,False),
                      current_lease(fddd_plan["job_key"],fddd_plan,True)]
    result["sourceBefore"]=safe_directory(ROOT/"source")
    result["holderChecks"]=[no_holders(ROOT/"source")]
    assert not STAGE.exists() and not SOURCE_BACKUP.exists() and not REMNANT_BACKUP.exists()
    # Extract only the already reviewed manifest members, with original Git modes.
    STAGE.mkdir()
    rows={r["path"]:r for r in current["files"]}
    with tarfile.open(I/"SOURCE-5c08.tar.gz","r:gz") as archive:
        members=archive.getmembers()
        assert len(members)==len(rows) and {m.name for m in members}==set(rows)
        for member in members:
            assert time.monotonic() < active_deadline
            relative=Path(member.name)
            assert not relative.is_absolute() and ".." not in relative.parts
            row=rows[member.name]
            path=STAGE/relative
            assert not path.exists() and not path.is_symlink()
            path.parent.mkdir(parents=True,exist_ok=True)
            if row["gitMode"]=="120000":
                assert member.issym()
                data=member.linkname.encode()
                os.symlink(member.linkname,path)
            else:
                assert member.isfile()
                data=archive.extractfile(member).read()
                path.write_bytes(data)
                path.chmod(int(row["gitMode"][-3:],8))
            assert hashlib.sha256(data).hexdigest()==row["sha256"]
            assert hashlib.sha1(("blob "+str(len(data))+"\0").encode()+data).hexdigest()==row["gitBlob"]
    assert not original_verify_at(STAGE,current["files"])
    # A refusal here still permits the separately qualified immutable source
    # stage; it never changes a cache, lease, lock or resolver state.
    cache_ready=False
    try:
        result["stateQualification"]=state_qualification(current)
        result["donorBefore"]=safe_directory(DONOR)
        result["remnantBefore"]=safe_directory(DEST)
        assert set(p.name for p in DEST.iterdir()) <= {"Maktabah"}, "5bb acquired new live contents"
        result["holderChecks"].extend([no_holders(DONOR),no_holders(DEST)])
        result["donorCheckouts"]=checkout_qualification(DONOR,DEST,current)
        assert DONOR.stat().st_dev==DEST.parent.stat().st_dev==E.stat().st_dev
        assert deadline-time.monotonic() > 45
        cache_ready=True
    except Exception as error:
        result["cacheHandoffRefusal"]=repr(error)
        assert all(x.get("childReaped") is True for x in result["commands"])
    # Original current source and old raw inputs retain their real bytes/inodes.
    assert time.monotonic() < active_deadline
    rename_owned(ROOT/"source",SOURCE_BACKUP)
    rename_owned(STAGE/"source",ROOT/"source")
    result["sourceStaged"]=True
    assert not original_verify_at(ROOT,current["files"])
    if cache_ready:
        rename_owned(DEST,REMNANT_BACKUP)
        rename_owned(DONOR,DEST)
        # Alternates files move with their checkout: preserve bytes at the new
        # real path rather than retaining an obsolete path in the hash ledger.
        for oldpath in list(result["protectedHashes"]):
            p=Path(oldpath)
            if p.is_relative_to(DONOR):
                result["protectedHashes"][str(DEST/p.relative_to(DONOR))]=result["protectedHashes"].pop(oldpath)
        for pin in PINS:
            p=DEST/NAMES[pin["identity"]]
            assert git(p,"rev-parse","HEAD",pin["state"]["revision"]+"^{commit}").splitlines()==[pin["state"]["revision"]]*2
            assert not git(p,"status","--porcelain","--untracked-files=normal",maximum=20)
        result["cacheHandedOff"]=True
    verify_stage_result(result)
    assert all(sha(p)==h for p,h in result["protectedHashes"].items())
    result["moves"]=moves
    result["status"]="SOURCE_AND_ORIGINAL_CACHE_HANDOFF_COMPLETE" if cache_ready else "SOURCE_STAGED_CACHE_HANDOFF_REFUSED"
    result["resolverInvocations"]=0
    result["compilerInvocations"]=0
    result["nativeTests"]="NOT_RUN"
except BaseException as error:
    result["error"]=repr(error)
    # Roll back only our exact directory identities, never remove/copy data.
    rollback=[]
    for move in reversed(moves):
        source,destination=Path(move["from"]),Path(move["to"])
        try:
            actual=metadata(destination)
            assert actual["exists"] and (actual["dev"],actual["ino"])==(move["dev"],move["ino"])
            assert not source.exists() and not source.is_symlink()
            destination.rename(source)
            rollback.append({"move":move,"restored":True})
        except BaseException as failure:
            rollback.append({"move":move,"restored":False,"error":repr(failure)})
            break
    result["rollback"]=rollback
    if moves and len(rollback)==len(moves) and all(x["restored"] for x in rollback):
        result["sourceStaged"]=False
        result["cacheHandedOff"]=False
        for oldpath in list(result["protectedHashes"]):
            p=Path(oldpath)
            if p.is_relative_to(DEST):
                result["protectedHashes"][str(DONOR/p.relative_to(DEST))]=result["protectedHashes"].pop(oldpath)
    result["moves"]=moves
finally:
    for f in reversed(held):
        f.close()
    result["normalLocksReleased"]=True
    result["allStartedChildrenReaped"]=all(x.get("childReaped") is True for x in result["commands"])
    result["endedAt"]=now()
    result["freeBytesAfter"]=os.statvfs("/System/Volumes/Data").f_bavail*os.statvfs("/System/Volumes/Data").f_frsize
    save("RESULT.json",result)
    print(json.dumps({"status":result["status"],"error":result.get("error"),
        "cacheHandoffRefusal":result.get("cacheHandoffRefusal"),"resultSHA256":sha(E/"RESULT.json"),
        "pid":result["pid"],"pgid":result["pgid"],"normalLocksReleased":True}),flush=True)
raise SystemExit(0 if result["status"] in {"SOURCE_AND_ORIGINAL_CACHE_HANDOFF_COMPLETE","SOURCE_STAGED_CACHE_HANDOFF_REFUSED"} else 1)
