"""Three exact read-only candidate-note commands, preserving the uncertain canonical journal and finite closure."""
import base64,datetime,fcntl,hashlib,json,os,pathlib,re,socket,stat,subprocess,time
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
PLAN=ROOT_FILL_NOTE_RECONCILE_PLAN
P=pathlib.Path
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
h=lambda b:hashlib.sha256(b).hexdigest()
def read_raw(path,limit):
    p=P(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)
assert os.getuid()==0 and socket.gethostname()==PLAN["hostname"]
assert REQUEST["mode"]=="reconcile-note" and REQUEST["fixtureID"]=="F-RICH" and REQUEST["entryTerminalObserved"] is True
Q=P(PLAN["controlRoot"]);E=P(PLAN["evidenceRoot"]);C=E/"caller";J=P(PLAN["canonicalJournal"])
adraw=read_raw(Q/"ADMISSION.actual.json",32768);assert h(adraw)==REQUEST["admissionSHA256"]
ad=json.loads(adraw)
assert ad["rootAllocationConfirmed"] is True and ad["phase"]=="rich-notes-f-rich-note-reconciliation"
assert ad["explicitAccountID"]==PLAN["explicitAccountID"] and ad["canonicalJournal"]==str(J)
assert ad["expectedTarget"]==PLAN["expectedTarget"] and ad["notesWritesMax"]==0 and ad["nativeCallsMax"]==3 and ad["combinedNativeCallsMax"]==4
assert ad["priorWriteResultSHA256"]==PLAN["priorWriteReceipts"]["result"]["sha256"]
assert ad["candidateNoteID"]==PLAN["candidateNoteID"] and ad["folderID"]==PLAN["folderID"] and ad["nativeCreateCallSHA256"]==PLAN["nativeCreateCall"]["sha256"]
pids={REQUEST["entryPID"]};pgs={REQUEST["entryPGID"]}
assert all(type(v) is int and v>1 for v in pids|pgs)
raws={};custody=[];errors=[];entry=None;caller=None;permitted=False;qualified=False;ownership=False;permission_attempts=None
def capture(tag,path,limit=65536):
    assert re.fullmatch("[A-Za-z0-9_.-]+",tag) and tag not in raws
    b=read_raw(path,limit)
    assert sum(len(base64.b64decode(v)) for v in raws.values())+len(b)<=98304,"Bounded exact raw custody"
    raws[tag]=base64.b64encode(b).decode()
    custody.append({"tag":tag,"path":str(path),"bytes":len(b),"sha256":h(b)})
    return json.loads(b)
try:
    if os.path.lexists(C/"ENTRY.json"):
        entry=capture("ENTRY.json",C/"ENTRY.json")
        assert entry["schema"]=="NotebookNoteReconcileEntry.v1" and entry["admissionSHA256"]==REQUEST["admissionSHA256"]
        assert entry["uid"]==entry["euid"]==501 and entry["pgid"]==REQUEST["entryPGID"]
        assert type(entry["pid"]) is int and entry["pid"]>1
        pids.add(entry["pid"]);ownership=True
    for name in ("PERMISSION-CALL-CHILD.json","READ-01-CHILD.json","READ-02-CHILD.json","READ-03-CHILD.json"):
        if os.path.lexists(C/name):
            child=capture(name,C/name,4096)
            assert type(child["pid"]) is int and child["pid"]>1 and child["pgid"]==REQUEST["entryPGID"]
            pids.add(child["pid"])
except BaseException as error:
    ownership=False;errors.append("Identity custody: "+type(error).__name__+": "+str(error)[:2000])
try:
    assert ownership and entry is not None
    assert entry["canonicalJournal"]==str(J) and entry["explicitAccountID"]==PLAN["explicitAccountID"]
    assert entry["producerInputs"]==PLAN["producerInputHashes"] and entry["jxaSHA256"]==PLAN["controls"]["permission-preflight.js"]
    assert entry["pythonInvocationPath"]=="/usr/bin/python3" and entry["osascriptPath"]=="/usr/bin/osascript"
    for name in ("PERMISSION-CALL-INTENT.json","PERMISSION-CALL-RESULT.json","PERMISSION-RESULT.json",*[f"READ-{i:02d}-{part}.json" for i in range(1,4) for part in ("INTENT","RESULT")]):
        if os.path.lexists(C/name):capture(name,C/name)
    caller=capture("CALLER-RESULT.json",C/"RESULT.json")
    assert caller["schema"]=="NotebookNoteReconcileCallerResult.v1" and caller["pid"]==entry["pid"] and caller["pgid"]==entry["pgid"]
    assert caller["notesWrites"]==0 and caller["notesLowLevelAppleEventCount"] is None and caller["automaticRetry"] is False and caller["automaticSuccessor"] is False
    assert caller["explicitAccountID"]==PLAN["explicitAccountID"] and caller["folderName"]==PLAN["folderName"] and caller["canonicalJournal"]==str(J)
    assert caller["candidateNoteID"]==PLAN["candidateNoteID"] and caller["folderID"]==PLAN["folderID"] and caller["title"]==PLAN["noteFixture"]["title"] and caller["nativeCreateCallSHA256"]==PLAN["nativeCreateCall"]["sha256"]
    assert caller["canonicalSuccessAdopted"] is False and caller["producerInvoked"] is False and caller["richFidelityAccepted"] is False
    assert caller["priorWriteResultSHA256"]==PLAN["priorWriteReceipts"]["result"]["sha256"] and caller["priorIntentRetained"] is True and caller["priorIntentDisposition"]=="RETAINED_NO_RETRY_AUTHORITY"
    assert caller["correctedScriptSHA256"]==PLAN["correctedNativeSHA256"] and caller["originalInputsUnchanged"] is True and caller["priorJournalUnchanged"] is True
    permission=caller["permissionResult"];native=permission["nativeResult"]
    assert permission==json.loads(base64.b64decode(raws["PERMISSION-RESULT.json"]))
    assert permission["schema"]=="NotebookNoteReconcilePermissionResult.v1" and permission["pid"]==entry["pid"] and permission["pgid"]==entry["pgid"] and permission["nonce"]==entry["nonce"]
    assert permission["notesEvents"]==permission["notesWrites"]==0 and permission["producerInvoked"] is False
    if native is not None:
        cr=json.loads(base64.b64decode(raws["PERMISSION-CALL-RESULT.json"]));ci=json.loads(base64.b64decode(raws["PERMISSION-CALL-INTENT.json"]))
        assert cr["exit"]==permission["childExitCode"] and json.loads(cr["stdout"])==native
        assert ci["argv"]==entry["argv"]==["/usr/bin/osascript","-l","JavaScript",str(Q/"permission-preflight.js"),entry["nonce"],str(entry["pid"])]
        assert native["schema"]=="NotebookNotesPermissionPreflight.v1" and native["nonce"]==entry["nonce"] and native["askUserIfNeeded"] is False and native["notesWrites"]==native["notesEventsSent"]==0
        assert native["nativePermissionCallAttempts"] in (0,1)
        permission_attempts=native["nativePermissionCallAttempts"]
        ident=native["caller"]
        assert ident["pid"] in pids and ident["ppid"]==entry["pid"] and ident["pgid"]==entry["pgid"] and ident["uid"]==ident["euid"]==501
        permitted=permission["childExitCode"]==0 and native["outcome"]=="PERMITTED_AT_CHECK" and native["permissionGrantedAtCheck"] is True and native["permissionCheckReturned"] is True and native["nativePermissionCallAttempts"]==1 and native["rawOSStatus"]==0 and native["before"]==native["after"] and native["before"]["count"]==1 and native["before"]["instance"]==PLAN["expectedTarget"]
    assert caller["permissionGrantedAtCheck"] is permission["permissionGrantedAtCheck"] is permitted
    assert caller["readCommandAttempts"] in (0,1,2,3) and len(caller["readChildren"])<=caller["readCommandAttempts"]
    modes=["inspect-attachments","body","plaintext"];responses=[];exits=[]
    for index,child in enumerate(caller["readChildren"],1):
        mode=modes[index-1];stem="READ-%02d"%index
        recorded=json.loads(base64.b64decode(raws[stem+"-CHILD.json"]))
        assert child["pid"]==recorded["pid"] in pids and child["pgid"]==recorded["pgid"]==entry["pgid"] and child["mode"]==recorded["mode"]==mode
        ci=json.loads(base64.b64decode(raws[stem+"-INTENT.json"]))
        assert ci["argv"]==["/usr/bin/osascript",PLAN["correctedNativePath"],mode,PLAN["explicitAccountID"],PLAN["folderName"],PLAN["folderID"],PLAN["noteFixture"]["title"],PLAN["candidateNoteID"]]
        assert ci["notesWrites"]==0 and ci["highLevelReadCommand"]==mode and ci["scriptSHA256"]==PLAN["correctedNativeSHA256"] and permitted
        assert index==1 or len(exits)==index-1 and exits[-1]==0
        if stem+"-RESULT.json" in raws:
            cr=json.loads(base64.b64decode(raws[stem+"-RESULT.json"]))
            assert cr["pid"]==child["pid"] and cr["pgid"]==child["pgid"] and cr["mode"]==mode
            exits.append(cr["exit"]);responses.append(cr["stdout"].rstrip("\n"))
    assert exits==caller["readNativeExitCodes"]
    if caller["outcome"]=="OBSERVED_CANDIDATE_NOTE_READ":
        assert caller["readCommandAttempts"]==len(caller["readChildren"])==3 and exits==[0,0,0] and caller["observedNoteID"]==PLAN["candidateNoteID"]
        inventory=responses[0].splitlines()
        assert inventory and inventory[0].split("\t")[:2]==[PLAN["candidateNoteID"],PLAN["noteFixture"]["title"]]
        items=[line.split("\t") for line in inventory[1:]]
        assert all(len(x)==2 for x in items) and len(items)==int(inventory[0].split("\t")[2])==len({x[0] for x in items})
        assert caller["attachments"]==items and caller["attachmentCount"]==len(items)
        assert caller["bodyHTML"]==responses[1] and caller["plaintext"]==responses[2]
        assert caller["bodySHA256"]==h(responses[1].encode("utf-8")) and caller["plaintextSHA256"]==h(responses[2].encode("utf-8"))
        qualified=True
    else:assert caller["observedNoteID"] is None
    terminal=json.loads(read_raw(Q/"STDOUT.log",65536));assert terminal==caller
    qualified=qualified and REQUEST["entryDirectChildExitCode"]==0 and REQUEST["entryWasStopped"] is False
except BaseException as error:
    qualified=False;errors.append("Inspection custody: "+type(error).__name__+": "+str(error)[:2000])
samples=[]
for i in range(2):
    left=REQUEST["deadlineEpoch"]-time.time();assert left>0
    q=subprocess.run(["/bin/ps","-axo","pid=,pgid="],capture_output=True,text=True,timeout=min(4,left))
    assert q.returncode==0 and len(q.stdout.encode())+len(q.stderr.encode())<=PLAN["metadataPSCapBytes"]
    rows=[]
    for line in q.stdout.splitlines():
        s=line.split();assert len(s)==2
        if int(s[0]) in pids or int(s[1]) in pgs:rows.append([int(s[0]),int(s[1])])
    samples.append({"atUTC":now(),"remaining":rows});assert not rows
    if i==0:assert REQUEST["deadlineEpoch"]-time.time()>5;time.sleep(5)
source_ok=False;protected_ok=False;journal_ok=False;ledger_free=False
try:
    for name,want in PLAN["originalInputFiles"].items():
        b=read_raw(P(PLAN["inputRoot"])/name,65536);assert h(b)==want["sha256"] and len(b)==want["bytes"]
    for name,want in PLAN["controls"].items():assert h(read_raw(Q/name,65536))==want
    assert h(read_raw(PLAN["correctedNativePath"],65536))==PLAN["correctedNativeSHA256"]
    assert h(read_raw(PLAN["correctiveProducerPath"],65536))==PLAN["correctiveProducerSHA256"]
    for row in PLAN["preservedOperationPlans"]:
        assert h(read_raw(row["path"],65536))==row["sha256"]
    source_ok=True
    before=capture("PROTECTED-BEFORE.json",Q/"PROTECTED-BEFORE.json");after=capture("PROTECTED-AFTER.json",Q/"PROTECTED-AFTER.json")
    assert before==after==PLAN["protectedSnapshotExpected"];protected_ok=True
    jb=capture("JOURNAL-BEFORE.json",Q/"JOURNAL-BEFORE.json");ja=capture("JOURNAL-AFTER.json",Q/"JOURNAL-AFTER.json")
    assert jb==ja and jb["files"]==PLAN["priorJournalFiles"] and jb["existed"] is True
    assert sorted(p.name for p in J.iterdir())==sorted(PLAN["priorJournalFiles"])
    for name,want in PLAN["priorJournalFiles"].items():
        b=read_raw(J/name,65536);assert len(b)==want["bytes"] and h(b)==want["sha256"]
        capture("PRIOR-"+name,J/name)
    assert not os.path.lexists(J/"note-F-RICH-RESULT.json")
    journal_ok=True
except BaseException as error:
    qualified=False;errors.append("Preservation: "+type(error).__name__+": "+str(error)[:2000])
try:
    ledger=P(PLAN["ledgerLock"]);assert all(not p.is_symlink() for p in (ledger,*ledger.parents))
    fd=os.open(ledger,os.O_RDONLY|os.O_NOFOLLOW)
    try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    finally:os.close(fd)
    ledger_free=True
except BaseException as error:errors.append("Ledger closure: "+type(error).__name__+": "+str(error)[:2000])
qualified=qualified and source_ok and protected_ok and journal_ok and ledger_free and not errors
assert time.time()<REQUEST["deadlineEpoch"]
result={"schema":"NotebookExactNoteReconciliationResult.v1","atUTC":now(),"outcome":caller["outcome"] if qualified else "BLOCKED_OR_UNQUALIFIED_INSPECTION","inspectionQualified":qualified,"candidateNoteID":PLAN["candidateNoteID"],"observedNoteID":caller["observedNoteID"] if qualified else None,"title":PLAN["noteFixture"]["title"],"attachments":caller["attachments"] if qualified else None,"attachmentCount":caller["attachmentCount"] if qualified else None,"bodyHTML":caller["bodyHTML"] if qualified else None,"plaintext":caller["plaintext"] if qualified else None,"bodySHA256":caller["bodySHA256"] if qualified else None,"plaintextSHA256":caller["plaintextSHA256"] if qualified else None,"explicitAccountID":PLAN["explicitAccountID"],"folderName":PLAN["folderName"],"folderID":PLAN["folderID"],"canonicalJournal":str(J),"priorWriteResultSHA256":PLAN["priorWriteReceipts"]["result"]["sha256"],"nativeCreateCallSHA256":PLAN["nativeCreateCall"]["sha256"],"priorIntentDisposition":"RETAINED_NO_RETRY_AUTHORITY","canonicalSuccessAdopted":False,"permissionGrantedAtCheck":permitted,"permissionNativeCallAttempts":permission_attempts,"nativeReadCommandAttempts":caller["readCommandAttempts"] if caller else None,"maximumCombinedNativeCalls":4,"producerReadReserveSeconds":98,"notesLowLevelAppleEventCount":None,"notesWrites":0,"producerInvoked":False,"richFidelityAccepted":False,"notebookAcceptance":False,"originalInputsUnchanged":source_ok,"priorJournalUnchanged":journal_ok,"protectedSnapshotUnchanged":protected_ok,"correctedScriptSHA256":PLAN["correctedNativeSHA256"],"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"errors":errors,"evidence":custody,"automaticRetry":False,"automaticSuccessor":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawr=(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode();assert len(rawr)<=32768
full=ownership and source_ok and ledger_free
out={"schema":"NotebookNoteReconcilePhysicalClosure.v1","atUTC":now(),"outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","resultSHA256":h(rawr),"inspectionQualifiedFromBoundEvidence":qualified,"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"recordedPrivateGroupClosed":ownership,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"sourceAndOriginalInputsUnchanged":source_ok,"protectedRetentionVerified":protected_ok,"priorCanonicalJournalPreserved":journal_ok,"ledgerReadOnlyLockFree":ledger_free,"notesWrites":0,"automaticSuccessor":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawp=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode();assert len(rawp)<=32768
for name,data in [("OPERATION-RESULT.json",rawr),("PHYSICAL-CLOSURE.json",rawp)]:
    path=E/name
    with path.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
    os.chown(path,501,20);os.chmod(path,0o600)
packet={"phase":"PHYSICAL_TERMINAL","path":str(E/"PHYSICAL-CLOSURE.json"),"outcome":out["outcome"],"sha256":h(rawp),"resultSHA256":h(rawr),"bytes":len(rawp),"rawPhysicalBase64":base64.b64encode(rawp).decode(),"rawResultBase64":base64.b64encode(rawr).decode(),"rawEvidenceBase64":raws,"atUTC":out["atUTC"],"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}
serialized=json.dumps(packet);assert len(serialized.encode())<=262144
print(serialized,flush=True)
