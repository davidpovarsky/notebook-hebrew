from pathlib import Path
import os,json,hashlib,subprocess,datetime,time,socket,sys
mode="ROOT_FILL_CALLBACK_MODE"
admission_sha="ROOT_FILL_FRESH_ADMISSION_SHA256"
assert mode in ("bft","native")
stage=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/control-callback-mac1-01/callback-qualification")
source=stage/"callback_recovery.py"
plan_path=stage/("PLAN.callback-"+mode+".execution.json")
expected_plans={"bft":"f4d35a2d48f295eab90f1963698dc237f913cbc62d964f08141f374133624161","native":"5bd2b26d6c56570d1f5a81a6824578827bcce648b6baa3621aa602c9f033b5c1"}
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert hashlib.sha256(source.read_bytes()).hexdigest()=="80faae3bdab31b2275627916a4851efd7db3e02d2b489045e1c60a5d1b4f4678"
assert hashlib.sha256(plan_path.read_bytes()).hexdigest()==expected_plans[mode]
plan=json.loads(plan_path.read_text());ev=Path(plan["evidenceRoot"]);admission=ev/"ADMISSION.json"
assert hashlib.sha256(admission.read_bytes()).hexdigest()==admission_sha
a=json.loads(admission.read_text())
assert a["planSHA256"]==expected_plans[mode] and a["phase"]=="callback-"+mode
assert a["rootAllocationConfirmed"] is True
if mode=="native":assert a["rootNativeGranted"] is True
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
absolute=datetime.datetime.fromisoformat(a["absoluteDeadlineUTC"])
current=datetime.datetime.now(datetime.timezone.utc)
assert 0<=(current-datetime.datetime.fromisoformat(a["at"])).total_seconds()<=300
assert plan["closureReserveSeconds"]<(absolute-current).total_seconds()<=plan["wallSeconds"]
for name in ["LAUNCH-INTENT.json","DISPATCH.json","PREFLIGHT.json","BUILD-RUN.json","TEST-RUN.json","RESULT.json","LAUNCH-RESULT.json"]:
    assert not (ev/name).exists(),"Prior invocation requires reconciliation: "+name
def write(name,value):
    p=ev/name
    with p.open("x") as out:json.dump(value,out,indent=2);out.write("\n");out.flush();os.fsync(out.fileno())
    os.chown(p,501,20)
cwd="/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/source/Packages/NotebookKit"
command=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1","/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer","/usr/bin/python3",str(source),mode]
identity={"at":now(),"owner":"/root/asana_quality_storage","phase":a["phase"],"sourceSHA":a["sourceSHA"],"admissionSHA256":admission_sha,"controllerSHA256":hashlib.sha256(source.read_bytes()).hexdigest(),"planSHA256":a["planSHA256"],"command":command,"cwd":cwd,"launcherPID":os.getpid(),"launcherPGID":os.getpgrp(),"rootReference":a["rootAdmissionReference"],"oneInvocationOnly":True,"noAutomaticSuccessor":True}
write("LAUNCH-INTENT.json",identity)
(ev/"launch_controller.py").write_bytes(Path(__file__).read_bytes());os.chown(ev/"launch_controller.py",501,20)
started=time.monotonic()
with (ev/"controller.log").open("xb") as log:
    os.chown(ev/"controller.log",501,20)
    assert (absolute-datetime.datetime.now(datetime.timezone.utc)).total_seconds()>plan["closureReserveSeconds"]
    child=subprocess.Popen(command,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    write("DISPATCH.json",{**identity,"dispatchedAt":now(),"wrapperPID":child.pid,"wrapperPGID":child.pid,"budgetsReleased":False})
    print(json.dumps({"state":"DISPATCHED_ONCE","phase":a["phase"],"wrapperPID":child.pid,"wrapperPGID":child.pid}),flush=True)
    remaining=(absolute-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
    try:
        rc=child.wait(timeout=max(1,min(plan["wallSeconds"],remaining+5)))
        terminal={"state":"WRAPPER_TERMINAL","exitCode":rc}
    except subprocess.TimeoutExpired:
        terminal={"state":"HANDOFF_REQUIRED_WRAPPER_TIMEOUT","exitCode":child.poll()}
terminal.update(wrapperPID=child.pid,wrapperPGID=child.pid,endedAt=now(),elapsedSeconds=time.monotonic()-started,budgetsReleased=False,requiresExternalPhysicalClosure=True)
write("LAUNCH-RESULT.json",terminal);print(json.dumps(terminal),flush=True)

if terminal["state"] == "WRAPPER_TERMINAL":
    code = terminal["exitCode"]
    sys.exit(code if code >= 0 else 128 - code)
sys.exit(124)
