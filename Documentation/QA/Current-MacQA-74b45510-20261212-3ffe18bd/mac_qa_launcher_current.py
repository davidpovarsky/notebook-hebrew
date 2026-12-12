"""Root supervisor; launches only the hash-bound source-bound full-app Mac QA controller in normal m1 Aqua."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
sys.dont_write_bytecode=True
from process_identity import process_identity

p,a=map(Path,sys.argv[1:3])
assert os.getuid()==0
if os.getpid()!=os.getpgrp():os.setsid()
plan=json.loads(p.read_text()); admission=json.loads(a.read_text())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert admission["rootAllocationConfirmed"] is True and admission["runtimeAdmission"] is True
assert plan["runtimeAdmission"] is True and plan["state"]=="READY_ACTUAL_SOURCE_AND_MANAGED_PLAN_BOUND"
assert plan["sourceSHA"]==admission["sourceSHA"]=="74b455109a29949f260d3c1af485daa194cd7637"
assert plan["owner"]==admission["owner"]=="/root/apple_notes_sync"
assert admission["rootAdmissionReference"]
assert os.uname().nodename==plan["hostname"]
assert admission["planSHA256"]==sha(p)
controller=p.parent/plan["controllerFile"]
assert sha(controller)==plan["controllerSHA256"]
assert sha(p.parent/"finite_observer.py")==plan["observerSHA256"]
assert sha(p.parent/"process_identity.py")==plan["identitySHA256"]
assert sha(Path(__file__))==plan["launcherSHA256"]
end=dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])
remaining=(end-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert 60<remaining<=1560
assert (end-dt.datetime.fromisoformat(admission["at"])).total_seconds()==1560
assert dt.datetime.fromisoformat(admission["at"])<=dt.datetime.now(dt.timezone.utc)<=dt.datetime.fromisoformat(admission["startByUTC"])
ev=Path(plan["evidenceRoot"]);assert ev.is_dir()
assert not (ev/"LAUNCHER-ENTRY.json").exists() and not (ev/"LAUNCHER-RETURN.json").exists()
identity=process_identity(os.getpid());assert identity and identity["pid"]==identity["pgid"]
print(json.dumps({"phase":"NEW_MAC_QA_LAUNCHER_ENTRY","at":dt.datetime.now(dt.timezone.utc).isoformat(),"identity":identity,"planSHA256":sha(p),"sourceSHA":plan["sourceSHA"],"budgetsReleased":False}),flush=True)
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env",
      "PYTHONDONTWRITEBYTECODE=1","DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer",
      "/usr/bin/python3",str(controller),str(p),str(a)]
proc=None;timeout=False;failure=None;returned=None
try:
    proc=subprocess.Popen(argv,start_new_session=True)
    entry={"at":dt.datetime.now(dt.timezone.utc).isoformat(),"identity":identity,"launcherPID":os.getpid(),"childPID":proc.pid,"childPGID":proc.pid,"argv":argv,"sourceSHA":plan["sourceSHA"],"planSHA256":sha(p)}
    print(json.dumps(entry),flush=True)
    pending=ev/".LAUNCHER-ENTRY.pending.json"
    with pending.open("x") as out:
        out.write(json.dumps(entry,indent=2)+"\n");out.flush();os.fchown(out.fileno(),501,20);os.fsync(out.fileno())
    os.link(pending,ev/"LAUNCHER-ENTRY.json")
    pending.unlink()
    directory_fd=os.open(ev,os.O_RDONLY)
    try:os.fsync(directory_fd)
    finally:os.close(directory_fd)
    proc.wait(timeout=max(0,(end-dt.datetime.now(dt.timezone.utc)).total_seconds()-15))
except subprocess.TimeoutExpired:
    timeout=True
except BaseException as exc:
    failure={"type":type(exc).__name__,"detail":str(exc)[:1000]}
finally:
    if proc is not None and proc.poll() is None:
        for sig,cap in [(signal.SIGTERM,5),(signal.SIGKILL,5)]:
            if proc.poll() is not None:break
            left=(end-dt.datetime.now(dt.timezone.utc)).total_seconds()
            if left<=0:break
            try:os.killpg(proc.pid,sig)
            except ProcessLookupError:pass
            try:proc.wait(timeout=min(cap,left))
            except subprocess.TimeoutExpired:pass
    returned={"endedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"identity":identity,"childPID":None if proc is None else proc.pid,"childPGID":None if proc is None else proc.pid,"childExitCode":None if proc is None else proc.poll(),"outerDeadlineExceeded":timeout,"error":failure,"externalPhysicalClosureRequired":True,"budgetsReleased":False,"sourceSHA":plan["sourceSHA"],"planSHA256":sha(p)}
    try:
        with (ev/"LAUNCHER-RETURN.json").open("x") as out:
            out.write(json.dumps(returned,indent=2)+"\n");out.flush();os.fsync(out.fileno())
        os.chown(ev/"LAUNCHER-RETURN.json",501,20)
    except BaseException as exc:
        returned["returnPersistenceError"]={"type":type(exc).__name__,"detail":str(exc)[:1000]}
    print(json.dumps(returned),flush=True)
if timeout:sys.exit(124)
if failure or returned.get("returnPersistenceError") or proc is None or proc.poll() is None:sys.exit(1)
code=proc.returncode
sys.exit(code if code>=0 else 128-code)
