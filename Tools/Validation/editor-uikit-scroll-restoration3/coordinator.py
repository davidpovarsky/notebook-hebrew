"""Run the original editor-uikit-scroll-restoration3 phases once, then independently close their owned scope."""
from pathlib import Path
import datetime, fcntl, json, os, platform, re, signal, subprocess, sys, time, traceback, shutil, zipfile, stat
from ci_binding import stage_source, bind, graph
from ci_support import (SOURCE_SHA, MANIFEST_SHA, BRANCH, DEVELOPER, GIB, SOURCE_PARENT_SHA, CI_RAM_PROFILE,
                        now, sha, save, context, verify_ci, capacity, run_owned,
                        process_rows, process_identity, same_process, qualified_group,
                        darwin_identity, same_darwin_process)

HERE = Path(__file__).resolve().parent
CONTROL_NAMES = ("manifest.json", "ci_support.py", "submit_gui_job.py",
                 "build_only.py", "test_only.py", "coordinator.py", "ci_binding.py",
                 "original_uikit.py", "original-source-manifest.json", "EXPECTED-UIKIT-SCROLL-RESTORATION3.json",
                 "unit_acceptance.py", "startup_diagnostic.py", "reuse_products.py", "REUSED-BUILD-INPUT.json")

def output(command, timeout=20):
    return subprocess.check_output(command, text=True, timeout=timeout)

def run_root():
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    assert os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
    assert os.environ.get("RUNNER_OS") == "macOS" and os.environ.get("RUNNER_ARCH") == "ARM64"
    assert os.environ.get("GITHUB_REF") == BRANCH
    run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    assert re.fullmatch(r"[0-9]+", run_id) and re.fullmatch(r"[0-9]+", attempt)
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    return temp / ("notebook-editor-uikit-scroll-restoration3-" + SOURCE_SHA[:12] + "-" + run_id + "-" + attempt)

def ps_rows():
    return process_rows()

def scopes(root, include_coordinator):
    c = context(root)
    owners = {}
    journal = root / "OWNED-CHILDREN.jsonl"
    if journal.exists():
        for line in journal.read_text().splitlines():
            row = json.loads(line)
            assert row["kind"] in ("started", "exited")
            # EXIT-only known children participate in the same identity and return checks.
            assert row["privateSession"] and row["pid"] == row["pgid"]
            assert row["identityQualified"] and row["leaderIdentity"] is not None, row
            leader = row["leaderIdentity"]
            assert leader["pid"] == row["pid"] and leader["pgid"] == row["pgid"] and leader["uid"] == c["uid"]
            key = row["scopeID"]
            item = owners.setdefault(key, {"pid": row["pid"], "pgid": row["pgid"],
                                          "leaderIdentity": leader, "witnesses": [leader]})
            assert item["pid"] == row["pid"] and same_process(item["leaderIdentity"], leader)
            for witness in row.get("remainingGroupIdentities", []):
                assert witness["pgid"] == item["pgid"] and witness["uid"] == c["uid"]
                item["witnesses"].append(witness)
    for phase in ("BUILD", "TEST"):
        path = root / (phase + "-WORKER.json")
        if path.exists():
            row = json.loads(path.read_text())
            leader = row["leaderIdentity"]
            assert row["uid"] == c["uid"] and row["pid"] == row["pgid"]
            assert leader["pid"] == row["pid"] and leader["pgid"] == row["pgid"] and leader["uid"] == c["uid"]
            owners["worker:" + phase + ":" + str(row["pid"]) + ":" + leader["lstart"]] = {
                "pid": row["pid"], "pgid": row["pgid"], "leaderIdentity": leader, "witnesses": [leader]}
    # Original native child records are the authority. Reading them adds no
    # observer subprocess while Simulator/XCTest are active.
    for phase in ("build", "test"):
        worker_path = root / (phase.upper() + "-WORKER.json")
        if not worker_path.exists():
            continue
        worker = json.loads(worker_path.read_text())
        assert worker["sourceSHA"] == SOURCE_SHA and worker["ciCommit"] == c["ciCommit"]
        for path in sorted((root / ("uikit-" + phase)).glob("PROCESS-*.json")):
            row = json.loads(path.read_text())
            identity = row["identity"]
            owner_pid = worker["pid"]
            if row["phase"] == "physical-shutdown":
                closer = json.loads((root / "CLOSURE-OBSERVER.json").read_text())
                assert closer["sourceSHA"] == SOURCE_SHA and closer["ciCommit"] == c["ciCommit"]
                assert closer["uid"] == c["uid"] and phase == "test"
                owner_pid = closer["pid"]
            assert row["runnerPID"] == owner_pid
            assert identity["pid"] == identity["pgid"] and identity["ppid"] == owner_pid
            assert len(identity["birth"]) == 2 and all(isinstance(v, int) for v in identity["birth"])
            # The native child inherits its UID from this own non-sudo worker.
            # A live group's actual member UIDs are checked before any signal.
            leader = dict(identity, uid=c["uid"])
            key = "original:" + phase + ":" + row["phase"] + ":" + str(identity["pid"]) + ":" + ":".join(map(str, identity["birth"]))
            owners[key] = {"pid": identity["pid"], "pgid": identity["pgid"],
                           "leaderIdentity": leader, "witnesses": [leader],
                           "originalDarwinIdentity": identity, "record": str(path)}
    if include_coordinator:
        leader = c["coordinatorIdentity"]
        owners["coordinator:" + str(c["coordinatorPID"]) + ":" + leader["lstart"]] = {
            "pid": c["coordinatorPID"], "pgid": c["coordinatorPGID"],
            "leaderIdentity": leader, "witnesses": [leader]}
    witness_path = root / "GROUP-WITNESSES.json"
    observed = json.loads(witness_path.read_text()) if witness_path.exists() else {}
    for key, proof in observed.items():
        if key not in owners:
            continue
        item = owners[key]
        assert same_process(item["leaderIdentity"], proof["leaderIdentity"])
        for witness in proof["members"]:
            assert witness["pgid"] == item["pgid"] and witness["uid"] == c["uid"]
            item["witnesses"].append(witness)
    closed_path = root / "CLOSED-SCOPES.json"
    proofs = json.loads(closed_path.read_text()) if closed_path.exists() else []
    closed = set()
    for proof in proofs:
        assert proof["sourceSHA"] == SOURCE_SHA and proof["ciCommit"] == c["ciCommit"]
        assert len(proof["samples"]) == 2 and all(not s["matched"] for s in proof["samples"])
        closed.update(proof["scopeIDs"])
    # A previous closure is scoped to the recorded lifetime, never just its numeric PID.
    return {key: item for key, item in owners.items() if key not in closed}

def targets(root, include_coordinator):
    owners = scopes(root, include_coordinator)
    return {v["pid"] for v in owners.values()}, {v["pgid"] for v in owners.values()}

def matched(root, include_coordinator):
    pids, groups = targets(root, include_coordinator)
    return [r for r in ps_rows() if r["pid"] in pids or r["pgid"] in groups]

def absence(root, include_coordinator):
    owners = scopes(root, include_coordinator)
    pids = {v["pid"] for v in owners.values()}
    groups = {v["pgid"] for v in owners.values()}
    samples = []
    for number in (1, 2):
        rows = [r for r in ps_rows() if r["pid"] in pids or r["pgid"] in groups]
        samples.append({"sample": number, "at": now(), "matched": rows})
        if number == 1:
            time.sleep(1)
    assert all(not s["matched"] for s in samples), samples
    if owners:
        path = root / "CLOSED-SCOPES.json"
        proofs = json.loads(path.read_text()) if path.exists() else []
        proofs.append({"sourceSHA": SOURCE_SHA, "ciCommit": context(root)["ciCommit"],
                       "scopeIDs": sorted(owners), "samples": samples, "at": now()})
        save(root, "CLOSED-SCOPES.json", proofs)
    return samples

def gui_state(root, item):
    c = context(root)
    target = "gui/" + str(c["uid"]) + "/" + item["label"]
    p = subprocess.run(["/bin/launchctl", "print", target], capture_output=True,
                       text=True, timeout=8)
    if p.returncode:
        assert "Could not find service" in p.stderr, (p.returncode, p.stderr)
        return {"present": False, "target": target}
    script = str(HERE / (item["phase"] + "_only.py"))
    assert script in p.stdout and str(root) in p.stdout, "Different job owns this GUI label"
    pid = re.search(r"(?m)^\s*pid = ([0-9]+)\s*$", p.stdout)
    code = re.search(r"(?m)^\s*last exit code = (-?[0-9]+)\s*$", p.stdout)
    return {"present": True, "target": target,
            "pid": int(pid.group(1)) if pid else None,
            "lastExitCode": int(code.group(1)) if code else None}

def stop_owned_groups(root):
    c = context(root)
    events = []
    for sig in (signal.SIGTERM, signal.SIGKILL):
        owners = scopes(root, False)
        groups = {v["pgid"] for v in owners.values()}
        rows = [r for r in ps_rows() if r["pgid"] in groups]
        for pgid in sorted({r["pgid"] for r in rows}):
            members = [r for r in rows if r["pgid"] == pgid]
            relevant = {key: item for key, item in owners.items() if item["pgid"] == pgid}
            witnesses = [w for item in relevant.values() for w in item["witnesses"]]
            assert all(r["uid"] == c["uid"] for r in members)
            for item in relevant.values():
                identity = item.get("originalDarwinIdentity")
                if identity is not None and same_darwin_process(identity, darwin_identity(identity["pid"])):
                    # Bridge the exact original birth to a live full-inventory
                    # witness only when cleanup is actually needed.
                    witnesses.extend(r for r in members if r["pid"] == identity["pid"] and r["pgid"] == identity["pgid"])
            assert qualified_group(members, witnesses), ("Reused or unqualified numeric group", members)
            assert pgid != os.getpgrp()
            # Retain the witnessed descendants before signalling their original leader.
            path = root / "GROUP-WITNESSES.json"
            proofs = json.loads(path.read_text()) if path.exists() else {}
            for key, item in relevant.items():
                proofs[key] = {"leaderIdentity": item["leaderIdentity"], "members": members, "at": now()}
            save(root, "GROUP-WITNESSES.json", proofs)
            try:
                os.killpg(pgid, sig)
                events.append({"pgid": pgid, "signal": sig, "at": now(), "identityWitnesses": witnesses})
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + 10
        while rows and time.monotonic() < deadline:
            time.sleep(0.2)
            rows = matched(root, False)
        if not rows:
            break
    assert not rows, ("Owned processes did not return", rows)
    return events

def close_gui(root):
    path = root / "GUI-JOBS.json"
    items = json.loads(path.read_text()) if path.exists() else []
    closed = []
    for item in items:
        if not item["absenceVerified"]:
            continue
        state = gui_state(root, item)
        if state["present"]:
            assert state["pid"] is None, ("GUI worker still active", state)
            subprocess.run(["/bin/launchctl", "bootout", state["target"]],
                           check=True, timeout=15, capture_output=True, text=True)
        after = gui_state(root, item)
        assert not after["present"]
        closed.append({"phase": item["phase"], "label": item["label"], "absent": True, "at": now()})
    return closed

def prepare(root):
    assert platform.system() == "Darwin" and platform.machine() == "arm64"
    assert root.parent == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    root.mkdir(mode=0o700)  # Exclusive admission; never reuse another run or attempt.
    for name in ("derived", "sources", "packages", "tmp", "GUI", "source", "native-uikit-scroll-restoration3", "uikit-build", "uikit-test", "delivery"):
        (root / name).mkdir(mode=0o700)
    source = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    assert HERE == source / "Tools/Validation/editor-uikit-scroll-restoration3"
    head = output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD"]).strip()
    assert head == os.environ["GITHUB_SHA"]
    assert output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD^"]).strip() == SOURCE_SHA
    assert output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD^^"]).strip() == SOURCE_PARENT_SHA
    changed = output(["/usr/bin/git", "-C", str(source), "diff", "--name-only", SOURCE_SHA, "HEAD"]).splitlines()
    assert changed and all(p == ".github/workflows/notebook-editor-uikit-scroll-restoration3.yml" or
                           p.startswith("Tools/Validation/editor-uikit-scroll-restoration3/") for p in changed)
    c = {"schema": 1, "sourceSHA": SOURCE_SHA, "ciCommit": head,
         "ciParentSHA": SOURCE_SHA, "sourceParentSHA": SOURCE_PARENT_SHA, "resourceProfile": CI_RAM_PROFILE,
         "source": str(source), "runnerTemp": str(root.parent), "evidenceDirectory": str(root),
         "host": os.uname().nodename, "uid": os.getuid(), "gid": os.getgid(),
         "coordinatorPID": os.getpid(), "coordinatorPGID": os.getpgrp(),
         "coordinatorIdentity": process_identity(os.getpid()),
         "runKey": "s" + SOURCE_SHA[:12] + "-" + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"],
         "githubRunID": os.environ["GITHUB_RUN_ID"], "githubRunAttempt": os.environ["GITHUB_RUN_ATTEMPT"],
         "githubRef": os.environ["GITHUB_REF"], "githubRepository": os.environ["GITHUB_REPOSITORY"],
         "runnerName": os.environ.get("RUNNER_NAME"), "runnerEnvironment": os.environ["RUNNER_ENVIRONMENT"],
         "developerDir": DEVELOPER, "python": str(Path(sys.executable).resolve(strict=True)),
         "controlFiles": {"Tools/Validation/editor-uikit-scroll-restoration3/" + n: sha(HERE / n) for n in CONTROL_NAMES},
         "createdAt": now(), "canonicalMacCacheOrLeaseUsed": False}
    c["controlFiles"][".github/workflows/notebook-editor-uikit-scroll-restoration3.yml"] = sha(source / ".github/workflows/notebook-editor-uikit-scroll-restoration3.yml")
    save(root, "CI-CONTEXT.json", c)
    verify_ci(root)
    stage_source(root, source)
    plan = {"workspace": str(root / "source"), "derived": str(root / "derived"),
            "sources": str(root / "sources"),
            "packages": str(root / "packages"), "owner": c["runKey"],
            "identity": "isolated GitHub run paths; not an original managed Mac lease"}
    save(root, "storage-plan.json", plan)
    # This proves only that the real GUI namespace exists. Each child independently requires Aqua.
    output(["/bin/launchctl", "print", "gui/" + str(c["uid"])], timeout=10)
    xcode = output(["/usr/bin/xcodebuild", "-version"]).strip()
    sdk = output(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"]).strip()
    runtimes = json.loads(output(["/usr/bin/xcrun", "simctl", "list", "runtimes", "-j"]))
    selected = [r for r in runtimes["runtimes"] if r["identifier"] == "com.apple.CoreSimulator.SimRuntime.iOS-27-0" and r["isAvailable"]]
    save(root, "HOST-CAPABILITY.json", {"xcode": xcode, "sdk": sdk, "runtimes": runtimes,
         "runtimeInstalledByThisJob": False, "permissionChanges": [],
         "UIAuthorization": "Not inferred from Kit141 or a shared-Mac receipt; actual supported XCTest execution is authoritative"})
    assert xcode == "Xcode 27.0\nBuild version 27A266a" and sdk == "27.0" and len(selected) == 1
    return c

def allocation(root, phase):
    build = phase == "build"
    row = {"coordinatedAtEpoch": time.time(),
           "ownIncrementalBytes": 1610612736 if build else 1073741824,
           "ownTransientBytes": 536870912 if build else 1073741824,
           "freshDependencyFetchBytes": GIB if build else 0,
           "operatingSystemMarginBytes": 4 * GIB, "ordinaryMarginBytes": GIB // 2,
           "peerRemainingBytes": 0, "workRAMBytes": 2 * GIB + (0 if build else GIB // 8),
           "diagnosticWorkRAMBytes": 0 if build else GIB // 8, "osRAMMarginBytes": GIB // 2,
           "resourceProfile": CI_RAM_PROFILE, "swiftJobs": 1,
           "RAMPolicyBasis": "Unique VM: original2GiB work plus128MiB diagnostic during test, separate512MiB reserve; no measured peak or hard cap claim",
           "cacheState": "fresh, empty, no warm claim" if build else "this run's authenticated build",
           "dependencyBudgetBasis": "Additional 1 GiB reserved for fresh four-pin mirrors/checkouts; budget, not a measured peak",
           "standardUniqueVM": True, "phase": phase}
    save(root, "EXECUTION-ALLOCATION.json", row)
    save(root, phase.upper() + "-ALLOCATION.json", row)
    save(root, phase.upper() + "-ADMISSION.json", capacity(root, row))

def launch_phase(root, phase, whole_seconds, result):
    c = context(root)
    allocation(root, phase)
    path = root / "GUI-JOBS.json"
    items = json.loads(path.read_text()) if path.exists() else []
    item = {"phase": phase, "label": "com.notebook.qa.editor-uikit-scroll-restoration3." + c["runKey"] + "-" + phase,
            "absenceVerified": False, "submitted": False}
    items.append(item); save(root, "GUI-JOBS.json", items)
    assert not gui_state(root, item)["present"], "Owned GUI label already exists"
    item["absenceVerified"] = True; save(root, "GUI-JOBS.json", items)
    result["phase"] = "submit-" + phase
    command = [c["python"], "-B", str(HERE / "submit_gui_job.py"), str(root), phase]
    rc, submitted = run_owned(root, Path(c["source"]), command, "submit-" + phase + ".log",
                              30, result, "SUBMIT-" + phase.upper() + "-PROCESS.json")
    assert rc == 0 and submitted.strip() == item["label"], submitted
    item["submitted"] = True; item["submittedAt"] = now(); save(root, "GUI-JOBS.json", items)
    deadline = time.monotonic() + whole_seconds
    receipt = root / ("BUILD-RESULT.json" if phase == "build" else "RESULT.json")
    worker_path = root / (phase.upper() + "-WORKER.json")
    worker_identity = None
    while time.monotonic() < deadline:
        if worker_path.is_file():
            worker = json.loads(worker_path.read_text())
            assert worker["sourceSHA"] == SOURCE_SHA and worker["ciCommit"] == c["ciCommit"]
            assert worker["phase"] == phase and worker["uid"] == c["uid"]
            identity = worker["originalDarwinIdentity"]
            assert identity["pid"] == identity["pgid"] == worker["pid"] == worker["pgid"]
            if worker_identity is None:
                worker_identity = identity
            assert same_darwin_process(worker_identity, identity), "Worker record changed lifetime"
            current = darwin_identity(identity["pid"])
            if current is None:
                break
            assert same_darwin_process(identity, current), "Worker PID changed lifetime"
        time.sleep(0.5)
    else:
        raise TimeoutError("Original " + phase + " GUI phase exceeded its outer cleanup allowance")
    # A result file is not an exit proof. The original Darwin lifetime is absent
    # before the one terminal GUI readback and the independent two-sample closure.
    assert worker_identity is not None and darwin_identity(worker_identity["pid"]) is None
    state = gui_state(root, item)
    assert state["present"], "Owned GUI job disappeared before terminal readback"
    assert receipt.is_file(), ("No original phase result", state)
    actual = json.loads(receipt.read_text())
    expected = "RETAINED_BUILD_QUALIFIED_TESTS_NOT_RUN" if phase == "build" else "PASSED"
    result[phase] = {"receipt": receipt.name, "sha256": sha(receipt),
                     "outcome": actual["outcome"], "guiTerminal": state,
                     "originalWorkerIdentity": worker_identity, "originalWorkerAbsent": True}
    assert state["pid"] is None
    result[phase]["absenceSamples"] = absence(root, False)
    result[phase]["guiClosure"] = close_gui(root)
    if phase == "test" and actual["outcome"] != "PASSED" and actual.get("executedCases", 0) > 0:
        result["nativeStatus"] = "EXECUTED_NOT_ACCEPTED"
        result["nativeExecutedCases"] = actual["executedCases"]
    assert actual["outcome"] == expected and state["lastExitCode"] == 0, result[phase]
    return actual

def retain_products(root, result):
    c = context(root)
    folder = root / "derived/Build/Products"
    if not folder.is_dir():
        save(root, "PRODUCTS-RETENTION.json", {"status": "NO_PRODUCTS_CREATED", "sourceSHA": SOURCE_SHA})
        return
    m, env, plan, _, _ = bind(root, "build", validate_toolchain=False)
    before = m.bundle_manifest(folder)
    save(root, "CURRENT-PRODUCTS-MANIFEST.json", {"sourceSHA": SOURCE_SHA, "files": before})
    archive = root / "delivery/Products.zip"
    assert not archive.exists()
    result["phase"] = "retain-products"
    rc, output = run_owned(root, root, ["/usr/bin/ditto", "-c", "-k", "--sequesterRsrc",
                                     "--keepParent", str(folder), str(archive)],
                           "retain-products.log", 180, result, "RETAIN-PRODUCTS-PROCESS.json")
    assert rc == 0
    assert m.bundle_manifest(folder) == before
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len(names) == len(set(names))
        for row in before:
            entry = z.getinfo("Products/" + row["path"])
            data = z.read(entry)
            if "symlink" in row:
                assert data.decode() == row["symlink"]
            else:
                assert len(data) == row["bytes"] and __import__("hashlib").sha256(data).hexdigest() == row["sha256"]
            assert (entry.external_attr >> 16) & 0o777 == int(row["mode"], 8)
    save(root, "PRODUCTS-RETENTION.json", {"status": "EXACT_PRODUCTS_ARCHIVED",
         "sourceSHA": SOURCE_SHA, "members": len(before),
         "archive": str(archive), "archiveBytes": archive.stat().st_size,
         "archiveSHA256": sha(archive),
         "manifestSHA256": sha(root / "CURRENT-PRODUCTS-MANIFEST.json"),
         "originalProductsUnchanged": True, "readbackOfEveryManifestMember": True,
         "old301Restored": False, "retainedDataDeleted": False})

def close_native_state(root):
    # Cleanup of this owned UDID does not require a new SDK admission query.
    m, env, plan, _, _ = bind(root, "test", validate_toolchain=False)
    owner_path = root / "uikit-test/SIMULATOR-OWNERSHIP.json"
    device_return = None
    if owner_path.exists():
        owner = json.loads(owner_path.read_text())
        assert owner["sourceSHA"] == SOURCE_SHA and owner["workspaceRoot"] == str(root)
        devices = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "devices", "-j"], env))
        selected = [d for r, rows in devices["devices"].items() for d in rows if d["udid"] == owner["udid"]]
        assert len(selected) == 1
        if selected[0]["state"] != "Shutdown":
            # Only the device identified by this isolated run is returned.
            m.EV = root / "uikit-test"
            code, closure = m.run_owned(["/usr/bin/xcrun", "simctl", "shutdown", owner["udid"]],
                                        root, env, 60, phase="physical-shutdown")
            assert code == 0
            devices = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "devices", "-j"], env))
            selected = [d for r, rows in devices["devices"].items() for d in rows if d["udid"] == owner["udid"]]
        assert len(selected) == 1 and selected[0]["state"] == "Shutdown"
        device_return = {"udid": owner["udid"], "state": "Shutdown", "createdDevice": False}
    dependency = None
    if (root / "uikit-build/RESOLVED-GRAPH.json").exists():
        dependency = graph(m, plan, env, True)
    bft_path = root / "BUILD-RESULT.json"
    if bft_path.exists():
        bft = json.loads(bft_path.read_text())
        if bft.get("frameworkResourcesVerified"):
            for name, key in (("APP-BUNDLE-MANIFEST.json", "appBundleManifestSHA256"),):
                path = root / "uikit-build" / name
                assert sha(path) == bft[key]
                manifest = json.loads(path.read_text())
                assert m.bundle_manifest(Path(manifest["app"])) == manifest["files"]
            assert sha(Path(bft["descriptor"]["path"])) == bft["descriptor"]["sha256"]
    receipt = {"sourceSHA": SOURCE_SHA, "source": m.verify_source(), "dependencies": dependency,
               "ownedSimulatorReturn": device_return, "permissionChanges": [],
               "oldMacNamespaceTouched": False, "newProductsOnly": True}
    save(root, "NATIVE-STATE-CLOSURE.json", receipt)
    return {"sourceFiles": receipt["source"]["entryCount"], "sourceMismatches": receipt["source"]["mismatches"],
            "ownedSimulatorReturn": device_return, "receiptSHA256": sha(root / "NATIVE-STATE-CLOSURE.json")}

def run():
    root = run_root()
    if os.getpgrp() != os.getpid():
        os.setsid()
    assert os.getpgrp() == os.getpid()
    result = {"schema": 1, "status": "FAILED", "nativeStatus": "NOT_RUN", "phase": "admission",
              "startedAt": now(), "sourceSHA": SOURCE_SHA, "commands": []}
    entered = False
    def interrupted(signum, frame):
        raise InterruptedError("CI coordinator interrupted by signal " + str(signum))
    signal.signal(signal.SIGINT, interrupted); signal.signal(signal.SIGTERM, interrupted)
    try:
        prepare(root); entered = True
        launch_phase(root, "build", 1440, result)
        native = launch_phase(root, "test", 1020, result)
        assert native["testCountPassed"] == 3 and not native["missingOrFailed"] and not native["unexpectedCases"]
        result["nativeStatus"] = "PASSED"
        result["status"] = "TESTS_PASSED_PHYSICAL_HANDOFF_PENDING"
    except BaseException as error:
        result["error"] = repr(error)
        result["traceback"] = traceback.format_exc()
    finally:
        # Cleanup is always attempted after any admitted child, including cancellation.
        signal.signal(signal.SIGINT, signal.SIG_IGN); signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if root.is_dir() and (root / "CI-CONTEXT.json").is_file():
            try:
                result["cleanupSignals"] = stop_owned_groups(root)
                result["guiClosure"] = close_gui(root)
                result["ownedPhaseAbsenceSamples"] = absence(root, False)
                retain_products(root, result)
                result["retentionAbsenceSamples"] = absence(root, False)
            except BaseException as error:
                result["status"] = "FAILED"
                result["cleanupError"] = repr(error)
            result["endedAt"] = now()
            result["coordinatorExitMustBeObservedByFollowingStep"] = True
            save(root, "COORDINATOR-RESULT.json", result)
        print(json.dumps(result, indent=2), flush=True)
    return 0 if result["status"] == "TESTS_PASSED_PHYSICAL_HANDOFF_PENDING" else 1

def emit(root):
    # Original full receipts remain in Actions logs; delivery also retains
    # xcresult and exact Products through the standard public-repository artifact.
    allowed_suffixes = {".json", ".jsonl", ".log", ".txt", ".stdout", ".stderr", ".plist"}
    delivery = root / "delivery"
    delivery.mkdir(exist_ok=True)
    proof = delivery / "evidence"
    proof.mkdir(exist_ok=True)
    rows = []
    for folder in (root, root / "GUI", root / "uikit-build", root / "uikit-test"):
        if not folder.exists():
            continue
        for path in sorted(folder.iterdir()):
            relative = path.relative_to(root)
            if path.is_file() and path.suffix in allowed_suffixes:
                target = proof / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
                assert sha(target) == sha(path)
                rows.append({"path": str(relative), "bytes": path.stat().st_size, "sha256": sha(path)})
                if path.suffix != ".plist":
                    print("::group::editor-uikit-scroll-restoration3/" + str(relative), flush=True)
                    print(path.read_text(errors="replace"), flush=True)
                    print("::endgroup::", flush=True)
            elif path.is_dir() and path.name.endswith(".xcresult"):
                target = proof / relative
                shutil.copytree(path, target, symlinks=True)
                for original in sorted(path.rglob("*")):
                    if original.is_file() and not original.is_symlink():
                        copied = target / original.relative_to(path)
                        assert sha(copied) == sha(original)
                        rows.append({"path": str(original.relative_to(root)), "bytes": original.stat().st_size,
                                     "sha256": sha(original)})
    save(delivery, "EVIDENCE-INDEX.json", {"sourceSHA": SOURCE_SHA, "files": rows,
         "productArchiveRetainedSeparately": (delivery / "Products.zip").exists(),
         "transport": "Standard GitHub Actions artifact; one-day provider retention followed by existing GCP custody",
         "noActionsCacheUpload": True})

def close():
    root = run_root()
    if not (root / "CI-CONTEXT.json").exists():
        print(json.dumps({"status": "NOT_ENTERED", "nativeStatus": "NOT_RUN"}), flush=True)
        return 1
    c = context(root)
    result = {"schema": 1, "status": "CLOSURE_NOT_PROVEN", "nativeStatus": "NOT_RUN",
              "observerPID": os.getpid(), "observerPGID": os.getpgrp(), "startedAt": now()}
    try:
        assert os.getpid() != c["coordinatorPID"]
        save(root, "CLOSURE-OBSERVER.json", {"sourceSHA": SOURCE_SHA, "ciCommit": c["ciCommit"],
             "pid": os.getpid(), "uid": os.getuid(), "originalDarwinIdentity": darwin_identity(os.getpid())})
        # A running original coordinator is not permission for another operator to replace it.
        assert not any(r["pid"] == c["coordinatorPID"] or r["pgid"] == c["coordinatorPGID"] for r in ps_rows())
        result["cleanupSignals"] = stop_owned_groups(root)
        result["guiClosure"] = close_gui(root)
        result["samples"] = absence(root, True)
        result["nativeStateClosure"] = close_native_state(root)
        result["nativeReturnAbsenceSamples"] = absence(root, True)
        lock_path = root / ".run.lock"
        if lock_path.exists():
            with lock_path.open("r+b") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                result["originalLocalLockAvailable"] = True
        else:
            assert not (root / "BUILD-WORKER.json").exists() and not (root / "TEST-WORKER.json").exists()
            result["originalLocalLockNotCreated"] = True
        result["processesAndGUIPhysicallyClosed"] = True
        result["nextPhaseAllocation"] = 0
        verify_ci(root)
        p = root / "COORDINATOR-RESULT.json"
        actual = json.loads(p.read_text()) if p.exists() else None
        result["coordinatorResultSHA256"] = sha(p) if p.exists() else None
        result["nativeStatus"] = actual["nativeStatus"] if actual else "NOT_RUN"
        result["sourceUnchanged"] = True
        result["status"] = "OWNED_SCOPE_PHYSICALLY_CLOSED"
        result["coordinatorAndPrivateGroupsAbsent"] = True
        result["nextPhaseAllocation"] = 0
        result["closureObserverReturnsWithThisActionsStep"] = True
    except BaseException as error:
        result["error"] = repr(error)
        result["traceback"] = traceback.format_exc()
    finally:
        result["endedAt"] = now()
        save(root, "PHYSICAL-CLOSURE.json", result)
        emit(root)
    return 0 if result["status"] == "OWNED_SCOPE_PHYSICALLY_CLOSED" else 1

if __name__ == "__main__":
    os.environ["DEVELOPER_DIR"] = DEVELOPER
    if len(sys.argv) != 2 or sys.argv[1] not in ("run", "close"):
        raise SystemExit("Expected run or close")
    raise SystemExit(run() if sys.argv[1] == "run" else close())
