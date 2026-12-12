#!/usr/bin/env python3
"""One no-prompt permission observation; no Notes event, launch, write, or successor."""
import argparse,datetime,hashlib,json,os,pathlib,socket,subprocess,sys,time,uuid
JXA_SHA256='fbe496070cc7f0020c95e5d1e971bf170240ff96daa013763fc4409dcf0ef648'
def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(data):
    return hashlib.sha256(data).hexdigest()
def record(path, value):
    assert not os.path.lexists(path), "Existing evidence must be retained: " + str(path)
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    parent_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(parent_fd)
    finally:
        os.close(parent_fd)
parser=argparse.ArgumentParser()
parser.add_argument("--fixtures",type=pathlib.Path,required=True)
parser.add_argument("--evidence",type=pathlib.Path,required=True)
parser.add_argument("--deadline-utc",required=True)
parser.add_argument("--admission",type=pathlib.Path,required=True)
parser.add_argument("--admission-sha256",required=True)
args=parser.parse_args()
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert os.getuid()==os.geteuid()==501 and os.stat("/dev/console").st_uid==501
started=datetime.datetime.now(datetime.timezone.utc)
deadline=datetime.datetime.fromisoformat(args.deadline_utc)
assert deadline.tzinfo is not None and 32<(deadline-started).total_seconds()<=120
stop=time.monotonic()+(deadline-started).total_seconds()
def left():return stop-time.monotonic()
raw_ad=args.admission.read_bytes();assert digest(raw_ad)==args.admission_sha256
ad=json.loads(raw_ad)
assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-permission-preflight" and ad["rootAdmissionReference"]
assert ad["permissionReadOnly"] is True and ad["automaticSuccessor"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["notesEventsMax"]==0 and ad["notesWritesMax"]==0
root=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c")
assert args.fixtures==root/"inputs" and args.evidence==root/"permission-preflight-01"/"caller"
assert pathlib.Path(__file__).resolve()==root/"permission-preflight-control-01"/"permission_preflight.py"
assert all(not p.is_symlink() for p in (args.fixtures,*args.fixtures.parents))
expected={"synthetic_notes.py":"8d128b664b5e8b3c7e1f89d1d848c4f5e88cefcb4356e994e016c4288d9faace","native-notes.applescript":"06bb217c042b563156c7eac009e347e24d04977ff15b8e2164ed19c8eed89ab2","FIXTURE-MANIFEST.json":"4e261c35e4792f8707da58f643000d250dccac7ea185b0289143d7d5989ba65b"}
before={}
for name,expected_hash in expected.items():
    p=args.fixtures/name;assert not p.is_symlink();before[name]=digest(p.read_bytes());assert before[name]==expected_hash
script=pathlib.Path(__file__).with_name("permission-preflight.js")
assert not script.is_symlink() and digest(script.read_bytes())==JXA_SHA256
assert not os.path.lexists(args.evidence) and args.evidence.parent.is_dir()
args.evidence.mkdir(mode=0o755)
nonce=uuid.uuid4().hex
cmd=["/usr/bin/osascript","-l","JavaScript",str(script),nonce,str(os.getpid())]
entry={"schema":"NotebookPermissionCallerEntry.v1","atUTC":stamp(),"deadlineUTC":deadline.isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"uid":os.getuid(),"euid":os.geteuid(),"pythonInvocationPath":"/usr/bin/python3","pythonResolvedExecutable":sys.executable,"osascriptPath":"/usr/bin/osascript","osascriptSHA256":digest(pathlib.Path("/usr/bin/osascript").read_bytes()),"nonce":nonce,"argv":cmd,"producerInputs":before,"jxaSHA256":JXA_SHA256,"admissionSHA256":args.admission_sha256,"maximumPermissionCallAttempts":1,"maximumNotesEvents":0,"maximumNotesWrites":0}
record(args.evidence/"ENTRY.json",entry)
record(args.evidence/"CALL-INTENT.json",{"atUTC":stamp(),"argv":cmd,"notesWrite":False,"permissionOnly":True,"askUserIfNeeded":False})
p=None
out={"schema":"NotebookPermissionCallerResult.v1","outcome":"BLOCKED_UNKNOWN","permissionGrantedAtCheck":False,"atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"nativeChild":None,"nativeResult":None,"notesEvents":0,"notesWrites":0,"automaticSuccessor":False,"retry":False,"nonce":nonce}
try:
    assert left()>=32
    # Inherit the original parent's owned process group, as synthetic_notes.py does.
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    child={"pid":p.pid,"pgid":os.getpgid(p.pid)}
    assert child["pgid"]==os.getpgrp()
    out["nativeChild"]=child
    record(args.evidence/"CALL-CHILD.json",dict(child,atUTC=stamp()))
    try:stdout,stderr=p.communicate(timeout=min(25,left()-7))
    except subprocess.TimeoutExpired:
        out["outcome"]="BLOCKED_PERMISSION_TIMEOUT"
        p.terminate()
        try:stdout,stderr=p.communicate(timeout=min(1,max(.1,left())))
        except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate(timeout=min(1,max(.1,left())))
        raise RuntimeError("Permission API did not return within 25 seconds")
    assert len(stdout)<=32768 and len(stderr)<=32768,"Bounded permission output exceeded"
    out["childExitCode"]=p.returncode
    record(args.evidence/"CALL-RESULT.json",{"atUTC":stamp(),"pid":p.pid,"pgid":child["pgid"],"exit":p.returncode,"stdout":stdout.decode("utf-8","replace"),"stderr":stderr.decode("utf-8","replace")})
    assert p.returncode==0
    native=json.loads(stdout.decode("utf-8"))
    assert native["schema"]=="NotebookNotesPermissionPreflight.v1" and native["nonce"]==nonce
    assert native["askUserIfNeeded"] is False and native["notesEventsSent"]==native["notesWrites"]==0
    assert native["targetBundleID"]=="com.apple.Notes" and native["nativePermissionCallAttempts"] in (0,1)
    identity=native["caller"]
    assert identity is not None and identity["pid"]==p.pid and identity["ppid"]==os.getpid() and identity["uid"]==identity["euid"]==501 and identity["pgid"]==child["pgid"]
    out["nativeResult"]=native
    permitted=native["outcome"]=="PERMITTED_AT_CHECK" and native["permissionGrantedAtCheck"] is True and native["permissionCheckReturned"] is True and native["rawOSStatus"]==0 and native["before"]==native["after"] and native["before"]["count"]==1
    out.update(outcome="PERMITTED_AT_CHECK" if permitted else (native["outcome"] if native["outcome"].startswith("BLOCKED_") else "BLOCKED_UNKNOWN"),permissionGrantedAtCheck=permitted)
except Exception as error:
    out.update(error=type(error).__name__+": "+str(error)[:2000],permissionGrantedAtCheck=False)
finally:
    if p is not None and p.poll() is None:
        p.terminate()
        try:p.wait(timeout=min(1,max(.1,left())))
        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=min(1,max(.1,left())))
after={name:digest((args.fixtures/name).read_bytes()) for name in expected}
assert after==before and digest(script.read_bytes())==JXA_SHA256
assert left()>0
out.update(atUTC=stamp(),producerInputsUnchanged=True,childExitCode=p.returncode if p is not None else None,elapsedSeconds=(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds(),independentPhysicalClosureRequired=True)
record(args.evidence/"RESULT.json",out)
print(json.dumps(out,ensure_ascii=False),flush=True)
# A denied/unknown permission observation is a completed read, not permission to proceed.
sys.exit(0)
