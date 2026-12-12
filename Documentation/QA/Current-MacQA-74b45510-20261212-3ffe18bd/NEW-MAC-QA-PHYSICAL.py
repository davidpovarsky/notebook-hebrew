"""NEW external physical closure for current74b Mac QA.
This is not the missing historical cd33 executable. It checks only the complete
recorded scope plus this observer's explicitly owned metadata children. It never
claims unrecorded/escaped/global process absence. Provider return remains external.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,time,datetime,hashlib,stat,fcntl,subprocess,signal,ctypes,errno,traceback
from process_identity import ProcBSDInfo,process_identity
from finite_observer import bounded_timeout,terminate_owned

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()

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

deadline=None;mono_deadline=None;owned=[];observations=[];physical_identity=None
result={"schema":"NotebookCurrent74bMacQANewPhysical.v1","outcome":"HANDOFF_REQUIRED","payloadAcceptance":False,"budgetsReleased":False,"externalPhysicalProviderNaturalTerminalRequired":True,"historicalPhysicalSourceRecovered":False,"unrecordedOrEscapedScope":"UNKNOWN_NOT_CLAIMED","globalHostIdleClaim":False,"runtimeExecuted":False,"signerInvoked":False,"automaticSuccessor":False}
def left(reserve=0):
    n=min(deadline-time.time(),mono_deadline-time.monotonic())-reserve
    if n<=0:raise TimeoutError("Original absolute whole deadline exhausted")
    return n
def digest_bytes(raw):return hashlib.sha256(raw).hexdigest()
def record_json(name):
    raw=read_raw(ev/name,64*1024*1024)
    assert digest_bytes(raw)==request["receiptSHA256"][name],name+" differs from actual receipt binding"
    return json.loads(raw),raw
def stream_hash(path,expected_bytes=None):
    left()
    p=Path(path);assert not p.is_symlink()
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd);assert stat.S_ISREG(before.st_mode)
        if expected_bytes is not None:assert before.st_size==expected_bytes
        h=hashlib.sha256();n=0
        while True:
            left();b=os.read(fd,512*1024)
            if not b:break
            h.update(b);n+=len(b)
        after=os.fstat(fd);leaf=p.lstat()
        fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        assert fields(before)==fields(after)==fields(leaf) and n==before.st_size
        return h.hexdigest()
    finally:os.close(fd)
def metadata(argv):
    allowance=min(5,left(10))
    p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_OPTIONAL_LOCKS="0"))
    row={"command":argv,"pid":p.pid,"pgid":p.pid,"startedAt":now(),"identity":None,"exitCode":None,"childReaped":False}
    owned.append(row)
    print(json.dumps({"phase":"NEW_PHYSICAL_METADATA_ENTRY",**row}),flush=True)
    try:
        row["identity"]=process_identity(p.pid)
        out,err=p.communicate(timeout=allowance)
        row.update(exitCode=p.returncode,childReaped=True,stdoutBytes=len(out),stderrBytes=len(err),stdoutSHA256=digest_bytes(out),stderrSHA256=digest_bytes(err),endedAt=now())
        assert len(out)+len(err)<=1024*1024 and p.returncode==0,"Bounded metadata command failed"
        return out.decode("utf-8")
    finally:
        if p.poll() is None:
            row["stop"]=terminate_owned(p,p.pid,mono_deadline)
        row.update(exitCode=p.poll(),childReaped=p.poll() is not None,endedAt=now())
        print(json.dumps({"phase":"NEW_PHYSICAL_METADATA_TERMINAL",**row}),flush=True)
def pid_absent(pid):
    allowance=min(4,left());begin=time.monotonic()
    value=ProcBSDInfo();ctypes.set_errno(0)
    count=lib.proc_pidinfo(pid,3,1,ctypes.byref(value),ctypes.sizeof(value));err=ctypes.get_errno()
    elapsed=time.monotonic()-begin;left()
    assert elapsed<=allowance,"PID query returned late"
    row={"pid":pid,"bytes":count,"errno":err,"elapsedSeconds":elapsed,"includesZombies":True,"absent":False}
    if count==0 and err==errno.ESRCH:row["absent"]=True
    elif count==ctypes.sizeof(value) and err==0 and value.pid==pid:
        row["presentIdentity"]={"pid":int(value.pid),"ppid":int(value.ppid),"pgid":int(value.pgid),"birth":[int(value.start_sec),int(value.start_usec)]}
    else:raise RuntimeError("Unknown PID query: "+json.dumps(row))
    return row
def group_empty(pgid):
    allowance=min(4,left());begin=time.monotonic()
    buf=(ctypes.c_int*256)();ctypes.set_errno(0)
    count=lib.proc_listpids(2,pgid,ctypes.byref(buf),ctypes.sizeof(buf));err=ctypes.get_errno()
    elapsed=time.monotonic()-begin;left()
    assert elapsed<=allowance,"Private group query returned late"
    row={"pgid":pgid,"bytes":count,"errno":err,"elapsedSeconds":elapsed,"includesZombies":True,"empty":False}
    if count==0 and err==0:row.update(empty=True,members=[])
    elif err==0 and 0<count<ctypes.sizeof(buf) and count%ctypes.sizeof(ctypes.c_int)==0:
        members=list(buf[:count//ctypes.sizeof(ctypes.c_int)])
        assert all(x>0 for x in members) and len(set(members))==len(members)
        row["members"]=members
    else:raise RuntimeError("Unknown or saturated private group query: "+json.dumps(row))
    return row
def lock_free(path):
    left();p=Path(path);assert not p.is_symlink()
    fd=os.open(p,os.O_RDWR|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd);assert stat.S_ISREG(s.st_mode)
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(fd,fcntl.LOCK_UN)
        return {"path":str(p),"free":True,"device":s.st_dev,"inode":s.st_ino}
    finally:os.close(fd)

try:
    assert os.getuid()==0 and sys.platform=="darwin"
    plan_path,admission_path,request_path=map(Path,sys.argv[1:4])
    plan_raw=read_raw(plan_path,128*1024);plan=json.loads(plan_raw)
    ad_raw=read_raw(admission_path,64*1024);ad=json.loads(ad_raw)
    request_raw=read_raw(request_path,1024*1024);request=json.loads(request_raw)
    assert request["runtimeAdmission"] is True and request["rootAuthority"]
    assert plan["runtimeAdmission"] is True and ad["rootAllocationConfirmed"] is True and ad["runtimeAdmission"] is True
    assert plan["sourceSHA"]==ad["sourceSHA"]==request["sourceSHA"]=="74b455109a29949f260d3c1af485daa194cd7637"
    assert plan["sourceTree"]=="fc6fadfb7ec156cda50e00e70d5be288d059cf86" and os.uname().nodename==plan["hostname"]
    assert digest_bytes(plan_raw)==ad["planSHA256"]==request["planSHA256"] and digest_bytes(ad_raw)==request["admissionSHA256"]
    assert digest_bytes(read_raw(Path(__file__),64*1024))==plan["externalPhysicalControllerSHA256"]
    assert digest_bytes(read_raw(plan_path.parent/"process_identity.py",16384))==plan["identitySHA256"]
    assert digest_bytes(read_raw(plan_path.parent/"finite_observer.py",16384))==plan["observerSHA256"]
    deadline=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp()
    assert request["absoluteDeadlineUTC"]==ad["absoluteDeadlineUTC"]
    assert deadline-datetime.datetime.fromisoformat(ad["at"]).timestamp()==1560 and 0<deadline-time.time()<=1560
    mono_deadline=time.monotonic()+deadline-time.time()
    if os.getpid()!=os.getpgrp():os.setsid()
    physical_identity=process_identity(os.getpid());assert physical_identity and physical_identity["pid"]==physical_identity["pgid"]
    result.update(startedAt=now(),physicalIdentity=physical_identity,sourceSHA=plan["sourceSHA"],planSHA256=digest_bytes(plan_raw),requestSHA256=digest_bytes(request_raw),absoluteDeadlineUTC=ad["absoluteDeadlineUTC"])
    print(json.dumps({"phase":"NEW_MAC_QA_PHYSICAL_ENTRY","identity":physical_identity,"at":now(),"sourceSHA":plan["sourceSHA"],"planSHA256":digest_bytes(plan_raw)}),flush=True)
    assert ctypes.sizeof(ProcBSDInfo)==136 and ProcBSDInfo.pid.offset==12 and ProcBSDInfo.pgid.offset==100 and ProcBSDInfo.start_sec.offset==120
    lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
    lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
    self_row=pid_absent(os.getpid());assert self_row.get("presentIdentity")==physical_identity
    root=Path(plan["root"]);src=root/"source";ev=Path(plan["evidenceRoot"])
    assert ev==root/"evidence/app-macos-qa-build-01"
    provider_raw=request["launcherProviderRaw"].encode("utf-8")
    assert digest_bytes(provider_raw)==request["launcherProviderSHA256"]
    provider=json.loads(provider_raw);job=provider["job"]
    assert provider["ok"] is True and job["id"]==request["launcherProviderJobID"]
    assert job["host"]=="host_a7a5c99a2800101b" and job["status"]=="succeeded" and job["exit_code"]==0 and job["error"] is None and job["output_truncated"] is False
    assert datetime.datetime.fromisoformat(job["finished_at"]).timestamp()<=time.time()<deadline
    worker,worker_raw=record_json("RESULT.json");build,build_raw=record_json("BUILD-RESULT.json")
    app_manifest,app_raw=record_json("APP-FILES.json");artifacts,artifact_raw=record_json("ARTIFACT-CHECKS.json")
    launcher,launcher_raw=record_json("LAUNCHER-ENTRY.json");returned,returned_raw=record_json("LAUNCHER-RETURN.json")
    entry,entry_raw=record_json("CONTROLLER-ENTRY.json");inventory,inventory_raw=record_json("RECORDED-PROCESS-INVENTORY.json")
    run,run_raw=record_json("BUILD-RUN.json")
    terminal=[json.loads(x) for x in job["output"].splitlines() if x.startswith("{")]
    assert any(x==returned for x in terminal) and any(x==worker for x in terminal)
    assert worker["outcome"]=="PASS" and worker["sourceSHA"]==plan["sourceSHA"] and worker["admission"]==ad and worker["command"]==plan["command"]
    assert worker["sourceMismatchesAfter"]==[] and worker["budgetsReleased"] is False and worker["externalPhysicalClosureRequired"] is True
    assert returned["childExitCode"]==0 and returned["outerDeadlineExceeded"] is False and returned["error"] is None and returned["budgetsReleased"] is False
    assert returned["planSHA256"]==launcher["planSHA256"]==entry["planSHA256"]==digest_bytes(plan_raw)
    assert launcher["sourceSHA"]==returned["sourceSHA"]==entry["sourceSHA"]==plan["sourceSHA"]
    assert datetime.datetime.fromisoformat(job["started_at"]).timestamp()<=datetime.datetime.fromisoformat(launcher["at"]).timestamp()<=datetime.datetime.fromisoformat(job["finished_at"]).timestamp()
    assert datetime.datetime.fromisoformat(ad["at"]).timestamp()<=datetime.datetime.fromisoformat(launcher["at"]).timestamp()<=datetime.datetime.fromisoformat(ad["startByUTC"]).timestamp()
    assert datetime.datetime.fromisoformat(returned["endedAt"]).timestamp()<=datetime.datetime.fromisoformat(job["finished_at"]).timestamp()
    assert build["exitCode"]==0 and build["stopReason"] is None and worker["build"]=={k:v for k,v in build.items() if k!="samples"}
    assert run["command"]==plan["command"] and run["pid"]==run["pgid"]
    assert worker["runnerPID"]==entry["identity"]["pid"] and entry["identity"]["pgid"]==launcher["childPGID"]==launcher["childPID"]
    assert inventory["complete"] is True and inventory["buildDispatched"] is True and digest_bytes(inventory_raw)==worker["processInventorySHA256"]
    samples_raw=read_raw(ev/"RESOURCE-SAMPLES.jsonl",64*1024*1024)
    assert digest_bytes(samples_raw)==request["receiptSHA256"]["RESOURCE-SAMPLES.jsonl"] and samples_raw.endswith(b"\n")
    samples=[json.loads(x) for x in samples_raw.splitlines()];assert samples==build["samples"]
    pids={launcher["identity"]["pid"],launcher["childPID"],entry["identity"]["pid"],run["pid"]};groups={launcher["identity"]["pgid"],launcher["childPGID"],entry["identity"]["pgid"],run["pgid"]};shared=set()
    assert launcher["identity"]["pid"]==launcher["identity"]["pgid"]
    for sample in samples:
        for key in ("processes","attributedProcesses"):
            value=sample.get(key)
            assert value is None or isinstance(value,list)
            for row in value or []:
                assert all(type(row[k]) is int and row[k]>0 for k in ("pid","pgid"))
                pids.add(row["pid"])
                if row["pgid"] not in groups:shared.add(row["pgid"])
    assert inventory["recordedPIDs"]==sorted(pids) and inventory["privateGroups"]==sorted(groups)
    assert inventory["sharedServiceGroupsNotClaimedOwned"]==sorted(shared-groups)
    assert inventory["monitoringGapCount"]==len(build["monitoringGaps"])
    lease_raw=read_raw(plan["managedLeasePath"],1024*1024);lease=json.loads(lease_raw)
    assert all(lease[k]==v for k,v in plan["managedLeaseExpected"].items())
    assert lease["state"]=="finished" and lease["exit_code"]==0 and lease["pid"]==run["pid"]
    assert datetime.datetime.fromisoformat(lease["started"]).timestamp()>=datetime.datetime.fromisoformat(run["startedAt"]).timestamp()
    assert datetime.datetime.fromisoformat(lease["finished"]).timestamp()<=datetime.datetime.fromisoformat(build["endedAt"]).timestamp()
    assert type(lease["child_pid"]) is int and lease["child_pid"]>1
    pids.add(lease["pid"]);pids.add(lease["child_pid"])
    manifest_raw=read_raw(root/plan["sourceManifest"],512*1024);manifest=json.loads(manifest_raw)
    assert digest_bytes(manifest_raw)==plan["sourceManifestSHA256"]==worker["manifestSHA256"] and manifest["sourceSHA"]==plan["sourceSHA"] and len(manifest["files"])==710
    for row in manifest["files"]:
        path=src/row["path"];assert path.is_file() and stat.S_IMODE(path.stat().st_mode)==(int(row["mode"],8)&0o777)
        assert stream_hash(path,row["bytes"])==row["sha256"],row["path"]
    assert metadata(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]).strip()==plan["sourceSHA"]
    assert not metadata(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"]).strip()
    pins=[]
    for pin in plan["pins"]:
        checkout=Path(plan["cachePlan"]["sources"])/"checkouts"/pin["directory"]
        assert metadata(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"]).strip()==pin["revision"]
        assert not metadata(["/usr/bin/git","-C",str(checkout),"status","--porcelain","--untracked-files=all"]).strip()
        pins.append({"directory":pin["directory"],"revision":pin["revision"],"trackedAndUntrackedClean":True})
    assert worker["dependencyPinsBefore"]==worker["dependencyPinsAfter"]==pins
    assert stream_hash(plan["managedPlanReceiptPath"])==plan["managedPlanReceiptSHA256"] and json.loads(read_raw(plan["managedPlanReceiptPath"],1024*1024))==plan["managedPlanActualJSON"]
    for path_key,sha_key in (("sourceStageReceiptPath","sourceStageReceiptSHA256"),("sourceStageClosurePath","sourceStageClosureSHA256"),("cacheSourceCopyPath","cacheSourceCopySHA256"),("ASCObservationPath","ASCObservationSHA256")):
        assert stream_hash(plan[path_key])==plan[sha_key]
    app=Path(worker["appPath"]);assert app==Path(plan["cachePlan"]["derived"])/"Build/Products/Debug/Notebook.app"
    assert app_manifest["path"]==str(app) and digest_bytes(app_raw)==worker["appFilesSHA256"] and digest_bytes(artifact_raw)==worker["artifactChecksSHA256"]
    actual_files=[];actual_links=[]
    for path in sorted(app.rglob("*")):
        left();rel=str(path.relative_to(app))
        if path.is_symlink():actual_links.append({"path":rel,"target":os.readlink(path)})
        elif path.is_file():actual_files.append({"path":rel,"bytes":path.stat().st_size,"sha256":stream_hash(path)})
    assert actual_files==app_manifest["files"] and actual_links==app_manifest["symlinks"]
    qa="com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
    expected={"Notebook.app":qa,"NotebookWidgets.appex":qa+".Widgets","NotebookShare.appex":qa+".Share","NotebookQuickLook.appex":qa+".QuickLook","NotebookThumbnail.appex":qa+".Thumbnail"}
    assert artifacts["sourceSHA"]==plan["sourceSHA"] and artifacts["qaBundleIdentifier"]==qa and artifacts["runtimeExecuted"] is False and artifacts["qaIdentityNotDistributedIdentity"] is True
    assert len(artifacts["artifactInfo"])==5 and {Path(x["path"]).name:x["info"]["CFBundleIdentifier"] for x in artifacts["artifactInfo"]}==expected
    for artifact in artifacts["artifactInfo"]:
        assert artifact["info"]["CFBundleShortVersionString"]=="1.5.2" and str(artifact["info"]["CFBundleVersion"])=="2026121102"
        for field in ("signing","entitlements"):
            log=artifact[field];assert log["exitCode"]==0 and stream_hash(ev/log["log"],log["bytes"])==log["sha256"]
    assert artifacts["frameworkResourceBundles"] and artifacts["metadataVerbatimComparison"] and artifacts["binary"]["exitCode"]==0
    assert stream_hash(ev/artifacts["binary"]["log"],artifacts["binary"]["bytes"])==artifacts["binary"]["sha256"]
    pids.update(row["pid"] for row in owned);groups.update(row["pgid"] for row in owned)
    assert physical_identity["pid"] not in pids and physical_identity["pgid"] not in groups
    locks=[str(root/"notebookkit.operation.lock"),plan["packageWriterLock"],"/Users/m1/.local/state/mac-storage/locks/"+plan["cachePlan"]["workspace_lock_key"]]
    for index in range(2):
        left(5 if index==0 else 0)
        sample={"at":now(),"pids":[pid_absent(pid) for pid in sorted(pids)],"privateGroups":[group_empty(pgid) for pgid in sorted(groups)],"locks":[lock_free(path) for path in locks]}
        observations.append(sample)
        assert all(x["absent"] for x in sample["pids"]) and all(x["empty"] for x in sample["privateGroups"]) and all(x["free"] for x in sample["locks"])
        if index==0:
            assert left()>5
            began=time.monotonic();time.sleep(5);assert time.monotonic()-began>=5
    assert read_raw(plan["managedLeasePath"],1024*1024)==lease_raw
    for name,key in ((plan["controllerFile"],"controllerSHA256"),(plan["launcherFile"],"launcherSHA256"),("process_identity.py","identitySHA256"),("finite_observer.py","observerSHA256"),(plan["externalPhysicalControllerFile"],"externalPhysicalControllerSHA256")):
        assert digest_bytes(read_raw(plan_path.parent/name,64*1024))==plan[key]
    left()
    result.update(outcome="FULL_RECORDED_SCOPE_PENDING_PHYSICAL_PROVIDER",payloadAcceptance=True,resultSHA256=digest_bytes(worker_raw),buildResultSHA256=digest_bytes(build_raw),appFilesSHA256=digest_bytes(app_raw),artifactChecksSHA256=digest_bytes(artifact_raw),processInventorySHA256=digest_bytes(inventory_raw),recordedPIDs=sorted(pids),privateGroups=sorted(groups),sharedServiceGroupsNotClaimedOwned=sorted(shared-groups),observations=observations,allRecordedTaskPIDsAbsentTwice=True,allPrivateGroupsAbsentTwice=True,locksFree=True,managedLease={"path":plan["managedLeasePath"],"sha256":digest_bytes(lease_raw),"value":lease},appFilesReadback={"files":len(actual_files),"symlinks":len(actual_links),"allExact":True},sourceFilesReadback=710,dependencyPins=pins,launcherProvider={"id":job["id"],"status":job["status"],"exitCode":job["exit_code"],"finishedAt":job["finished_at"],"rawSHA256":digest_bytes(provider_raw)},noForeignSignals=True,retainedAppEvidenceAndCachesNotFreed=True)
except BaseException as exc:
    result.update(error={"type":type(exc).__name__,"detail":str(exc)[:2000]},traceback=traceback.format_exc(),observations=observations,payloadAcceptance=False)
result.update(at=now(),metadataChildren=owned,physicalIdentity=physical_identity,budgetsReleased=False,externalPhysicalProviderNaturalTerminalRequired=True)
try:
    left()
    raw=(json.dumps(result,indent=2)+"\n").encode();assert len(raw)<=8*1024*1024
    path=ev/"PHYSICAL-CLOSURE.new.json"
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
    try:
        with os.fdopen(os.dup(fd),"wb") as out:out.write(raw);out.flush();os.fsync(out.fileno())
        os.fchown(fd,501,20)
    finally:os.close(fd)
    print(json.dumps({"phase":"NEW_MAC_QA_PHYSICAL_TERMINAL","outcome":result["outcome"],"path":str(path),"sha256":digest_bytes(raw),"at":now(),"payloadAcceptance":result["payloadAcceptance"],"budgetsReleased":False,"providerNaturalTerminalRequired":True}),flush=True)
except BaseException as exc:
    result.update(outcome="HANDOFF_REQUIRED",payloadAcceptance=False,persistenceError={"type":type(exc).__name__,"detail":str(exc)[:1000]})
    print(json.dumps({"phase":"NEW_MAC_QA_PHYSICAL_TERMINAL","rawResult":result,"budgetsReleased":False}),flush=True)
sys.exit(0 if result["payloadAcceptance"] else 1)
