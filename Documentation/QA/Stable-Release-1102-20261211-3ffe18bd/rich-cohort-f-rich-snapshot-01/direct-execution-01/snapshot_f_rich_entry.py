#!/usr/bin/env python3
"""NEW read-only F-RICH snapshot binding: fresh permission, then unchanged three-read producer branch."""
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
Q=root/"snapshot-f-rich-control-01";J=root/"rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c"
assert pathlib.Path(__file__).resolve()==Q/"snapshot_f_rich_entry.py"
assert args.admission==Q/"ADMISSION.actual.json"
plan=json.loads((Q/"PLAN.actual.json").read_bytes())
assert digest(json.dumps(plan,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())==ad["planCanonicalSHA256"]
assert ad["rootAllocationConfirmed"] is True and ad["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-snapshot-f-rich" and ad["rootAdmissionReference"]
assert ad["mode"]=="snapshot-one" and ad["fixtureID"]=="F-RICH" and ad["automaticSuccessor"] is False and ad["automaticRetry"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["nativeCallsMax"]==3 and ad["notesWritesMax"]==0 and ad["combinedNativeCallsMax"]==4
assert ad["canonicalJournal"]==str(J)==plan["canonicalJournal"]
assert ad["explicitAccountID"]==plan["explicitAccountID"] and ad["accountResultSHA256"]==plan["accountReceipts"]["result"]["sha256"]
assert ad["expectedTarget"]==plan["expectedTarget"]
assert args.fixtures==root/"inputs" and args.evidence==root/"snapshot-f-rich-01"/"caller"
assert all(not p.is_symlink() for p in (args.fixtures,*args.fixtures.parents))
expected=plan["producerInputHashes"]
before={}
for name,expected_hash in expected.items():
    p=args.fixtures/name;assert not p.is_symlink();before[name]=digest(p.read_bytes());assert before[name]==expected_hash
producer=pathlib.Path(plan["correctiveProducerPath"]);corrected=pathlib.Path(plan["correctedNativePath"]);cp=pathlib.Path(plan["correctionPlanActualPath"])
assert producer==root/"create-folder-corrective-control-02"/"synthetic_notes_reconciled.py"
assert cp==producer.parent/"CORRECTION-PLAN.snapshot-one-F-RICH.actual.json"
assert ad["folderCreationResultSHA256"]==plan["folderCreationReceipts"]["result"]["sha256"] and ad["folderID"]==plan["folderID"]
assert ad["noteCreationResultSHA256"]==plan["noteCreationReceipts"]["result"]["sha256"] and ad["noteID"]==plan["noteID"]
assert all(not q.is_symlink() for p in (producer,corrected,cp) for q in (p,*p.parents))
assert digest(producer.read_bytes())==plan["correctiveProducerSHA256"] and digest(corrected.read_bytes())==plan["correctedNativeSHA256"]
assert digest(cp.read_bytes())==ad["correctionPlanSHA256"]
assert ad["reconciliationResultSHA256"]==plan["reconciliationReceipts"]["result"]["sha256"]
script=Q/"permission-preflight.js"
assert not script.is_symlink() and digest(script.read_bytes())==JXA_SHA256
assert not os.path.lexists(args.evidence) and args.evidence.parent.is_dir()
args.evidence.mkdir(mode=0o755)
nonce=uuid.uuid4().hex
cmd=["/usr/bin/osascript","-l","JavaScript",str(script),nonce,str(os.getpid())]
entry={"schema":"NotebookFRichSnapshotEntry.v1","atUTC":stamp(),"deadlineUTC":deadline.isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"uid":os.getuid(),"euid":os.geteuid(),"pythonInvocationPath":"/usr/bin/python3","pythonResolvedExecutable":sys.executable,"osascriptPath":"/usr/bin/osascript","osascriptSHA256":digest(pathlib.Path("/usr/bin/osascript").read_bytes()),"nonce":nonce,"argv":cmd,"producerInputs":before,"jxaSHA256":JXA_SHA256,"admissionSHA256":args.admission_sha256,"canonicalJournal":str(J),"explicitAccountID":plan["explicitAccountID"],"expectedTarget":plan["expectedTarget"],"maximumNativeCalls":3,"maximumNotesWrites":0,"maximumCombinedNativeCalls":4,"originalNativeChildPIDRecorded":False,"originalNativeChildInheritsPG":True}
record(args.evidence/"ENTRY.json",entry)
p=None
out={"schema":"NotebookFRichSnapshotPermissionResult.v1","outcome":"REFUSED_BEFORE_PRODUCER","permissionGrantedAtCheck":False,"atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"nativeChild":None,"nativeResult":None,"notesEvents":0,"notesWrites":0,"producerInvoked":False,"automaticSuccessor":False,"retry":False,"nonce":nonce}
try:
    assert J.is_dir() and not J.is_symlink() and sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"]),"Canonical journal membership changed; no snapshot replay"
    for name,want in plan["priorJournalFiles"].items():
        raw=(J/name).read_bytes();assert not (J/name).is_symlink() and len(raw)==want["bytes"] and digest(raw)==want["sha256"]
    assert all(not os.path.lexists(J/name) for name in plan["operationAbsentNames"]),"Snapshot evidence already exists; no replay"
    if os.path.lexists(J):assert J.is_dir() and not J.is_symlink() and J.stat().st_uid==501 and J.stat().st_gid==20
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
    out.update(outcome="PERMITTED_AT_CHECK" if permitted else "REFUSED_BEFORE_PRODUCER",permissionGrantedAtCheck=permitted)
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
if out["permissionGrantedAtCheck"] is not True:
    print(json.dumps(out,ensure_ascii=False),flush=True)
    sys.exit(0)
# The permission is time-local. The unchanged snapshot branch still requires
# 98 seconds before its three scoped reads; no deadline is reset or extended.
assert left()>=98
assert J.is_dir() and not J.is_symlink() and sorted(p.name for p in J.iterdir())==sorted(plan["priorJournalFiles"]),"Canonical journal membership changed; no snapshot replay"
for name,want in plan["priorJournalFiles"].items():
    raw=(J/name).read_bytes();assert not (J/name).is_symlink() and len(raw)==want["bytes"] and digest(raw)==want["sha256"]
assert all(not os.path.lexists(J/name) for name in plan["operationAbsentNames"]),"Snapshot evidence already exists; no replay"
argv=["/usr/bin/python3",str(producer),"snapshot-one","--fixture","F-RICH","--fixtures",str(args.fixtures),"--evidence",str(J),"--account-id",plan["explicitAccountID"],"--deadline-utc",deadline.isoformat(),"--correction-plan",str(cp),"--correction-plan-sha256",ad["correctionPlanSHA256"]]
record(args.evidence/"PRODUCER-EXEC-INTENT.json",{"schema":"NotebookFRichSnapshotExecIntent.v1","atUTC":stamp(),"pid":os.getpid(),"pgid":os.getpgrp(),"argv":argv,"canonicalJournal":str(J),"accountResultSHA256":plan["accountReceipts"]["result"]["sha256"],"explicitAccountID":plan["explicitAccountID"],"producerSHA256":plan["correctiveProducerSHA256"],"nativeSHA256":plan["correctedNativeSHA256"],"originalProducerSHA256":before["synthetic_notes.py"],"originalNativeSHA256":before["native-notes.applescript"],"correctionPlanSHA256":ad["correctionPlanSHA256"],"reconciliationResultSHA256":plan["reconciliationReceipts"]["result"]["sha256"],"operationKey":"snapshot-F-RICH","fixtureID":"F-RICH","folderCreationResultSHA256":plan["folderCreationReceipts"]["result"]["sha256"],"noteCreationResultSHA256":plan["noteCreationReceipts"]["result"]["sha256"],"folderID":plan["folderID"],"noteID":plan["noteID"],"minimumProducerReadReserveSeconds":98,"manifestSHA256":before["FIXTURE-MANIFEST.json"],"maximumNativeCalls":3,"maximumNotesWrites":0,"maximumCombinedNativeCalls":4,"unknownOutcomePolicy":"READ_INCOMPLETE_NO_AUTOMATIC_RETRY","nativeChildPIDRecorded":False,"nativeChildInheritsPG":True})
assert left()>=98
try:
    os.execv("/usr/bin/python3",argv)
except BaseException as error:
    record(args.evidence/"PRODUCER-EXEC-ERROR.json",{"atUTC":stamp(),"error":type(error).__name__+": "+str(error)[:2000],"producerExecReturned":True,"unknownOutcomePolicy":"READ_INCOMPLETE_NO_AUTOMATIC_RETRY"})
    raise
