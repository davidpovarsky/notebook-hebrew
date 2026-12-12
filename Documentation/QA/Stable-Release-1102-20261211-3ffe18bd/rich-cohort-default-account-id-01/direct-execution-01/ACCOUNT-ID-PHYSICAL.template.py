"""Default-account-ID read binding of the existing finite two-observation physical return."""
import base64,datetime,fcntl,hashlib,json,os,pathlib,socket,stat,subprocess,time
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
PLAN=ROOT_FILL_ACCOUNT_ID_PLAN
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
assert REQUEST["mode"]=="default-account-id" and REQUEST["entryTerminalObserved"] is True
Q=P(PLAN["controlRoot"]);E=P(PLAN["evidenceRoot"]);C=E/"caller"
adraw=read_raw(Q/"ADMISSION.actual.json",32768)
assert h(adraw)==REQUEST["admissionSHA256"]
ad=json.loads(adraw);assert ad["rootAllocationConfirmed"] is True and ad["phase"]=="rich-notes-default-account-id"
assert ad["expectedTarget"]==PLAN["expectedTarget"] and ad["defaultAccountIDReadOnly"] is True
entry_raw=read_raw(C/"ENTRY.json",65536);entry=json.loads(entry_raw)
rawr=read_raw(C/"RESULT.json",65536);r=json.loads(rawr)
assert h(rawr)==REQUEST["resultSHA256"]
assert entry["schema"]=="NotebookDefaultAccountCallerEntry.v1" and r["schema"]=="NotebookDefaultAccountCallerResult.v1"
assert entry["admissionSHA256"]==REQUEST["admissionSHA256"]
assert entry["uid"]==entry["euid"]==501 and entry["pythonInvocationPath"]=="/usr/bin/python3" and entry["osascriptPath"]=="/usr/bin/osascript"
assert entry["pid"]==r["pid"] and entry["pgid"]==r["pgid"] and entry["nonce"]==r["nonce"]
assert entry["producerInputs"]==PLAN["producerInputHashes"] and entry["jxaSHA256"]==PLAN["controls"]["default-account-id.js"]
assert r["producerInputsUnchanged"] is True and r["notesWrites"]==0 and r["notesLowLevelAppleEventCount"] is None and r["automaticSuccessor"] is False and r["retry"] is False
assert r["notesReadCommandAttempts"] in (None,0,1) and entry["expectedTarget"]==PLAN["expectedTarget"]
intent=json.loads(read_raw(C/"CALL-INTENT.json",8192))
assert intent["notesWrite"] is False and intent["defaultAccountIDReadOnly"] is True and intent["freshPermissionRequired"] is True and intent["askUserIfNeeded"] is False
assert intent["readCommand"]=="defaultAccount.id()"
assert intent["argv"]==entry["argv"]==["/usr/bin/osascript","-l","JavaScript",str(Q/"default-account-id.js"),entry["nonce"],str(entry["pid"])]
pids={REQUEST["entryPID"],entry["pid"]};pgs={REQUEST["entryPGID"],entry["pgid"]}
child=r["nativeChild"]
if child is not None:
    recorded=json.loads(read_raw(C/"CALL-CHILD.json",4096))
    assert recorded["pid"]==child["pid"] and recorded["pgid"]==child["pgid"]==entry["pgid"]
    pids.add(child["pid"]);pgs.add(child["pgid"])
else:
    assert not os.path.lexists(C/"CALL-CHILD.json") and r["childExitCode"] is None
native=r["nativeResult"]
permitted=False;qualified=False
if native is not None:
    assert child is not None and native["schema"]=="NotebookNotesDefaultAccountID.v1" and native["nonce"]==entry["nonce"]
    assert native["askUserIfNeeded"] is False and native["notesWrites"]==0 and native["notesLowLevelAppleEventCount"] is None
    assert native["expectedTarget"]==PLAN["expectedTarget"] and native["notesReadCommandAttempts"] in (0,1) and native["readCommand"]=="defaultAccount.id()"
    assert native["nativePermissionCallAttempts"] in (0,1) and native["targetBundleID"]=="com.apple.Notes"
    caller=native["caller"]
    assert caller["pid"]==child["pid"] and caller["ppid"]==entry["pid"] and caller["pgid"]==entry["pgid"] and caller["uid"]==caller["euid"]==501
    permitted=native["permissionGrantedAtCheck"] is True and native["permissionCheckReturned"] is True and native["rawOSStatus"]==0 and native["before"]==native["after"] and native["before"]["count"]==1 and native["before"]["instance"]==PLAN["expectedTarget"] and r["childExitCode"]==0
    value=native["defaultAccountID"]
    qualified=permitted and native["outcome"]=="QUALIFIED_DEFAULT_ACCOUNT_ID" and native["defaultAccountIDReadCompleted"] is True and native["notesReadCommandAttempts"]==1 and native["notesReadCommandReturned"] is True and native["beforeRead"]==native["afterRead"]==native["before"] and isinstance(value,str) and 0<len(value)<=1024 and all(ord(c)>=32 and ord(c)!=127 for c in value)
    assert r["notesReadCommandAttempts"]==native["notesReadCommandAttempts"]
else:
    assert r["notesReadCommandAttempts"] is None
assert r["permissionGrantedAtCheck"] is permitted and r["defaultAccountIDReadCompleted"] is qualified
assert r["defaultAccountID"]==(native["defaultAccountID"] if qualified else None)
samples=[]
for i in range(2):
    left=REQUEST["deadlineEpoch"]-time.time();assert left>0
    q=subprocess.run(["/bin/ps","-axo","pid=,pgid="],capture_output=True,text=True,timeout=min(4,left))
    assert q.returncode==0 and len(q.stdout.encode())+len(q.stderr.encode())<=PLAN["metadataPSCapBytes"]
    rows=[]
    for line in q.stdout.splitlines():
        s=line.split()
        assert len(s)==2
        if int(s[0]) in pids or int(s[1]) in pgs:rows.append([int(s[0]),int(s[1])])
    samples.append({"atUTC":now(),"remaining":rows});assert not rows
    if i==0:
        assert REQUEST["deadlineEpoch"]-time.time()>5
        time.sleep(5)
for name,want in PLAN["producerInputHashes"].items():assert h(read_raw(P(PLAN["inputRoot"])/name,65536))==want
for name,want in PLAN["controls"].items():assert h(read_raw(Q/name,65536))==want
ledger=P(PLAN["ledgerLock"])
assert all(not p.is_symlink() for p in (ledger,*ledger.parents))
fd=os.open(ledger,os.O_RDONLY|os.O_NOFOLLOW)
try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
finally:os.close(fd)
custody=[]
for name,limit in [("ENTRY.json",65536),("CALL-INTENT.json",8192),("CALL-CHILD.json",4096),("CALL-RESULT.json",524288),("RESULT.json",65536)]:
    p=C/name
    if os.path.lexists(p):
        b=read_raw(p,limit);custody.append({"name":name,"bytes":len(b),"sha256":h(b)})
assert time.time()<REQUEST["deadlineEpoch"]
out={"schema":"NotebookNotesDefaultAccountPhysicalClosure.v1","atUTC":now(),"outcome":"FULL_PHYSICAL_RETURN","resultSHA256":h(rawr),"callerOutcome":r["outcome"],"permissionGrantedAtCheckFromCaller":permitted,"defaultAccountIDReadCompletedFromCaller":qualified,"defaultAccountID":r["defaultAccountID"],"callerContract":PLAN["callerContract"],"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"sourceAndProducerInputsUnchanged":True,"ledgerReadOnlyLockFree":True,"notesReadCommandAttempts":r["notesReadCommandAttempts"],"notesLowLevelAppleEventCount":None,"notesWrites":0,"nativeCallAttempts":native["nativePermissionCallAttempts"] if native else None,"callerEvidence":custody,"permissionPortableToDifferentCaller":False,"automaticSuccessor":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawp=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode()
assert len(rawp)<=32768
path=E/"PHYSICAL-CLOSURE.json"
with path.open("xb") as f:f.write(rawp);f.flush();os.fsync(f.fileno())
os.chown(path,501,20);os.chmod(path,0o600)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","path":str(path),"outcome":out["outcome"],"sha256":h(rawp),"resultSHA256":h(rawr),"bytes":len(rawp),"rawPhysicalBase64":base64.b64encode(rawp).decode(),"rawResultBase64":base64.b64encode(rawr).decode(),"atUTC":out["atUTC"],"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}),flush=True)
