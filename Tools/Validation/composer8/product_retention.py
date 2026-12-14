"""Preserve the original Xcode AppKit Products and xcresult; transport is not native acceptance."""
from pathlib import Path
import hashlib, json, os, shutil, stat, time, zipfile
from ci_support import SOURCE_SHA, context, verify_ci, capacity, run_owned, now, sha, save

def file_sha(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()

def product_manifest(folder):
    folder = folder.resolve(strict=True)
    rows = []
    for path in sorted(folder.rglob("*")):
        mode = path.lstat().st_mode
        row = {"path": str(path.relative_to(folder)), "mode": format(stat.S_IMODE(mode), "04o")}
        if stat.S_ISLNK(mode):
            assert path.resolve(strict=True).is_relative_to(folder), ("External product symlink", row["path"])
            row.update(kind="symlink", symlink=os.readlink(path))
        elif stat.S_ISDIR(mode):
            row.update(kind="directory")
        else:
            assert stat.S_ISREG(mode), ("Unexpected product file kind", row["path"])
            row.update(kind="file", bytes=path.stat().st_size, sha256=file_sha(path))
        rows.append(row)
    return rows

def retain_products(root):
    c = context(root)
    verify_ci(root)
    derived = root / "derived"
    candidates = [derived / "Build/Products"]
    folders = {p.resolve(strict=True) for p in candidates if p.is_dir()}
    if not folders:
        value = {"status": "NO_PRODUCTS_CREATED", "sourceSHA": SOURCE_SHA}
        save(root, "PRODUCTS-RETENTION.json", value)
        return value
    assert len(folders) == 1, ("Ambiguous original Products root", [str(p) for p in folders])
    folder = folders.pop()
    assert folder.is_relative_to(derived.resolve(strict=True))
    build_path = root / "BUILD-RESULT.json"
    build = json.loads(build_path.read_text()) if build_path.is_file() else {}
    for executable in build.get("builtTestExecutables", []):
        path = Path(executable["path"]).resolve(strict=True)
        assert path.is_relative_to(folder) and file_sha(path) == executable["sha256"]
    before = product_manifest(folder)
    total = sum(row.get("bytes", 0) for row in before)
    receipt_files = [p for p in root.iterdir() if p.is_file()]
    for name in ("GUI", "Tests.xcresult", "Build.xcresult"):
        directory = root / name
        if directory.is_dir():
            receipt_files += [p for p in directory.rglob("*") if p.is_file() or p.is_symlink()]
    assert all(not p.is_symlink() for p in receipt_files), "Receipt symlink requires separate qualification"
    receipt_bytes = sum(p.stat().st_size for p in receipt_files)
    archive_bound = 2 * total + 32 * 1024 ** 2
    allocation = json.loads((root / "BUILD-ALLOCATION.json").read_text())
    allocation.update(coordinatedAtEpoch=time.time(), phase="retention",
                      ownIncrementalBytes=archive_bound + 2 * receipt_bytes, ownTransientBytes=16 * 1024 ** 2,
                      freshDependencyFetchBytes=0, peerRemainingBytes=0,
                      dependencyBudgetBasis="Build/test/app processes returned. Extra Products ZIP bounded by twice actual regular-file bytes plus 32 MiB; receipt/xcresult copy bounded by twice measured receipt bytes plus 16 MiB. Existing cache/source not counted twice.")
    admission = capacity(root, allocation)
    save(root, "RETENTION-ALLOCATION.json", allocation)
    save(root, "RETENTION-ADMISSION.json", admission)
    save(root, "CURRENT-PRODUCTS-MANIFEST.json", {"sourceSHA": SOURCE_SHA,
         "originalProductsPath": str(folder), "regularFileBytes": total, "files": before})
    delivery = root / "delivery"
    delivery.mkdir(mode=0o700, exist_ok=True)
    archive = delivery / "Products.zip"
    assert not archive.exists(), "Never overwrite an earlier archive"
    result = {"schema": 1, "phase": "retention", "status": "RETENTION_FAILED", "sourceSHA": SOURCE_SHA,
              "startedAt": now(), "commands": [], "sourceProductsPath": str(folder),
              "receiptBytesBeforeDelivery": receipt_bytes, "combinedExtraAllocationBytes": allocation["ownIncrementalBytes"] + allocation["ownTransientBytes"]}
    try:
        command = ["/usr/bin/ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", str(folder), str(archive)]
        rc, _ = run_owned(root, root, command, "retain-products.log", 180,
                          result, "RETAIN-PRODUCTS-PROCESS.json")
        assert rc == 0, "Original ditto Products archive failed"
        assert product_manifest(folder) == before, "Original Products changed during retention"
        assert archive.stat().st_size <= archive_bound, "Archive exceeded its extra growth budget"
        with zipfile.ZipFile(archive) as zipped:
            assert zipped.testzip() is None
            names = zipped.namelist()
            assert len(names) == len(set(names)), "Duplicate archive member"
            for row in before:
                name = folder.name + "/" + row["path"] + ("/" if row["kind"] == "directory" else "")
                entry = zipped.getinfo(name)
                assert (entry.external_attr >> 16) & 0o777 == int(row["mode"], 8), name
                if row["kind"] == "directory":
                    assert entry.is_dir()
                elif row["kind"] == "symlink":
                    assert zipped.read(entry).decode() == row["symlink"]
                else:
                    value, count = hashlib.sha256(), 0
                    with zipped.open(entry) as stream:
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            count += len(chunk)
                            value.update(chunk)
                    assert count == row["bytes"] and value.hexdigest() == row["sha256"], name
        result.update(status="EXACT_PRODUCTS_ARCHIVED", members=len(before),
                      archive=str(archive), archiveBytes=archive.stat().st_size,
                      archiveSHA256=file_sha(archive),
                      manifestSHA256=sha(root / "CURRENT-PRODUCTS-MANIFEST.json"),
                      buildReceiptSHA256=sha(build_path) if build_path.is_file() else None,
                      originalProductsUnchanged=True, readbackOfEveryManifestMember=True,
                      buildOutcome=build.get("outcome", "NOT_RUN"),
                      limits="Preservation only. Native result and independent closure are separate. Future reuse must verify source, platform, resources, dependencies and runner routing. This is not a native59 or mounted14 build.")
        return result
    except BaseException as error:
        result["error"] = repr(error)
        raise
    finally:
        result["endedAt"] = now()
        save(root, "PRODUCTS-RETENTION.json", result)

def deliver_receipts(root):
    destination = root / "delivery/receipts"
    destination.mkdir(parents=True, exist_ok=True)
    allowed = {".json", ".jsonl", ".log", ".txt", ".stdout", ".stderr"}
    for path in sorted(root.iterdir()):
        if path.is_file() and (path.suffix in allowed or path.name == "Package.resolved"):
            shutil.copy2(path, destination / path.name)
    gui = root / "GUI"
    if gui.is_dir():
        (destination / "GUI").mkdir(exist_ok=True)
        for path in sorted(gui.iterdir()):
            if path.is_file() and path.suffix in {".stdout", ".stderr"}:
                shutil.copy2(path, destination / "GUI" / path.name)
    for name in ("Tests.xcresult", "Build.xcresult"):
        source_result = root / name
        if source_result.is_dir():
            # Preserve genuine diagnostics even for a failed build/test.
            assert not any(p.is_symlink() for p in source_result.rglob("*")), "Unexpected xcresult symlink"
            shutil.copytree(source_result, destination / name, dirs_exist_ok=True)
    c = context(root)
    shutil.copy2(Path(c["source"]) / "Tools/Validation/composer8/manifest.json", destination / "SOURCE-MANIFEST.json")
    index = [{"path": str(p.relative_to(destination)), "bytes": p.stat().st_size,
              "sha256": file_sha(p)} for p in sorted(destination.rglob("*")) if p.is_file()]
    save(root / "delivery", "RECEIPTS-INDEX.json", {"sourceSHA": SOURCE_SHA, "files": index})
