import base64,datetime,fcntl,hashlib,json,os,pathlib,socket,stat,subprocess,time
REQUEST=ROOT_FILL_PHYSICAL_REQUEST
CFG=ROOT_FILL_EXECUTION_BINDING
assert socket.gethostname()==CFG["hostname"]=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
assert REQUEST["rootTerminalObserved"] is True and time.time()<REQUEST["deadlineEpoch"]
E=pathlib.Path(CFG["stageEvidencePath"]);I=pathlib.Path(CFG["inputRoot"]);N=pathlib.Path(CFG["stageRoot"])
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rp=E/"FILE-STAGE-RESULT.json"
supplied=base64.b64decode(REQUEST["rawResultBase64"],validate=True) if REQUEST.get("rawResultBase64") else None
if rp.is_file():
    assert not rp.is_symlink() and rp.stat().st_size<=65536
    rawr=rp.read_bytes()
    if supplied is not None:assert rawr==supplied
else:
    assert supplied is not None
    rawr=supplied
assert len(rawr)<=65536
r=json.loads(rawr);resultSHA=hashlib.sha256(rawr).hexdigest()
if REQUEST.get("resultSHA256"):assert resultSHA==REQUEST["resultSHA256"]
assert r["controllerPID"]==REQUEST["rootPID"] and r["controllerPGID"]==REQUEST["rootPGID"]
assert r["admissionCanonicalSHA256"]==REQUEST["admissionCanonicalSHA256"]
assert r["nativeAppLaunches"]==r["nativeNotesCalls"]==r["syntaxCalls"]==0
if not rp.is_file():assert r["outcome"]!="PASS_RICH_INPUT_STAGE"
pids={r["controllerPID"]};pgs={r["controllerPGID"]}
for x in r["children"]:pids.add(x["pid"]);pgs.add(x["pgid"])
samples=[]
for i in range(2):
    rows=[]
    budget=min(4,REQUEST["deadlineEpoch"]-time.time());assert budget>0
    raw=subprocess.check_output(["/bin/ps","-axo","pid=,pgid="],text=True,timeout=budget)
    for line in raw.splitlines():
        s=line.split()
        if len(s)==2 and (int(s[0]) in pids or int(s[1]) in pgs):rows.append([int(s[0]),int(s[1])])
    samples.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"remaining":rows})
    assert not rows,rows
    if i==0:assert REQUEST["deadlineEpoch"]-time.time()>5;time.sleep(5)
for f in r["files"]:
    p=I/f["name"];s=p.lstat()
    assert all(not q.is_symlink() for q in (p,*p.parents))
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==501 and s.st_gid==20 and s.st_size==f["bytes"] and h(p)==f["sha256"]
stage_pass=r["outcome"]=="PASS_RICH_INPUT_STAGE"
if stage_pass:
    assert r["fileCount"]==30 and r["payloadBytes"]==42161 and r["unchanged"] is True and r["protectedBefore"]==r["protectedAfter"]==CFG["protectedExistingCohort"]
    assert set(f["name"] for f in r["files"])==set(CFG["inputFiles"])
    assert all(f["sha256"]==CFG["inputFiles"][f["name"]]["sha256"] for f in r["files"])
    actual={str(p.relative_to(I)) for p in I.rglob("*") if p.is_file()}
    assert actual==set(CFG["inputFiles"]) and all(not p.is_symlink() for p in I.rglob("*"))
elif not r["namespaceCreated"]:
    assert not os.path.lexists(N)
ledger=pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7")
fd=os.open(ledger/"sync.lock",os.O_RDONLY|os.O_NOFOLLOW)
try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
finally:os.close(fd)
assert time.time()<REQUEST["deadlineEpoch"]
out={"schema":"NotebookRichInputStagePhysicalClosure.v1","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"stageResultSHA256":resultSHA,"stageOutcome":r["outcome"],"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"completedFilesStillExact":True,"completeStageFilesVerified":stage_pass,"protectedRetentionVerifiedFromWorker":stage_pass,"ledgerReadOnlyLockFree":True,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"nativeAppLaunches":0,"nativeNotesCalls":0,"syntaxCalls":0,"partialFilesPreserved":not stage_pass and r["namespaceCreated"],"outcome":"FULL_PHYSICAL_RETURN","absoluteDeadlineUTC":r["phaseDeadlineUTC"]}
rawp=(json.dumps(out,indent=2)+"\n").encode();p=E/"FILE-STAGE-PHYSICAL-CLOSURE.json"
if E.is_dir():
    with p.open("xb") as f:f.write(rawp);f.flush();os.fsync(f.fileno())
    os.chown(p,501,20)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","path":str(p) if E.is_dir() else None,"outcome":out["outcome"],"sha256":hashlib.sha256(rawp).hexdigest(),"resultSHA256":resultSHA,"bytes":len(rawp),"rawPhysicalBase64":base64.b64encode(rawp).decode(),"rawResultBase64":base64.b64encode(rawr).decode(),"atUTC":out["atUTC"],"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}),flush=True)
