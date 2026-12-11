"""Finite execution envelope for the original Notebook release tools; no publication."""
from pathlib import Path
import ast,datetime as dt,hashlib,importlib.util,json,os,resource,shlex,shutil,socket,stat,subprocess,sys,time
plan_path,admission_path=map(Path,sys.argv[1:3])
plan=json.loads(plan_path.read_text()); admission=json.loads(admission_path.read_text())
start=time.monotonic(); whole_end=start+(dt.datetime.fromisoformat(admission["absoluteDeadlineUTC"])-dt.datetime.now(dt.timezone.utc)).total_seconds()
active_end=min(start+plan["activeSeconds"],whole_end-plan["closureReserveSeconds"])
assert 0<whole_end-start<=plan["wallSeconds"] and active_end>start
assert os.getuid()==501 and socket.gethostname()==plan["hostname"]
assert admission["rootAllocationConfirmed"] is True and admission["planSHA256"]==hashlib.sha256(plan_path.read_bytes()).hexdigest()
assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==plan["controllerSHA256"]
stage=plan_path.parent
observer=stage/"finite_observer.py"
assert hashlib.sha256(observer.read_bytes()).hexdigest()==plan["observerSHA256"]
spec=importlib.util.spec_from_file_location("approved_observer",observer); module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
bounded_timeout=module.bounded_timeout
observe_groups=module.observe_groups
memory_observation=module.memory_observation
terminate_owned=module.terminate_owned
archive_controller=Path(plan["originalArchiveController"])
assert hashlib.sha256(archive_controller.read_bytes()).hexdigest()==plan["originalArchiveControllerSHA256"]
original_ast=ast.parse(archive_controller.read_text())
selected=[n for n in original_ast.body if isinstance(n,ast.FunctionDef) and n.name in {"digest","write","tree_manifest","verify_source"}]
assert len(selected)==4
exec(compile(ast.Module(body=selected,type_ignores=[]),str(archive_controller),"exec"),globals())
src=Path(plan["sourcePath"]); original=Path(plan["originalUnsignedArchive"]); canonical=Path(plan["canonicalUnsignedArchive"])
signed=Path(plan["signedArchive"]); exported=Path(plan["exportPath"]); validation=Path(plan["validationPath"]);ev=Path(plan["evidencePath"])
env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer")
groups=set();pids={os.getpid()};current=None;samples=[];step_receipts=[];peak=0;entered=False
result={"schema":"NotebookOriginalSignExportResult.v1","sourceSHA":plan["sourceSHA"],"owner":plan["owner"],"startedAt":module.now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"signed":False,"exported":False,"validatedByApple":False,"uploaded":False,"budgetsReleased":False}
def read_command(argv,cap=5):
    q=subprocess.run(argv,cwd=src,env=env,capture_output=True,text=True,timeout=bounded_timeout(active_end,cap))
    assert q.returncode==0,{"command":argv,"exit":q.returncode,"stderr":q.stderr[-500:]}
    return q.stdout.strip()
def assert_absent(path):
    assert not os.path.lexists(path),"Existing or ambiguous output: "+str(path)
    for p in path.parents:
        if p==Path("/Users/m1"):break
        assert not p.is_symlink(),"Symlink output ancestor: "+str(p)
def allocated(deadline):
    paths=[p for p in [canonical.parent,exported,validation,ev,stage] if p.exists()]
    q=subprocess.run(["/usr/bin/du","-sk"]+[str(p) for p in paths],capture_output=True,text=True,timeout=bounded_timeout(deadline,5))
    assert q.returncode==0,"Owned allocation observation unavailable"
    return sum(int(x.split()[0])*1024 for x in q.stdout.splitlines())
def execute(label,argv,cap):
    global current,peak
    bounded_timeout(active_end,1)
    log=ev/(label+".log")
    with log.open("xb") as stream:
        current=subprocess.Popen(argv,cwd=src,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        groups.add(current.pid);pids.add(current.pid)
        record={"label":label,"at":module.now(),"argv":argv,"pid":current.pid,"pgid":current.pid}
        write(ev/(label+"-RUN.json"),record)
        step_end=min(active_end,time.monotonic()+cap)
        try:
            while current.poll() is None:
                obs=observe_groups([current.pid],deadline=min(step_end,time.monotonic()+6))
                assert obs["available"],"Owned process observation unavailable"
                for row in obs["rows"]:pids.add(row["pid"])
                mem=memory_observation(deadline=min(step_end,time.monotonic()+6))
                assert mem["available"],"Global memory observation unavailable"
                own_rss=obs["rssBytes"]+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                disk=allocated(step_end);free=shutil.disk_usage(ev).free
                peak=max(peak,own_rss)
                samples.append({"at":module.now(),"step":label,"processObservation":obs,"ownedRSSBytesIncludingControllerPeak":own_rss,"memory":mem,"ownedAllocatedBytes":disk,"freeBytes":free})
                assert own_rss<=plan["ownRAMForecastBytes"],"Owned RSS cap exceeded"
                assert disk<=plan["newDiskForecastBytes"],"Owned disk cap exceeded"
                assert mem["pressure"]!=4,"Critical memory pressure"
                assert free>plan["operatingDiskMarginBytes"]+admission["peerAdditionalBudgetBytes"],"Operating disk margin plus peers exhausted"
                assert mem["freePercent"]/100*plan["physicalRAMBytes"]>=plan["operatingRAMMarginBytes"],"Operating RAM reserve exhausted"
                if current.poll() is None:time.sleep(bounded_timeout(step_end,2))
            current.wait(timeout=bounded_timeout(whole_end,5))
        except BaseException:
            if current.poll() is None:result.setdefault("terminations",[]).append(terminate_owned(current,current.pid,min(whole_end,time.monotonic()+25)))
            raise
        record.update(endedAt=module.now(),exitCode=current.returncode,logSHA256=digest(log,whole_end))
        write(ev/(label+"-RESULT.json"),record);step_receipts.append(record)
        assert current.returncode==0,label+" exited "+str(current.returncode)
        after=observe_groups([current.pid],deadline=min(whole_end,time.monotonic()+6))
        assert after["available"] and not after["rows"],"Completed command group still present; no successor"
        current=None
def authorized_tool(name,*args):
    tool=src/"Tools/Release/Notebook"/name
    assert digest(tool,active_end)==plan["toolSHA256"][name]
    shell="source /Users/m1/.config/apple-signing/env.sh && export NOTEBOOK_RELEASE_ROOT="+shlex.quote(plan["releaseRoot"])+" && exec "+shlex.join(["/usr/bin/python3",str(tool),*args])
    return ["/bin/zsh","-c",shell]
try:
    assert read_command(["/bin/launchctl","managername"])=="Aqua"
    assert read_command(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"])==plan["sourceSHA"]
    assert read_command(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])==""
    assert digest(src/"Tools/Release/Notebook/release_config.py",active_end)==plan["toolSHA256"]["release_config.py"]
    assert Path("/Users/m1/.config/apple-signing/env.sh").is_file()
    assert validation.is_dir()
    for p in [canonical,signed,exported,ev]+[validation/n for n in plan["newValidationFiles"]]:assert_absent(p)
    mem=memory_observation(deadline=min(active_end,time.monotonic()+6))
    assert mem["available"] and mem["pressure"]!=4
    free=shutil.disk_usage(src).free
    required_disk=plan["newDiskForecastBytes"]+plan["operatingDiskMarginBytes"]+admission["peerAdditionalBudgetBytes"]
    required_ram=plan["ownRAMForecastBytes"]+plan["operatingRAMMarginBytes"]+admission["peerAdditionalRAMBytes"]
    assert free>required_disk and mem["freePercent"]/100*plan["physicalRAMBytes"]>=required_ram,"Fresh capacity does not fit"
    source_before=verify_source(active_end);source_before.update(actualGitHEAD=plan["sourceSHA"],trackedDirty=False)
    manifest_path=Path(plan["archiveManifestPath"])
    assert digest(manifest_path,active_end)==plan["archiveManifestSHA256"]
    expected=json.loads(manifest_path.read_bytes())["entries"]
    assert tree_manifest(original,active_end)==expected,"Original unsigned archive changed"
    ev.mkdir(mode=0o700);entered=True
    write(ev/"PLAN.json",plan);write(ev/"ADMISSION.json",admission)
    write(ev/"FRESH-ADMISSION.json",{"at":module.now(),"uid":os.getuid(),"manager":"Aqua","memory":mem,"freeBytes":free,"requiredDiskBytes":required_disk,"requiredRAMBytes":required_ram})
    write(ev/"SOURCE-BEFORE.json",source_before)
    write(ev/"ONE-RUN-INTENT.json",{"at":module.now(),"rootAuthority":admission["rootAdmissionReference"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"steps":plan["steps"],"noValidationOrUpload":True})
    print(json.dumps({"enteredAt":module.now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"evidence":str(ev),"admissionSHA256":digest(admission_path,active_end)}),flush=True)
    canonical.parent.mkdir(parents=True,exist_ok=True)
    execute("01-canonical-copy",["/usr/bin/ditto",str(original),str(canonical)],120)
    copied=tree_manifest(canonical,active_end);assert copied==expected
    assert stat.S_IMODE(canonical.stat().st_mode)==stat.S_IMODE(original.stat().st_mode)
    assert all((original/x["path"]).stat().st_ino!=(canonical/x["path"]).stat().st_ino for x in expected if x["kind"]=="file")
    write(ev/"CANONICAL-COPY.json",{"source":str(original),"destination":str(canonical),"sourceManifestSHA256":plan["archiveManifestSHA256"],"entries":len(copied),"files":sum(x["kind"]=="file" for x in copied),"logicalBytes":sum(x.get("bytes",0) for x in copied),"allBytesModesAndEntriesMatch":True,"independentFileInodes":True})
    execute("02-unsigned-actions-audit",authorized_tool("audit_registered_actions.py",plan["sourceSHA"],str(canonical/"Products/Applications/Notebook.app"),"archive-unsigned-1101"),60)
    execute("03-original-sign-and-export",authorized_tool("sign_and_export.py",plan["sourceSHA"]),900)
    verify_path=validation/"ipa-verification.json";verification=json.loads(verify_path.read_bytes())
    assert verification["sourceSHA"]==plan["sourceSHA"] and verification["unsignedArchivePreserved"] is True
    assert len(verification["bundles"])==5
    assert {b["CFBundleIdentifier"] for b in verification["bundles"]}==set(plan["bundleIDs"])
    assert all(b["CFBundleShortVersionString"]=="1.5.2" and b["CFBundleVersion"]=="2026121101" and b["profileTeam"]==["NA6HPWARQ2"] for b in verification["bundles"])
    ipa=Path(verification["ipaPath"]);assert ipa.parent==exported and digest(ipa,active_end)==verification["ipaSHA256"]
    execute("04-exported-actions-audit",authorized_tool("audit_registered_actions.py",plan["sourceSHA"],str(exported/"unpacked/Payload/Notebook.app"),"export-ipa-1101"),60)
    assert tree_manifest(original,active_end)==expected and tree_manifest(canonical,active_end)==expected
    after=verify_source(active_end);after.update(actualGitHEAD=read_command(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]),trackedDirty=bool(read_command(["/usr/bin/git","-C",str(src),"status","--porcelain","--untracked-files=no"])))
    assert after["actualGitHEAD"]==plan["sourceSHA"] and after["trackedDirty"] is False
    write(ev/"SOURCE-AFTER.json",after)
    result.update(outcome="PASS_SIGNED_EXPORTED_IPA_AUDITS",signed=True,exported=True,originalUnsignedArchivePreserved=True,canonicalUnsignedArchivePreserved=True,ipaPath=str(ipa),ipaBytes=ipa.stat().st_size,ipaSHA256=verification["ipaSHA256"],ipaVerificationSHA256=digest(verify_path,whole_end),actualBundles=verification["bundles"],unsignedActionsAuditSHA256=digest(validation/"archive-unsigned-1101-registered-actions.json",whole_end),exportedActionsAuditSHA256=digest(validation/"export-ipa-1101-registered-actions.json",whole_end))
except BaseException as e:
    result.update(outcome="FAILED_PRESERVED" if entered else "REFUSED_BEFORE_PRODUCT_MUTATION",error=type(e).__name__+": "+str(e))
    if current is not None and current.poll() is None:
        result.setdefault("terminations",[]).append(terminate_owned(current,current.pid,min(whole_end,time.monotonic()+25)))
finally:
    result["commandGroups"]=sorted(groups);result["observedPIDs"]=sorted(pids);result["steps"]=step_receipts;result["peakObservedOwnedRSSBytes"]=peak
    result["rssScope"]="Owned command groups plus controller peak; shared Xcode services are not attributed as owned RSS."
    result["externalControllerClosureRequired"]=True
    closure=[]
    try:
        for i in range(2):
            c=observe_groups(groups,deadline=min(whole_end,time.monotonic()+6));closure.append(c)
            if i==0:time.sleep(bounded_timeout(whole_end,5))
        result["commandGroupClosure"]=closure
        if not all(x["available"] and not x["rows"] for x in closure):result["outcome"]="HANDOFF_OPEN_GROUP"
    except BaseException as e:result["outcome"]="HANDOFF_CLOSURE_UNAVAILABLE";result["closureError"]=str(e)
    result["endedAt"]=module.now()
    if entered:
        result["resourceSamplesSHA256"]=write(ev/"RESOURCE-SAMPLES.json",samples)
        try:result["finalOwnedAllocatedBytes"]=allocated(whole_end)
        except BaseException as e:
            result["finalOwnedAllocatedBytes"]=None;result["allocationObservationError"]=type(e).__name__+": "+str(e)
            result["outcome"]="HANDOFF_ALLOCATION_UNAVAILABLE"
        result["outputPresence"]={"canonicalUnsigned":os.path.lexists(canonical),"signedArchive":os.path.lexists(signed),"exportDirectory":os.path.lexists(exported)}
        write(ev/"RESULT.json",result)
    else:write(stage/"REFUSAL.json",result)
    print(json.dumps({k:result.get(k) for k in ["outcome","error","endedAt","signed","exported","validatedByApple","uploaded","ipaPath","ipaSHA256"]}),flush=True)
sys.exit(0 if result.get("outcome")=="PASS_SIGNED_EXPORTED_IPA_AUDITS" else 1)
