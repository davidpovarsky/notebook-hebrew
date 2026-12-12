"""Run only the reviewed existing NotebookKit iOS callback BFT or native phase."""
from pathlib import Path
import os, sys, json, hashlib, stat, subprocess, time, datetime, fcntl, traceback, plistlib, socket, re, shlex
from finite_observer import observe_groups, memory_observation, require_admission, require_resource_fit, bounded_timeout, terminate_owned

assert len(sys.argv) == 2 and sys.argv[1] in ("bft", "native")
mode = sys.argv[1]
stage = Path(__file__).parent
prepared_path = stage / "PLAN.callbacks.prepared.json"
prepared_sha = "bf7b9911bd33aae563add6565ccfabb7b1b45d0f039080e7c52868326b5f0360"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(prepared_path) == prepared_sha
prepared = json.loads(prepared_path.read_text())
phase = prepared[mode]
plan_path = stage / ("PLAN.callback-" + mode + ".execution.json")
plan = json.loads(plan_path.read_text())
root = Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
src = Path(prepared["sourceRoot"])
package = Path(prepared["packageRoot"])
ev = Path(phase["evidenceRoot"])
manifest_path = Path(prepared["sourceManifest"])
manifest = json.loads(manifest_path.read_text())
env = dict(os.environ, DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer",
           GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", PYTHONDONTWRITEBYTECODE="1")
selectors = prepared["selectedTests"]
assert selectors == [
    "NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure",
    "NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence",
]
admission = json.loads((ev / "ADMISSION.json").read_text())
deadline = require_admission(plan_path, admission, "callback-" + mode)
assert plan["preparedPlanSHA256"] == admission["preparedPlanSHA256"] == prepared_sha
assert not any((ev / n).exists() for n in ["PREFLIGHT.json", "BUILD-RUN.json", "TEST-RUN.json", "RESULT.json", "DEVICE-CREATE-DISPATCH.json"])
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
groups, locks = [], []
device = None
cache = None
result = {"owner": prepared["owner"], "sourceSHA": prepared["sourceSHA"], "phase": phase["phase"],
          "startedAt": now(), "runnerPID": os.getpid(), "outcome": "NOT_RUN",
          "selectedTests": selectors, "runtimeExecuted": False, "admission": admission,
          "preparedPlanSHA256": prepared_sha, "memoryEstimateIsHardCap": False}

def write(name, value):
    with (ev / name).open("x") as out:
        json.dump(value, out, indent=2); out.write("\n"); out.flush(); os.fsync(out.fileno())

def free():
    s = os.statvfs("/System/Volumes/Data")
    return s.f_bavail * s.f_frsize

def source_verify():
    bad = []
    for f in manifest["files"]:
        bounded_timeout(deadline, 1, reserve=17)
        p = src / f["path"]
        if not p.is_file() or p.stat().st_size != f["bytes"] or sha(p) != f["sha256"] or stat.S_IMODE(p.stat().st_mode) != (int(f["mode"], 8) & 0o777):
            bad.append(f["path"])
    return bad

def tree(base):
    entries = []
    for p in sorted([base] + list(base.rglob("*"))):
        bounded_timeout(deadline, 1, reserve=17)
        s = p.lstat(); row = {"path": str(p.relative_to(base)), "mode": stat.S_IMODE(s.st_mode)}
        if stat.S_ISLNK(s.st_mode):
            row.update(type="link", target=os.readlink(p))
        elif stat.S_ISDIR(s.st_mode):
            row.update(type="directory")
        elif stat.S_ISREG(s.st_mode):
            h = hashlib.sha256()
            with p.open("rb") as handle:
                while True:
                    bounded_timeout(deadline, 1, reserve=17)
                    block = handle.read(1024 * 1024)
                    if not block: break
                    h.update(block)
            row.update(type="file", bytes=s.st_size, sha256=h.hexdigest())
        else:
            raise AssertionError("Unexpected artifact type: " + str(p))
        entries.append(row)
    return entries

def hold(path):
    handle = Path(path).open("a+")
    try: fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BaseException: handle.close(); raise
    locks.append(handle)
    return handle

def release(handle):
    fcntl.flock(handle, fcntl.LOCK_UN); handle.close(); locks.remove(handle)

def probe(name, argv, cap=15, reserve=None):
    reserve = plan["closureReserveSeconds"] if reserve is None else reserve
    timeout = bounded_timeout(deadline, cap, reserve=reserve)
    started = now(); stop = None
    stdout = ev / (name + ".stdout"); stderr = ev / (name + ".stderr")
    with stdout.open("xb") as out, stderr.open("xb") as err:
        p = subprocess.Popen(argv, cwd=package, env=env, stdout=out, stderr=err, start_new_session=True)
        groups.append(p.pid)
        write(name + "-RUN.json", {"at": started, "pid": p.pid, "pgid": p.pid, "command": argv})
        problem = None
        try: p.wait(timeout=timeout)
        except BaseException as exc:
            problem = exc
            if p.poll() is None: stop = terminate_owned(p, p.pid, deadline)
    receipt = {"startedAt": started, "endedAt": now(), "pid": p.pid, "pgid": p.pid,
               "command": argv, "exitCode": p.poll(), "termination": stop,
               "stdoutSHA256": sha(stdout), "stderrSHA256": sha(stderr)}
    write(name + "-RESULT.json", receipt)
    if problem is not None: raise problem
    assert p.poll() == 0 and stop is None, name + " failed: " + stderr.read_text(errors="replace")[-500:]
    return stdout.read_text(errors="replace")

def monitored(name, argv, limit):
    bounded_timeout(deadline, limit, reserve=plan["closureReserveSeconds"])
    started = now(); samples = []; stop = None; missing = None; critical = None
    log = ev / (name.lower() + ".log")
    with log.open("xb") as out:
        p = subprocess.Popen(argv, cwd=package, env=env, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        groups.append(p.pid)
        write(name + "-RUN.json", {"startedAt": started, "pid": p.pid, "pgid": p.pid, "command": argv})
        until = min(deadline - plan["closureReserveSeconds"], time.monotonic() + limit)
        try:
            while p.poll() is None:
                sample_deadline = min(until, time.monotonic() + 6)
                observed = observe_groups([p.pid], deadline=sample_deadline)
                memory = memory_observation(deadline=sample_deadline)
                sample = {"at": now(), "processObservation": observed, "memory": memory, "freeBytes": free()}
                samples.append(sample)
                missing = (missing or time.monotonic()) if not (observed["available"] and memory["available"]) else None
                critical = (critical or time.monotonic()) if memory.get("pressure") == 4 else None
                if missing is not None and time.monotonic() - missing >= 30: stop = "OBSERVATION_UNAVAILABLE_30S"
                if critical is not None and time.monotonic() - critical >= 30: stop = "SUSTAINED_CURRENT_CRITICAL_MEMORY_PRESSURE"
                if time.monotonic() > until: stop = "TIMEOUT"
                if sample["freeBytes"] < 805306368: stop = "MATERIAL_ENOSPC_RISK"
                if stop:
                    sample["termination"] = terminate_owned(p, p.pid, deadline)
                    if not sample["termination"]["terminalObserved"]: result["closureError"] = "Owned command termination unobserved"
                    break
                time.sleep(min(3, max(0, until - time.monotonic())))
        except BaseException:
            if p.poll() is None:
                result["exceptionTermination"] = terminate_owned(p, p.pid, deadline)
            raise
    receipt = {"startedAt": started, "endedAt": now(), "exitCode": p.poll(), "stopReason": stop,
               "command": argv, "samples": samples, "logSHA256": sha(log), "logBytes": log.stat().st_size}
    write(name + "-RESULT.json", receipt)
    assert p.poll() == 0 and stop is None, name + " did not complete normally"
    return receipt, log.read_text(errors="replace")

def current_fit(label):
    observed = memory_observation(deadline=min(deadline - plan["closureReserveSeconds"], time.monotonic() + 6))
    available = free()
    fit = require_resource_fit(plan, admission, observed, available)
    write(label + ".json", {"at": now(), "memory": observed, "freeBytes": available, "fit": fit})
    return fit

def observed_cache():
    value = json.loads(probe("managed-plan", prepared["cache"]["planCommand"], 20))
    assert value["workspace"] == str(package) and value["project"] == "NotebookKit"
    assert value["profile"] == "ios-livecontrol-callbacks-3ffe18bd"
    for key in ["job_key", "package_key"]:
        assert re.fullmatch(r"[0-9a-f]{24}", value[key])
    for key, parent, identity in [("derived", "derived", "job_key"), ("sources", "sources", "job_key"), ("packages", "packages", "package_key")]:
        p = Path(value[key]); assert p == Path("/Users/m1/caches/managed") / parent / value[identity]
        assert not p.is_symlink()
    assert value["job_key"] != "a91c58bffefd76a0164b27c3"
    assert value["package_key"] != "7395facf8adaf75d2e6598e8"
    assert re.fullmatch(r"[0-9a-f]{24}\.workspace\.lock", value["workspace_lock_key"])
    assert value["workspace_lock_key"] != "bba6792006962f1e03fb4d80.workspace.lock"
    write("MANAGED-PLAN.json", value)
    return value

PIN_DIRECTORIES = {
    "beautiful-mermaid-swift": ("beautiful-mermaid-swift", "beautiful-mermaid-swift-b33dfee2"),
    "elk-swift": ("elk-swift", "elk-swift-c0e11bee"),
    "swiftmath": ("SwiftMath", "SwiftMath-843ed1ef"),
    "swiftsoup": ("SwiftSoup", "SwiftSoup-04d4e63a"),
}

def verify_copied_pins(label):
    verified = []
    for index, pin in enumerate(prepared["pins"]):
        name, repository = PIN_DIRECTORIES[pin["identity"]]
        checkout = Path(cache["sources"]) / "checkouts" / name
        head = probe(label + "-head-" + str(index), ["/usr/bin/git", "-C", str(checkout), "rev-parse", "HEAD"], 5, reserve=17).strip()
        dirty = probe(label + "-clean-" + str(index), ["/usr/bin/git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=no"], 5, reserve=17).strip()
        assert head == pin["revision"] and not dirty
        alternate = checkout / ".git/objects/info/alternates"
        if alternate.exists():
            assert alternate.read_text().strip() == str(Path(cache["sources"]) / "repositories" / repository / "objects")
        for base in [Path(cache["sources"]), Path(cache["packages"])]:
            assert not (base / "repositories" / repository / "objects/info/alternates").exists()
        verified.append({"identity": pin["identity"], "revision": head, "trackedClean": True})
    write(label + ".json", verified)

def qualify_shared_packages(existing, original_packages):
    qualification = prepared["cache"]["reconciledSharedPackage"]
    assert existing == Path(qualification["path"]) and existing.is_dir() and not existing.is_symlink()
    for receipt in qualification["receipts"]:
        assert sha(receipt["path"]) == receipt["sha256"], "Shared-cache qualification receipt changed"
    assert set(p.name for p in existing.iterdir()) == {"manifests", "repositories"}
    expected_names = {PIN_DIRECTORIES[p["identity"]][1] for p in prepared["pins"]}
    assert set(p.name for p in (existing / "repositories").iterdir()) == expected_names
    for p in [existing] + list(existing.rglob("*")):
        bounded_timeout(deadline, 1, reserve=17)
        metadata = p.lstat()
        assert (metadata.st_uid, metadata.st_gid) == (501, 20) and not p.is_symlink()
    prior_leases = []
    for path in Path("/Users/m1/.local/state/mac-storage/leases").glob("*.json"):
        bounded_timeout(deadline, 1, reserve=17)
        lease = json.loads(path.read_text())
        if lease.get("package_key") != cache["package_key"]:
            continue
        assert lease["state"] == "finished", "Shared package cache has an unclosed managed lease"
        for key in ["pid", "child_pid"]:
            pid = lease.get(key)
            if pid is None:
                continue
            assert isinstance(pid, int) and pid > 0
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                pass
            else:
                raise AssertionError("Shared package cache still has a live recorded process")
        lock_path = Path("/Users/m1/.local/state/mac-storage/locks") / lease["workspace_lock_key"]
        assert lock_path.is_file() and not lock_path.is_symlink()
        with lock_path.open("rb") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(handle, fcntl.LOCK_UN)
        prior_leases.append({"path": str(path), "sha256": sha(path), "recordedProcessesAbsent": True, "workspaceLockFree": True})
    assert prior_leases, "No recorded shared-cache owner reconciliation"
    reused, pins = {}, []
    for index, pin in enumerate(prepared["pins"]):
        repository = PIN_DIRECTORIES[pin["identity"]][1]
        target = existing / "repositories" / repository
        donor = original_packages / "repositories" / repository
        assert not (target / "objects/info/alternates").exists()
        object_arg = pin["revision"] + "^{tree}"
        actual = probe("shared-pin-tree-" + str(index), ["/usr/bin/git", "--git-dir", str(target), "rev-parse", object_arg], 5).strip()
        expected = probe("owned-pin-tree-" + str(index), ["/usr/bin/git", "--git-dir", str(donor), "rev-parse", object_arg], 5).strip()
        assert re.fullmatch(r"[0-9a-f]{40}", actual) and actual == expected
        reused[str(target)] = tree(target)
        pins.append({"identity": pin["identity"], "revision": pin["revision"], "tree": actual,
                     "bareHEADNotUsedAsPin": True})
    write("SHARED-PACKAGE-REUSE.json", {"path": str(existing), "pins": pins, "priorLeases": prior_leases,
                                     "exactOwnedPinTrees": True, "stagingCacheWrites": False})
    return reused

def copy_pins():
    original = Path(prepared["cache"]["originalOwnedSources"])
    old_packages = Path(prepared["cache"]["originalOwnedPackages"])
    target = Path(cache["sources"]); new_packages = Path(cache["packages"])
    assert not target.exists() and not Path(cache["derived"]).exists(), "Existing owned source/derived paths need reconciliation"
    reused = qualify_shared_packages(new_packages, old_packages)
    assert len({p.stat().st_dev for p in [original, old_packages, target.parent, new_packages.parent]}) == 1
    original_lock = hold("/Users/m1/.local/state/mac-storage/locks/bba6792006962f1e03fb4d80.workspace.lock")
    before = []; copied = []
    try:
        for index, pin in enumerate(prepared["pins"]):
            name, repository = PIN_DIRECTORIES[pin["identity"]]
            checkout = original / "checkouts" / name
            assert probe("source-head-" + str(index), ["/usr/bin/git", "-C", str(checkout), "rev-parse", "HEAD"], 5).strip() == pin["revision"]
            assert not probe("source-clean-" + str(index), ["/usr/bin/git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=no"], 5).strip()
            for prefix, source_base, destination_base in [("checkout", original / "checkouts", target / "checkouts"), ("source-repository", original / "repositories", target / "repositories"), ("package-repository", old_packages / "repositories", new_packages / "repositories")]:
                component = name if prefix == "checkout" else repository
                source = source_base / component; destination = destination_base / component
                assert source.is_dir() and not source.is_symlink()
                if prefix != "checkout":
                    assert not (source / "objects/info/alternates").exists(), "Original bare repository has external object dependency"
                    probe("source-object-" + str(index) + "-" + prefix, ["/usr/bin/git", "--git-dir", str(source), "cat-file", "-e", pin["revision"] + "^{commit}"], 5)
                before.append({"source": str(source), "destination": str(destination), "entries": tree(source),
                               "reuseExistingPackage": prefix == "package-repository"})
        assert len(before) == 12
        logical = sum(x.get("bytes", 0) for item in before for x in item["entries"])
        allocated = sum((Path(item["source"]) / x["path"]).lstat().st_blocks * 512 for item in before for x in item["entries"])
        assert max(logical, allocated) <= prepared["cache"]["newMaterializationUpperBoundBytes"], "Current four-pin source exceeds the admitted copy forecast"
        write("CACHE-COPY-PLAN.json", {"sources": before, "logicalBytes": logical, "allocatedBytes": allocated})
        for index, item in enumerate(before):
            source = Path(item["source"]); destination = Path(item["destination"])
            if item["reuseExistingPackage"]:
                assert tree(destination) == reused[str(destination)], "Shared package cache changed before reuse"
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            assert not destination.exists()
            probe("copy-" + str(index), ["/bin/cp", "-cRp", str(source), str(destination)], 15)
            assert tree(destination) == item["entries"], "Owned cache clone differs"
            for row in item["entries"]:
                if row["type"] == "file":
                    a = (source / row["path"]).stat(); b = (destination / row["path"]).stat()
                    assert (a.st_dev, a.st_ino) != (b.st_dev, b.st_ino), "Copied mutable inode aliases original"
            copied.append({"source": str(source), "destination": str(destination), "independentRegularFileInodes": True})
        for pin in prepared["pins"]:
            name, repository = PIN_DIRECTORIES[pin["identity"]]
            for relative in [".git/objects/info/alternates", ".git/config"]:
                p = target / "checkouts" / name / relative
                if not p.exists(): continue
                raw = p.read_bytes()
                if relative.endswith("alternates"):
                    assert raw.decode().strip() == str(original / "repositories" / repository / "objects")
                changed = raw.replace(str(original).encode(), str(target).encode())
                if changed != raw:
                    mode_bits = stat.S_IMODE(p.stat().st_mode)
                    p.chmod(mode_bits | stat.S_IWUSR)
                    p.write_bytes(changed); p.chmod(mode_bits)
        verify_copied_pins("COPIED-PINS")
        assert len(copied) == 8 and len(reused) == 4
        assert all(tree(Path(path)) == entries for path, entries in reused.items()), "Shared package repositories changed during staging"
        assert all(tree(Path(item["source"])) == item["entries"] for item in before), "Original owned cache changed"
        write("CACHE-COPY.json", {"copies": copied, "reusedPackageRepositories": list(reused),
                                  "sharedPackagesUnchangedDuringStaging": True, "sourceUnchanged": True, "pins": prepared["pins"],
                                  "workspaceStateCopied": False, "foreignCacheWrites": False,
                                  "compiledProductsReused": False, "sourceLogicalBytes": logical,
                                  "sourceAllocatedBytes": allocated})
    finally:
        release(original_lock)

def static_notebookkit_metadata(raw, descriptor_path, target, products, executable):
    expected = prepared["staticNotebookKitDependency"]
    assert raw == expected["descriptorValue"] and sha(descriptor_path) == expected["xctestrunSHA256"]
    assert target.get("BlueprintName") == "NotebookKitTests" and target.get("ProductModuleName") == "NotebookKitTests"
    assert not target.get("IsUITestBundle", False) and target["TestHostPath"].endswith("/Xcode/Agents/xctest")
    metadata_path = products / "Debug-iphonesimulator/NotebookKit"
    assert not metadata_path.exists(), "This qualification is only for the observed absent bookkeeping entry"
    proof_path = Path(expected["proofPath"])
    assert sha(proof_path) == expected["proofSHA256"]
    proof = json.loads(proof_path.read_text())
    object_path = products / "Debug-iphonesimulator/NotebookKit.o"
    assert str(executable) == proof["binary"]["path"] and str(object_path) == proof["object"]["path"]
    for path, record in [(executable, proof["binary"]), (object_path, proof["object"])]:
        bounded_timeout(deadline, 1, reserve=17)
        assert path.is_file() and not path.is_symlink()
        assert path.stat().st_size == record["bytes"] and sha(path) == record["sha256"]
    records = {row["label"]: row for row in proof["probes"]}
    assert all(row["returncode"] == 0 for row in records.values())
    for label in ["objectArchitectures", "testBinaryArchitectures"]:
        assert set(records[label]["stdout"].split()) == {"arm64", "x86_64"}
    headers = [line for line in records["objectMachOHeader"]["stdout"].splitlines() if line.startswith("MH_MAGIC_64")]
    assert len(headers) == 2 and all("OBJECT" in line.split() for line in headers)
    loads = [line.strip().split()[0] for line in records["testBinaryDynamicLoads"]["stdout"].splitlines() if line.startswith("\t")]
    assert loads and not any("NotebookKit" in load for load in loads), "A missing dynamic NotebookKit dependency is never accepted"
    symbols = records["testBinaryDefinedSymbols"]
    assert symbols["productionNotebookKitDefinedSymbolCount"] > 0 and symbols["productionExamples"]
    assert all("$s11NotebookKit" in line and " U " not in line for line in symbols["productionExamples"])
    links = proof["linkFileLists"]
    assert len(links) == 2 and {Path(row["path"]).parent.name for row in links} == {"arm64", "x86_64"}
    for row in links:
        path = Path(row["path"])
        assert Path(cache["derived"]) in path.parents and sha(path) == row["sha256"]
        assert str(object_path) in shlex.split(path.read_text())
    return {"descriptorValue": raw, "metadataPath": str(metadata_path), "metadataPathExists": False,
            "testTargetLinkage": "NotebookKit.o linked directly as MH_OBJECT into this non-UI test bundle",
            "shippingLibraryDeclaration": "dynamic unchanged", "objectPath": str(object_path),
            "objectSHA256": proof["object"]["sha256"], "testExecutableSHA256": proof["binary"]["sha256"],
            "proofSHA256": expected["proofSHA256"], "xctestrunUnchanged": True}

def descriptor(products):
    matches = []
    for path in products.glob("*.xctestrun"):
        value = plistlib.loads(path.read_bytes())
        configurations = value.get("TestConfigurations", [])
        targets = [target for cfg in configurations if cfg.get("IsEnabled", True)
                   for target in cfg.get("TestTargets", []) if target.get("IsEnabled", True)]
        if not configurations:
            targets = [target for name, target in value.items() if name != "__xctestrun_metadata__" and isinstance(target, dict)]
        selected = [target for target in targets if target.get("BlueprintName") == "NotebookKitTests" or target.get("ProductModuleName") == "NotebookKitTests"]
        if selected: matches.append((path, selected, targets))
    assert len(matches) == 1 and len(matches[0][1]) == 1, "Actual enabled NotebookKitTests descriptor is not unique"
    path, selected, targets = matches[0]
    target = selected[0]
    def resolve(value, host=None):
        assert isinstance(value, str) and value
        value = value.replace("__TESTROOT__", str(products)).replace("__PLATFORMS__", "/Applications/Xcode.app/Contents/Developer/Platforms")
        if host is not None: value = value.replace("__TESTHOST__", str(host))
        assert "__" not in value, "Unresolved test product token"
        p = Path(value); assert p.is_absolute() and p.exists(), "Descriptor product missing: " + value
        return p
    host = resolve(target["TestHostPath"]) if target.get("TestHostPath") else None
    bundle = resolve(target["TestBundlePath"], host)
    assert bundle.suffix == ".xctest" and bundle.is_dir()
    assert products.resolve() in bundle.resolve().parents
    info = plistlib.loads((bundle / "Info.plist").read_bytes())
    assert "iPhoneSimulator" in info.get("CFBundleSupportedPlatforms", []) or info.get("DTPlatformName") == "iphonesimulator"
    executable = bundle / info["CFBundleExecutable"]
    archs = probe("test-bundle-architecture", ["/usr/bin/xcrun", "lipo", "-archs", str(executable)], 15, reserve=17).split()
    assert "arm64" in archs, "Actual iOS test bundle lacks arm64"
    dependencies, static_metadata = [], []
    for value in target.get("DependentProductPaths", []):
        if value == prepared["staticNotebookKitDependency"]["descriptorValue"]:
            static_metadata.append(static_notebookkit_metadata(value, path, target, products, executable))
        else:
            dependencies.append(str(resolve(value, host)))
    assert not target.get("OnlyTestIdentifiers") and not target.get("SkipTestIdentifiers"), "Generated descriptor already filters required cases"
    return {"xctestrun": {"path": str(path), "sha256": sha(path), "bytes": path.stat().st_size},
            "testBundle": str(bundle), "testHost": str(host) if host else None, "architectures": archs,
            "dependentProducts": dependencies, "staticLinkedTargetMetadata": static_metadata, "actualTargets": targets, "selectedTarget": target}

def app_products_verify():
    old = Path(prepared["preservedAppProducts"]["manifestRoot"]); bad = []
    for name in ["APP-FILES.preserved.json", "UITEST-RUNNER-FILES.preserved.json"]:
        assert sha(old / name) == prepared["preservedAppProducts"]["manifestSHA256"][name], "Qualified preserved-product manifest changed"
        listing = json.loads((old / name).read_text()); base = Path(listing["path"])
        for f in listing["files"]:
            bounded_timeout(deadline, 1, reserve=17)
            p = base / f["path"]
            if not p.is_file() or p.stat().st_size != f["bytes"] or sha(p) != f["sha256"]: bad.append(str(p))
        for link in listing["symlinks"]:
            p = base / link["path"]
            if not p.is_symlink() or os.readlink(p) != link["target"]: bad.append(str(p))
    return bad

try:
    assert socket.gethostname() == prepared["host"] and os.getuid() == 501
    actual_receipts = prepared["actualInputReceipts"]
    for item in actual_receipts.values():
        assert sha(item["path"]) == item["sha256"], "Qualified Mac1 input receipt changed"
    source_result = json.loads(Path(actual_receipts["sourceResult"]["path"]).read_text())
    source_closure = json.loads(Path(actual_receipts["sourceClosure"]["path"]).read_text())
    donor_plan = json.loads(Path(actual_receipts["sourceManagedPlan"]["path"]).read_text())
    assert source_result["outcome"] == "PASS" and source_result["sourceSHA"] == prepared["sourceSHA"]
    assert source_result["genuineGitHEAD"] == prepared["sourceSHA"] and source_result["inputCount"] == 710
    assert source_result["sourceManifestSHA256"] == prepared["sourceManifestSHA256"]
    assert source_closure["outcome"] == "FULL_PHYSICAL_RETURN" and source_closure["resultSHA256"] == actual_receipts["sourceResult"]["sha256"]
    assert donor_plan["workspace"] == str(src) and donor_plan["sources"] == prepared["cache"]["originalOwnedSources"]
    assert donor_plan["packages"] == prepared["cache"]["originalOwnedPackages"]
    assert donor_plan["workspace_lock_key"] == "bba6792006962f1e03fb4d80.workspace.lock"
    product_result = json.loads(Path(actual_receipts["preservedProductResult"]["path"]).read_text())
    product_closure = json.loads(Path(actual_receipts["preservedProductClosure"]["path"]).read_text())
    assert product_result["outcome"] == "PASS" and product_result["new1102Acceptance"] is False
    assert product_result["sourceSHA"] == prepared["preservedAppProducts"]["historicalSourceSHA"]
    assert product_closure["outcome"] == "FULL_RECORDED_CHILD_RETURN" and product_closure["resultSHA256"] == actual_receipts["preservedProductResult"]["sha256"]
    assert sha(manifest_path) == prepared["sourceManifestSHA256"] and len(manifest["files"]) == 710
    assert not source_verify()
    for relative, digest in prepared["originalTestSourceSHA256"].items(): assert sha(src / relative) == digest
    assert sha(package / "Package.swift") == prepared["packageManifestSHA256"]
    assert sha(package / "Package.resolved") == prepared["packageLockSHA256"]
    assert sha(src / "Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved") == prepared["appLockSHA256"]
    assert sha(src / "Packages/NotesSyncKit/Package.resolved") == prepared["notesSyncKitLockSHA256"]
    assert sha("/Users/m1/.local/share/mac-storage/mac_storage.py") == prepared["managedToolSHA256"]
    assert sha("/Users/m1/.local/bin/mac-storage") == prepared["managedLauncherSHA256"]
    assert not app_products_verify(), "Accepted app products changed"
    hold(root / "notebookkit.operation.lock")
    assert probe("bootstrap", ["/bin/launchctl", "managername"], 10).strip() == "Aqua"
    assert probe("toolchain", ["/usr/bin/xcrun", "xcodebuild", "-version"], 15).strip() == prepared["toolchain"]
    result["resourceFit"] = current_fit("PRE-ENTRY-RESOURCES")
    cache = observed_cache()
    package_lock = Path("/Users/m1/.local/state/mac-storage/locks") / cache["workspace_lock_key"]
    probe_lock = hold(package_lock)
    if mode != "bft" or not prepared.get("completedBuildReuse"): release(probe_lock)
    result["cachePlan"] = cache
    assert not (ev / "result.xcresult").exists()
    write("PREFLIGHT.json", result)
    if mode == "bft":
        reuse = prepared.get("completedBuildReuse")
        assert reuse is not None, "This continuation cannot compile or copy caches"
        built = Path(reuse["evidenceRoot"])
        assert built != ev and reuse["sourceSHA"] == prepared["sourceSHA"]
        for name, digest in reuse["receiptSHA256"].items():
            assert sha(built / name) == digest
        prior_result = json.loads((built / "RESULT.json").read_text())
        prior_closure = json.loads((built / "PHYSICAL-CLOSURE.json").read_text())
        build = json.loads((built / "BUILD-RESULT.json").read_text())
        assert prior_result["sourceSHA"] == prepared["sourceSHA"] and prior_result["cachePlan"] == cache
        assert prior_result["outcome"] == "FAILED" and prior_result["error"] == "Descriptor product missing: " + str(Path(cache["derived"]) / "Build/Products/Debug-iphonesimulator/NotebookKit")
        assert not prior_result["sourceMismatchesAfter"] and not prior_result["appProductMismatchesAfter"]
        assert prior_closure["physicalClosureConfirmed"] is True and prior_closure["sourceSHA"] == prepared["sourceSHA"]
        assert build["exitCode"] == 0 and build["stopReason"] is None and build["command"] == reuse["buildCommand"]
        assert sha(built / "build.log") == build["logSHA256"]
        result.update(compilationReusedFrom=str(built), compilerRanThisPhase=False, priorBuildResultSHA256=reuse["receiptSHA256"]["BUILD-RESULT.json"])
        write("COMPLETED-COMPILATION-REUSED.json", reuse)
        result["build"] = {k: v for k, v in build.items() if k != "samples"}
        assert not source_verify()
        verify_copied_pins("POST-BUILD-PINS")
        products = Path(cache["derived"]) / "Build/Products"
        assert products.is_dir()
        checks = descriptor(products)
        signatures = []
        artifacts = sorted(p for p in products.rglob("*") if p.suffix in [".app", ".xctest", ".framework"] and p.is_dir() and not p.is_symlink())
        assert Path(checks["testBundle"]) in artifacts
        for index, artifact in enumerate(artifacts):
            probe("signature-" + str(index), ["/usr/bin/codesign", "--verify", "--deep", "--strict", str(artifact)], 20, reserve=17)
            signatures.append(str(artifact))
        original = tree(products)
        preserved = ev / "preserved-products"; assert not preserved.exists()
        probe("preserve-products", ["/bin/cp", "-cRp", str(products), str(preserved)], 60, reserve=17)
        assert tree(preserved) == original, "Preserved Products differ in bytes/modes/links"
        checks.update(sourceSHA=prepared["sourceSHA"], signedProductsVerified=signatures, cachePlan=cache)
        write("ARTIFACT-CHECKS.json", checks)
        write("PRODUCT-FILES.json", {"path": str(products), "entries": original})
        write("PRODUCT-CUSTODY.json", {"products": str(products), "preservedProducts": str(preserved),
                                      "exactBytesModesLinks": True, "xctestrunSHA256": checks["xctestrun"]["sha256"],
                                      "archiveClaimed": False})
        result.update(outcome="PASS", artifactChecksSHA256=sha(ev / "ARTIFACT-CHECKS.json"),
                      productFilesSHA256=sha(ev / "PRODUCT-FILES.json"), runtimeExecuted=False)
    else:
        assert admission["rootNativeGranted"] is True and admission["createFreshDevice"] is True
        built = Path(prepared["bft"]["evidenceRoot"])
        for name, field in [("RESULT.json", "bftResultSHA256"), ("PHYSICAL-CLOSURE.json", "bftPhysicalClosureSHA256"),
                            ("ARTIFACT-CHECKS.json", "bftArtifactChecksSHA256"), ("PRODUCT-FILES.json", "bftProductFilesSHA256")]:
            assert sha(built / name) == admission[field]
        assert json.loads((built / "RESULT.json").read_text())["outcome"] == "PASS"
        assert json.loads((built / "PHYSICAL-CLOSURE.json").read_text())["physicalClosureConfirmed"] is True
        checks = json.loads((built / "ARTIFACT-CHECKS.json").read_text())
        assert checks["sourceSHA"] == prepared["sourceSHA"] and checks["cachePlan"] == cache
        products = Path(cache["derived"]) / "Build/Products"
        product_files = json.loads((built / "PRODUCT-FILES.json").read_text())
        assert tree(products) == product_files["entries"]
        assert sha(checks["xctestrun"]["path"]) == checks["xctestrun"]["sha256"]
        verify_copied_pins("PRE-NATIVE-PINS")
        runtimes = json.loads(probe("runtimes", ["/usr/bin/xcrun", "simctl", "list", "runtimes", "--json"], 20))["runtimes"]
        selected = [r for r in runtimes if r.get("identifier") == prepared["runtime"]]
        assert len(selected) == 1 and selected[0]["isAvailable"] and selected[0]["buildversion"] == prepared["runtimeBuild"]
        available = json.loads(probe("devices", ["/usr/bin/xcrun", "simctl", "list", "devices", "--json"], 20))["devices"]
        assert not any(d.get("name") == phase["deviceName"] for group in available.values() for d in group)
        write("DEVICE-CREATE-DISPATCH.json", {"at": now(), "owner": prepared["owner"], "name": phase["deviceName"],
                                            "deviceType": phase["deviceType"], "runtime": prepared["runtime"]})
        created = probe("create-device", ["/usr/bin/xcrun", "simctl", "create", phase["deviceName"], phase["deviceType"], prepared["runtime"]], 30).strip()
        assert re.fullmatch(r"[A-Fa-f0-9]{8}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{4}-[A-Fa-f0-9]{12}", created), "Uncertain device creation requires reconciliation"
        device = created
        write("DEVICE-OWNERSHIP.json", {"at": now(), "owner": prepared["owner"], "udid": device,
                                        "name": phase["deviceName"], "runtime": prepared["runtime"],
                                        "deviceType": phase["deviceType"], "dataErased": False})
        probe("boot", ["/usr/bin/xcrun", "simctl", "boot", device], 30)
        monitored("BOOTSTATUS", ["/usr/bin/xcrun", "simctl", "bootstatus", device, "-b"], 240)
        argv = [arg.replace("$" + "{verifiedBft.xctestrun.path}", checks["xctestrun"]["path"])
                .replace("$" + "{ownedDevice.udid}", device) for arg in phase["command"]]
        test, raw = monitored("TEST", argv, phase["commandLimitSeconds"])
        summary = json.loads(probe("test-summary", ["/usr/bin/xcrun", "xcresulttool", "get", "test-results", "summary", "--path", str(ev / "result.xcresult")], 45))
        write("TEST-SUMMARY.json", summary)
        passed = re.findall(r"Test Case '([^']+)' passed", raw)
        normalized = [re.sub(r"^-\[([^ ]+) ([^\]]+)\]$", r"\1.\2", item).replace("NotebookKitTests.", "") for item in passed]
        expected = {s.split("/", 1)[1].replace("/", ".") for s in selectors}
        assert summary["totalTestCount"] == summary["passedTests"] == 2 and summary["failedTests"] == summary["skippedTests"] == summary["expectedFailures"] == 0
        assert len(normalized) == 2 and set(normalized) == expected
        configurations = summary["devicesAndConfigurations"]
        assert len(configurations) == 1
        actual_device = configurations[0]["device"]
        assert actual_device["deviceId"] == device and actual_device["platform"] == "iOS Simulator"
        assert actual_device["osVersion"] == "27.0" and actual_device["osBuildNumber"] == prepared["runtimeBuild"]
        verify_copied_pins("POST-NATIVE-PINS")
        assert tree(products) == product_files["entries"], "Callback Products changed"
        result.update(outcome="PASS", runtimeExecuted=True, passedTestNames=normalized, testSummary=summary,
                      testCommand={k: v for k, v in test.items() if k != "samples"})
except BaseException as exc:
    result.update(outcome="FAILED", error=str(exc), traceback=traceback.format_exc())
    if (ev / "DEVICE-CREATE-DISPATCH.json").exists() and device is None:
        result["closureError"] = "Device creation was dispatched without a reconciled UUID"
finally:
    if device is not None:
        try:
            timeout = bounded_timeout(deadline, 45, reserve=17)
            p = subprocess.run(["/usr/bin/xcrun", "simctl", "shutdown", device], env=env, capture_output=True, text=True, timeout=timeout)
            write("DEVICE-SHUTDOWN.json", {"at": now(), "udid": device, "exitCode": p.returncode,
                                           "stdout": p.stdout, "stderr": p.stderr, "dataRetained": True})
            if p.returncode: result["closureError"] = "Device shutdown failed"
        except (OSError, subprocess.TimeoutExpired, TimeoutError) as exc:
            result["closureError"] = "Device shutdown unavailable: " + str(exc)
    try:
        result["sourceMismatchesAfter"] = source_verify()
        result["appProductMismatchesAfter"] = app_products_verify()
        if result["sourceMismatchesAfter"] or result["appProductMismatchesAfter"]: result["outcome"] = "FAILED"
    except Exception as exc:
        result["integrityObservationError"] = str(exc); result["outcome"] = "HANDOFF_REQUIRED"
    closure = []
    for index in range(2):
        observed = observe_groups(groups, deadline=min(deadline, time.monotonic() + 6))
        closure.append({"at": now(), "observation": observed})
        if index == 0: time.sleep(min(5, max(0, deadline - time.monotonic())))
    if any(not sample["observation"]["available"] or sample["observation"]["rows"] for sample in closure):
        result["closureError"] = "Owned process-group closure unobserved or still live"
    for handle in list(locks): release(handle)
    if result.get("closureError"): result["outcome"] = "HANDOFF_REQUIRED"
    if time.monotonic() > deadline: result["outcome"] = "FAILED_OPERATION_BOUND_EXCEEDED"
    result.update(endedAt=now(), childClosureSamples=closure, freeBytesAfter=free(),
                  controllerClosureRequiresExternalTwoChecks=True, budgetsReleased=False)
    write("RESULT.json", result)
    write("OWNERSHIP.json", {"at": now(), "owner": prepared["owner"], "controllerPID": os.getpid(),
                             "controllerPGID": os.getpgrp(), "commandPGIDs": groups,
                             "deviceUDID": device, "cachePlan": cache, "budgetsReleased": False})
    print(json.dumps({k: v for k, v in result.items() if k not in ["traceback", "admission"]}))

sys.exit(0 if result.get("outcome") == "PASS" else 1)
