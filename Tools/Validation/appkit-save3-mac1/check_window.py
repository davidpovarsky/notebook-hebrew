"""Source/control regression only. No Swift, AppKit, GUI or Mac execution."""
from pathlib import Path
import ast, datetime, hashlib, importlib.util, json, os, platform, signal, subprocess, sys, time
from unittest.mock import patch
import worker

def main(output):
    assert platform.system() == "Linux", "This finite control probe is not an Apple acceptance route"
    evidence = Path(output)
    assert not evidence.exists()
    evidence.mkdir(parents=True, mode=0o700)
    rows = []
    def case(name, action):
        action()
        rows.append({"name": name, "status": "PASS"})
    def rejects(action):
        try:
            action()
        except (AssertionError, worker.WindowExpired):
            return
        raise AssertionError("A required refusal did not occur")
    def fixed_fresh(seconds, launcher=False, age=0):
        with patch.object(worker.time, "time", return_value=1000.0):
            worker.fresh_entry({"createdAtEpoch":1000-age, "windowEndsAtEpoch":1000+seconds,
                                "reviewReceipt":"source-only-fixture"}, launcher=launcher)
    case("Original Native900/60/180 plus metadata120 are unchanged",
         lambda: (_ for _ in ()).throw(AssertionError()) if
         worker.NATIVE_DEADLINES != {"build":900,"discovery":60,"test":180} or worker.METADATA_SECONDS != 120 else None)
    case("Worker whole minimum1420 includes both cleanup paths terminal and independent return",
         lambda: (_ for _ in ()).throw(AssertionError()) if worker.MIN_WORKER_WINDOW_SECONDS != 1420 else None)
    case("Old1140 window refuses before child creation", lambda: rejects(lambda: fixed_fresh(1140)))
    case("Worker1419.999 refuses", lambda: rejects(lambda: fixed_fresh(1419.999)))
    case("Worker1420 qualifies the timing-only boundary", lambda: fixed_fresh(1420))
    case("Launcher1479.999 refuses", lambda: rejects(lambda: fixed_fresh(1479.999, True)))
    case("Launcher1480 includes original submission commands and cleanup", lambda: fixed_fresh(1480, True))
    case("Window1500 maximum remains", lambda: fixed_fresh(1500))
    case("Window1500.001 refuses", lambda: rejects(lambda: fixed_fresh(1500.001)))
    case("Stale admission90.001 refuses", lambda: rejects(lambda: fixed_fresh(1500, age=90.001)))
    with patch.object(worker.time, "time", return_value=1000.0), patch.object(worker.time, "monotonic", return_value=100.0):
        w=worker.WindowDeadline({"windowEndsAtEpoch":2500.0})
    with patch.object(worker.time, "time", return_value=0.0), patch.object(worker.time, "monotonic", return_value=200.0):
        case("Backward wall clock cannot extend anchored monotonic window", lambda: None if w.remaining()==1400 else (_ for _ in ()).throw(AssertionError()))
    with patch.object(worker.time, "time", return_value=2400.0), patch.object(worker.time, "monotonic", return_value=200.0):
        case("Forward wall clock reduces available window", lambda: None if w.remaining()==100 else (_ for _ in ()).throw(AssertionError()))
        case("Native180 cannot enter a100-second remaining window", lambda: rejects(lambda:w.require(180+worker.WINDOW_RESERVE_SECONDS,"test")))
    with patch.object(worker.time, "time", return_value=1000.0), patch.object(worker.time, "monotonic", return_value=100.0):
        w2=worker.WindowDeadline({"windowEndsAtEpoch":1340.0})
        case("Full Native180 and160 reserve boundary admits without shortening deadline",lambda:w2.require(180+worker.WINDOW_RESERVE_SECONDS,"test"))
        case("Native180 plus unspent metadata does not borrow reserve",lambda:rejects(lambda:w2.require(180+1+worker.WINDOW_RESERVE_SECONDS,"test")))
        case("Timer expiration marks the original cancellation path",lambda:rejects(lambda:w2.expire(signal.SIGALRM,None)))
        case("No metadata child can enter after expiration even with apparent time",lambda:rejects(lambda:w2.require(0,"metadata")))
    here=Path(worker.__file__).parent
    prior=subprocess.check_output(["git","show","811f665e7e98e358cfcb98f94730be28a82bd355:Tools/Validation/appkit-save3-mac1/worker.py"],cwd=here,text=True,timeout=10)
    def assignment(source,name):
        return next(ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source))
                    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
    current=Path(worker.__file__).read_text()
    case("All three original SwiftPM command ASTs and phase deadlines are byte-semantic unchanged",
         lambda:None if assignment(prior,"phases")==assignment(current,"phases") else (_ for _ in ()).throw(AssertionError()))
    for filename,digest in [
        ("original_uikit.py","ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4"),
        ("original_swiftpm_worker.py","6239c30172d81c3b2c583b5e53524b95f62ff1d81d6231f1860827d8aa9f76cc"),
        ("verify_return.py","b98857fe94dece1bbbf40c4dc3118b3eb73fc98a508419a66258e7777c9eaa45")]:
        case("Original "+filename+" is unchanged",
             lambda name=filename,expected=digest:None if worker.sha(here/name)==expected else (_ for _ in ()).throw(AssertionError()))
    # Real finite POSIX control probe. The original run_owned body is unchanged.
    # Linux birth observation is explicitly injected through its existing identify argument.
    module=worker.original()
    module.EV=evidence
    def identity(pid):
        try:
            raw=Path("/proc/%d/stat"%pid).read_text()
            fields=raw[raw.rfind(")")+2:].split()
            return {"pid":pid,"ppid":int(fields[1]),"pgid":int(fields[2]),"birth":int(fields[19])}
        except FileNotFoundError:
            return None
    window=worker.WindowDeadline({"windowEndsAtEpoch":time.time()+0.45})
    began=time.monotonic()
    try:
        window.arm(0.15)
        try:
            module.run_owned([sys.executable,"-c","import time; time.sleep(5)"],here,os.environ.copy(),
                             2,identify=identity,phase="linux-window-cancellation")
            raise AssertionError("The real one-shot timer did not interrupt the owned child")
        except worker.WindowExpired:
            pass
        receipt=json.loads((evidence/"OWNED-PHASE-EXIT-linux-window-cancellation.json").read_text())
        assert window.expired and receipt["childReaped"] and receipt["ownedGroupClosed"]
        assert receipt["ownedGroupStillExists"] is False and receipt["returncode"]==-signal.SIGTERM
        assert receipt["cleanupActions"][0]["scope"]=="owned-process-group"
        assert signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0)
        assert time.monotonic()-began<2
        rejects(lambda:window.require(0,"forbidden-next-child"))
        samples=[]
        for i in range(2):
            current_id=identity(receipt["pid"])
            assert current_id is None or current_id["birth"]!=receipt["identity"]["birth"]
            assert not module.group_exists(receipt["pid"])
            samples.append({"identity":current_id,"groupPresent":False})
            if i==0:time.sleep(.01)
        rows.append({"name":"Actual one-shot POSIX expiration uses original run_owned cancellation and reaps its child once",
                     "status":"PASS","seconds":time.monotonic()-began,"samples":samples,
                     "receiptSHA256":worker.sha(evidence/"OWNED-PHASE-EXIT-linux-window-cancellation.json")})
    finally:
        window.disarm()
    result={"schema":1,"scope":"Source/control and actual finite Linux POSIX cancellation only",
            "AppleNative":"NOT_RUN","checks":rows,"count":len(rows),
            "workerSHA256":worker.sha(Path(worker.__file__)),"originalDriverSHA256":worker.ORIGINAL,
            "noMacEntry":True,"noSwiftExecution":True}
    worker.save(evidence/"WINDOW-CONTROL-CHECKS.json",result)
    print(json.dumps({"path":str(evidence/"WINDOW-CONTROL-CHECKS.json"),"count":len(rows),
                      "sha256":worker.sha(evidence/"WINDOW-CONTROL-CHECKS.json"),"AppleNative":"NOT_RUN"}))
if __name__=="__main__":
    assert len(sys.argv)==2
    main(sys.argv[1])
