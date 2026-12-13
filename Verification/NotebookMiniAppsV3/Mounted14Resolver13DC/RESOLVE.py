from native_common import *
import sys

def main():
    ev = ROOT / "evidence-resolve-sdk-13dc-01"
    ev.mkdir(exist_ok=False)
    need, margin = map(float, sys.argv[1:3])
    result = {"status": "NOT_RUN", "notebookSHA": NOTEBOOK_SHA, "hanlinSHA": HANLIN_SHA,
              "startedAt": utc(), "nativeTests": "NOT_RUN", "declaredMethods": 14, "executedMethods": 0}
    sdk_reader = None
    try:
        sdk_reader = SDK_OPERATION.open("rb")
        fcntl.flock(sdk_reader, fcntl.LOCK_SH | fcntl.LOCK_NB)
        preflight(ev, need, margin)
        before = LOCK.read_bytes()
        (ev / "BEFORE-Package.resolved").write_bytes(before)
        execution = phase(ev, "resolve", wrapper(need, margin) + [
            "-resolvePackageDependencies", *STRICT], 600)
        after = LOCK.read_bytes()
        (ev / "AFTER-Package.resolved").write_bytes(after)
        rows = checkouts()
        save(ev, "CHECKOUTS.json", rows)
        expected = {p["identity"]: p for p in json.loads(before)["pins"]}
        actual = {p["identity"]: p for p in json.loads(after)["pins"]}
        changes = {k: {"before": expected.get(k), "after": actual.get(k)}
                   for k in sorted(set(expected) | set(actual)) if expected.get(k) != actual.get(k)}
        source_after = verify_inputs()
        result.update(execution=execution, lockBeforeSHA256=hashlib.sha256(before).hexdigest(),
                      lockAfterSHA256=hashlib.sha256(after).hexdigest(), pinChanges=changes,
                      checkoutCount=len(rows), checkoutIdentities=sorted(x["identity"] for x in rows),
                      exactCleanCheckouts=all(x["matches"] for x in rows), sourceAfter=source_after)
        result["status"] = ("PASS_EXACT_DEPENDENCY_ADMISSION"
            if execution["exitCode"] == 0 and not execution["timedOut"] and before == after
            and not changes and len(rows) == 20 and {x["identity"] for x in rows} == set(expected)
            and all(x["matches"] for x in rows) and not source_after["changed"]
            else "REQUIRES_DEPENDENCY_RECONCILIATION")
    except BaseException as error:
        result.update(status="FAIL_RESOLUTION_OR_ADMISSION", error=repr(error),
                      traceback=traceback.format_exc())
    finally:
        if sdk_reader is not None:
            fcntl.flock(sdk_reader, fcntl.LOCK_UN)
            sdk_reader.close()
        result.update(finishedAt=utc(), freeAfterBytes=shutil.disk_usage(ROOT).free)
        save(ev, "RESULT.json", result)
        print(json.dumps(result), flush=True)
    raise SystemExit(0 if result["status"] == "PASS_EXACT_DEPENDENCY_ADMISSION" else 1)

if __name__ == "__main__":
    main()
