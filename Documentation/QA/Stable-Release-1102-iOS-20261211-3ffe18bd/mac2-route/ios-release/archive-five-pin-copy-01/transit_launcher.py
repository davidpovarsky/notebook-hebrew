"""Original finite 6c01 Aqua outer; diagnostics go to stderr to preserve the source stream."""
from pathlib import Path
import datetime as dt,hashlib,json,os,signal,subprocess,sys,time
p,a=map(Path,sys.argv[1:3]);assert os.getuid()==0
plan=json.loads(p.read_text());ad=json.loads(a.read_text())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert ad["rootAllocationConfirmed"] is True and ad["planSHA256"]==sha(p)
controller=p.parent/plan["controllerFile"]
assert sha(controller)==plan["controllerSHA256"] and sha(p.parent/"finite_observer.py")==plan["observerSHA256"]
end=dt.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
remaining=end-time.time();assert 20<remaining<=120
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer","/usr/bin/python3",str(controller),str(p),str(a)]
assert end-time.time()>20
proc=subprocess.Popen(argv,start_new_session=True)
print(json.dumps({"phase":"REMOTE_LAUNCHER","at":dt.datetime.now(dt.timezone.utc).isoformat(),"launcherPID":os.getpid(),"launcherPGID":os.getpgrp(),"childPID":proc.pid,"childPGID":proc.pid,"role":ad["role"]}),file=sys.stderr,flush=True)
timeout=False
try:proc.wait(timeout=max(.01,end-time.time()-15))
except subprocess.TimeoutExpired:
 timeout=True
 for sig,cap in [(signal.SIGTERM,5),(signal.SIGKILL,5)]:
  if proc.poll() is not None:break
  try:os.killpg(proc.pid,sig)
  except ProcessLookupError:pass
  try:proc.wait(timeout=max(.01,min(cap,end-time.time())))
  except subprocess.TimeoutExpired:pass
print(json.dumps({"phase":"REMOTE_LAUNCHER_TERMINAL","endedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"childExitCode":proc.poll(),"outerDeadlineExceeded":timeout,"externalPhysicalClosureRequired":True,"budgetsReleased":False}),file=sys.stderr,flush=True)
if timeout:sys.exit(124)
code=proc.returncode
sys.exit(code if code>=0 else 128-code)
