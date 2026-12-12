# Exact unchanged original GET-only observer; no validation/upload command is called.
from pathlib import Path
import os,sys,json,hashlib,subprocess,socket,time,datetime,shutil
from finite_observer import bounded_timeout,terminate_owned,memory_observation
p,a=map(Path,sys.argv[1:3]);plan=json.loads(p.read_bytes());ad=json.loads(a.read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(p)==ad["planSHA256"] and sha(__file__)==plan["controllerSHA256"]
assert os.getuid()==501 and socket.gethostname()==plan["hostname"]
assert ad["rootAllocationConfirmed"] is True and ad["rootAdmissionReference"] and ad["sourceSHA"]==plan["sourceSHA"]
remaining=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()-time.time()
assert 20<remaining<=120
hard_end=time.monotonic()+remaining;end=hard_end-20
src=Path(plan["sourcePath"]);ev=Path(plan["evidencePath"]);assert not os.path.lexists(ev)
assert sha(src/"Tools/Release/Notebook/observe_release_build.py")==plan["originalObserverSHA256"]
assert sha(src/"Tools/Release/Notebook/release_config.py")==plan["releaseConfigSHA256"]
assert sha(src/"Config/Shared.xcconfig")==plan["sharedConfigSHA256"]
assert plan["sourceStageReceiptSHA256"] and sha(plan["sourceStageReceiptPath"])==plan["sourceStageReceiptSHA256"]
assert plan["sourceStageClosureSHA256"] and sha(plan["sourceStageClosurePath"])==plan["sourceStageClosureSHA256"]
def read(argv):
 q=subprocess.run(argv,capture_output=True,text=True,timeout=bounded_timeout(end,5))
 assert q.returncode==0,q.stderr[-500:];return q.stdout.strip()
assert read(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"])==plan["sourceSHA"]
assert not read(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])
mem=memory_observation(time.monotonic()+6);capacity=int(read(["/usr/sbin/sysctl","-n","hw.memsize"]))
assert mem["available"] and mem["pressure"]<4
assert capacity*mem["freePercent"]/100>=plan["ownRAMForecastBytes"]+2147483648+ad["peerAdditionalRAMBytes"]
assert shutil.disk_usage(src).free>=plan["newDiskForecastBytes"]+4294967296+ad["peerAdditionalBudgetBytes"]
ev.mkdir(parents=True);proc=None
r={"sourceSHA":plan["sourceSHA"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"outcome":"FAILED","readOnlyGET":True,"validated":False,"uploaded":False,"noEnvironmentValuesRecorded":True}
try:
 with (ev/"stdout.json").open("wb") as out,(ev/"stderr.log").open("wb") as err:
  allowance=bounded_timeout(end,90)
  proc=subprocess.Popen(plan["command"],cwd=src,stdout=out,stderr=err,start_new_session=True)
  r.update(commandPID=proc.pid,commandPGID=proc.pid)
  (ev/"ENTRY.json").write_text(json.dumps(r,indent=2)+"\n")
  proc.wait(timeout=bounded_timeout(end,allowance))
 assert proc.returncode==0,{"exit":proc.returncode}
 observation=json.loads((ev/"stdout.json").read_bytes())
 assert observation["sourceSHA"]==plan["sourceSHA"] and observation["appId"]=="6840483652"
 assert isinstance(observation["builds"],list) and isinstance(observation["uploads"],list)
 r.update(outcome="PASS" if not observation["builds"] and not observation["uploads"] else "EXISTING_BUILD_OR_UPLOAD_STOP",observation=observation,observationPath=str(ev/"stdout.json"),observationSHA256=sha(ev/"stdout.json"),originalExitCode=proc.returncode)
except BaseException as exc:
 if proc is not None and proc.poll() is None:terminate_owned(proc,proc.pid,hard_end)
 r.update(error=type(exc).__name__+": "+str(exc),availabilityNotEstablished=True)
finally:
 r.update(endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),physicalClosureRequired=True,budgetsReleased=False)
 (ev/"RESULT.json").write_text(json.dumps(r,indent=2)+"\n")
 print(json.dumps({"outcome":r["outcome"],"result":str(ev/"RESULT.json"),"sha256":sha(ev/"RESULT.json"),"physicalClosureRequired":True}),flush=True)
sys.exit(0 if r["outcome"]=="PASS" else 1)
