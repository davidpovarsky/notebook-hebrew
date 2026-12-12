#!/usr/bin/env python3
"""NEW read-only reconciliation: fresh nonprompting check, then one exact corrected-script inspect-folder."""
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
assert deadline.tzinfo is not None and 34<(deadline-started).total_seconds()<=120
stop=time.monotonic()+(deadline-started).total_seconds()
def left():return stop-time.monotonic()
raw_ad=args.admission.read_bytes();assert digest(raw_ad)==args.admission_sha256
ad=json.loads(raw_ad)
root=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c")
Q=root/"folder-reconcile-control-01";J=root/"rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c"
assert pathlib.Path(__file__).resolve()==Q/"inspect_folder_entry.py"
assert args.admission==Q/"ADMISSION.actual.json"
plan=json.loads((Q/"PLAN.actual.json").read_bytes())
assert digest(json.dumps(plan,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())==ad["planCanonicalSHA256"]
assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-inspect-folder-reconciliation" and ad["rootAdmissionReference"]
assert ad["mode"]=="inspect-folder" and ad["automaticSuccessor"] is False and ad["automaticRetry"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["nativeCallsMax"]==3 and ad["notesWritesMax"]==0
assert ad["canonicalJournal"]==str(J)==plan["canonicalJournal"]
assert ad["explicitAccountID"]==plan["explicitAccountID"] and ad["accountResultSHA256"]==plan["accountReceipts"]["result"]["sha256"]
assert ad["expectedTarget"]==plan["expectedTarget"]
assert args.fixtures==root/"inputs" and args.evidence==root/"folder-reconcile-01"/"caller"
assert all(not p.is_symlink() for p in (args.fixtures,*args.fixtures.parents))
expected=plan["producerInputHashes"]
before={}
for name,expected_hash in expected.items():
    p=args.fixtures/name;assert not p.is_symlink();before[name]=digest(p.read_bytes());assert before[name]==expected_hash
script=Q/"permission-preflight.js"
assert not script.is_symlink() and digest(script.read_bytes())==JXA_SHA256
assert not os.path.lexists(args.evidence) and args.evidence.parent.is_dir()
args.evidence.mkdir(mode=0o755)
nonce=uuid.uuid4().hex
cmd=["/usr/bin/osascript","-l","JavaScript",str(script),nonce,str(os.getpid())]
entry={"schema":"NotebookFolderReconcileEntry.v1","atUTC":stamp(),"deadlineUTC":deadline.isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"uid":os.getuid(),"euid":os.geteuid(),"pythonInvocationPath":"/usr/bin/python3","pythonResolvedExecutable":sys.executable,"osascriptPath":"/usr/bin/osascript","osascriptSHA256":digest(pathlib.Path("/usr/bin/osascript").read_bytes()),"nonce":nonce,"argv":cmd,"producerInputs":before,"jxaSHA256":JXA_SHA256,"admissionSHA256":args.admission_sha256,"canonicalJournal":str(J),"explicitAccountID":plan["explicitAccountID"],"expectedTarget":plan["expectedTarget"],"maximumNativeCalls":3,"maximumNotesWrites":0,"inspectionChildPIDRecorded":True,"inspectionChildInheritsPG":True}
record(args.evidence/"ENTRY.json",entry)
corrected=Q/"native-notes.corrected.applescript"
p=None
out={"schema":"NotebookFolderReconcilePermissionResult.v1","outcome":"REFUSED_BEFORE_INSPECTION","permissionGrantedAtCheck":False,"atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"nativeChild":None,"nativeResult":None,"notesEvents":0,"notesWrites":0,"producerInvoked":False,"automaticSuccessor":False,"retry":False,"nonce":nonce}
try:
    assert J.is_dir() and not J.is_symlink() and J.stat().st_uid==501 and J.stat().st_gid==20
    assert sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"])
    for name,want in plan["priorJournalFiles"].items():
        path=J/name;assert not path.is_symlink();raw=path.read_bytes();assert len(raw)==want["bytes"] and digest(raw)==want["sha256"]
    assert not os.path.lexists(J/"folder-main-RESULT.json")
    assert not corrected.is_symlink() and digest(corrected.read_bytes())==plan["controls"]["native-notes.corrected.applescript"]
    record(args.evidence/"PERMISSION-CALL-INTENT.json",{"atUTC":stamp(),"argv":cmd,"notesWrite":False,"askUserIfNeeded":False})
    assert left()>=34
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    child={"pid":p.pid,"pgid":os.getpgid(p.pid)}
    assert child["pgid"]==os.getpgrp()
    out["nativeChild"]=child
    record(args.evidence/"PERMISSION-CALL-CHILD.json",dict(child,atUTC=stamp()))
    try:stdout,stderr=p.communicate(timeout=min(25,left()-7))
    except subprocess.TimeoutExpired:
        p.terminate()
        try:stdout,stderr=p.communicate(timeout=min(1,max(.1,left())))
        except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate(timeout=min(1,max(.1,left())))
        raise RuntimeError("Nonprompting permission check did not return within 25 seconds")
    assert len(stdout)<=32768 and len(stderr)<=32768,"Bounded permission output exceeded"
    out["childExitCode"]=p.returncode
    record(args.evidence/"PERMISSION-CALL-RESULT.json",{"atUTC":stamp(),"pid":p.pid,"pgid":child["pgid"],"exit":p.returncode,"stdout":stdout.decode("utf-8","replace"),"stderr":stderr.decode("utf-8","replace")})
    assert p.returncode==0
    native=json.loads(stdout.decode("utf-8"))
    assert native["schema"]=="NotebookNotesPermissionPreflight.v1" and native["nonce"]==nonce
    assert native["askUserIfNeeded"] is False and native["notesEventsSent"]==native["notesWrites"]==0
    assert native["targetBundleID"]=="com.apple.Notes" and native["nativePermissionCallAttempts"] in (0,1)
    identity=native["caller"]
    assert identity is not None and identity["pid"]==p.pid and identity["ppid"]==os.getpid() and identity["uid"]==identity["euid"]==501 and identity["pgid"]==child["pgid"]
    out["nativeResult"]=native
    permitted=native["outcome"]=="PERMITTED_AT_CHECK" and native["permissionGrantedAtCheck"] is True and native["permissionCheckReturned"] is True and native["nativePermissionCallAttempts"]==1 and native["rawOSStatus"]==0 and native["before"]==native["after"] and native["before"]["count"]==1 and native["before"]["instance"]==plan["expectedTarget"]
    out.update(outcome="PERMITTED_AT_CHECK" if permitted else "REFUSED_BEFORE_INSPECTION",permissionGrantedAtCheck=permitted)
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
out.update(atUTC=stamp(),producerInputsUnchanged=True,childExitCode=p.returncode if p is not None else None,elapsedSeconds=(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds())
record(args.evidence/"PERMISSION-RESULT.json",out)
result={"schema":"NotebookFolderReconcileCallerResult.v1","outcome":"BLOCKED_UNKNOWN","atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"permissionGrantedAtCheck":out["permissionGrantedAtCheck"],"permissionResult":out,"readChild":None,"readCommandAttempts":0,"readNativeExitCode":None,"folderMultiplicity":"unknown","folderID":None,"noteCount":None,"explicitAccountID":plan["explicitAccountID"],"folderName":plan["folderName"],"canonicalJournal":str(J),"priorWriteResultSHA256":plan["priorWriteReceipts"]["result"]["sha256"],"notesWrites":0,"notesLowLevelAppleEventCount":None,"correctedScriptSHA256":plan["controls"]["native-notes.corrected.applescript"],"priorIntentRetained":True,"priorIntentDisposition":"RETAINED_NO_RETRY_AUTHORITY","automaticRetry":False,"automaticSuccessor":False}
ip=None
if out["permissionGrantedAtCheck"] is True:
    argv=["/usr/bin/osascript",str(corrected),"inspect-folder",plan["explicitAccountID"],plan["folderName"],""]
    try:
        assert left()>=34
        record(args.evidence/"INSPECT-CALL-INTENT.json",{"atUTC":stamp(),"argv":argv,"notesWrites":0,"highLevelReadCommand":"inspect-folder","scriptSHA256":result["correctedScriptSHA256"],"priorIntentRetained":True})
        assert left()>=32
        result["readCommandAttempts"]=1
        ip=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        child={"pid":ip.pid,"pgid":os.getpgid(ip.pid)}
        assert child["pgid"]==os.getpgrp();result["readChild"]=child
        record(args.evidence/"INSPECT-CALL-CHILD.json",dict(child,atUTC=stamp()))
        try:stdout,stderr=ip.communicate(timeout=min(32,left()))
        except subprocess.TimeoutExpired:
            ip.terminate()
            try:stdout,stderr=ip.communicate(timeout=min(1,max(.1,left())))
            except subprocess.TimeoutExpired:ip.kill();stdout,stderr=ip.communicate(timeout=min(1,max(.1,left())))
            raise RuntimeError("Read-only inspect-folder did not return within the original32-second subprocess allowance")
        assert len(stdout)<=32768 and len(stderr)<=32768,"Bounded inspect output exceeded"
        result["readNativeExitCode"]=ip.returncode
        record(args.evidence/"INSPECT-CALL-RESULT.json",{"atUTC":stamp(),"pid":ip.pid,"pgid":child["pgid"],"exit":ip.returncode,"stdout":stdout.decode("utf-8","replace"),"stderr":stderr.decode("utf-8","replace")})
        if ip.returncode==0:
            parts=stdout.decode("utf-8").rstrip("\n").split("\t")
            assert len(parts)==3 and parts[1]==plan["explicitAccountID"] and parts[2].isdigit()
            count=int(parts[2]);assert count>=0 and parts[0]
            if parts[0]=="NOT_FOUND":
                assert count==0
                result.update(outcome="OBSERVED_EXACT_FOLDER_ABSENT",folderMultiplicity="zero",noteCount=0,correctedScriptCompiledAtRead=True)
            else:
                result.update(outcome="OBSERVED_ONE_EXACT_FOLDER",folderMultiplicity="one",folderID=parts[0],noteCount=count,correctedScriptCompiledAtRead=True)
        elif "Synthetic folder is ambiguous" in stderr.decode("utf-8","replace") and "(1701)" in stderr.decode("utf-8","replace"):
            result.update(outcome="OBSERVED_EXACT_FOLDER_AMBIGUOUS",folderMultiplicity="ambiguous",correctedScriptCompiledAtRead=True)
        else:
            result.update(outcome="BLOCKED_NATIVE_INSPECT_ERROR",nativeError=stderr.decode("utf-8","replace")[:2000],correctedScriptCompiledAtRead=False)
    except Exception as error:
        result.update(outcome="BLOCKED_UNKNOWN",error=type(error).__name__+": "+str(error)[:2000],folderMultiplicity="unknown",folderID=None,noteCount=None)
    finally:
        if ip is not None and ip.poll() is None:
            ip.terminate()
            try:ip.wait(timeout=min(1,max(.1,left())))
            except subprocess.TimeoutExpired:ip.kill();ip.wait(timeout=min(1,max(.1,left())))
else:result["outcome"]="BLOCKED_PERMISSION"
assert {name:digest((args.fixtures/name).read_bytes()) for name in expected}==before
assert digest(script.read_bytes())==JXA_SHA256 and digest(corrected.read_bytes())==plan["controls"]["native-notes.corrected.applescript"]
assert sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"])
for name,want in plan["priorJournalFiles"].items():
    path=J/name;assert not path.is_symlink();raw=path.read_bytes();assert len(raw)==want["bytes"] and digest(raw)==want["sha256"]
assert left()>0
result.update(atUTC=stamp(),originalInputsUnchanged=True,priorJournalUnchanged=True,readNativeExitCode=ip.returncode if ip is not None else None,elapsedSeconds=(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds(),independentPhysicalClosureRequired=True)
record(args.evidence/"RESULT.json",result)
print(json.dumps(result,ensure_ascii=False),flush=True)
