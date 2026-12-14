"""Build the original five-case AppKit host; no XCTest execution in this phase."""
from pathlib import Path
import fcntl, json, os, subprocess, sys, time, traceback
from ci_support import (SOURCE_SHA, DEVELOPER, now, sha, save, worker_entry, verify_ci,
                        capacity, run_owned, verify_dependencies, growth)
from xcode_support import (SEED_REL, SEED_SHA, seed_metadata, xcode_command,
                           validate_build_settings, verify_built_host)

def main(root):
    result = {"schema":1,"sourceSHA":SOURCE_SHA,"outcome":"FAILED","testOutcome":"NOT_RUN",
              "executedTests":0,"expectedTests":8,"phase":"preflight","startedAt":now(),"commands":[]}
    source = allocation = None
    try:
        c = worker_entry(root,"build")
        source = Path(c["source"])
        with (root/".run.lock").open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            manifest = verify_ci(root)
            assert os.environ.get("NOTEBOOK_HANLIN_BRIDGE_PACKAGE")==c["producerSource"]+"/Packages/HanlinMiniAppsBridge"
            assert os.environ.get("NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")==c["producerSource"]+"/Packages/HanlinPresentationSDK"
            assert "NOTEBOOK_HANLIN_SDK_ROOT" not in os.environ and "NOTEBOOK_UNIFIED_DOCUMENTS_ROOT" not in os.environ
            def metadata(cmd):
                return subprocess.check_output(cmd,text=True,timeout=20).strip()
            result["bootstrap"]={"manager":metadata(["/bin/launchctl","managername"]),
                                 "uid":metadata(["/bin/launchctl","manageruid"])}
            assert result["bootstrap"]=={"manager":"Aqua","uid":str(c["uid"])}
            result["xcode"]=metadata(["/usr/bin/xcodebuild","-version"])
            result["swift"]=metadata(["/usr/bin/swift","--version"])
            assert result["xcode"]=="Xcode 27.0\nBuild version 27A266a"
            assert result["swift"]=="Apple Swift version 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1)\nTarget: arm64-apple-macosx27.0.0"
            result["macOSSDK"]=metadata(["/usr/bin/xcrun","--sdk","macosx","--show-sdk-version"])
            assert result["macOSSDK"]=="27.0"
            allocation=json.loads((root/"BUILD-ALLOCATION.json").read_text())
            assert 0<=time.time()-allocation["coordinatedAtEpoch"]<180
            result["capacityBudget"]=allocation;result["actualCapacity"]=capacity(root,allocation)
            plan=json.loads((root/"storage-plan.json").read_text())
            assert all(plan[k]==str(root/k) for k in ("derived","sources","packages"))
            assert all(not list((root/k).iterdir()) for k in ("derived","sources","packages"))
            result["derivedPath"]=plan["derived"]
            seed=source/SEED_REL
            assert sha(seed)==SEED_SHA
            (root/"PROJECT-LOCK-BEFORE.json").write_bytes(seed.read_bytes())
            result["phase"]="resolve"
            command=xcode_command(root,"resolve")
            save(root,"RESOLVE-COMMAND.json",{"command":command,"timeoutSeconds":240,
                 "seedSHA256":SEED_SHA,"manualLockMutation":False,"freshOriginal23PinGraph":True})
            started=time.monotonic()
            rc,_=run_owned(root,source,command,"resolve.log",240,result,"BUILD-PROCESS.json")
            (root/"PROJECT-LOCK-AFTER-RESOLVE.json").write_bytes(seed.read_bytes())
            result["resolveExitCode"]=rc
            assert rc==0,"Original Xcode package resolve failed"
            result["combinedResolveSeconds"]=time.monotonic()-started
            assert result["combinedResolveSeconds"]<=240
            deps=verify_dependencies(root,source,plan)
            resolution={"at":now(),"sourceSHA":SOURCE_SHA,"producerSHA":c["producerSHA"],
                        "lockSHA256":sha(seed),"pins":json.loads(seed.read_bytes())["pins"],
                        "dependencies":deps,"originalXcodeResolver":True,"seedMetadata":seed_metadata(root,source)}
            save(root,"RESOLVE-RESULT.json",resolution)
            (root/"Package.resolved").write_bytes(seed.read_bytes())
            verify_ci(root)
            result["phase"]="build-settings"
            rc,text=run_owned(root,source,xcode_command(root,"settings"),"build-settings.log",60,result,"BUILD-PROCESS.json")
            assert rc==0
            result["actualBuildSettings"]=validate_build_settings(root,text)
            capacity(root,allocation)
            result["phase"]="build"
            rc,_=run_owned(root,source,xcode_command(root,"build"),"build.log",900,result,"BUILD-PROCESS.json")
            result["buildExitCode"]=rc
            assert rc==0,"Original AppKit build-for-testing failed"
            assert verify_dependencies(root,source,plan)==deps
            seed_metadata(root,source,require_resolved=True)
            result["phase"]="built-host-qualification"
            host=verify_built_host(root)
            result["hostReceiptSHA256"]=sha(root/"BUILT-HOST.json")
            result["builtTestExecutables"]=[{"path":x["executable"],"sha256":x["sha256"],"bytes":x["bytes"]} for x in host["binaries"]]
            result["descriptor"]=host["descriptor"]
            result["actualResourcesVerified"]=True
            result["sourceVerification"]=verify_ci(root)["sourceFileCount"]
            result["projectLockMetadata"]=seed_metadata(root,source,require_resolved=True)
            result["observedGrowth"]=growth(root,9*1024**3)
            result["outcome"]="BUILD_PASSED_TESTS_NOT_RUN";result["phase"]="build-complete"
    except BaseException as error:
        result["error"]=repr(error);result["traceback"]=traceback.format_exc()
    finally:
        if source is not None:
            try:
                result["sourceFileCountAfter"]=verify_ci(root)["sourceFileCount"]
            except BaseException as error:
                result["sourcePostflightError"]=repr(error);result["outcome"]="FAILED"
            seed=source/SEED_REL
            if seed.is_file():
                (root/"PROJECT-LOCK-FINAL.json").write_bytes(seed.read_bytes())
        if allocation is not None:
            try:
                result["resourceReturnObservation"]=capacity(root,allocation,enforce=False)
                assert result["resourceReturnObservation"]["pressure"]==1
            except BaseException as error:
                result["resourceReturnObservationError"]=repr(error);result["outcome"]="FAILED"
        result["endedAt"]=now();save(root,"BUILD-RESULT.json",result)
        print(json.dumps(result),flush=True)
    return 0 if result["outcome"]=="BUILD_PASSED_TESTS_NOT_RUN" else 1

if __name__=="__main__":
    os.environ["DEVELOPER_DIR"]=DEVELOPER
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
