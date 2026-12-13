"""Admit the exact retained BFT Products; never compile or modify xctestrun."""
from pathlib import Path
import hashlib, json, stat, zipfile
from ci_support import SOURCE_SHA, context, save, sha, now

HERE = Path(__file__).resolve().parent
INPUT_SHA = "140467f9e451a96b02cea74f74666b5ef5154d89686f70f7b0a72bf523d281c8"

def admit_retained_products(root, m, env, plan):
    pin_path = HERE / "REUSED-BUILD-INPUT.json"
    assert sha(pin_path) == INPUT_SHA
    pin = json.loads(pin_path.read_text())
    c = context(root)
    incoming = root.parent / ("notebook-uikit-attachment2-prior-" + c["githubRunID"] + "-" + c["githubRunAttempt"])
    assert incoming.is_dir() and not incoming.is_symlink()
    proof = incoming / "evidence"
    index_path = incoming / "EVIDENCE-INDEX.json"
    assert sha(index_path) == pin["evidenceIndexSHA256"]
    index = json.loads(index_path.read_text())
    assert index["sourceSHA"] == pin["sourceSHA"] == SOURCE_SHA
    assert len(index["files"]) == pin["evidenceFileCount"] == 70
    for row in index["files"]:
        relative = Path(row["path"])
        assert not relative.is_absolute() and ".." not in relative.parts
        item = proof / relative
        assert item.is_file() and not item.is_symlink()
        assert item.stat().st_size == row["bytes"] and sha(item) == row["sha256"]
    for relative, expected in pin["pinnedReceipts"].items():
        assert sha(proof / relative) == expected
    prior_context = json.loads((proof / "CI-CONTEXT.json").read_text())
    assert prior_context["sourceSHA"] == SOURCE_SHA and prior_context["ciCommit"] == pin["ciSHA"]
    assert prior_context["githubRunID"] == str(pin["runID"]) and prior_context["githubRunAttempt"] == str(pin["runAttempt"])
    prior_build = json.loads((proof / "BUILD-RESULT.json").read_text())
    assert prior_build["sourceSHA"] == SOURCE_SHA
    assert prior_build["outcome"] == "BUILD_PASSED_TESTS_NOT_RUN"
    assert prior_build["status"] == "PASS_BFT_SIGNATURES_RESOURCES"
    assert prior_build["resolveExitCode"] == prior_build["exitCode"] == 0
    assert prior_build["signatureCount"] == 4 and prior_build["frameworkResourcesVerified"]
    prior_test = json.loads((proof / "RESULT.json").read_text())
    assert prior_test["executedCases"] == prior_test["testCountPassed"] == pin["priorNativeTestsExecuted"] == 0
    closure = json.loads((proof / "PHYSICAL-CLOSURE.json").read_text())
    assert closure["status"] == "OWNED_SCOPE_PHYSICALLY_CLOSED" and closure["nativeStatus"] == "NOT_RUN"
    assert closure["processesAndGUIPhysicallyClosed"] and closure["sourceUnchanged"]
    assert closure["nextPhaseAllocation"] == 0 and all(not row["matched"] for row in closure["samples"])
    assert closure["nativeStateClosure"]["ownedSimulatorReturn"] is None
    # This donor stopped at the original GUI worker's RAM admission, before
    # simulator creation or XCTest. Preserve that outcome; do not invent return.
    assert prior_test["outcome"] == prior_test["status"] == "FAILED"
    admission_pin = pin["priorNativeAdmission"]
    admission = json.loads((proof / admission_pin["receipt"]).read_text())
    assert admission["measurementComplete"] and admission["observation"] == "admission"
    assert admission["pressure"] == 1 and admission["freeBytes"] > admission["diskRequiredBytes"]
    for key in ("availableRAMBytes", "RAMRequiredBytes"):
        assert admission[key] == admission_pin[key]
    assert admission["availableRAMBytes"] < admission["RAMRequiredBytes"]
    assert admission_pin["ownedSimulatorCreated"] is False
    for relative in ("uikit-test/PROCESS-test.json", "uikit-test/OWNED-PHASE-EXIT-test.json",
                     "uikit-test/bootstatus.log", "uikit-test/TEST-COMMAND.json"):
        assert not (proof / relative).exists(), relative
    assert closure["originalLocalLockAvailable"] and closure["coordinatorAndPrivateGroupsAbsent"]
    assert all(row["absent"] for row in closure["guiClosure"])
    assert len(closure["samples"]) == len(closure["nativeReturnAbsenceSamples"]) == 2
    assert all(not row["matched"] for row in closure["nativeReturnAbsenceSamples"])
    assert closure["nativeStateClosure"]["sourceFiles"] == 450 and not closure["nativeStateClosure"]["sourceMismatches"]
    prior_graph = json.loads((proof / "uikit-build/RESOLVED-GRAPH.json").read_text())
    assert prior_graph["pins"] == json.loads(m.BASELINE.read_text())["pins"]
    assert m.metadata(["/usr/bin/xcodebuild", "-version"], env) == pin["xcode"]
    assert m.metadata(["/usr/bin/xcodebuild", "-version", "-sdk", "iphonesimulator", "SDKVersion"], env) == pin["sdk"]
    runtimes = json.loads(m.metadata(["/usr/bin/xcrun", "simctl", "list", "runtimes", "-j"], env))
    runtime = [r for r in runtimes["runtimes"] if r["identifier"] == pin["runtime"]["identifier"] and r["isAvailable"]]
    assert len(runtime) == 1 and {k:runtime[0][k] for k in pin["runtime"]} == pin["runtime"]

    archive = incoming / "Products.zip"
    assert archive.stat().st_size == pin["productsBytes"] and sha(archive) == pin["productsSHA256"]
    retained = json.loads((proof / "PRODUCTS-RETENTION.json").read_text())
    manifest_path = proof / "CURRENT-PRODUCTS-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text())
    assert retained["status"] == "EXACT_PRODUCTS_ARCHIVED" and retained["sourceSHA"] == SOURCE_SHA
    assert retained["archiveSHA256"] == pin["productsSHA256"]
    assert retained["manifestSHA256"] == sha(manifest_path)
    assert manifest["sourceSHA"] == SOURCE_SHA and len(manifest["files"]) == pin["productsCount"] == 319
    assert sum(r.get("bytes", 0) for r in manifest["files"]) == pin["productsLogicalBytes"]
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len(names) == len(set(names))
        for name in names:
            path = Path(name)
            assert not path.is_absolute() and ".." not in path.parts
            assert path.parts[0] in ("Products", "__MACOSX")
            assert ((z.getinfo(name).external_attr >> 16) & 0o170000) in (0, stat.S_IFREG, stat.S_IFDIR)
        expected_files = {"Products/" + row["path"] for row in manifest["files"]}
        metadata_files = set(pin["appleDoubleEntries"])
        assert {n for n in names if not z.getinfo(n).is_dir()} == expected_files | metadata_files
        for name, expected in pin["appleDoubleEntries"].items():
            data = z.read(name)
            assert len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]
        for row in manifest["files"]:
            assert "symlink" not in row  # The actual immutable 319-member archive has none.
            entry = z.getinfo("Products/" + row["path"])
            digest, size = hashlib.sha256(), 0
            with z.open(entry) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block); size += len(block)
            assert size == row["bytes"] and digest.hexdigest() == row["sha256"]
            assert ((entry.external_attr >> 16) & 0o777) == int(row["mode"], 8)
    build = Path(plan["derived"]) / "Build"
    assert not (build / "Products").exists()
    build.mkdir(parents=True, exist_ok=True)
    code, extraction = m.run_owned(["/usr/bin/ditto", "-x", "-k", str(archive), str(build)],
                                   root, env, 120, phase="retained-products-extract")
    assert code == 0
    assert m.bundle_manifest(build / "Products") == manifest["files"]
    current = m.verify_built_host(plan, env)
    assert current["signatureCount"] == 4 and current["frameworkResourcesVerified"]
    assert current["descriptor"]["sha256"] == prior_build["descriptor"]["sha256"]
    assert current["descriptor"]["modified"] is False
    assert current["descriptor"]["targets"] == prior_build["descriptor"]["targets"]
    for file_name in ("APP-BUNDLE-MANIFEST.json",):
        assert json.loads((m.EV / file_name).read_text())["files"] == json.loads((proof / "uikit-build" / file_name).read_text())["files"]
    assert m.bundle_manifest(build / "Products") == manifest["files"]
    receipt = {"sourceSHA": SOURCE_SHA, "priorRunID": pin["runID"], "priorArtifactID": pin["artifactID"],
               "inputSHA256": INPUT_SHA, "priorBuildReceiptSHA256": sha(proof / "BUILD-RESULT.json"),
               "priorPhysicalReceiptSHA256": sha(proof / "PHYSICAL-CLOSURE.json"),
               "evidenceFilesVerified": 70, "productFilesVerified": 319,
               "productsSHA256": pin["productsSHA256"], "generatedDescriptorUnchanged": True,
               "sameXcodeSDKRuntime": True, "runtime": pin["runtime"],
               "currentSignatureCount": 4, "sourceFilesVerified": 450, "currentGraphRequalified": True,
               "compileInvoked": False, "nativeTestsInvoked": False, "archiveChanged": False,
               "old301CustodyRestored": False, "extraction": extraction, "at": now()}
    save(root, "REUSED-BUILD-ADMISSION.json", receipt)
    current.update(compileInvoked=False, reusedBuildAdmissionSHA256=sha(root / "REUSED-BUILD-ADMISSION.json"),
                   retainedBuildRunID=pin["runID"], retainedBuildArtifactID=pin["artifactID"])
    return current
