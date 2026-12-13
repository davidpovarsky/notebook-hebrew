"""Original6c01 supervisor; only the argv binding changes for the exact ef97 read worker."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

p,a=map(Path,sys.argv[1:3])
assert os.getuid()==0
plan=json.loads(p.read_text()); admission=json.loads(a.read_text())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert admission["rootAllocationConfirmed"] is True
assert admission["planSHA256"]==sha(p)
controller=p.parent/plan["controllerFile"]
assert sha(controller)==plan["controllerSHA256"]
assert sha(p.parent/"finite_observer.py")==plan["observerSHA256"]
end=dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])
remaining=(end-dt.datetime.now(dt.timezone.utc)).total_seconds()
assert 20<remaining<=120
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env",
      "PYTHONDONTWRITEBYTECODE=1","DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer",
      "/usr/bin/python3",str(controller),str(p.parent/"INPUTS.json"),str(p),str(a),sha(a)]
proc=subprocess.Popen(argv,start_new_session=True)
print(json.dumps({"at":dt.datetime.now(dt.timezone.utc).isoformat(),"launcherPID":os.getpid(),
                  "childPID":proc.pid,"childPGID":proc.pid,"argv":argv}),flush=True)
timeout=False
try:
    proc.wait(timeout=max(0,remaining-15))
except subprocess.TimeoutExpired:
    timeout=True
    for sig,wait in [(signal.SIGTERM,5),(signal.SIGKILL,5)]:
        if proc.poll() is not None:break
        try:os.killpg(proc.pid,sig)
        except ProcessLookupError:pass
        try:proc.wait(timeout=wait)
        except subprocess.TimeoutExpired:pass
print(json.dumps({"endedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"childExitCode":proc.poll(),
                  "outerDeadlineExceeded":timeout,"externalPhysicalClosureRequired":True,
                  "budgetsReleased":False}),flush=True)
if timeout:sys.exit(124)
code=proc.returncode
sys.exit(code if code>=0 else 128-code)
