"""NEW original F-RICH snapshot receipt binding; complete parent journal and same independent closure retained."""
import base64,datetime,fcntl,hashlib,json,os,pathlib,re,socket,stat,subprocess,time
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
PLAN=ROOT_FILL_F_RICH_SNAPSHOT_PLAN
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
assert REQUEST["mode"]=="snapshot-one" and REQUEST["fixtureID"]=="F-RICH" and REQUEST["entryTerminalObserved"] is True
Q=P(PLAN["controlRoot"]);E=P(PLAN["evidenceRoot"]);C=E/"caller";J=P(PLAN["canonicalJournal"])
adraw=read_raw(Q/"ADMISSION.actual.json",32768);assert h(adraw)==REQUEST["admissionSHA256"]
ad=json.loads(adraw)
assert ad["rootAllocationConfirmed"] is True and ad["phase"]=="rich-notes-snapshot-f-rich"
assert ad["explicitAccountID"]==PLAN["explicitAccountID"] and ad["canonicalJournal"]==str(J)
assert ad["expectedTarget"]==PLAN["expectedTarget"] and ad["notesWritesMax"]==0 and ad["combinedNativeCallsMax"]==4 and ad["nativeCallsMax"]==3
pids={REQUEST["entryPID"]};pgs={REQUEST["entryPGID"]}
assert all(type(v) is int and v>1 for v in pids|pgs)
raws={};custody=[];errors=[];entry=None;permission=None;exec_intent=None;invocation=None
ownership=False;permitted=False;accepted=False;original_result=None;producer_calls=None;write_attempts=None
disposition="READ_INCOMPLETE_NO_AUTOMATIC_RETRY"
def capture(tag,path,limit=65536):
    assert re.fullmatch("[A-Za-z0-9_.-]+",tag) and tag not in raws
    b=read_raw(path,limit)
    assert sum(len(base64.b64decode(v)) for v in raws.values())+len(b)<=98304,"Bounded exact raw custody"
    raws[tag]=base64.b64encode(b).decode()
    custody.append({"tag":tag,"path":str(path),"bytes":len(b),"sha256":h(b)})
    return json.loads(b)
# Recover only recorded private-group identities before interpreting the operation.
try:
    if os.path.lexists(C/"ENTRY.json"):
        entry=capture("ENTRY.json",C/"ENTRY.json")
        assert entry["schema"]=="NotebookFRichSnapshotEntry.v1" and entry["admissionSHA256"]==REQUEST["admissionSHA256"]
        assert entry["uid"]==entry["euid"]==501 and entry["pgid"]==REQUEST["entryPGID"]
        assert type(entry["pid"]) is int and entry["pid"]>1
        pids.add(entry["pid"]);ownership=True
    if os.path.lexists(C/"PERMISSION-CALL-CHILD.json"):
        child=capture("PERMISSION-CALL-CHILD.json",C/"PERMISSION-CALL-CHILD.json",4096)
        assert type(child["pid"]) is int and child["pid"]>1 and child["pgid"]==REQUEST["entryPGID"]
        pids.add(child["pid"])
except BaseException as error:
    ownership=False;errors.append("Identity custody: "+type(error).__name__+": "+str(error)[:2000])
try:
    assert ownership and entry is not None
    assert entry["canonicalJournal"]==str(J) and entry["explicitAccountID"]==PLAN["explicitAccountID"]
    assert entry["producerInputs"]==PLAN["producerInputHashes"] and entry["jxaSHA256"]==PLAN["controls"]["permission-preflight.js"]
    assert entry["pythonInvocationPath"]=="/usr/bin/python3" and entry["osascriptPath"]=="/usr/bin/osascript"
    assert entry["originalNativeChildPIDRecorded"] is False and entry["originalNativeChildInheritsPG"] is True
    if os.path.lexists(C/"PERMISSION-CALL-INTENT.json"):
        pi=capture("PERMISSION-CALL-INTENT.json",C/"PERMISSION-CALL-INTENT.json",8192)
        assert pi["argv"]==entry["argv"]==["/usr/bin/osascript","-l","JavaScript",str(Q/"permission-preflight.js"),entry["nonce"],str(entry["pid"])]
        assert pi["notesWrite"] is False and pi["askUserIfNeeded"] is False
    if os.path.lexists(C/"PERMISSION-CALL-RESULT.json"):
        cr=capture("PERMISSION-CALL-RESULT.json",C/"PERMISSION-CALL-RESULT.json")
        assert cr["pid"] in pids and cr["pgid"]==entry["pgid"]
    if os.path.lexists(C/"PERMISSION-RESULT.json"):
        permission=capture("PERMISSION-RESULT.json",C/"PERMISSION-RESULT.json")
        assert permission["schema"]=="NotebookFRichSnapshotPermissionResult.v1" and permission["pid"]==entry["pid"] and permission["pgid"]==entry["pgid"] and permission["nonce"]==entry["nonce"]
        assert permission["notesEvents"]==permission["notesWrites"]==0 and permission["producerInvoked"] is False and permission["producerInputsUnchanged"] is True
        native=permission["nativeResult"]
        if native is not None:
            assert cr["exit"]==permission["childExitCode"] and json.loads(cr["stdout"])==native
            identity=native["caller"]
            assert native["schema"]=="NotebookNotesPermissionPreflight.v1" and native["nonce"]==entry["nonce"]
            assert native["askUserIfNeeded"] is False and native["notesEventsSent"]==native["notesWrites"]==0
            assert identity["pid"] in pids and identity["ppid"]==entry["pid"] and identity["pgid"]==entry["pgid"] and identity["uid"]==identity["euid"]==501
            permitted=permission["childExitCode"]==0 and native["outcome"]=="PERMITTED_AT_CHECK" and native["permissionGrantedAtCheck"] is True and native["permissionCheckReturned"] is True and native["nativePermissionCallAttempts"]==1 and native["rawOSStatus"]==0 and native["before"]==native["after"] and native["before"]["count"]==1 and native["before"]["instance"]==PLAN["expectedTarget"]
        assert permission["permissionGrantedAtCheck"] is permitted
    before=capture("JOURNAL-BEFORE.json",Q/"JOURNAL-BEFORE.json")
    assert before["path"]==str(J) and before["existed"] is True and before["files"]==PLAN["priorJournalFiles"]
    names=[]
    if os.path.lexists(J):
        assert J.is_dir() and not J.is_symlink() and J.stat().st_uid==501 and J.stat().st_gid==20
        names=sorted(p.name for p in J.iterdir());assert len(names)<=64
        for name,want in before["files"].items():
            b=read_raw(J/name,65536);assert h(b)==want["sha256"] and len(b)==want["bytes"]
    else:assert before["files"]=={}
    new=sorted(set(names)-set(before["files"]))
    if os.path.lexists(C/"PRODUCER-EXEC-INTENT.json"):
        exec_intent=capture("PRODUCER-EXEC-INTENT.json",C/"PRODUCER-EXEC-INTENT.json",16384)
        expected_argv=["/usr/bin/python3",PLAN["correctiveProducerPath"],"snapshot-one","--fixture","F-RICH","--fixtures",PLAN["inputRoot"],"--evidence",str(J),"--account-id",PLAN["explicitAccountID"],"--deadline-utc",entry["deadlineUTC"],"--correction-plan",PLAN["correctionPlanActualPath"],"--correction-plan-sha256",ad["correctionPlanSHA256"]]
        assert exec_intent["argv"]==expected_argv and exec_intent["pid"]==entry["pid"] and exec_intent["pgid"]==entry["pgid"]
        assert exec_intent["accountResultSHA256"]==PLAN["accountReceipts"]["result"]["sha256"] and exec_intent["explicitAccountID"]==PLAN["explicitAccountID"] and exec_intent["canonicalJournal"]==str(J)
        assert exec_intent["producerSHA256"]==PLAN["correctiveProducerSHA256"] and exec_intent["nativeSHA256"]==PLAN["correctedNativeSHA256"] and exec_intent["manifestSHA256"]==PLAN["producerInputHashes"]["FIXTURE-MANIFEST.json"]
        assert exec_intent["originalProducerSHA256"]==PLAN["producerInputHashes"]["synthetic_notes.py"] and exec_intent["originalNativeSHA256"]==PLAN["producerInputHashes"]["native-notes.applescript"]
        assert exec_intent["schema"]=="NotebookFRichSnapshotExecIntent.v1" and exec_intent["operationKey"]=="snapshot-F-RICH" and exec_intent["fixtureID"]=="F-RICH" and exec_intent["folderCreationResultSHA256"]==PLAN["folderCreationReceipts"]["result"]["sha256"] and exec_intent["folderID"]==PLAN["folderID"] and exec_intent["noteID"]==PLAN["noteID"] and exec_intent["noteCreationResultSHA256"]==PLAN["noteCreationReceipts"]["result"]["sha256"] and exec_intent["minimumProducerReadReserveSeconds"]==98 and exec_intent["maximumNotesWrites"]==0 and exec_intent["maximumCombinedNativeCalls"]==4 and exec_intent["reconciliationResultSHA256"]==PLAN["reconciliationReceipts"]["result"]["sha256"]
        assert exec_intent["correctionPlanSHA256"]==ad["correctionPlanSHA256"]
        cpraw=read_raw(PLAN["correctionPlanActualPath"],65536);assert h(cpraw)==ad["correctionPlanSHA256"]
        cp=json.loads(cpraw);expected_cp=json.loads(read_raw(Q/"CORRECTION-PLAN.prepared.json",65536))
        expected_cp.update(runtimeAdmission=True,rootAuthority=ad["rootAdmissionReference"],operation={"mode":"snapshot-one","fixture":"F-RICH","asset":None,"deadlineUTC":entry["deadlineUTC"]})
        assert cp==expected_cp
        lineage={"originalProducerSHA256":PLAN["producerInputHashes"]["synthetic_notes.py"],"correctiveProducerSHA256":PLAN["correctiveProducerSHA256"],"originalManifestSHA256":PLAN["producerInputHashes"]["FIXTURE-MANIFEST.json"],"originalNativeSHA256":PLAN["producerInputHashes"]["native-notes.applescript"],"actualNativeSHA256":PLAN["correctedNativeSHA256"],"failureResultSHA256":PLAN["priorWriteReceipts"]["result"]["sha256"],"absenceResultSHA256":PLAN["reconciliationReceipts"]["result"]["sha256"]}
        assert exec_intent["nativeChildPIDRecorded"] is False and exec_intent["nativeChildInheritsPG"] is True and permitted
        if os.path.lexists(C/"PRODUCER-EXEC-ERROR.json"):capture("PRODUCER-EXEC-ERROR.json",C/"PRODUCER-EXEC-ERROR.json",8192)
        invokes=[n for n in new if re.fullmatch("INVOKE-[0-9a-f]{32}\\.json",n)]
        assert len(invokes)<=1,"More than the one authorized producer invocation"
        if invokes:
            invocation=invokes[0][7:-5]
            iv=capture(invokes[0],J/invokes[0],16384)
            assert iv["scopeUUID"]==PLAN["scopeUUID"] and iv["mode"]=="snapshot-one" and iv["fixture"]=="F-RICH" and iv["asset"] is None
            assert iv["accountID"]==PLAN["explicitAccountID"] and iv["deadlineUTC"]==entry["deadlineUTC"] and iv["pid"]==entry["pid"] and iv["pgid"]==entry["pgid"] and iv["maximumNotesWrites"]==1
            assert iv["manifestSHA256"]==PLAN["producerInputHashes"]["FIXTURE-MANIFEST.json"] and iv["nativeScriptSHA256"]==PLAN["correctedNativeSHA256"] and iv["producerSHA256"]==PLAN["correctiveProducerSHA256"]
            assert iv["originalNativeScriptSHA256"]==PLAN["producerInputHashes"]["native-notes.applescript"] and iv["sourceCorrection"]==lineage
            modes=["inspect-attachments","body","plaintext"]
            allowed={invokes[0],"INVOCATION-"+invocation+"-RESULT.json"}
            for index in range(1,4):
                allowed.update({"CALL-"+invocation+"-%02d-INTENT.json"%index,"CALL-"+invocation+"-%02d-RESULT.json"%index})
            assert set(new)<=allowed,"Unknown canonical journal file"
            journal={}
            for name in new:
                if name!=invokes[0]:journal[name]=capture(name,J/name)
            observed=[];producer_calls=0;write_attempts=0
            for index,mode in enumerate(modes,1):
                stem="CALL-"+invocation+"-%02d"%index
                ci=journal.get(stem+"-INTENT.json");cr=journal.get(stem+"-RESULT.json")
                if ci is not None:
                    assert producer_calls==index-1 and (index==1 or observed[-1] is not None and observed[-1]["exit"]==0),"Read calls are not sequential"
                    assert ci["scopeUUID"]==PLAN["scopeUUID"] and ci["mode"]==mode and ci["write"] is False and 0<ci["remainingSeconds"]<=120
                    assert ci["argv"]==["/usr/bin/osascript",PLAN["correctedNativePath"],mode,PLAN["explicitAccountID"],PLAN["folderName"],PLAN["folderID"],PLAN["noteFixture"]["title"],PLAN["noteID"]]
                    producer_calls+=1
                if cr is not None:
                    assert ci is not None and cr["scopeUUID"]==PLAN["scopeUUID"] and cr["mode"]==mode
                observed.append(cr)
            final=journal.get("INVOCATION-"+invocation+"-RESULT.json")
            if final is not None:
                assert producer_calls==3 and all(c is not None and c["exit"]==0 for c in observed)
                assert final["scopeUUID"]==PLAN["scopeUUID"] and final["mode"]=="snapshot-one" and final["nativeCalls"]==3 and final["nativeWriteDispatchAttempts"]==0
                value=final["result"]
                assert value["fixtureID"]=="F-RICH" and value["nativeNoteID"]==PLAN["noteID"] and value["title"]==PLAN["noteFixture"]["title"] and value["readOnly"] is True and value["richFidelityAccepted"] is False
                inventory=observed[0]["stdout"].rstrip("\n").splitlines()
                assert inventory and inventory[0].split("\t")[:2]==[PLAN["noteID"],PLAN["noteFixture"]["title"]]
                items=[line.split("\t") for line in inventory[1:]]
                assert all(len(x)==2 for x in items) and len(items)==int(inventory[0].split("\t")[2])==len({x[0] for x in items})
                assert value["attachments"]==items
                assert value["bodyHTML"]==observed[1]["stdout"].rstrip("\n") and value["plaintext"]==observed[2]["stdout"].rstrip("\n")
                assert value["bodySHA256"]==h(value["bodyHTML"].encode("utf-8")) and value["plaintextSHA256"]==h(value["plaintext"].encode("utf-8"))
                terminal=json.loads(read_raw(Q/"STDOUT.log",65536))
                assert terminal=={"scopeUUID":PLAN["scopeUUID"],"mode":"snapshot-one","invocation":invocation,"nativeCalls":3,"nativeWriteDispatchAttempts":0,"result":value}
                assert REQUEST["entryDirectChildExitCode"]==0 and REQUEST["entryWasStopped"] is False
                original_result=final;accepted=True;disposition="OBSERVED_F_RICH_SNAPSHOT"
        else:assert not new
    else:
        assert not new,"Journal changed without owned exec intent"
        if permission is not None and permission["permissionGrantedAtCheck"] is False:
            disposition="REFUSED_BEFORE_PRODUCER";producer_calls=0;write_attempts=0
except BaseException as error:
    accepted=False;errors.append("Operation custody: "+type(error).__name__+": "+str(error)[:2000])
# The original native subprocess has no PID field and inherits the verified
# producer group; group absence is the explicit custody claim, not a fabricated PID.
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
    if i==0:
        assert REQUEST["deadlineEpoch"]-time.time()>5;time.sleep(5)
source_ok=False;protected_ok=False;ledger_free=False
try:
    for name,want in PLAN["originalInputFiles"].items():
        b=read_raw(P(PLAN["inputRoot"])/name,65536);assert h(b)==want["sha256"] and len(b)==want["bytes"]
    for name,want in PLAN["controls"].items():assert h(read_raw(Q/name,65536))==want
    assert h(read_raw(PLAN["correctedNativePath"],65536))==PLAN["correctedNativeSHA256"]
    assert h(read_raw(PLAN["correctiveProducerPath"],65536))==PLAN["correctiveProducerSHA256"]
    assert h(read_raw(PLAN["preservedFolderPlan"]["path"],65536))==PLAN["preservedFolderPlan"]["sha256"]
    assert h(read_raw(PLAN["preservedNotePlan"]["path"],65536))==PLAN["preservedNotePlan"]["sha256"]
    for name,want in PLAN["priorJournalFiles"].items():
        b=read_raw(J/name,65536);assert h(b)==want["sha256"] and len(b)==want["bytes"]
    source_ok=True
    before=capture("PROTECTED-BEFORE.json",Q/"PROTECTED-BEFORE.json")
    after=capture("PROTECTED-AFTER.json",Q/"PROTECTED-AFTER.json")
    assert before==after==PLAN["protectedSnapshotExpected"]
    protected_ok=True
except BaseException as error:
    accepted=False;errors.append("Preservation: "+type(error).__name__+": "+str(error)[:2000])
try:
    ledger=P(PLAN["ledgerLock"]);assert all(not p.is_symlink() for p in (ledger,*ledger.parents))
    fd=os.open(ledger,os.O_RDONLY|os.O_NOFOLLOW)
    try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    finally:os.close(fd)
    ledger_free=True
except BaseException as error:errors.append("Ledger closure: "+type(error).__name__+": "+str(error)[:2000])
accepted=accepted and source_ok and protected_ok and ledger_free and not errors
if errors and disposition=="OBSERVED_F_RICH_SNAPSHOT":disposition="OBSERVED_RESULT_WITH_UNRESOLVED_CUSTODY_NO_RETRY"
assert time.time()<REQUEST["deadlineEpoch"]
result={"schema":"NotebookFRichSnapshotOperationResult.v1","atUTC":now(),"outcome":disposition,"snapshotObserved":accepted,"originalSnapshotResult":original_result,"invocation":invocation,"permissionGrantedAtCheck":permitted,"explicitAccountID":PLAN["explicitAccountID"],"accountResultSHA256":PLAN["accountReceipts"]["result"]["sha256"],"canonicalJournal":str(J),"priorWriteResultSHA256":PLAN["priorWriteReceipts"]["result"]["sha256"],"reconciliationResultSHA256":PLAN["reconciliationReceipts"]["result"]["sha256"],"operationKey":"snapshot-F-RICH","fixtureID":"F-RICH","folderID":PLAN["folderID"],"folderCreationResultSHA256":PLAN["folderCreationReceipts"]["result"]["sha256"],"noteCreationResultSHA256":PLAN["noteCreationReceipts"]["result"]["sha256"],"noteID":PLAN["noteID"],"producerReadReserveSeconds":98,"richInputSHA256":PLAN["noteFixture"]["sha256"],"richInputBytes":PLAN["noteFixture"]["bytes"],"richBodyFidelityAccepted":False,"notebookAcceptance":False,"correctiveProducerSHA256":PLAN["correctiveProducerSHA256"],"actualNativeSHA256":PLAN["correctedNativeSHA256"],"correctionPlanSHA256":ad["correctionPlanSHA256"],"parentJournalPreserved":source_ok,"producerExecIntentPresent":exec_intent is not None,"producerNativeCalls":producer_calls,"nativeWriteDispatchAttempts":write_attempts,"permissionNativeCallAttempts":permission["nativeResult"]["nativePermissionCallAttempts"] if permission is not None and permission.get("nativeResult") else None,"maximumCombinedNativeCalls":4,"notesLowLevelAppleEventCount":None,"sourceInputsUnchanged":source_ok,"protectedSnapshotUnchanged":protected_ok,"originalNativeChildPIDRecorded":False,"originalNativeChildInheritsPG":True,"originalNativeChildPID":None,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"evidence":custody,"errors":errors,"automaticRetry":False,"automaticSuccessor":False,"unknownOutcomePolicy":"READ_INCOMPLETE_NO_AUTOMATIC_RETRY","absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawr=(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode();assert len(rawr)<=32768
full=ownership and source_ok and ledger_free
out={"schema":"NotebookFRichSnapshotPhysicalClosure.v1","atUTC":now(),"outcome":"FULL_PHYSICAL_RETURN" if full else "HANDOFF_REQUIRED","resultSHA256":h(rawr),"snapshotObservedFromBoundEvidence":accepted,"operationOutcome":disposition,"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"ownershipCompleteForRecordedPrivateGroup":ownership,"originalNativePIDNotRecorded":True,"originalNativeInheritedGroupChecked":ownership,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"sourceAndProducerInputsUnchanged":source_ok,"parentJournalPreserved":source_ok,"protectedRetentionVerified":protected_ok,"ledgerReadOnlyLockFree":ledger_free,"automaticSuccessor":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawp=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode();assert len(rawp)<=32768
for name,data in [("OPERATION-RESULT.json",rawr),("PHYSICAL-CLOSURE.json",rawp)]:
    path=E/name
    with path.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
    os.chown(path,501,20);os.chmod(path,0o600)
packet={"phase":"PHYSICAL_TERMINAL","path":str(E/"PHYSICAL-CLOSURE.json"),"outcome":out["outcome"],"sha256":h(rawp),"resultSHA256":h(rawr),"bytes":len(rawp),"rawPhysicalBase64":base64.b64encode(rawp).decode(),"rawResultBase64":base64.b64encode(rawr).decode(),"rawEvidenceBase64":raws,"atUTC":out["atUTC"],"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}
serialized=json.dumps(packet);assert len(serialized.encode())<=262144
print(serialized,flush=True)
