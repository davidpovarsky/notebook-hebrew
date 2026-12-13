"""Run the original AppKit host build and eight cases once; close their real owned scope."""
from pathlib import Path
from product_retention import retain_products, deliver_receipts
from app_process import close_apps
from xcode_support import seed_metadata
import datetime, fcntl, json, os, platform, re, signal, subprocess, sys, time, traceback
from ci_support import (SOURCE_SHA, MANIFEST_SHA, BRANCH, DEVELOPER, GIB, SOURCE_PARENT_SHA, CI_RAM_PROFILE, PRODUCER_SHA, PRODUCER_PARENT_SHA,
                        now, sha, save, context, verify_ci, capacity, run_owned,
                        process_rows, process_identity, same_process, qualified_group)

HERE = Path(__file__).resolve().parent
CONTROL_NAMES = ("manifest.json", "ci_support.py", "submit_gui_job.py",
                 "build_only.py", "test_only.py", "coordinator.py", "product_retention.py",
                 "xcode_support.py", "app_process.py", "original-Package.resolved")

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
    return temp / ("notebook-composer8-" + SOURCE_SHA[:12] + "-" + run_id + "-" + attempt)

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
    for name in ("derived", "sources", "packages", "tmp", "GUI"):
        (root / name).mkdir(mode=0o700)
    source = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    assert HERE == source / "Tools/Validation/composer8"
    head = output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD"]).strip()
    assert head == os.environ["GITHUB_SHA"]
    assert output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD^"]).strip() == SOURCE_SHA
    assert output(["/usr/bin/git", "-C", str(source), "rev-parse", "HEAD^^"]).strip() == SOURCE_PARENT_SHA
    changed = output(["/usr/bin/git", "-C", str(source), "diff", "--name-only", SOURCE_SHA, "HEAD"]).splitlines()
    assert changed and all(p == ".github/workflows/notebook-composer8.yml" or
                           p.startswith("Tools/Validation/composer8/") for p in changed)
    producer = (source / "original-hanlin").resolve(strict=True)
    assert producer.parent == source and not (source / "original-hanlin").is_symlink()
    assert output(["/usr/bin/git", "-C", str(producer), "rev-parse", "HEAD"]).strip() == PRODUCER_SHA
    assert output(["/usr/bin/git", "-C", str(producer), "rev-parse", "HEAD^"]).strip() == PRODUCER_PARENT_SHA
    assert "NOTEBOOK_HANLIN_SDK_ROOT" not in os.environ
    c = {"schema": 1, "sourceSHA": SOURCE_SHA, "ciCommit": head,
         "producerSHA": PRODUCER_SHA, "producerSource": str(producer),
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
         "controlFiles": {"Tools/Validation/composer8/" + n: sha(HERE / n) for n in CONTROL_NAMES},
         "createdAt": now(), "canonicalMacCacheOrLeaseUsed": False}
    c["controlFiles"][".github/workflows/notebook-composer8.yml"] = sha(source / ".github/workflows/notebook-composer8.yml")
    save(root, "CI-CONTEXT.json", c)
    verify_ci(root)
    plan = {"workspace": str(source), "derived": str(root / "derived"),
            "packages": str(root / "packages"), "sources": str(root / "sources"), "owner": c["runKey"],
            "identity": "isolated GitHub run paths; not an original managed Mac lease"}
    save(root, "storage-plan.json", plan)
    # This proves only that the real GUI namespace exists. Each child independently requires Aqua.
    output(["/bin/launchctl", "print", "gui/" + str(c["uid"])], timeout=10)
    return c

def allocation(root, phase):
    build = phase == "build"
    row = {"coordinatedAtEpoch": time.time(),
           "ownIncrementalBytes": 4 * GIB if build else 134217728,
           "ownTransientBytes": GIB if build else 134217728,
           "freshDependencyFetchBytes": 4 * GIB if build else 0,
           "operatingSystemMarginBytes": 4 * GIB, "ordinaryMarginBytes": GIB // 2,
           "peerRemainingBytes": 0, "workRAMBytes": 2 * GIB, "osRAMMarginBytes": GIB // 2,
           "resourceProfile": CI_RAM_PROFILE, "swiftJobs": 1,
           "RAMPolicyBasis": "Disposable unique GitHub VM: unchanged 2 GiB work allowance plus 512 MiB additional reserve; no lower measured footprint or hard cap claim",
           "cacheState": "fresh, empty, no warm claim" if build else "this run's authenticated build",
           "dependencyBudgetBasis": "Original 23-pin nested graph and the AppKit application host: 4 GiB dependency fetch, 4 GiB build growth and 1 GiB transient allowance; 61,451,098 B pinned source including the original AppKit host binding. Provisioning budgets, not measured footprints; no four-pin/warm-cache credit",
           "RAMScopeLimit": "The established disposable-VM 2 GiB work plus 512 MiB reserve is an admission policy, not a proven peak for this wider graph. OOM, non-normal pressure or growth-budget failure remains a failed attempt",
           "standardUniqueVM": True, "phase": phase}
    save(root, "EXECUTION-ALLOCATION.json", row)
    save(root, phase.upper() + "-ALLOCATION.json", row)
    save(root, phase.upper() + "-ADMISSION.json", capacity(root, row))

def launch_phase(root, phase, whole_seconds, result):
    c = context(root)
    allocation(root, phase)
    path = root / "GUI-JOBS.json"
    items = json.loads(path.read_text()) if path.exists() else []
    item = {"phase": phase, "label": "com.notebook.qa.composer8." + c["runKey"] + "-" + phase,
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
    while time.monotonic() < deadline:
        state = gui_state(root, item)
        if not state["present"] or (state.get("pid") is None and state.get("lastExitCode") is not None):
            break
        time.sleep(0.5)
    else:
        raise TimeoutError("Original " + phase + " GUI phase exceeded its outer cleanup allowance")
    assert state["present"], "Owned GUI job disappeared before terminal readback"
    assert receipt.is_file(), ("No original phase result", state)
    actual = json.loads(receipt.read_text())
    expected = "BUILD_PASSED_TESTS_NOT_RUN" if phase == "build" else "PASSED"
    result[phase] = {"receipt": receipt.name, "sha256": sha(receipt),
                     "outcome": actual["outcome"], "guiTerminal": state}
    assert state["pid"] is None
    result[phase]["absenceSamples"] = absence(root, False)
    result[phase]["guiClosure"] = close_gui(root)
    result[phase]["appClosure"] = close_apps(root)
    assert actual["outcome"] == expected and state["lastExitCode"] == 0, result[phase]
    return actual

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
        launch_phase(root, "build", 1260, result)  # One natural resolve240, original build900, return reserve120.
        native = launch_phase(root, "test", 480, result)
        assert native["testCountPassed"] == 8 and not native["missingOrFailed"] and not native["unexpectedCases"]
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
                result["appClosure"] = close_apps(root)
            except BaseException as error:
                result["status"] = "FAILED"
                result["cleanupError"] = repr(error)
            try:
                assert not result.get("cleanupError"), "Products retained only after original phase closure"
                assert len(result["ownedPhaseAbsenceSamples"]) == 2
                assert all(not sample["matched"] for sample in result["ownedPhaseAbsenceSamples"])
                result["productsRetention"] = retain_products(root)
            except BaseException as error:
                result["productsRetentionError"] = repr(error)
            native_path = root / "RESULT.json"
            if native_path.is_file():
                actual_native = json.loads(native_path.read_text())
                result["nativeStatus"] = actual_native.get("nativeStatus", "NOT_RUN")
                result["nativeExecutedCases"] = actual_native.get("executedCases", 0)
                result["nativeRawLogSHA256"] = actual_native.get("nativeLogSHA256")
                result["nativeResultSHA256"] = sha(native_path)
            result["endedAt"] = now()
            result["coordinatorExitMustBeObservedByFollowingStep"] = True
            save(root, "COORDINATOR-RESULT.json", result)
        print(json.dumps(result, indent=2), flush=True)
    return 0 if result["status"] == "TESTS_PASSED_PHYSICAL_HANDOFF_PENDING" else 1

def emit(root):
    # Full raw logs remain in Actions; exact receipts and Products are retained separately.
    try:
        deliver_receipts(root)
    except BaseException as error:
        print(json.dumps({"receiptDeliveryError": repr(error)}), flush=True)
    allowed_suffixes = {".json", ".jsonl", ".log", ".txt", ".stdout", ".stderr"}
    for p in sorted(root.iterdir()):
        if p.is_file() and (p.suffix in allowed_suffixes or p.name == "Package.resolved"):
            print("::group::composer8/" + p.name, flush=True)
            print(p.read_text(errors="replace"), flush=True)
            print("::endgroup::", flush=True)
    gui = root / "GUI"
    if gui.exists():
        for p in sorted(gui.iterdir()):
            if p.suffix in {".stdout", ".stderr"}:
                print("::group::composer8/GUI/" + p.name, flush=True)
                print(p.read_text(errors="replace"), flush=True)
                print("::endgroup::", flush=True)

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
        # A running original coordinator is not permission for another operator to replace it.
        assert not any(r["pid"] == c["coordinatorPID"] or r["pgid"] == c["coordinatorPGID"] for r in ps_rows())
        result["cleanupSignals"] = stop_owned_groups(root)
        result["guiClosure"] = close_gui(root)
        result["samples"] = absence(root, True)
        result["appClosure"] = close_apps(root)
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
        result["sourceUnchanged"] = seed_metadata(root, Path(c["source"]))["byteIdentical"]
        result["productAndTestSourcesUnchanged"] = True
        result["projectLockMetadata"] = seed_metadata(root, Path(c["source"]))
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
