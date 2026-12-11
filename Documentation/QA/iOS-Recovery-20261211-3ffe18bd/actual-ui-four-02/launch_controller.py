from pathlib import Path
import os,json,hashlib,subprocess,datetime,time,traceback,socket
root=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0")
ev=root/"recovery-3ffe18bd/ios-ui-four-02"
source=root/"recovery-3ffe18bd/ios-qa-source-v3-ui02/ui4_continuation.py"
admission=ev/"ADMISSION.json"
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert hashlib.sha256(admission.read_bytes()).hexdigest()=="b47b1591dc732aa487a0cc28d0a2cca5a4783b777e5d35190f57026e3e9d7b72"
assert hashlib.sha256(source.read_bytes()).hexdigest()=="b5b7bc5ca65b0b634f5134a7bcc6ad31b18c8961e8ffa1af0d7156ebe7aa2299"
a=json.loads(admission.read_text())
assert a["planSHA256"]=="179d92a3ea9afbfe17c6c4d9eafd29c9286ac6216952b0784a45e19da83ae035"
for name in ["LAUNCH-INTENT.json","DISPATCH.json","PREFLIGHT.json","ui-RUN.json", "DEVICE-CREATE-DISPATCH.json","RESULT.json","LAUNCH-RESULT.json"]:
    assert not (ev/name).exists(),"Prior dispatch must be reconciled, never replayed: "+name
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(name,value):
    p=ev/name
    with p.open("x") as out:
        json.dump(value,out,indent=2);out.write("\n");out.flush();os.fsync(out.fileno())
    os.chown(p,501,20)
command=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1","/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer","/usr/bin/python3",str(source)]
identity={"at":now(),"owner":"/root/asana_quality_storage","sourceSHA":a["sourceSHA"],"admissionSHA256":hashlib.sha256(admission.read_bytes()).hexdigest(),"controllerSHA256":hashlib.sha256(source.read_bytes()).hexdigest(),"planSHA256":a["planSHA256"],"command":command,"cwd":str(root/"source"),"launcherPID":os.getpid(),"launcherPGID":os.getpgrp(),"rootReference":a["rootAdmissionReference"],"oneInvocationOnly":True}
write("LAUNCH-INTENT.json",identity)
(ev/"launch_controller.py").write_bytes(Path(__file__).read_bytes())
os.chown(ev/"launch_controller.py",501,20)
started=time.monotonic()
with (ev/"controller.log").open("xb") as log:
    os.chown(ev/"controller.log",501,20)
    child=subprocess.Popen(command,cwd=root/"source",stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    dispatch={**identity,"dispatchedAt":now(),"wrapperPID":child.pid,"wrapperPGID":child.pid,"budgetsReleased":False}
    write("DISPATCH.json",dispatch)
    print(json.dumps({"state":"DISPATCHED_ONCE","launcherPID":os.getpid(),"wrapperPID":child.pid,"wrapperPGID":child.pid,"dispatchPath":str(ev/"DISPATCH.json")}),flush=True)
    deadline=datetime.datetime.fromisoformat(a["absoluteDeadlineUTC"])
    remaining=(deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
    try:
        rc=child.wait(timeout=max(1,min(1500,remaining+5)))
        terminal={"state":"WRAPPER_TERMINAL","exitCode":rc,"wrapperPID":child.pid,"wrapperPGID":child.pid,"endedAt":now(),"elapsedSeconds":time.monotonic()-started,"budgetsReleased":False,"requiresExternalPhysicalClosure":True}
    except subprocess.TimeoutExpired:
        terminal={"state":"HANDOFF_REQUIRED_WRAPPER_TIMEOUT","exitCode":child.poll(),"wrapperPID":child.pid,"wrapperPGID":child.pid,"endedAt":now(),"elapsedSeconds":time.monotonic()-started,"budgetsReleased":False,"requiresExternalPhysicalClosure":True}
write("LAUNCH-RESULT.json",terminal)
print(json.dumps(terminal),flush=True)
