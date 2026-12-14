"""Execute only the unchanged original ActionOwnership5 and new composer3 cases in the real app."""
from pathlib import Path
import fcntl, json, os, subprocess, sys, time, traceback
from ci_support import (SOURCE_SHA, DEVELOPER, now, sha, save, worker_entry, verify_ci,
                        capacity, run_owned, verify_dependencies, growth)
from xcode_support import (TARGET, TEST_CLASSES, verify_built_host, seed_metadata,
                           observed_cases, qualify_xcresult)
from app_process import AppHostMonitor, close_apps

def main(root):
    result={"schema":1,"sourceSHA":SOURCE_SHA,"phase":"preflight","outcome":"FAILED",
            "nativeStatus":"NOT_RUN","expectedTests":8,"executedCases":0,"testCountPassed":0,
            "missingOrFailed":[],"unexpectedCases":[],"commands":[],"startedAt":now()}
    source=allocation=None
    try:
        c=worker_entry(root,"test");source=Path(c["source"])
        with (root/".run.lock").open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            manifest=verify_ci(root)
            assert os.environ.get("NOTEBOOK_HANLIN_BRIDGE_PACKAGE")==c["producerSource"]+"/Packages/HanlinMiniAppsBridge"
            assert os.environ.get("NOTEBOOK_HANLIN_PRESENTATION_PACKAGE")==c["producerSource"]+"/Packages/HanlinPresentationSDK"
            manager=subprocess.check_output(["/bin/launchctl","managername"],text=True,timeout=20).strip()
            manageruid=subprocess.check_output(["/bin/launchctl","manageruid"],text=True,timeout=20).strip()
            assert manager=="Aqua" and manageruid==str(c["uid"])
            result["bootstrap"]={"manager":manager,"uid":manageruid}
            build=json.loads((root/"BUILD-RESULT.json").read_text())
            assert build["sourceSHA"]==SOURCE_SHA and build["outcome"]=="BUILD_PASSED_TESTS_NOT_RUN"
            assert build["executedTests"]==0 and build["expectedTests"]==8
            assert build["hostReceiptSHA256"]==sha(root/"BUILT-HOST.json")
            result["buildReceiptSHA256"]=sha(root/"BUILD-RESULT.json")
            allocation=json.loads((root/"TEST-ALLOCATION.json").read_text())
            assert 0<=time.time()-allocation["coordinatedAtEpoch"]<180
            result["actualCapacity"]=capacity(root,allocation)
            plan=json.loads((root/"storage-plan.json").read_text())
            deps=verify_dependencies(root,source,plan)
            assert deps==json.loads((root/"RESOLVE-RESULT.json").read_text())["dependencies"]
            seed_metadata(root,source,require_resolved=True)
            host=verify_built_host(root,admission=True)
            methods=[x.split(".",1)[1] for x in manifest["testNames"]]
            assert {x.split("/",1)[0] for x in methods}==set(TEST_CLASSES)
            assert len(methods)==len(set(methods))==8
            command=["/usr/bin/xcodebuild","test-without-building","-xctestrun",host["descriptor"]["path"],
                     "-destination","platform=macOS,arch=arm64","-destination-timeout","60",
                     "-parallel-testing-enabled","NO","-resultBundlePath",str(root/"Tests.xcresult")]
            command+=["-only-testing:"+TARGET+"/"+name for name in methods]
            save(root,"TEST-COMMAND.json",{"command":command,"timeoutSeconds":300,"expectedTests":8,
                 "sourceSHA":SOURCE_SHA,"methods":methods,"newBuildReceiptSHA256":result["buildReceiptSHA256"],
                 "actualLifecycleGate":"Original setup and fixture require NSApplication.isRunning/regular and active visible NSWindow; no host-state mutation by control"})
            result["phase"]="test"
            with AppHostMonitor(root) as monitor:
                rc,text=run_owned(root,source,command,"native.log",300,result,"PROCESS.json")
            result["nativeExitCode"]=rc
            result["appObservationSHA256"]=sha(root/"APP-HOST-OBSERVATION.json")
            observed=observed_cases(text)
            result["actualCases"]=observed;result["executedCases"]=len(observed["started"])
            result["testCountPassed"]=len(observed["passed"])
            result["nativeStatus"]="FAILED" if observed["started"] else "NOT_RUN"
            result["appClosure"]=close_apps(root)
            assert monitor.rows,"The real app process was not observed"
            for kind in ("summary","tests"):
                result["phase"]="extract-"+kind
                cmd=["/usr/bin/xcrun","xcresulttool","get","test-results",kind,"--path",str(root/"Tests.xcresult")]
                code,text=run_owned(root,source,cmd,"xcresult-"+kind+".log",60,result,"EXTRACT-"+kind.upper()+"-PROCESS.json")
                result["extract-"+kind+"-exit"]=code
                (root/("XCRESULT-"+kind+".json")).write_text(text)
            assert rc==0,"Original focused native XCTest failed"
            assert result["extract-summary-exit"]==result["extract-tests-exit"]==0
            qualification=qualify_xcresult(json.loads((root/"XCRESULT-summary.json").read_text()),
                json.loads((root/"XCRESULT-tests.json").read_text()),(root/"native.log").read_text(errors="replace"),methods)
            save(root,"EXACT8-QUALIFICATION.json",qualification);result["qualification"]=qualification
            assert verify_dependencies(root,source,plan)==deps
            seed_metadata(root,source,require_resolved=True)
            verify_built_host(root,admission=True)
            result["observedGrowth"]=growth(root,int(9.25*1024**3))
            result["nativeStatus"]="PASSED";result["outcome"]="PASSED";result["phase"]="test-complete"
    except BaseException as error:
        result["error"]=repr(error);result["traceback"]=traceback.format_exc()
    finally:
        # Record actual partial execution even when failure happens before parsing.
        if (root/"native.log").is_file():
            try:
                actual=observed_cases((root/"native.log").read_text(errors="replace"))
                result["actualCases"]=actual;result["executedCases"]=len(actual["started"])
                result["testCountPassed"]=len(actual["passed"])
                result["nativeLogSHA256"]=sha(root/"native.log")
                if result["outcome"]!="PASSED":
                    result["nativeStatus"]="FAILED" if actual["started"] else "NOT_RUN"
                result["missingOrFailed"]=[x for x in actual["rejected"]]
            except BaseException as error:
                result["nativeClassificationError"]=repr(error);result["nativeStatus"]="UNQUALIFIED"
                result["outcome"]="FAILED"
        if (root/"CI-CONTEXT.json").is_file():
            try:
                result["finalAppClosure"]=close_apps(root)
            except BaseException as error:
                result["appClosureError"]=repr(error);result["outcome"]="FAILED"
        if source is not None:
            try: result["sourceFileCountAfter"]=verify_ci(root)["sourceFileCount"]
            except BaseException as error:
                result["sourcePostflightError"]=repr(error);result["outcome"]="FAILED"
        if allocation is not None:
            try:
                result["resourceReturnObservation"]=capacity(root,allocation,enforce=False)
                assert result["resourceReturnObservation"]["pressure"]==1
            except BaseException as error:
                result["resourceReturnObservationError"]=repr(error);result["outcome"]="FAILED"
        result["endedAt"]=now();save(root,"RESULT.json",result)
        print(json.dumps(result),flush=True)
    return 0 if result["outcome"]=="PASSED" else 1

if __name__=="__main__":
    os.environ["DEVELOPER_DIR"]=DEVELOPER
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
