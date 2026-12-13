"""Explicit reuse of original Native2 Products; never fabricate a new build receipt."""
from pathlib import Path, PurePosixPath
import json, os, shutil, stat, time, zipfile
from ci_support import SOURCE_SHA, PRODUCER_SHA, context, verify_ci, capacity, run_owned, now, sha, save
from product_retention import file_sha, product_manifest

HERE = Path(__file__).resolve().parent

def donor_contract():
    return json.loads((HERE / "DONOR.json").read_text())

def seed_path(root):
    c = context(root)
    p = Path(c["runnerTemp"]) / ("notebook-remaining25-prior-" + c["githubRunID"] + "-" + c["githubRunAttempt"])
    assert not p.is_symlink() and p.resolve(strict=True).parent == root.parent
    assert p.stat().st_uid == c["uid"]
    return p

def safe_relative(value):
    p = PurePosixPath(value)
    assert not p.is_absolute() and ".." not in p.parts and value == p.as_posix(), value
    return p

def validate_donor(root):
    c = context(root)
    d = donor_contract()
    seed = seed_path(root)
    assert d["sourceSHA"] == SOURCE_SHA and d["producerSHA"] == PRODUCER_SHA
    assert str(Path(c["source"])) == d["originalSourcePath"], "Original source/resource absolute path changed"
    index = seed / "RECEIPTS-INDEX.json"
    assert sha(index) == d["receiptIndexSHA256"]
    rows = json.loads(index.read_text())["files"]
    assert len(rows) == len({r["path"] for r in rows}) == 52
    expected = {"Products.zip", "RECEIPTS-INDEX.json"}
    for row in rows:
        relative = safe_relative(row["path"])
        p = seed / "receipts" / relative
        assert p.is_file() and not p.is_symlink() and p.resolve(strict=True).is_relative_to(seed)
        assert p.stat().st_size == row["bytes"] and file_sha(p) == row["sha256"], row["path"]
        expected.add("receipts/" + str(relative))
    actual = {str(p.relative_to(seed)) for p in seed.rglob("*") if not p.is_dir()}
    assert actual == expected, ("Unexpected donor artifact members", sorted(actual ^ expected))
    for name, digest in d["criticalFiles"].items():
        assert sha(seed / name) == digest, name
    archive = seed / "Products.zip"
    assert archive.stat().st_size == d["productsArchiveBytes"] and file_sha(archive) == d["productsArchiveSHA256"]
    original = json.loads((seed / "receipts/SOURCE-MANIFEST.json").read_text())
    current = verify_ci(root)
    assert original["files"] == current["files"] and original["sourceSHA"] == current["sourceSHA"] == SOURCE_SHA
    assert original["producerSHA"] == current["producerSHA"] == PRODUCER_SHA
    build = json.loads((seed / "receipts/BUILD-RESULT.json").read_text())
    native = json.loads((seed / "receipts/RESULT.json").read_text())
    closure = json.loads((seed / "receipts/PHYSICAL-CLOSURE.json").read_text())
    retention = json.loads((seed / "receipts/PRODUCTS-RETENTION.json").read_text())
    ci = json.loads((seed / "receipts/CI-CONTEXT.json").read_text())
    assert ci["ciCommit"] == d["ciCommit"] and ci["githubRunID"] == str(d["runID"])
    assert ci["evidenceDirectory"] == d["originalRoot"] and ci["source"] == d["originalSourcePath"]
    assert build["outcome"] == "BUILD_PASSED_TESTS_NOT_RUN" and build["executedTests"] == 0
    assert build["sourceSHA"] == SOURCE_SHA and not build["sourceMismatches"]
    assert build["builtTestExecutables"] == d["testExecutables"]
    assert build["toolchain"] == d["toolchain"] and build["xcode"] == d["xcode"]
    assert build["combinedResolveSeconds"] <= 240 and len(build["commands"]) == 3
    assert all(r["exitCode"] == 0 for r in build["commands"])
    for row in build["commands"]:
        assert file_sha(seed / "receipts" / safe_relative(row["log"])) == row["sha256"]
    assert native["outcome"] == "PASSED" and native["testCountPassed"] == 2
    assert not native["missingOrFailed"] and not native["unexpectedCases"]
    assert closure["status"] == "OWNED_SCOPE_PHYSICALLY_CLOSED"
    assert closure["processesAndGUIPhysicallyClosed"] and closure["sourceUnchanged"]
    assert closure["nextPhaseAllocation"] == 0 and closure["nativeStatus"] == "PASSED"
    assert len(closure["samples"]) == 2 and all(not s["matched"] for s in closure["samples"])
    assert retention["status"] == "EXACT_PRODUCTS_ARCHIVED" and retention["members"] == d["productsMembers"]
    assert retention["archiveSHA256"] == d["productsArchiveSHA256"]
    assert retention["readbackOfEveryManifestMember"] and retention["originalProductsUnchanged"]
    products = json.loads((seed / "receipts/CURRENT-PRODUCTS-MANIFEST.json").read_text())
    assert products["sourceSHA"] == SOURCE_SHA and products["originalProductsPath"] == d["originalProductsPath"]
    assert len(products["files"]) == d["productsMembers"] == 817
    assert sum(r.get("bytes", 0) for r in products["files"]) == d["regularFileBytes"]
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        expected_names = set()
        for row in products["files"]:
            safe_relative(row["path"])
            name = "Products/" + row["path"] + ("/" if row["kind"] == "directory" else "")
            info = z.getinfo(name)
            assert (info.external_attr >> 16) & 0o777 == int(row["mode"], 8)
            assert row["kind"] in ("file", "directory"), "Unexpected donor symlink or special member"
            assert info.is_dir() == (row["kind"] == "directory")
            if row["kind"] == "file":
                assert info.file_size == row["bytes"]
            expected_names.add(name)
        assert sorted(set(names) - expected_names) == d["extraArchiveMembers"]
    return d, seed, products, build

def verify_restored_products(root):
    d, seed, products, build = validate_donor(root)
    actual = root / "derived/out/Products"
    assert actual.resolve(strict=True).is_relative_to(root)
    assert product_manifest(actual) == products["files"], "Restored Products bytes/modes/path set changed"
    mapping = json.loads((root / "PRODUCTS-PATH-MAPPING.json").read_text())
    old = Path(d["originalRoot"])
    assert mapping["oldRoot"] == str(old) and mapping["actualCurrentRoot"] == str(root)
    assert mapping["createdByThisRun"] and mapping["currentRunID"] == context(root)["githubRunID"]
    assert old.is_symlink() and os.readlink(old) == str(root) and old.resolve(strict=True) == root
    for row in d["testExecutables"]:
        p = Path(row["path"])
        relative = p.relative_to(Path(d["originalProductsPath"]))
        current = actual / relative
        assert p.resolve(strict=True) == current.resolve(strict=True)
        assert file_sha(current) == row["sha256"] and current.stat().st_size == row["bytes"]
    return {"members": len(products["files"]), "regularFileBytes": d["regularFileBytes"],
            "actualProductsPath": str(actual), "donorProductsPath": d["originalProductsPath"],
            "mappingSHA256": sha(root / "PRODUCTS-PATH-MAPPING.json"),
            "allBytesModesAndPathsUnchanged": True}

def restore_products(root, result):
    d, seed, products, build = validate_donor(root)
    c = context(root)
    old = Path(d["originalRoot"])
    assert old.parent == Path(c["runnerTemp"]) == root.parent and old != root
    assert not os.path.lexists(old), "Original absolute-path alias already exists; refuse"
    assert not (root / "derived/out").exists(), "Never overwrite existing Products"
    copied = root / "donor"
    copied.mkdir(mode=0o700)
    shutil.copytree(seed / "receipts", copied / "receipts")
    shutil.copy2(seed / "RECEIPTS-INDEX.json", copied / "RECEIPTS-INDEX.json")
    save(root, "DONOR-CUSTODY.json", {"sourceSHA": SOURCE_SHA, "producerSHA": PRODUCER_SHA,
         "artifactID": d["artifactID"], "runID": d["runID"], "originalIndexSHA256": d["receiptIndexSHA256"],
         "all52OriginalReceiptBytesVerified": True, "originalBuildReceiptUnmodified": True,
         "qualification": "Archived prior native2 build only; remaining25 not run by this receipt."})
    os.symlink(str(root), old)
    save(root, "PRODUCTS-PATH-MAPPING.json", {"oldRoot": str(old), "actualCurrentRoot": str(root),
         "oldProductsPath": d["originalProductsPath"], "actualProductsPath": str(root / "derived/out/Products"),
         "sourcePathUnchanged": c["source"], "currentRunID": c["githubRunID"], "currentAttempt": c["githubRunAttempt"],
         "currentCICommit": c["ciCommit"], "donorCICommit": d["ciCommit"], "createdByThisRun": True,
         "originalPathAbsentBeforeCreate": True, "ownerUID": os.getuid(),
         "scope": "Fresh unique VM only; compatibility alias for original compiled absolute resource paths. This does not change the donor receipt identity."})
    (root / "derived/out").mkdir()
    result["phase"] = "restore-exact-donor-products"
    command = ["/usr/bin/ditto", "-x", "-k", str(seed / "Products.zip"), str(root / "derived/out")]
    rc, _ = run_owned(root, Path(c["source"]), command, "restore-products.log", 180, result, "RESTORE-PROCESS.json")
    assert rc == 0
    observation = verify_restored_products(root)
    save(root, "PRODUCTS-RESTORE.json", observation)
    return build

def verify_native_loading(root, result):
    d = donor_contract()
    paths = []
    for row in d["testExecutables"]:
        p = Path(row["path"]).resolve(strict=True)
        paths.append((p, p.parent.parent.parent))
    library = root / "derived/out/Products/Debug/libNotebookKit.dylib"
    assert library.is_file()
    paths.append((library, library))
    observations = []
    for i, (binary, signed_path) in enumerate(paths):
        commands = [
            (["/usr/bin/lipo", "-archs", str(binary)], "architecture"),
            (["/usr/bin/codesign", "--verify", "--deep", "--strict", "--verbose=2", str(signed_path)], "signature"),
            (["/usr/bin/otool", "-L", str(binary)], "load-paths")]
        item = {"binary": str(binary), "sha256": file_sha(binary), "signedPath": str(signed_path)}
        for command, kind in commands:
            result["phase"] = "verify-donor-" + kind
            rc, output = run_owned(root, Path(context(root)["source"]), command,
                                   "donor-" + str(i) + "-" + kind + ".log", 30, result, "LOAD-CHECK-PROCESS.json")
            assert rc == 0, (kind, str(binary), rc)
            if kind == "architecture":
                assert output.strip() == "arm64", ("Different native architecture", output)
            item[kind] = {"exitCode": rc, "logSHA256": sha(root / ("donor-" + str(i) + "-" + kind + ".log"))}
        observations.append(item)
    save(root, "PRODUCTS-LOAD-QUALIFICATION.json", {"sourceSHA": SOURCE_SHA,
         "toolchain": d["toolchain"], "xcode": d["xcode"], "binaries": observations,
         "limits": "Static signature/architecture checks and original resource path mapping. Actual SwiftPM discovery and native execution remain separate runtime gates."})
    return observations

def retain_reused_products(root):
    d = donor_contract()
    seed = seed_path(root)
    delivery = root / "delivery"
    delivery.mkdir(mode=0o700, exist_ok=True)
    archive = delivery / "Products.zip"
    result = {"schema": 1, "phase": "retention", "sourceSHA": SOURCE_SHA,
              "status": "DONOR_RETENTION_FAILED", "startedAt": now(),
              "originalBuildReceiptUnmodified": True, "newBuildExecuted": False}
    try:
        assert file_sha(seed / "Products.zip") == d["productsArchiveSHA256"]
        assert not archive.exists()
        # The measured existing archive is copied once; no new compilation or repack.
        allocation = json.loads((root / "PREPARE-ALLOCATION.json").read_text())
        allocation.update(coordinatedAtEpoch=time.time(), phase="retention",
                          ownIncrementalBytes=d["productsArchiveBytes"] + 16*1024**2,
                          ownTransientBytes=16*1024**2, freshDependencyFetchBytes=0)
        save(root, "RETENTION-ALLOCATION.json", allocation)
        save(root, "RETENTION-ADMISSION.json", capacity(root, allocation))
        shutil.copyfile(seed / "Products.zip", archive)
        assert file_sha(archive) == d["productsArchiveSHA256"] and archive.stat().st_size == d["productsArchiveBytes"]
        result.update(status="ORIGINAL_DONOR_ARCHIVE_RETAINED", archiveBytes=archive.stat().st_size,
                      archiveSHA256=d["productsArchiveSHA256"], reusedProductsUnchanged=None)
        if (root / "PRODUCTS-RESTORE.json").is_file():
            result["restoredProducts"] = verify_restored_products(root)
            result["reusedProductsUnchanged"] = True
            result["status"] = "VERIFIED_DONOR_PRODUCTS_RETAINED_UNCHANGED"
        result["limits"] = "Retention is independent from remaining25 acceptance. Donor native2 is not rerun."
        return result
    except BaseException as error:
        result["error"] = repr(error)
        raise
    finally:
        result["endedAt"] = now()
        save(root, "PRODUCTS-RETENTION.json", result)
