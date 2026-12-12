"""One admitted, source-bound unsigned iOS Archive. No signing or publication."""
from pathlib import Path
import datetime as dt
import fcntl
import hashlib
import json
import os
import plistlib
import re
import resource
import shutil
import socket
import stat
import subprocess
import sys
import time
import traceback
from finite_observer import bounded_timeout, observe_groups, memory_observation, terminate_owned

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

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

def write(path, obj):
    data = (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    return hashlib.sha256(data).hexdigest()

plan_path, admission_path = map(Path, sys.argv[1:3])
plan = json.loads(plan_path.read_text())
admission = json.loads(admission_path.read_text())
assert plan["schema"] == "NotebookUnsignedArchiveExecution.v1"
assert plan["sourceSHA"] == admission["sourceSHA"] == "57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert plan["owner"] == admission["owner"] == "/root/asana_quality_storage"
assert admission["phase"] == "unsigned-archive"
assert admission["planSHA256"] == digest(plan_path)
assert digest(Path(plan["preparedRecipePath"])) == plan["preparedRecipeSHA256"]
recipe = json.loads(Path(plan["preparedRecipePath"]).read_text())
assert plan["command"] == recipe["command"] and plan["effectiveXcodeArgv"] == recipe["effectiveXcodeArgv"]
assert plan["controllerSHA256"] == digest(__file__)
assert plan["observerSHA256"] == digest(Path(__file__).with_name("finite_observer.py"))
assert admission["rootAllocationConfirmed"] is True and admission["rootAdmissionReference"]
assert admission["rootDispatcher"] == "agent-e6f2288e8ca740e481a2369c4de28709"
start = dt.datetime.fromisoformat(admission["at"])
end = dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])
current = dt.datetime.now(dt.timezone.utc)
assert start.tzinfo and end.tzinfo
assert 0 <= (current - start).total_seconds() <= 300
assert 180 < (end - current).total_seconds() <= 3180
assert 0 < (end - start).total_seconds() <= 3180
for key in ("peerAdditionalBudgetBytes", "peerAdditionalRAMBytes"):
    assert type(admission[key]) is int and admission[key] >= 0
assert isinstance(admission["peerScopes"], list) and admission["peerJoinReference"]
assert os.getuid() == 501 and os.environ.get("HOME") == "/Users/m1"
assert socket.gethostname() == plan["hostname"]
hard_deadline = time.monotonic() + (end - current).total_seconds()
work_deadline = hard_deadline - 180
ev, src = Path(plan["evidencePath"]), Path(plan["sourcePath"])
archive = Path(plan["archivePath"])
cache = plan["cachePlan"]
assert not os.path.lexists(ev) and not os.path.lexists(archive)
assert not os.path.lexists(Path(cache["derived"]))
ev.mkdir(parents=True)
write(ev / "ADMISSION.json", admission)
write(ev / "PLAN.json", plan)
result = {"sourceSHA":plan["sourceSHA"],"owner":plan["owner"],"startedAt":now(),
          "controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),
          "outcome":"FAILED","archiveDispatched":False,"signed":False,
          "exported":False,"uploaded":False,"runtimeTestsExecuted":False,
          "releaseAccepted":False,"budgetsReleased":False}
proc = None
groups = []
operation_lock = None
probe_counter = 0
source_manifest = None
package_before = None
stop_reason = None

def probe(label, argv, timeout=10, deadline=None):
    global probe_counter
    deadline = work_deadline if deadline is None else deadline
    allowance = bounded_timeout(deadline, timeout)
    probe_counter += 1
    prefix = ev / ("%03d-%s" % (probe_counter, label))
    with prefix.with_suffix(".stdout").open("xb") as out, prefix.with_suffix(".stderr").open("xb") as err:
        q = subprocess.Popen(argv, cwd=src, env=env, stdout=out, stderr=err, start_new_session=True)
        groups.append(q.pid)
        try:
            q.wait(timeout=allowance)
        except Exception:
            termination = terminate_owned(q, q.pid, min(hard_deadline, deadline + 20))
            write(prefix.with_suffix(".termination.json"), termination)
            raise
    receipt = {"at":now(),"argv":argv,"pid":q.pid,"pgid":q.pid,"exitCode":q.returncode,
               "stdoutSHA256":digest(prefix.with_suffix(".stdout"), deadline),
               "stderrSHA256":digest(prefix.with_suffix(".stderr"), deadline)}
    write(prefix.with_suffix(".json"), receipt)
    assert q.returncode == 0, "%s failed with %s" % (label, q.returncode)
    return prefix.with_suffix(".stdout").read_bytes()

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

def footprint(deadline):
    paths = [Path(cache["sources"]),Path(cache["derived"]),archive,ev]
    present = [str(p) for p in paths if p.exists()]
    q = subprocess.run(["/usr/bin/du","-sk"]+present,capture_output=True,text=True,
                       timeout=bounded_timeout(deadline,5))
    assert q.returncode == 0, "Owned allocation observation failed"
    return sum(int(line.split()[0])*1024 for line in q.stdout.splitlines())

env = os.environ.copy()
env.update(plan["environment"])
try:
    operation_lock = (Path(plan["stageRoot"]) / "archive.operation.lock").open("a+")
    fcntl.flock(operation_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    source_manifest = verify_source(work_deadline)
    write(ev / "SOURCE-BEFORE.json",source_manifest)
    assert digest(Path(plan["cacheStageReceiptPath"]),work_deadline) == plan["cacheStageReceiptSHA256"]
    cr = json.loads(Path(plan["cacheStageReceiptPath"]).read_text())
    assert cr["outcome"] == "PASS" and cr["destination"] == cache["sources"]
    assert cr["sourceUnchanged"] and cr["independentFileInodes"] and cr["alternateTargetsOwned"]
    assert digest(Path(cr["manifestPath"]),work_deadline) == cr["manifestSHA256"] == plan["cacheFilesSHA256"]
    source_cache_rows = json.loads(Path(cr["manifestPath"]).read_text())["destinationAfter"]
    actual_cache_rows = tree_manifest(Path(cache["sources"]),work_deadline)
    assert actual_cache_rows == source_cache_rows, "Prepared private cache changed"
    for p, expected in [(plan["managedTool"]["path"],plan["managedTool"]["sha256"]),
                        (plan["managedTool"]["implementation"],plan["managedTool"]["implementationSHA256"])]:
        assert digest(p,work_deadline) == expected
    actual_plan = json.loads(probe("managed-plan",plan["managedPlanCommand"],15))
    assert actual_plan == cache, "Managed cache keys or workspace changed"
    toolchain = probe("xcode-version",["/usr/bin/xcodebuild","-version"],10).decode().strip()
    assert toolchain == plan["toolchain"]
    sdk = probe("iphoneos-sdk",["/usr/bin/xcrun","--sdk","iphoneos","--show-sdk-version"],10).decode().strip()
    assert sdk == "27.0"
    manager = probe("aqua-manager",["/bin/launchctl","managername"],5).decode().strip()
    assert manager == "Aqua"
    pins_before = verify_pins("pins-before",work_deadline)
    write(ev / "PINS-BEFORE.json",pins_before)
    package_before = tree_manifest(Path(cache["packages"])/"repositories",work_deadline)
    write(ev / "PACKAGE-CACHE-BEFORE.json",package_before)
    hw = int(probe("physical-memory",["/usr/sbin/sysctl","-n","hw.memsize"],5).decode().strip())
    fresh = memory_observation(deadline=min(work_deadline,time.monotonic()+6))
    free = shutil.disk_usage(src).free
    required_disk = plan["newDiskForecastBytes"] + plan["operatingDiskMarginBytes"] + admission["peerAdditionalBudgetBytes"]
    required_ram = plan["ownRAMForecastBytes"] + plan["operatingRAMMarginBytes"] + admission["peerAdditionalRAMBytes"]
    assert fresh["available"] and fresh["pressure"] != 4, "Current memory admission unavailable/critical"
    assert free > required_disk, "Current disk does not fit explicit fresh allocation"
    assert hw * fresh["freePercent"] / 100 >= required_ram, "Current rounded free RAM does not fit explicit fresh allocation"
    initial_footprint = footprint(work_deadline)
    assert initial_footprint <= plan["newDiskForecastBytes"]
    admission_result = {"at":now(),"uid":os.getuid(),"hostname":socket.gethostname(),"manager":manager,
                        "toolchain":toolchain,"sdk":sdk,"physicalMemoryBytes":hw,"memory":fresh,
                        "freeBytes":free,"requiredDiskBytes":required_disk,"requiredRAMBytes":required_ram,
                        "ownedAllocatedBytes":initial_footprint,"peerScopes":admission["peerScopes"]}
    write(ev / "FRESH-ADMISSION.json",admission_result)
    command_allowance = bounded_timeout(work_deadline,3000)
    write(ev / "ONE-RUN-INTENT.json",{"at":now(),"command":plan["command"],"effectiveXcodeArgv":plan["effectiveXcodeArgv"],
                                    "commandWindowSeconds":command_allowance,"hardDeadlineUTC":admission["absoluteDeadlineUTC"],
                                    "newDiskForecastBytes":plan["newDiskForecastBytes"],"ownRAMForecastBytes":plan["ownRAMForecastBytes"]})
    # The managed wrapper owns its workspace lock; the outer operation lock stays held.
    with (ev / "build.log").open("xb") as output:
        command_allowance = bounded_timeout(work_deadline,3000)
        proc = subprocess.Popen(plan["command"],cwd=src,env=env,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
        groups.append(proc.pid)
        result.update(archiveDispatched=True,buildPID=proc.pid,buildPGID=proc.pid)
        write(ev / "BUILD-RUN.json",{"at":now(),"pid":proc.pid,"pgid":proc.pid,"command":plan["command"],"commandWindowSeconds":command_allowance})
        command_deadline = min(work_deadline,time.monotonic()+command_allowance)
        samples, peak, missing_since, critical_since, last_du = [], None, None, None, 0
        allocated = initial_footprint
        while proc.poll() is None:
            t = time.monotonic()
            sample_deadline = min(command_deadline,t+9)
            observed = observe_groups([proc.pid],deadline=min(sample_deadline,t+3))
            mem = memory_observation(deadline=sample_deadline)
            free = shutil.disk_usage(src).free
            if time.monotonic()-last_du >= 20:
                try:
                    allocated = footprint(command_deadline)
                    last_du = time.monotonic()
                except Exception as exc:
                    stop_reason = "OWNED_DISK_OBSERVATION_UNAVAILABLE: "+str(exc)
            rss = observed["rssBytes"]
            if rss is not None:
                peak = max(peak or 0,rss)
            sample = {"at":now(),"processObservation":observed,"memory":mem,"freeBytes":free,"ownedAllocatedBytes":allocated}
            samples.append(sample)
            missing_since = (missing_since or t) if not (observed["available"] and mem["available"]) else None
            critical_since = (critical_since or t) if mem.get("pressure") == 4 else None
            if missing_since is not None and t-missing_since >= 30: stop_reason = "OBSERVATION_UNAVAILABLE_30S"
            if critical_since is not None and t-critical_since >= 30: stop_reason = "SUSTAINED_CRITICAL_MEMORY_PRESSURE"
            if rss is not None and rss + resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > plan["ownRAMForecastBytes"]: stop_reason = "OWNED_OBSERVED_RSS_CAP"
            if allocated > plan["newDiskForecastBytes"]: stop_reason = "OWNED_NEW_DISK_CAP"
            if free < plan["operatingDiskMarginBytes"]: stop_reason = "OPERATING_DISK_MARGIN"
            if time.monotonic() >= command_deadline: stop_reason = "COMMAND_DEADLINE"
            if stop_reason:
                result["termination"] = terminate_owned(proc,proc.pid,hard_deadline)
                break
            time.sleep(min(3,max(0,command_deadline-time.monotonic())))
        phase = {"startedAt":result["startedAt"],"endedAt":now(),"exitCode":proc.poll(),"stopReason":stop_reason,
                 "peakObservedBuildGroupRSSBytes":peak,"samples":samples,
                 "rssScope":"Owned process group plus controller; global pressure/swap separately observed. Shared Xcode services are not attributed as owned RSS."}
        write(ev / "BUILD-RESULT.json",phase)
        result["buildExitCode"] = proc.poll()
        assert proc.poll() == 0 and stop_reason is None, "Unsigned Archive command failed/stopped"
    # Closure reserve includes source/product custody and two independent group observations.
    audit_deadline = hard_deadline - 20
    source_after = verify_source(audit_deadline)
    write(ev / "SOURCE-AFTER.json",source_after)
    pins_after = verify_pins("pins-after",audit_deadline)
    write(ev / "PINS-AFTER.json",pins_after)
    package_after = tree_manifest(Path(cache["packages"])/"repositories",audit_deadline)
    write(ev / "PACKAGE-CACHE-AFTER.json",package_after)
    assert package_after == package_before, "Shared package repository bytes/modes changed; retain for reconciliation"
    assert archive.is_dir()
    products = []
    for item in plan["shippingProducts"]:
        product = archive/item["path"]
        info = plistlib.loads((product/"Info.plist").read_bytes())
        assert info["CFBundleIdentifier"] == item["bundleID"]
        assert info["CFBundleShortVersionString"] == "1.5.2" and info["CFBundleVersion"] == "2026121102"
        assert info["CFBundleSupportedPlatforms"] == ["iPhoneOS"]
        binary = product/info["CFBundleExecutable"]
        platform = probe("platform-"+item["target"],["/usr/bin/xcrun","vtool","-show-build",str(binary)],10,audit_deadline).decode()
        assert re.search(r"platform\s+IOS\b",platform) and "IOSSIMULATOR" not in platform
        architectures = probe("arch-"+item["target"],["/usr/bin/lipo","-archs",str(binary)],5,audit_deadline).decode().strip()
        assert "arm64" in architectures.split()
        products.append(dict(item,version=info["CFBundleShortVersionString"],build=info["CFBundleVersion"],
                             infoSHA256=digest(product/"Info.plist",audit_deadline),executableSHA256=digest(binary,audit_deadline),
                             architectures=architectures,platform="iPhoneOS"))
    write(ev / "ACTUAL-FIVE-PRODUCTS.json",products)
    app = archive/"Products/Applications/Notebook.app"
    root_meta = app/"Metadata.appintents/extract.actionsdata"
    framework_meta = app/"Frameworks/NotebookKit.framework/Metadata.appintents"
    metadata = {"rootActionsSHA256":digest(root_meta,audit_deadline),"framework":{}}
    log = (ev/"build.log").read_text(errors="replace")
    generated_paths = [Path(x.strip()) for x in re.findall(r"Embedding generated App Intents metadata from (.+)",log)]
    generated_paths = [p for p in generated_paths if p.is_relative_to(Path(cache["derived"])) and p.is_dir()]
    if not generated_paths:
        derived = Path(cache["derived"])
        candidates = [derived/"Build/Intermediates.noindex/ArchiveIntermediates/Notebook/IntermediateBuildFilesPath/UninstalledProducts/iphoneos/NotebookKit.appintents/Metadata.appintents", derived/"Build/Intermediates.noindex/ArchiveIntermediates/Notebook/BuildProductsPath/AppStore-iphoneos/NotebookKit.appintents/Metadata.appintents"]
        generated_paths = [p for p in candidates if p.is_dir() and all((p/n).is_file() for n in ("extract.actionsdata","extract.packagedata","version.json"))]
    assert generated_paths, "No retained generated framework metadata at exact Archive paths"
    generated = generated_paths[-1]
    for name in ("extract.actionsdata","extract.packagedata","version.json"):
        a,b = framework_meta/name,generated/name
        assert digest(a,audit_deadline) == digest(b,audit_deadline), "Generated framework metadata differs"
        metadata["framework"][name] = digest(a,audit_deadline)
    metadata.update(generatedPath=str(generated),originalGitBoundRegisteredActionsAudit="PENDING_MAC1",
                    auditToolSHA256=plan["registeredActionsAuditSHA256"],runtimeAcceptanceClaim=False)
    write(ev / "GENERATED-METADATA-CUSTODY.json",metadata)
    write(ev / "ARCHIVE-FILES.json",{"archive":str(archive),"sourceSHA":plan["sourceSHA"],
                                    "entries":tree_manifest(archive,audit_deadline)})
    allocated = footprint(audit_deadline)
    assert allocated <= plan["newDiskForecastBytes"], "Final owned footprint exceeds allocation"
    lease_path = Path(plan["managedLeasePath"])
    lease = json.loads(lease_path.read_text())
    write(ev / "MANAGED-LEASE-TERMINAL.json",lease)
    assert lease.get("state") == "finished" and lease.get("exit_code") == 0, "Managed terminal lease does not confirm success"
    result.update(outcome="PASS_UNSIGNED_ARCHIVE_CUSTODY",archivePath=str(archive),
                  finalOwnedAllocatedBytes=allocated,actualShippingProducts=5,
                  originalRegisteredActionsAudit="PENDING_MAC1",
                  productReceiptSHA256=digest(ev/"ACTUAL-FIVE-PRODUCTS.json",audit_deadline),
                  archiveFilesSHA256=digest(ev/"ARCHIVE-FILES.json",audit_deadline),
                  generatedMetadataSHA256=digest(ev/"GENERATED-METADATA-CUSTODY.json",audit_deadline))
except Exception as exc:
    result.update(outcome="FAILED",error=str(exc),traceback=traceback.format_exc())
    if proc is not None and proc.poll() is None:
        result["termination"] = terminate_owned(proc,proc.pid,hard_deadline)
finally:
    if result.get("archiveDispatched"):
        try:
            if not (ev/"SOURCE-AFTER.json").exists():
                write(ev/"SOURCE-AFTER.json",verify_source(hard_deadline-20))
            if not (ev/"PINS-AFTER.json").exists():
                write(ev/"PINS-AFTER.json",verify_pins("pins-after",hard_deadline-20))
            if package_before is not None and not (ev/"PACKAGE-CACHE-AFTER.json").exists():
                after_failure = tree_manifest(Path(cache["packages"])/"repositories",hard_deadline-20)
                write(ev/"PACKAGE-CACHE-AFTER.json",after_failure)
                assert after_failure == package_before, "Shared package repository bytes/modes changed"
        except Exception as exc:
            result["custodyReconciliationError"] = str(exc)
            result["outcome"] = "FAILED_CUSTODY_UNPROVEN"
    closure = []
    for index in range(2):
        observation = observe_groups(groups,deadline=min(hard_deadline,time.monotonic()+6))
        closure.append(observation)
        if index == 0:
            time.sleep(min(5,max(0,hard_deadline-time.monotonic())))
    result["processGroupClosure"] = closure
    if any(not x["available"] or x["rows"] for x in closure):
        result["outcome"] = "HANDOFF_REQUIRED"
        result["closureError"] = "Owned process group remains or absence unavailable; no foreign stops"
    if operation_lock:
        fcntl.flock(operation_lock,fcntl.LOCK_UN)
        operation_lock.close()
    if time.monotonic() > hard_deadline:
        result["outcome"] = "FAILED_OPERATION_BOUND_EXCEEDED"
    result.update(endedAt=now(),freeBytesAfter=shutil.disk_usage(src).free,
                  controllerClosureRequiresExternalTwoChecks=True,budgetsReleased=False,
                  observedProcessGroups=sorted(set(groups)))
    write(ev/"RESULT.json",result)
    print(json.dumps({k:result.get(k) for k in ("outcome","error","archiveDispatched","buildExitCode","archivePath","endedAt")}),flush=True)
sys.exit(0 if result["outcome"] == "PASS_UNSIGNED_ARCHIVE_CUSTODY" else 1)
