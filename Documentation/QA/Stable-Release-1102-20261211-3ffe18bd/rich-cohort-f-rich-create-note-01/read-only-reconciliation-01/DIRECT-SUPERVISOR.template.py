"""NEW finite read-only reconciliation of exact F-RICH native-response candidate; uncertain note history remains immutable."""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,base64,signal,shutil,stat,socket,importlib.util,re,fcntl,pathlib,plistlib
sys.dont_write_bytecode=True
PLAN=ROOT_FILL_NOTE_RECONCILE_PLAN
AD=ROOT_FILL_NOTE_RECONCILE_ADMISSION
PAYLOAD=ROOT_FILL_NOTE_RECONCILE_CONTROL_PAYLOADS
ad=AD
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
assert PLAN["runtimeAdmission"] is False and PLAN["runtimeAuthority"] is None
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]=="rich-notes-f-rich-note-reconciliation" and ad["transportPhase"]=="note-reconcile-direct-execution-01"
assert ad["mode"]=="reconcile-note" and ad["fixtureID"]=="F-RICH" and ad["automaticSuccessor"] is False and ad["automaticRetry"] is False
assert ad["nativePermissionCallAttemptsMax"]==1 and ad["nativeCallsMax"]==3 and ad["notesWritesMax"]==0 and ad["combinedNativeCallsMax"]==4
assert ad["explicitAccountID"]==PLAN["explicitAccountID"] and ad["accountResultSHA256"]==PLAN["accountReceipts"]["result"]["sha256"]
assert ad["canonicalJournal"]==PLAN["canonicalJournal"] and ad["priorWriteResultSHA256"]==PLAN["priorWriteReceipts"]["result"]["sha256"]
assert ad["expectedTarget"]==PLAN["expectedTarget"]
assert ad["candidateNoteID"]==PLAN["candidateNoteID"] and ad["folderID"]==PLAN["folderID"] and ad["nativeCreateCallSHA256"]==PLAN["nativeCreateCall"]["sha256"]
assert ad["directProvider"] is True and ad["GCPWrites"] is False and ad["rootAdmissionReference"] and ad["sourceReviewReference"] and ad["peerJoinReference"]
assert isinstance(ad["peerScopes"],list)
assert ad["callerContract"]==PLAN["callerContract"]
assert ad["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
assert 118<end-time.time()<=140 and end-datetime.datetime.fromisoformat(ad["at"]).timestamp()==140
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"])
assert PLAN["wholeSeconds"]==140 and PLAN["activeSeconds"]==120 and PLAN["closureReserveSeconds"]==20 and PLAN["producerReadReserveSeconds"]==98
assert PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==33554432 and PLAN["osDiskBytes"]==4294967296 and PLAN["osRAMBytes"]==2684354560
for key in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(ad[key]) is int and ad[key]>=536870912
Q=Path(PLAN["controlRoot"]);ev=Q;N=Path(PLAN["evidenceRoot"]);C=N/"caller";I=Path(PLAN["inputRoot"]);J=Path(PLAN["canonicalJournal"])
assert Q.parent==N.parent==I.parent==J.parent and len({Q,N,I,J})==4 and not os.path.lexists(Q) and not os.path.lexists(N)
assert J.name=="rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c"
assert J.is_dir() and not J.is_symlink() and sorted(p.name for p in J.iterdir())==sorted(PLAN["priorJournalFiles"]) and not os.path.lexists(J/"note-F-RICH-RESULT.json")
for p in (I,*I.parents):assert p.is_dir() and not p.is_symlink()
assert I.stat().st_uid==I.parent.stat().st_uid==501 and I.stat().st_gid==I.parent.stat().st_gid==20
assert os.stat("/dev/console").st_uid==501
assert sha(PLAN["identityModulePath"])==PLAN["identityModuleSHA256"]
spec=importlib.util.spec_from_file_location("original_permission_identity",PLAN["identityModulePath"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
provider=m.process_identity(os.getpid());assert provider and provider["pid"]==provider["pgid"]==os.getpid()
print(json.dumps({"phase":"DIRECT_PROVIDER_ENTRY","at":now(),"identity":provider,"wholeDeadlineUTC":ad["absoluteDeadlineUTC"],"readOnlyNoteReconciliation":True,"GCPWrites":False}),flush=True)
CAP=16*1024**2;RESERVE=64*1024
procs=[];handles=[];local=[];mac_closure={}
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())

def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original metadata cap, now inside the unchanged Mac forecast"
 assert allocated()+len(b)+4096<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(ev/name,501,20);os.chmod(ev/name,0o600)
 assert allocated()<=PLAN["ownNEWBytes"],"Original combined Mac NEW cap"
 return hashlib.sha256(b).hexdigest()

def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)

def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)

def ownedargv(code):
 return ["/usr/bin/env","PYTHONDONTWRITEBYTECODE=1","/usr/bin/python3","-c",code]

def jsonlines(path):
 found=[]
 for b in path.read_bytes().splitlines():
  try:found.append(json.loads(b))
  except (UnicodeDecodeError,json.JSONDecodeError):pass
 return found

def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass

def allocated():
 total=0
 for root in (ev,N,J):
  if os.path.lexists(root):
   assert root.is_dir() and not root.is_symlink()
   total+=root.lstat().st_blocks*512
   for p in root.rglob("*"):
    assert not p.is_symlink()
    total+=p.lstat().st_blocks*512
 return total

def md(args,t=4,work=True):
 timeout=remaining(t,work);q=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 stdout=q.stdout.encode();stderr=q.stderr.encode()
 limit=PLAN["metadataPSCapBytes"] if args[:2]==["/bin/ps","-axo"] else 262144
 diagnostic={"command":args[0],"returncode":q.returncode,"stdoutBytes":len(stdout),"stderrBytes":len(stderr),"stdoutRowCount":len(q.stdout.splitlines()),"stdoutSHA256":hashlib.sha256(stdout).hexdigest(),"stderrSHA256":hashlib.sha256(stderr).hexdigest(),"limitBytes":limit}
 assert q.returncode==0 and len(stdout)+len(stderr)<=limit,diagnostic
 return q.stdout

def read_raw(path,limit):
    p=Path(path)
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
B=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7")
ledger=pathlib.Path(PLAN["ledgerLock"]).parent
managed=pathlib.Path("/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes")
plan=PLAN["protectedExistingCohort"]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
call=lambda argv:md(argv,t=4,work=False)
def snapshot():
    out={}
    for n,expected in plan["protectedState"].items():
        p=ledger/n;assert not p.is_symlink() and h(p)==expected,n;out[n]=expected
    current=[]
    for p in sorted(managed.rglob("*")):
        assert not p.is_symlink(),str(p)
        if p.is_file():current.append({"name":str(p.relative_to(managed)),"bytes":p.stat().st_size,"sha256":h(p)})
    assert current==plan["managedFiles"],"Managed files changed"
    for v in plan["protectedLocalFiles"]:
        p=B/"library"
        for part in pathlib.PurePosixPath(v["name"]).parts:p=p/part;assert not p.is_symlink()
        assert p.stat().st_size==v["bytes"] and h(p)==v["sha256"]
    assert all(not os.path.lexists(ledger/n) for n in ["pending.json","entry-window.json"])
    pre=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
    pref=plistlib.loads(call(pre+["/usr/bin/defaults","export","com.davidpovarsky.NotebookHebrew.QA.d2f85ca0","-"]).encode())
    config={"configuration":json.loads(pref["AppleNotesSync.configuration.v1"]),"direction":pref["AppleNotesSync.direction.v2"],"batchSize":pref["AppleNotesSync.batchSize.v2"]}
    assert config==plan["configuration"]
    return {"protectedState":out,"managedFiles":current,"protectedLocalFiles":plan["protectedLocalFiles"],"configuration":config}
PROVIDER_RAW=read_raw(PLAN["retainedStageProviderPath"],65536)
proof={}
for name,row in PLAN["stageReceipts"].items():
    b=read_raw(row["path"],65536);assert hashlib.sha256(b).hexdigest()==row["sha256"];proof[name]=json.loads(b)
assert hashlib.sha256(PROVIDER_RAW).hexdigest()==PLAN["stageProviderSHA256"]
pv=json.loads(PROVIDER_RAW);j=pv["job"]
assert pv["ok"] is True and j["id"]==PLAN["stageProviderJobID"] and j["status"]=="succeeded" and j["exit_code"]==0 and j["error"] is None and j["output_truncated"] is False
r=proof["result"];ph=proof["physical"];ag=proof["aggregate"]
assert r["outcome"]=="PASS_RICH_INPUT_STAGE" and r["fileCount"]==30 and r["payloadBytes"]==42161 and r["unchanged"] is True and r["protectedBefore"]==r["protectedAfter"]
assert {x["name"]:{"bytes":x["bytes"],"sha256":x["sha256"]} for x in r["files"]}==PLAN["originalInputFiles"]
assert r["nativeAppLaunches"]==r["nativeNotesCalls"]==r["syntaxCalls"]==0
assert ph["outcome"]=="FULL_PHYSICAL_RETURN" and ph["stageResultSHA256"]==PLAN["stageReceipts"]["result"]["sha256"] and ph["completeStageFilesVerified"] is True and ph["ledgerReadOnlyLockFree"] is True
assert len(ph["samples"])==2 and all(not x["remaining"] for x in ph["samples"])
assert ag["outcome"]=="FULL_RECORDED_CHILD_RETURN" and ag["remote"]["externalReadNaturalExit"]==0 and ag["remote"]["receipt"]["sha256"]==PLAN["stageReceipts"]["physical"]["sha256"]
assert len(ag["directKnownChildObservations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in ag["directKnownChildObservations"])
last=json.loads(j["output"].splitlines()[-1])
assert last["status"]=="PASS" and last["physicalSHA256"]==PLAN["stageReceipts"]["aggregate"]["sha256"] and last["workerResultSHA256"]==PLAN["stageReceipts"]["result"]["sha256"] and last["macPhysicalSHA256"]==PLAN["stageReceipts"]["physical"]["sha256"]
assert datetime.datetime.fromisoformat(j["finished_at"])<datetime.datetime.fromisoformat(r["phaseDeadlineUTC"])
for name,want in PLAN["originalInputFiles"].items():
    b=read_raw(I/name,65536);assert hashlib.sha256(b).hexdigest()==want["sha256"] and len(b)==want["bytes"]
decoded={}
assert set(PAYLOAD)==set(PLAN["transportPayloads"])
for name,row in PAYLOAD.items():
    assert Path(name).name==name
    b=base64.b64decode(row["base64"],validate=True)
    assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==PLAN["controls"][name]
    decoded[name]=b
for name,row in PLAN["retainedControls"].items():
    b=read_raw(row["path"],65536)
    assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]==PLAN["controls"][name]
    decoded[name]=b
assert set(decoded)==set(PLAN["controls"])
# The completed account getter supplies only this explicit ID; permission is checked afresh before exec.
previous={}
for name,row in PLAN["accountReceipts"].items():
    b=read_raw(row["path"],65536);assert hashlib.sha256(b).hexdigest()==row["sha256"];previous[name]=json.loads(b)
pp=json.loads(decoded["ACCOUNT-PROVIDER.raw.json"]);pj=pp["job"]
assert pp["ok"] is True and pj["id"]==PLAN["accountProviderJobID"] and pj["status"]=="succeeded" and pj["exit_code"]==0 and pj["error"] is None and pj["output_truncated"] is False
pr=previous["result"];pf=previous["physical"];pa=previous["aggregate"];nr=pr["nativeResult"]
assert pr["outcome"]=="QUALIFIED_DEFAULT_ACCOUNT_ID" and pr["defaultAccountIDReadCompleted"] is True and pr["producerInputsUnchanged"] is True and pr["notesWrites"]==0
assert pr["defaultAccountID"]==nr["defaultAccountID"]==PLAN["explicitAccountID"] and pr["notesReadCommandAttempts"]==nr["notesReadCommandAttempts"]==1
assert nr["defaultAccountIDReadCompleted"] is True and nr["rawOSStatus"]==0 and nr["permissionGrantedAtCheck"] is True and nr["permissionCheckReturned"] is True and nr["askUserIfNeeded"] is False
assert nr["beforeRead"]==nr["afterRead"]==nr["before"]==nr["after"] and nr["before"]["count"]==1 and nr["before"]["instance"]==PLAN["expectedTarget"]
assert pf["outcome"]=="FULL_PHYSICAL_RETURN" and pf["resultSHA256"]==PLAN["accountReceipts"]["result"]["sha256"] and pf["sourceAndProducerInputsUnchanged"] is True and pf["ledgerReadOnlyLockFree"] is True
assert pf["defaultAccountIDReadCompletedFromCaller"] is True and pf["defaultAccountID"]==PLAN["explicitAccountID"]
assert pf["callerContract"]["prefix"]==PLAN["callerContract"]["prefix"] and pf["callerContract"]["pythonPath"]==PLAN["callerContract"]["pythonPath"] and pf["callerContract"]["osascriptPath"]==PLAN["callerContract"]["osascriptPath"]
assert len(pf["samples"])==2 and all(not x["remaining"] for x in pf["samples"])
assert pa["outcome"]=="FULL_RECORDED_CHILD_RETURN" and pa["remote"]["externalReadNaturalExit"]==0 and pa["remote"]["receipt"]["sha256"]==PLAN["accountReceipts"]["physical"]["sha256"]
assert len(pa["directKnownChildObservations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in pa["directKnownChildObservations"])
pt=json.loads(pj["output"].splitlines()[-1])
assert pt["status"]=="COMPLETED_DEFAULT_ACCOUNT_READ" and pt["defaultAccountIDReadCompleted"] is True and pt["defaultAccountID"]==PLAN["explicitAccountID"] and pt["physicalSHA256"]==PLAN["accountReceipts"]["aggregate"]["sha256"] and pt["workerResultSHA256"]==PLAN["accountReceipts"]["result"]["sha256"] and pt["macPhysicalSHA256"]==PLAN["accountReceipts"]["physical"]["sha256"]
assert datetime.datetime.fromisoformat(pj["finished_at"])<datetime.datetime.fromisoformat(pf["absoluteDeadlineUTC"])
# Preserve the failed canonical attempt and its real physical/provider return.
failed={}
for name,row in PLAN["priorWriteReceipts"].items():
    b=read_raw(row["path"],65536);assert hashlib.sha256(b).hexdigest()==row["sha256"];failed[name]=json.loads(b)
wp=json.loads(decoded["PRIOR-WRITE-PROVIDER.raw.json"]);wj=wp["job"]
assert wp["ok"] is True and wj["id"]==PLAN["priorWriteProviderJobID"] and wj["status"]=="succeeded" and wj["exit_code"]==0 and wj["error"] is None and wj["output_truncated"] is False
wr=failed["result"];wf=failed["physical"];wa=failed["aggregate"]
assert wr["outcome"]=="UNCERTAIN_DO_NOT_RETRY_WRITE" and wr["noteCreationObserved"] is False and wr["originalNoteResult"] is None
assert wr["invocation"]==PLAN["priorWriteInvocation"] and wr["explicitAccountID"]==PLAN["explicitAccountID"] and wr["canonicalJournal"]==str(J)
assert wr["entryDirectChildExitCode"]==1 and wr["entryWasStopped"] is False and wr["nativeWriteDispatchAttempts"]==1 and wr["errors"]==[]
assert wr["sourceInputsUnchanged"] is True and wr["protectedSnapshotUnchanged"] is True
assert wf["outcome"]=="FULL_PHYSICAL_RETURN" and wf["resultSHA256"]==PLAN["priorWriteReceipts"]["result"]["sha256"] and wf["noteCreationObservedFromBoundEvidence"] is False
assert wf["sourceAndProducerInputsUnchanged"] is True and wf["protectedRetentionVerified"] is True and wf["ledgerReadOnlyLockFree"] is True and wf["originalNativePIDNotRecorded"] is True
assert len(wf["samples"])==2 and all(not x["remaining"] for x in wf["samples"])
assert wa["outcome"]=="FULL_RECORDED_CHILD_RETURN" and wa["remote"]["externalReadNaturalExit"]==0 and wa["remote"]["receipt"]["sha256"]==PLAN["priorWriteReceipts"]["physical"]["sha256"]
assert len(wa["directKnownChildObservations"])==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in wa["directKnownChildObservations"])
wt=json.loads(wj["output"].splitlines()[-1])
assert wt["status"]=="COMPLETED_WITHOUT_ACCEPTED_F_RICH_NOTE" and wt["noteCreationObserved"] is False and wt["physicalSHA256"]==PLAN["priorWriteReceipts"]["aggregate"]["sha256"] and wt["workerResultSHA256"]==PLAN["priorWriteReceipts"]["result"]["sha256"] and wt["macPhysicalSHA256"]==PLAN["priorWriteReceipts"]["physical"]["sha256"]
assert datetime.datetime.fromisoformat(wj["finished_at"])<datetime.datetime.fromisoformat(wr["absoluteDeadlineUTC"])
assert wr["parentJournalPreserved"] is True and wr["folderID"]==PLAN["folderID"] and wr["richInputSHA256"]==PLAN["noteFixture"]["sha256"] and wr["richInputBytes"]==966
assert {v["tag"]:{"bytes":v["bytes"],"sha256":v["sha256"]} for v in wr["evidence"] if v["path"].startswith(str(J)+"/")}==PLAN["failedNoteFiles"]
assert all(PLAN["priorJournalFiles"][name]==row for name,row in PLAN["failedNoteFiles"].items()) and len(PLAN["priorJournalFiles"])==18
original=read_raw(I/"native-notes.applescript",65536)
assert original.count(b"repeat with offset from 1 to expectedCount")==1 and original.count(b"item (8 + offset) of argv")==1
corrected=original.replace(b"repeat with offset from 1 to expectedCount",b"repeat with attachmentIndex from 1 to expectedCount").replace(b"item (8 + offset) of argv",b"item (8 + attachmentIndex) of argv")
assert hashlib.sha256(corrected).hexdigest()==PLAN["correctedNativeSHA256"] and read_raw(PLAN["correctedNativePath"],65536)==corrected
assert hashlib.sha256(read_raw(PLAN["correctiveProducerPath"],65536)).hexdigest()==PLAN["correctiveProducerSHA256"]
for row in PLAN["preservedOperationPlans"]:
    assert hashlib.sha256(read_raw(row["path"],65536)).hexdigest()==row["sha256"]
nativeRaw=read_raw(PLAN["nativeCreateCall"]["path"],65536)
assert len(nativeRaw)==PLAN["nativeCreateCall"]["bytes"] and hashlib.sha256(nativeRaw).hexdigest()==PLAN["nativeCreateCall"]["sha256"]
nc=json.loads(nativeRaw)
assert nc["scopeUUID"]==PLAN["scopeUUID"] and nc["mode"]=="create-note" and nc["exit"]==0 and nc["stderr"]==""
assert nc["stdout"]==PLAN["candidateNoteID"]+"\t"+PLAN["noteFixture"]["title"]+"\t1\n"
intentRaw=read_raw(PLAN["nativeCreateCallIntent"]["path"],65536)
assert len(intentRaw)==PLAN["nativeCreateCallIntent"]["bytes"] and hashlib.sha256(intentRaw).hexdigest()==PLAN["nativeCreateCallIntent"]["sha256"]
ni=json.loads(intentRaw)
assert ni["write"] is True and ni["mode"]=="create-note" and ni["scopeUUID"]==PLAN["scopeUUID"]
assert ni["argv"]==["/usr/bin/osascript",PLAN["correctedNativePath"],"create-note",PLAN["explicitAccountID"],PLAN["folderName"],PLAN["folderID"],PLAN["noteFixture"]["title"],str(I/PLAN["noteFixture"]["inputPath"])]
folderRaw=read_raw(J/"folder-main-RESULT.json",65536)
assert hashlib.sha256(folderRaw).hexdigest()==PLAN["parentFolderCanonicalSHA256"] and json.loads(folderRaw)["value"]==PLAN["parentFolderValue"]
pre=PLAN["callerContract"]["prefix"]
assert pre==["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
assert md(pre+["/bin/launchctl","managername"]).strip()=="Aqua"
pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
report=md(["/usr/bin/memory_pressure","-Q"]);match=re.search(r"free percentage:\s*(\d+)%",report);assert match
available=total*int(match.group(1))//100;free=shutil.disk_usage("/System/Volumes/Data").free
needDisk=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]+PLAN["ownNEWBytes"];needRAM=PLAN["osRAMBytes"]+ad["peerAdditionalRAMBytes"]+PLAN["ownRAMBytes"]
assert pressure==1 and free>=needDisk and available>=needRAM,{"free":free,"needDisk":needDisk,"freeRAM":available,"needRAM":needRAM,"pressure":pressure}
rows=[]
for line in md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
    x=line.strip().split(None,4)
    if len(x)==5 and any(k in x[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(x)
assert not rows,{"unexpectedProducerRows":rows}
ledgerLock=Path(PLAN["ledgerLock"])
assert all(not p.is_symlink() for p in (ledgerLock,*ledgerLock.parents))
lockfd=os.open(ledgerLock,os.O_RDONLY|os.O_NOFOLLOW)
try:
    fcntl.flock(lockfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    protectedBefore=snapshot();assert protectedBefore==PLAN["protectedSnapshotExpected"]
    journalBefore={"path":str(J),"existed":os.path.lexists(J),"files":{}}
    if os.path.lexists(J):
        assert J.is_dir() and not J.is_symlink() and J.stat().st_uid==501 and J.stat().st_gid==20
        names=sorted(p.name for p in J.iterdir());assert len(names)<=64
        totalPrior=0
        for name in names:
            b=read_raw(J/name,65536);totalPrior+=len(b);assert totalPrior<=131072
            journalBefore["files"][name]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
    assert journalBefore["existed"] is True and journalBefore["files"]==PLAN["priorJournalFiles"],"Prior canonical intent/error and complete failed journal must remain exact"
except BaseException:
    os.close(lockfd);lockfd=None;raise
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat(ad["startByUTC"]) and active-time.time()>98
for p in (Q,N):p.mkdir(mode=0o700);os.chown(p,501,20)
for name,b in decoded.items():save(name,b);os.chmod(Q/name,0o644)
adraw=(json.dumps(ad,ensure_ascii=False,indent=2)+"\n").encode();adsha=save("ADMISSION.actual.json",adraw)
save("PLAN.actual.json",(json.dumps(PLAN,ensure_ascii=False,indent=2)+"\n").encode())
save("STAGE-PROVIDER.raw.json",PROVIDER_RAW)
persist("PROTECTED-BEFORE.json",protectedBefore)
persist("JOURNAL-BEFORE.json",journalBefore)
assert isinstance(ACTUAL_SOURCE,bytes) and len(ACTUAL_SOURCE)<131072
save("DIRECT-SUPERVISOR.actual.py",ACTUAL_SOURCE)
pythonDeadline=datetime.datetime.fromtimestamp(active,datetime.timezone.utc).isoformat()
command=pre+["/usr/bin/python3",str(Q/"reconcile_f_rich_entry.py"),"--fixtures",str(I),"--evidence",str(C),"--deadline-utc",pythonDeadline,"--admission",str(Q/"ADMISSION.actual.json"),"--admission-sha256",adsha]
persist("DIRECT-ADMISSION.json",{"at":now(),"providerIdentity":provider,"sourceControls":PLAN["controls"],"callerContract":PLAN["callerContract"],"command":command,"admissionSHA256":adsha,"capacity":{"freeBytes":free,"requiredDiskBytes":needDisk,"availableRAMBytes":available,"requiredRAMBytes":needRAM,"pressure":pressure},"stageAuthority":PLAN["stageReceipts"],"accountPredecessor":PLAN["accountReceipts"],"nativePermissionCallAttemptsMax":1,"nativeCallsMax":3,"notesWritesMax":0,"combinedNativeCallsMax":4,"canonicalJournal":str(J),"GCPWrites":False})
result={"outcome":"FAILED_OR_UNKNOWN","mode":"reconcile-note","fixtureID":"F-RICH","at":now(),"automaticRetry":False,"automaticSuccessor":False,"readOnlyNoteReconciliation":True,"physicalClosureRequired":True}
p=None;stopped=False;start=time.monotonic()
try:
    out=(ev/"STDOUT.log").open("xb",buffering=0);err=(ev/"STDERR.log").open("xb",buffering=0);handles.extend((out,err))
    for f in handles:os.fchown(f.fileno(),501,20);os.fchmod(f.fileno(),0o600)
    assert remaining(120,work=True)>98
    p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(p)
    identity=m.process_identity(p.pid);assert identity and identity["pid"]==identity["pgid"]==p.pid and identity["ppid"]==os.getpid()
    persist("CALLER-LAUNCH.json",{"at":now(),"identity":identity,"command":command})
    print(json.dumps({"phase":"NOTE_RECONCILE_CALLER_ENTRY","at":now(),"identity":identity,"readOnlyNoteReconciliation":True}),flush=True)
    for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
    streams={p.stdout.fileno():out,p.stderr.fileno():err}
    while streams or p.poll() is None:
        allowance=remaining(work=True)
        assert shutil.disk_usage("/System/Volumes/Data").free>=PLAN["osDiskBytes"]+ad["peerAdditionalBudgetBytes"]
        assert allocated()<=PLAN["ownNEWBytes"]
        rd,_,_=select.select(list(streams),[],[],allowance)
        for fileno in rd:
            b=os.read(fileno,65536)
            if b:
                assert used()+len(b)<=CAP-RESERVE
                streams[fileno].write(b)
            else:del streams[fileno]
    result.update(outcome="CALLER_TERMINAL",entryDirectChildExitCode=p.returncode,inspectIntentPresent=os.path.lexists(C/"READ-01-INTENT.json"))
    # Only this separate inspection result is new; the failed canonical journal is immutable.
except BaseException as exc:result.update(error=type(exc).__name__+": "+str(exc)[:2000],callerOutcomeUncertain=p is not None)
finally:
    if p is not None and p.poll() is None:stopped=True;stop_local(p)
    for f in handles:f.close()
    try:
        protectedAfter=snapshot();assert protectedAfter==protectedBefore
        persist("PROTECTED-AFTER.json",protectedAfter)
        journalAfter={"path":str(J),"existed":os.path.lexists(J),"files":{}}
        assert J.is_dir() and not J.is_symlink()
        names=sorted(p.name for p in J.iterdir());assert names==sorted(PLAN["priorJournalFiles"])
        for name in names:
            b=read_raw(J/name,65536);journalAfter["files"][name]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
        assert journalAfter==journalBefore
        persist("JOURNAL-AFTER.json",journalAfter)
    except BaseException as exc:result["protectedPreservationError"]=type(exc).__name__+": "+str(exc)[:2000]
    finally:
        if lockfd is not None:os.close(lockfd);lockfd=None
    result.update(at=now(),elapsedSeconds=time.monotonic()-start,entryDirectChildExitCode=p.poll() if p is not None else None,entryWasStopped=stopped)
    try:persist("TRANSPORT-RESULT.json",result,terminal=True)
    except BaseException as exc:
        result["transportPersistenceError"]=type(exc).__name__+": "+str(exc)[:2000]
        print(json.dumps({"phase":"TRANSPORT_PERSISTENCE_FAILED","error":result["transportPersistenceError"]}),flush=True)
# A transport failure never skips the independent physical attempt.
try:
    assert p is not None and p.poll() is not None
    request={"mode":"reconcile-note","fixtureID":"F-RICH","deadlineEpoch":end-2,"entryPID":p.pid,"entryPGID":p.pid,"entryTerminalObserved":True,"entryDirectChildExitCode":p.returncode,"entryWasStopped":stopped,"admissionSHA256":adsha}
    physical=decoded["NOTE-RECONCILE-PHYSICAL.template.py"].decode()
    replacements={"REQUEST=ROOT_FILL_PHYSICAL_REQUEST":"REQUEST="+repr(request),"PLAN=ROOT_FILL_NOTE_RECONCILE_PLAN":"PLAN="+repr(PLAN)}
    for key,value in replacements.items():
        assert physical.splitlines().count(key)==1;physical=physical.replace("\n"+key+"\n","\n"+value+"\n")
    allowance=end-time.time()-2;assert allowance>6
    cp=subprocess.Popen(ownedargv(physical),stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
    try:
        persist("PHYSICAL-LAUNCH.json",{"at":now(),"pid":cp.pid,"pgid":cp.pid})
        a,b=cp.communicate(timeout=allowance)
    except BaseException:stop_local(cp);raise
    assert len(a)<=256*1024 and len(b)<=128*1024
    save("PHYSICAL-STDERR.log",b);j=json.loads(a);assert j["phase"]=="PHYSICAL_TERMINAL"
    rawp=base64.b64decode(j.pop("rawPhysicalBase64"),validate=True);rawr=base64.b64decode(j.pop("rawResultBase64"),validate=True)
    assert hashlib.sha256(rawp).hexdigest()==j["sha256"] and hashlib.sha256(rawr).hexdigest()==j["resultSHA256"]
    evidence=j.pop("rawEvidenceBase64")
    assert isinstance(evidence,dict) and sum(len(base64.b64decode(v,validate=True)) for v in evidence.values())<=98304
    for name,value in evidence.items():
        assert re.fullmatch("[A-Za-z0-9_.-]+",name)
        save("CUSTODY-"+name,base64.b64decode(value,validate=True))
    save("PHYSICAL-CLOSURE.mac-raw.json",rawp);save("RESULT.mac-raw.json",rawr)
    mac_closure={"externalReadPID":cp.pid,"externalReadPGID":cp.pid,"externalReadNaturalExit":cp.returncode,"receipt":j}
    assert cp.returncode==0 and j["outcome"]=="FULL_PHYSICAL_RETURN"
except BaseException as exc:mac_closure.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
    for iteration in range(2):
        q=md(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],t=remaining(1),work=False)
        rows=[]
        for line in q.splitlines():
            f=line.split(None,3)
            if len(f)==4 and (int(f[0]) in known or int(f[2]) in known):rows.append(line.strip())
        local.append({"at":now(),"available":True,"remainingRecordedOwnedRows":rows})
        if iteration==0:assert remaining(1)>.5;time.sleep(.5)
except BaseException as exc:local.append({"at":now(),"available":False,"error":type(exc).__name__+": "+str(exc)[:2000]})
full=mac_closure.get("externalReadNaturalExit")==0 and mac_closure.get("outcome")!="HANDOFF_REQUIRED" and "error" not in mac_closure and mac_closure.get("receipt",{}).get("outcome")=="FULL_PHYSICAL_RETURN" and len(local)==2 and all(x["available"] and not x["remainingRecordedOwnedRows"] for x in local) and time.time()<=end
physical={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","mode":"reconcile-note","fixtureID":"F-RICH","remote":mac_closure,"directKnownChildObservations":local,"providerIdentity":provider,"directProviderNaturalTerminalRequired":True,"withinOriginalWholeDeadline":time.time()<=end,"automaticSuccessor":False,"retainedBytesNotFreed":True}
try:physical_sha=persist("PHYSICAL-CLOSURE.json",physical,physical=True)
except BaseException as exc:
    physical_sha=None;full=False
    print(json.dumps({"phase":"PHYSICAL_PERSISTENCE_FAILED","error":type(exc).__name__+": "+str(exc)[:2000],"record":physical}),flush=True)
operation=json.loads((ev/"RESULT.mac-raw.json").read_bytes()) if (ev/"RESULT.mac-raw.json").is_file() else {}
completed=full and p is not None and p.poll() is not None and "transportPersistenceError" not in result
qualified=completed and not stopped and p.returncode==0 and operation.get("inspectionQualified") is True
print(json.dumps({"phase":"DIRECT_PROVIDER_TERMINAL","at":now(),"providerIdentity":provider,"status":"COMPLETED_NOTE_RECONCILIATION" if qualified else ("COMPLETED_WITHOUT_QUALIFIED_INSPECTION" if completed else "FAILED_OR_HANDOFF_REQUIRED"),"inspectionQualified":qualified,"inspectionOutcome":operation.get("outcome"),"candidateNoteID":PLAN["candidateNoteID"],"observedNoteID":operation.get("observedNoteID") if qualified else None,"folderID":PLAN["folderID"],"attachmentCount":operation.get("attachmentCount") if qualified else None,"bodySHA256":operation.get("bodySHA256") if qualified else None,"plaintextSHA256":operation.get("plaintextSHA256") if qualified else None,"canonicalSuccessAdopted":False,"explicitAccountID":PLAN["explicitAccountID"],"canonicalJournal":str(J),"priorIntentDisposition":"RETAINED_NO_RETRY_AUTHORITY","nativeReadCommandAttempts":operation.get("nativeReadCommandAttempts"),"notesLowLevelAppleEventCount":None,"notesWrites":0,"producerInvoked":False,"callerContract":PLAN["callerContract"],"physical":physical,"physicalSHA256":physical_sha,"evidence":str(ev),"workerResultPath":str(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"workerResultSHA256":sha(ev/"RESULT.mac-raw.json") if (ev/"RESULT.mac-raw.json").is_file() else None,"macPhysicalPath":str(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"macPhysicalSHA256":sha(ev/"PHYSICAL-CLOSURE.mac-raw.json") if (ev/"PHYSICAL-CLOSURE.mac-raw.json").is_file() else None,"GCPWrites":False,"automaticRetry":False,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if completed else 1)
