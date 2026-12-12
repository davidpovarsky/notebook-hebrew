#!/usr/bin/env python3
"""NEW read-only reconciliation of the native-response F-RICH candidate; three unchanged guarded read modes."""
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
assert deadline.tzinfo is not None and 98<(deadline-started).total_seconds()<=120
stop=time.monotonic()+(deadline-started).total_seconds()
def left():return stop-time.monotonic()
raw_ad=args.admission.read_bytes();assert digest(raw_ad)==args.admission_sha256
ad=json.loads(raw_ad)
root=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c")
Q=root/"note-reconcile-control-01";J=root/"rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c"
assert pathlib.Path(__file__).resolve()==Q/"reconcile_f_rich_entry.py"
assert args.admission==Q/"ADMISSION.actual.json"
plan=json.loads((Q/"PLAN.actual.json").read_bytes())
assert digest(json.dumps(plan,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())==ad["planCanonicalSHA256"]
assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-f-rich-note-reconciliation" and ad["rootAdmissionReference"]
assert ad["mode"]=="reconcile-note" and ad["fixtureID"]=="F-RICH" and ad["automaticSuccessor"] is False and ad["automaticRetry"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["nativeCallsMax"]==3 and ad["notesWritesMax"]==0 and ad["combinedNativeCallsMax"]==4
assert ad["canonicalJournal"]==str(J)==plan["canonicalJournal"]
assert ad["explicitAccountID"]==plan["explicitAccountID"] and ad["accountResultSHA256"]==plan["accountReceipts"]["result"]["sha256"]
assert ad["expectedTarget"]==plan["expectedTarget"]
assert ad["candidateNoteID"]==plan["candidateNoteID"] and ad["folderID"]==plan["folderID"] and ad["nativeCreateCallSHA256"]==plan["nativeCreateCall"]["sha256"]
assert ad["priorWriteResultSHA256"]==plan["priorWriteReceipts"]["result"]["sha256"]
assert args.fixtures==root/"inputs" and args.evidence==root/"note-reconcile-01"/"caller"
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
entry={"schema":"NotebookNoteReconcileEntry.v1","atUTC":stamp(),"deadlineUTC":deadline.isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"uid":os.getuid(),"euid":os.geteuid(),"pythonInvocationPath":"/usr/bin/python3","pythonResolvedExecutable":sys.executable,"osascriptPath":"/usr/bin/osascript","osascriptSHA256":digest(pathlib.Path("/usr/bin/osascript").read_bytes()),"nonce":nonce,"argv":cmd,"producerInputs":before,"jxaSHA256":JXA_SHA256,"admissionSHA256":args.admission_sha256,"canonicalJournal":str(J),"explicitAccountID":plan["explicitAccountID"],"expectedTarget":plan["expectedTarget"],"maximumNativeCalls":3,"maximumNotesWrites":0,"maximumCombinedNativeCalls":4,"inspectionChildPIDRecorded":True,"inspectionChildInheritsPG":True}
record(args.evidence/"ENTRY.json",entry)
corrected=pathlib.Path(plan["correctedNativePath"])
assert all(not p.is_symlink() for p in (corrected,*corrected.parents))
p=None
out={"schema":"NotebookNoteReconcilePermissionResult.v1","outcome":"REFUSED_BEFORE_INSPECTION","permissionGrantedAtCheck":False,"atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"nativeChild":None,"nativeResult":None,"notesEvents":0,"notesWrites":0,"producerInvoked":False,"automaticSuccessor":False,"retry":False,"nonce":nonce}
try:
    assert J.is_dir() and not J.is_symlink() and J.stat().st_uid==501 and J.stat().st_gid==20
    assert sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"])
    for name,want in plan["priorJournalFiles"].items():
        path=J/name;assert not path.is_symlink();raw=path.read_bytes();assert len(raw)==want["bytes"] and digest(raw)==want["sha256"]
    assert not os.path.lexists(J/"note-F-RICH-RESULT.json")
    assert not corrected.is_symlink() and digest(corrected.read_bytes())==plan["correctedNativeSHA256"]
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
result={"schema":"NotebookNoteReconcileCallerResult.v1","outcome":"BLOCKED_UNKNOWN","atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"permissionGrantedAtCheck":out["permissionGrantedAtCheck"],"permissionResult":out,"readChildren":[],"readCommandAttempts":0,"readNativeExitCodes":[],"observedNoteID":None,"candidateNoteID":plan["candidateNoteID"],"title":plan["noteFixture"]["title"],"attachments":None,"attachmentCount":None,"bodyHTML":None,"plaintext":None,"bodySHA256":None,"plaintextSHA256":None,"explicitAccountID":plan["explicitAccountID"],"folderName":plan["folderName"],"folderID":plan["folderID"],"canonicalJournal":str(J),"priorWriteResultSHA256":plan["priorWriteReceipts"]["result"]["sha256"],"nativeCreateCallSHA256":plan["nativeCreateCall"]["sha256"],"notesWrites":0,"notesLowLevelAppleEventCount":None,"correctedScriptSHA256":plan["correctedNativeSHA256"],"priorIntentRetained":True,"priorIntentDisposition":"RETAINED_NO_RETRY_AUTHORITY","canonicalSuccessAdopted":False,"producerInvoked":False,"richFidelityAccepted":False,"automaticRetry":False,"automaticSuccessor":False}
ip=None;responses=[]
if out["permissionGrantedAtCheck"] is True:
    try:
        assert left()>=98,"Original three-read reserve unavailable; no Notes read dispatched"
        assert sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"])
        for name,want in plan["priorJournalFiles"].items():
            raw=(J/name).read_bytes();assert not (J/name).is_symlink() and len(raw)==want["bytes"] and digest(raw)==want["sha256"]
        assert not os.path.lexists(J/"note-F-RICH-RESULT.json")
        assert digest(corrected.read_bytes())==plan["correctedNativeSHA256"]
        for index,mode in enumerate(["inspect-attachments","body","plaintext"],1):
            argv=["/usr/bin/osascript",str(corrected),mode,plan["explicitAccountID"],plan["folderName"],plan["folderID"],plan["noteFixture"]["title"],plan["candidateNoteID"]]
            stem="READ-%02d"%index
            record(args.evidence/(stem+"-INTENT.json"),{"atUTC":stamp(),"argv":argv,"notesWrites":0,"highLevelReadCommand":mode,"scriptSHA256":result["correctedScriptSHA256"],"priorIntentRetained":True,"remainingSeconds":left()})
            assert left()>0.1
            result["readCommandAttempts"]+=1
            ip=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            child={"pid":ip.pid,"pgid":os.getpgid(ip.pid),"mode":mode}
            assert child["pgid"]==os.getpgrp();result["readChildren"].append(child)
            record(args.evidence/(stem+"-CHILD.json"),dict(child,atUTC=stamp()))
            try:stdout,stderr=ip.communicate(timeout=min(32,left()))
            except subprocess.TimeoutExpired:
                ip.terminate()
                try:stdout,stderr=ip.communicate(timeout=min(1,max(.1,left())))
                except subprocess.TimeoutExpired:ip.kill();stdout,stderr=ip.communicate(timeout=min(1,max(.1,left())))
                raise RuntimeError("Read-only native command did not return within the original32-second subprocess allowance")
            assert len(stdout)<=32768 and len(stderr)<=32768,"Bounded inspect output exceeded"
            result["readNativeExitCodes"].append(ip.returncode)
            record(args.evidence/(stem+"-RESULT.json"),{"atUTC":stamp(),"pid":ip.pid,"pgid":child["pgid"],"mode":mode,"exit":ip.returncode,"stdout":stdout.decode("utf-8","replace"),"stderr":stderr.decode("utf-8","replace")})
            assert ip.returncode==0,"Native read failed; raw result retained"
            responses.append(stdout.decode("utf-8").rstrip("\n"))
        inventory=responses[0].splitlines()
        assert inventory and inventory[0].split("\t")[:2]==[plan["candidateNoteID"],plan["noteFixture"]["title"]]
        items=[line.split("\t") for line in inventory[1:]]
        assert all(len(x)==2 for x in items) and len(items)==int(inventory[0].split("\t")[2])==len({x[0] for x in items})
        result.update(outcome="OBSERVED_CANDIDATE_NOTE_READ",observedNoteID=plan["candidateNoteID"],attachments=items,attachmentCount=len(items),bodyHTML=responses[1],plaintext=responses[2],bodySHA256=digest(responses[1].encode("utf-8")),plaintextSHA256=digest(responses[2].encode("utf-8")))
    except Exception as error:
        result.update(outcome="BLOCKED_UNKNOWN",error=type(error).__name__+": "+str(error)[:2000],observedNoteID=None)
    finally:
        if ip is not None and ip.poll() is None:
            ip.terminate()
            try:ip.wait(timeout=min(1,max(.1,left())))
            except subprocess.TimeoutExpired:ip.kill();ip.wait(timeout=min(1,max(.1,left())))
else:result["outcome"]="BLOCKED_PERMISSION"
assert {name:digest((args.fixtures/name).read_bytes()) for name in expected}==before
assert digest(script.read_bytes())==JXA_SHA256 and digest(corrected.read_bytes())==plan["correctedNativeSHA256"]
assert sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"])
for name,want in plan["priorJournalFiles"].items():
    path=J/name;assert not path.is_symlink();raw=path.read_bytes();assert len(raw)==want["bytes"] and digest(raw)==want["sha256"]
assert left()>0
result.update(atUTC=stamp(),originalInputsUnchanged=True,priorJournalUnchanged=True,elapsedSeconds=(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds(),independentPhysicalClosureRequired=True)
record(args.evidence/"RESULT.json",result)
print(json.dumps(result,ensure_ascii=False),flush=True)
