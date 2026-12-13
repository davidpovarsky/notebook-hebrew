"""Finite root supervisor for the unchanged original Notebook publication command."""
from pathlib import Path
import datetime as dt,hashlib,importlib.util,json,os,re,resource,shutil,socket,stat,subprocess,sys,time
plan_path,admission_path=map(Path,sys.argv[1:3])
stage=plan_path.parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
plan=json.loads(plan_path.read_bytes())
assert sha(stage/plan["controllerFile"])==plan["controllerSHA256"]
assert sha(stage/"finite_observer.py")==plan["observerSHA256"]
spec=importlib.util.spec_from_file_location("publication_process_helpers",stage/"finite_observer.py")
obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
# SOURCE in this immutable helper is historical f0. Use only its source-neutral helpers.
bounded_timeout=obs.bounded_timeout
observe_groups=obs.observe_groups
memory_observation=obs.memory_observation
terminate_owned=obs.terminate_owned
original_path=stage/plan["originalPlanFile"]
assert sha(original_path)==plan["originalPlanSHA256"]
original=json.loads(original_path.read_bytes())
admission=json.loads(admission_path.read_bytes())
assert os.getuid()==0 and socket.gethostname()==plan["hostname"]
assert admission["rootAllocationConfirmed"] is True and admission["rootPublishGranted"] is True
assert admission["planSHA256"]==sha(plan_path)
assert admission["rootDispatcher"]==plan["rootDispatcher"] and admission["rootAdmissionReference"]
assert admission["sourceSHA"]==plan["sourceSHA"]==original["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
at=dt.datetime.fromisoformat(admission["at"]);end=dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])
now=dt.datetime.now(dt.timezone.utc)
assert at.tzinfo and end.tzinfo and 0<=(now-at).total_seconds()<=300
assert 0<(end-at).total_seconds()<=original["wholeSeconds"]==1200
whole_end=time.monotonic()+(end-now).total_seconds()
preflight_end=whole_end-original["activeSeconds"]-original["closureReserveSeconds"]
assert original["activeSeconds"]==900 and original["closureReserveSeconds"]==180
assert preflight_end>time.monotonic(),"Full original command allowance no longer available"
for k in ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes"]:
    assert type(admission[k]) is int and admission[k]>=0
source=Path(plan["sourcePath"]);ev=Path(plan["evidencePath"])
validation=Path(plan["validationPath"])
new_files=[Path(x) for x in original["newlyWrittenOriginalFilesMustBeAbsent"]]
proc=None;entered=False;groups=set();pids={os.getpid()};samples=[];peak=0
result={"schema":"NotebookOriginalPublicationResult.v1","startedAt":obs.now(),"controllerPID":os.getpid(),
        "controllerPGID":os.getpgrp(),"sourceSHA":plan["sourceSHA"],"publicationAttempted":False,
        "outcome":"NOT_RUN","uploadState":"NOT_INVOKED","testFlightVerified":False,"budgetsReleased":False}
def digest(path,deadline):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            bounded_timeout(deadline,1)
            b=f.read(1024*1024)
            if not b:break
            h.update(b)
    return h.hexdigest()
def write(path,value):
    b=(json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
    with Path(path).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    os.chmod(path,0o600);os.chown(path,501,20)
    return hashlib.sha256(b).hexdigest()
def absent(path):
    assert not os.path.lexists(path),"Existing or ambiguous new publication output: "+str(path)
    for p in Path(path).parents:
        if p==Path("/Users/m1"):break
        assert not p.is_symlink(),"Symlink publication-output ancestor"
def read(argv,deadline,cap=5):
    r=subprocess.run(argv,capture_output=True,text=True,timeout=bounded_timeout(deadline,cap))
    assert r.returncode==0,{"argv":argv,"exit":r.returncode,"stderr":r.stderr[-500:]}
    return r.stdout.strip()
def verify_source(deadline):
    m=Path(plan["sourceManifestPath"])
    assert digest(m,deadline)==original["sourceManifestSHA256"]
    data=json.loads(m.read_bytes())
    assert data["sourceSHA"]==plan["sourceSHA"] and len(data["files"])==710
    for item in data["files"]:
        p=source/item["path"];s=p.lstat()
        assert stat.S_ISREG(s.st_mode) and s.st_size==item["bytes"]
        assert stat.S_IMODE(s.st_mode)==int(item["mode"][-3:],8) and digest(p,deadline)==item["sha256"],item["path"]
    prefix=["/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env","GIT_OPTIONAL_LOCKS=0","GIT_TERMINAL_PROMPT=0","/usr/bin/git","-C",str(source)]
    assert read(prefix+["rev-parse","HEAD"],deadline)==plan["sourceSHA"]
    assert read(prefix+["status","--porcelain","--untracked-files=no"],deadline)==""
    return {"sourceSHA":plan["sourceSHA"],"inputCount":710,"manifestSHA256":original["sourceManifestSHA256"],"actualGitHEAD":plan["sourceSHA"],"trackedClean":True}
def footprint(deadline):
    paths=[p for p in [stage,ev]+new_files if p.exists()]
    r=read(["/usr/bin/du","-sk"]+[str(p) for p in paths],deadline,5)
    return sum(int(x.split()[0])*1024 for x in r.splitlines())
def verify_gates(deadline):
    c=admission["callbackEvidence"]
    assert c["productionEquivalentToReleaseCandidate"] is True
    assert c["releaseSourceSHA"]==plan["sourceSHA"] and re.fullmatch("[0-9a-f]{40}",c["testSourceSHA"])
    assert c["originalCallbackTestSHA256"]==plan["originalCallbackTestSHA256"] and c["rootQualificationReference"]
    for path_key,sha_key in [("resultPath","resultSHA256"),("physicalClosurePath","physicalClosureSHA256")]:
        assert digest(c[path_key],deadline)==c[sha_key]
    r=json.loads(Path(c["resultPath"]).read_bytes())
    closed=json.loads(Path(c["physicalClosurePath"]).read_bytes())
    assert r["sourceSHA"]==c["testSourceSHA"] and r["outcome"]=="PASS" and r["runtimeExecuted"] is True
    assert closed["physicalClosureConfirmed"] is True
    assert r["selectedTests"]==plan["selectedTests"]
    expected={s.split("/",1)[1].replace("/",".") for s in plan["selectedTests"]}
    assert len(r["passedTestNames"])==2 and set(r["passedTestNames"])==expected
    s=r["testSummary"]
    assert s["totalTestCount"]==s["passedTests"]==2 and s["failedTests"]==s["skippedTests"]==s["expectedFailures"]==0
    m=admission["rootMergeFacts"]
    assert m["rootConfirmed"] is True and m["productInputsUnchanged"] is True
    assert m["releaseSourceSHA"]==plan["sourceSHA"] and m["sourceManifestSHA256"]==original["sourceManifestSHA256"]
    for key in ["pr4MergeCommit","approvedReleaseMergeCommit","targetCommit"]:
        assert re.fullmatch("[0-9a-f]{40}",m[key]),"Missing actual root merge fact: "+key
    assert m["targetBranch"] and m["evidenceReference"]
    return {"callbackResultSHA256":c["resultSHA256"],"callbackPhysicalClosureSHA256":c["physicalClosureSHA256"],
            "callbackTestSourceSHA":c["testSourceSHA"],"releaseSourceSHA":plan["sourceSHA"],"rootMergeFacts":m}
try:
    for p in [ev]+new_files:absent(p)
    assert validation.is_dir()
    gates=verify_gates(preflight_end)
    before=verify_source(preflight_end)
    for name,value in original["tools"].items():assert digest(source/"Tools/Release/Notebook"/name,preflight_end)==value
    legacy=original["originalLegacyLocalizationAudit"]
    assert digest(legacy["path"],preflight_end)==legacy["sha256"]
    for item in plan["acceptedEvidence"]:assert digest(item["path"],preflight_end)==item["sha256"]
    verification=json.loads((validation/"ipa-verification.json").read_bytes())
    assert verification["sourceSHA"]==plan["sourceSHA"] and verification["ipaSHA256"]==original["ipaSHA256"]
    assert len(verification["bundles"])==5
    assert {b["CFBundleIdentifier"] for b in verification["bundles"]}==set(plan["bundleIDs"])
    assert all(b["CFBundleShortVersionString"]=="1.5.2" and b["CFBundleVersion"]=="2026121102" and b["profileTeam"]==["NA6HPWARQ2"] for b in verification["bundles"])
    ipa=Path(original["ipaPath"])
    assert ipa.stat().st_size==original["ipaBytes"] and digest(ipa,preflight_end)==original["ipaSHA256"]
    memory=memory_observation(deadline=min(preflight_end,time.monotonic()+6))
    free=shutil.disk_usage(source).free
    required_disk=plan["newDiskForecastBytes"]+plan["operatingDiskMarginBytes"]+admission["peerAdditionalBudgetBytes"]
    required_ram=plan["ownRAMForecastBytes"]+plan["operatingRAMMarginBytes"]+admission["peerAdditionalRAMBytes"]
    assert memory["available"] and memory["pressure"]!=4
    assert free>required_disk and memory["freePercent"]/100*plan["physicalRAMBytes"]>=required_ram,"Fresh publication capacity does not fit"
    ev.mkdir(mode=0o700);os.chown(ev,501,20);entered=True
    write(ev/"PLAN.json",plan);write(ev/"ORIGINAL-PLAN.json",original);write(ev/"ADMISSION.json",admission)
    write(ev/"GATES.json",gates);write(ev/"SOURCE-BEFORE.json",before)
    write(ev/"FRESH-ADMISSION.json",{"at":obs.now(),"memory":memory,"freeBytes":free,"requiredDiskBytes":required_disk,"requiredRAMBytes":required_ram})
    write(ev/"ONE-RUN-INTENT.json",{"at":obs.now(),"argv":original["originalCommand"],"controllerPID":os.getpid(),
          "controllerPGID":os.getpgrp(),"rootAdmissionReference":admission["rootAdmissionReference"],"oneOriginalInvocationOnly":True,"automaticRetry":False})
    log=ev/"publication.log"
    with log.open("xb") as stream:
        os.chown(log,501,20)
        assert whole_end-time.monotonic()>=original["activeSeconds"]+original["closureReserveSeconds"],"Full original command allowance unavailable before Popen"
        active_end=time.monotonic()+original["activeSeconds"]
        proc=subprocess.Popen(original["originalCommand"],cwd=source,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        groups.add(proc.pid);pids.add(proc.pid)
        result.update(publicationAttempted=True,uploadState="UNCONFIRMED",commandPID=proc.pid,commandPGID=proc.pid)
        write(ev/"COMMAND-RUN.json",{"at":obs.now(),"pid":proc.pid,"pgid":proc.pid,"argv":original["originalCommand"],"activeSeconds":original["activeSeconds"]})
        print(json.dumps({"enteredAt":obs.now(),"controllerPID":os.getpid(),"commandPID":proc.pid,"commandPGID":proc.pid,"evidence":str(ev)}),flush=True)
        while proc.poll() is None:
            process=observe_groups(groups,deadline=min(active_end,time.monotonic()+6))
            assert process["available"],"Owned process observation unavailable"
            for row in process["rows"]:pids.add(row["pid"])
            memory=memory_observation(deadline=min(active_end,time.monotonic()+6))
            assert memory["available"],"Memory observation unavailable"
            rss=process["rssBytes"]+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;peak=max(peak,rss)
            disk=footprint(active_end);free=shutil.disk_usage(source).free
            samples.append({"at":obs.now(),"process":process,"memory":memory,"ownedRSSBytesIncludingControllerPeak":rss,"ownedNewFilesAllocatedBytes":disk,"freeBytes":free})
            assert rss<=plan["ownRAMForecastBytes"] and disk<=plan["newDiskForecastBytes"],"Owned publication resource cap exceeded"
            assert memory["pressure"]!=4 and memory["freePercent"]/100*plan["physicalRAMBytes"]>=plan["operatingRAMMarginBytes"]
            assert free>plan["operatingDiskMarginBytes"]+admission["peerAdditionalBudgetBytes"],"Operating disk plus peer reserve exhausted"
            if proc.poll() is None:time.sleep(bounded_timeout(active_end,2))
        proc.wait(timeout=bounded_timeout(whole_end,5))
    result["originalCommandExitCode"]=proc.returncode
    write(ev/"COMMAND-RESULT.json",{"at":obs.now(),"exitCode":proc.returncode,"logSHA256":digest(log,whole_end)})
    assert proc.returncode==0,"Original publication command failed; reconcile ASC before any retry"
    final_deadline=whole_end-40
    assert all(p.is_file() and p.stat().st_size>0 for p in new_files)
    source_after=verify_source(final_deadline);write(ev/"SOURCE-AFTER.json",source_after)
    assert ipa.stat().st_size==original["ipaBytes"] and digest(ipa,final_deadline)==original["ipaSHA256"]
    result.update(outcome="PASS_ORIGINAL_VALIDATION_UPLOAD_COMMAND",uploadState="UPLOAD_TOOL_SUCCEEDED_PENDING_ASC_POSTCHECK",
                  originalLogs=[{"path":str(p),"sha256":digest(p,final_deadline),"bytes":p.stat().st_size} for p in new_files],
                  ipaSHA256=original["ipaSHA256"],ipaBytes=original["ipaBytes"],sourceUnchanged=True)
except BaseException as exc:
    result.update(outcome="FAILED_PRESERVED" if entered else "REFUSED_BEFORE_PUBLICATION",error=type(exc).__name__+": "+str(exc))
    if result["publicationAttempted"]:result["uploadState"]="UNKNOWN_RECONCILE_ASC_BEFORE_RETRY"
    if proc is not None and proc.poll() is None:
        result["termination"]=terminate_owned(proc,proc.pid,min(whole_end,time.monotonic()+25))
finally:
    closure=[]
    try:
        for i in range(2):
            closure.append(observe_groups(groups,deadline=min(whole_end,time.monotonic()+6)))
            if i==0:time.sleep(bounded_timeout(whole_end,5))
        if not all(x["available"] and not x["rows"] for x in closure):result["outcome"]="HANDOFF_OPEN_GROUP"
    except BaseException as exc:result["outcome"]="HANDOFF_CLOSURE_UNAVAILABLE";result["closureError"]=str(exc)
    result.update(endedAt=obs.now(),observedPIDs=sorted(pids),commandGroups=sorted(groups),commandGroupClosure=closure,
                  peakObservedOwnedRSSBytes=peak,externalControllerClosureRequired=True,budgetsReleased=False,
                  automaticRetry=False,rssScope="Owned command groups and controller peak; no attribution of shared services",
                  diskObservationScope="Owned publication evidence, staged envelope and newly written original logs; global free-space reserve monitored separately")
    if entered:
        result["resourceSamplesSHA256"]=write(ev/"RESOURCE-SAMPLES.json",samples)
        try:result["finalOwnedNewFilesAllocatedBytes"]=footprint(whole_end)
        except BaseException as exc:result["finalOwnedNewFilesAllocatedBytes"]=None;result["allocationObservationError"]=str(exc);result["outcome"]="HANDOFF_ALLOCATION_UNAVAILABLE"
        write(ev/"RESULT.json",result)
    else:write(stage/("REFUSAL-"+sha(admission_path)[:12]+".json"),result)
    print(json.dumps({k:result.get(k) for k in ["outcome","error","endedAt","publicationAttempted","uploadState","originalCommandExitCode","testFlightVerified"]}),flush=True)
sys.exit(0 if result.get("outcome")=="PASS_ORIGINAL_VALIDATION_UPLOAD_COMMAND" else 1)
