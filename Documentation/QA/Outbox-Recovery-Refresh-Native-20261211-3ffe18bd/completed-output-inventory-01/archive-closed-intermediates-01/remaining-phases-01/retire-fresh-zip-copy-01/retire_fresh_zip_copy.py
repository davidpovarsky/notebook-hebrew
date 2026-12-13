#!/usr/bin/env python3
"""NEW exact one-copy adapter: verified C846 fresh-GET ZIP only; original local ZIP stays.
Original conditional-leaf helpers and the actual C846 source/Products preservation contract are reused.
No directory, generated-cache, source, raw evidence, product, metadata-sidecar or remote mutation.
"""
import datetime as dt
import fcntl,hashlib,json,os,re,resource,signal,socket,stat,subprocess,sys,time
from pathlib import Path
import pathlib,importlib.util
sys.dont_write_bytecode=True
ROOT=Path("/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd")
EV=ROOT/"archive-closed-intermediates-01"
TARGET=Path("/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex")
D=TARGET.parent.parent;SOURCE=ROOT/"source"
EXPECTED_SOURCE="c84682089f25ce6381a93765da13bb0c55dea557"
ZIP_COPY=EV/"transfer-only-01/FreshArchiveRestore/C846-INTERMEDIATES.zip"
ORIGINAL_ZIP=EV/"C846-INTERMEDIATES.zip"
OWN_NEW=16*1024*1024;OWN_RSS=256*1024*1024
started=time.monotonic();active_deadline=started+40
locks=[];children=[];journal=None;evidence=None;evidence_owned=False;plan_path=None
env=os.environ.copy();env.update(LC_ALL="C",TZ="UTC",GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
result={"schema":"NotebookC846FreshZipDuplicateRetirement.v1","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),
 "outcome":"REFUSED","deletedFiles":0,"deletedDirectories":0,"deletionStarted":False,"retirementCompleted":False,
 "deletionAuthorized":True,"archiveAuthorized":False,"networkCommands":0,"protectedWrites":0,
 "protectedRetentionVerified":False,"originalLocalZipPreserved":False,"allProductsKeptLocal":False,
 "actualReclaimClaimed":False,"futureOperationFitClaimed":False,"requiresExternalPhysicalClosure":True,
 "budgetsReleased":False,"locks":[]}
def now():
    return dt.datetime.now(dt.timezone.utc)


def left():
    return active_deadline - time.monotonic()


def require_time(reserve=0):
    assert left() > reserve, "Original active deadline/reserved proof time exhausted"
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    assert peak <= OWN_RSS, "Own bounded helper RSS exceeded"


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            require_time()
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def metadata(p):
    """Reject lexical links, including every ancestor, without following a foreign tree."""
    p = Path(p)
    assert p.is_absolute() and ".." not in p.parts
    for q in reversed((p,) + tuple(p.parents)):
        s = os.lstat(q)
        assert not stat.S_ISLNK(s.st_mode), str(q)
    assert str(p.resolve()) == str(p), str(p)
    s = os.lstat(p)
    return {"path": str(p), "device": s.st_dev, "inode": s.st_ino,
            "uid": s.st_uid, "gid": s.st_gid, "mode": stat.S_IMODE(s.st_mode),
            "type": "directory" if stat.S_ISDIR(s.st_mode) else
                    "file" if stat.S_ISREG(s.st_mode) else "other",
            "logicalBytes": s.st_size, "allocatedBytes": s.st_blocks * 512,
            "mtimeNS": s.st_mtime_ns, "nlink": s.st_nlink}


def same_file(p, expected):
    a = metadata(p)
    keys = ("device", "inode", "uid", "gid", "mode", "logicalBytes", "mtimeNS")
    assert a["type"] == "file" and a["nlink"] == 1
    assert all(a[k] == expected[k] for k in keys), str(p)
    return a


def run(argv, timeout=3):
    require_time(1)
    limit = min(timeout, left() - 1)
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, start_new_session=True)
    children.append({"pid": p.pid, "pgid": p.pid, "argv": argv})
    try:
        out, err = p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(p.pid, sig)
            except ProcessLookupError:
                pass
            try:
                out, err = p.communicate(timeout=min(.25, max(.01, left())))
                break
            except subprocess.TimeoutExpired:
                continue
        raise RuntimeError("Owned bounded probe timed out; no further mutation")
    children[-1]["returncode"] = p.returncode
    return p.returncode, out, err


def resources():
    rc, out, err = run(["/usr/bin/memory_pressure", "-Q"])
    m = re.search(r"System-wide memory free percentage:\s*(\d+)%", out)
    assert rc == 0 and m, "Memory observation unavailable"
    rc, out, err = run(["/usr/sbin/sysctl", "-n", "hw.memsize"])
    assert rc == 0
    total = int(out)
    rc, out, err = run(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"])
    assert rc == 0
    pressure = int(out)
    v = os.statvfs("/Users/m1")
    return {"freeDiskBytes": v.f_bavail * v.f_frsize,
            "availableRAMBytes": total * int(m.group(1)) // 100, "pressure": pressure,
            "ownPeakRSSBytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def producer_census():
    rc, out, err = run(["/bin/ps", "-axo", "pid=,ppid=,pgid=,uid=,comm="])
    assert rc == 0
    rows = [s for s in out.splitlines()
            if any(t in s.lower() for t in ("xcodebuild", "swift-frontend", "xctest", "clang"))]
    assert not rows, {"unjoinedProducers": rows}
    return {"exit": rc, "matchingProducers": rows}


def write_json(name, value):
    require_time()
    p = evidence / name
    with p.open("x") as f:
        json.dump(value, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    assert p.stat().st_size <= OWN_NEW
    return {"path": str(p), "sha256": sha_file(p)}


def checkpoint(kind, data, durable=False):
    row = {"atUTC": now().isoformat(), "kind": kind, **data}
    journal.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    journal.flush()
    if durable:
        os.fsync(journal.fileno())
    assert journal.tell() < OWN_NEW // 2


def unlink_exact(row):
    p = Path(row["path"])
    same_file(p, row)
    parent = metadata(p.parent)
    assert parent["type"] == "directory"
    fd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        assert (s.st_dev, s.st_ino) == (parent["device"], parent["inode"])
        os.unlink(p.name, dir_fd=fd)
    finally:
        os.close(fd)


def bound_receipt(binding):
    require_time()
    p = Path(binding["path"])
    m = metadata(p)
    assert m["type"] == "file" and (m["uid"], m["gid"]) == (501, 20)
    raw = p.read_bytes()
    assert len(raw) <= OWN_NEW and sha_bytes(raw) == binding["sha256"]
    return json.loads(raw)


def sha(p):
    return sha_file(p)

def budget(cap):
    require_time()
    return min(cap,left())

def md(argv,t=8):
    rc,out,err=run(argv,t)
    assert rc==0,(argv[0],rc,err)
    return out

def lease_snapshot():
 def match(v):
  if isinstance(v,str):return any(v==x or v.startswith(x+'/') for x in [str(ROOT),str(D),P['packages']])
  if isinstance(v,list):return any(match(x) for x in v)
  if isinstance(v,dict):return any(match(x) for x in v.values())
  return False
 paths=list(pathlib.Path('/Users/m1/.local/state/mac-storage/leases').glob('*.json'));assert len(paths)<=2048
 rows=[];total=0
 for p in paths:
  budget(1);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=262144
  total+=s.st_size;assert total<=8*1024**2
  b=p.read_bytes();v=json.loads(b)
  if match(v):
   assert v.get('state')=='finished' and v.get('finished'),'Managed source/cache lease is not returned'
   rows.append({'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'state':v['state'],'finished':v['finished']})
 return sorted(rows,key=lambda r:r['path'])


def verify_source():
 manifest=json.loads((ROOT/'control-source-01/SOURCE-c8468208.json').read_bytes())
 assert manifest['sourceSHA']==EXPECTED_SOURCE and len(manifest['files'])==710
 for row in manifest['files']:
  budget(1);rel=pathlib.PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts
  p=SOURCE/rel
  assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==(int(row['mode'],8)&0o777),row['path']
 return {'sourceSHA':EXPECTED_SOURCE,'files':710,'manifestSHA256':sha(ROOT/'control-source-01/SOURCE-c8468208.json')}


def verify_pins():
 workspace=json.loads((D/'workspace-state.json').read_bytes())
 actual={x['packageRef']['identity']:x['state']['checkoutState']['revision'] for x in workspace['object']['dependencies'] if x['state'].get('name')=='sourceControlCheckout'}
 assert actual=={x['identity']:x['revision'] for x in P['pins']}
 rows=[]
 for pin in P['pins']:
  p=D/'checkouts'/pin['directory'];assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501
  head=md(['/usr/bin/git','-C',str(p),'rev-parse','HEAD'],4).strip()
  clean=md(['/usr/bin/git','-C',str(p),'status','--porcelain=v1','--untracked-files=all'],4)
  assert head==pin['revision'] and not clean
  rows.append({'identity':pin['identity'],'path':str(p),'revision':head,'trackedAndUntrackedClean':True})
 return rows


def protected_snapshot():
 rows=[]
 for folder,dirs,files in os.walk(D,followlinks=False):
  parent=pathlib.Path(folder)
  for n in list(dirs):
   p=parent/n
   if p==TARGET:dirs.remove(n);continue
   if p.is_symlink():files.append(n);dirs.remove(n)
  for n in sorted(files):
   budget(1);p=parent/n;s=p.lstat();row={'path':str(p.relative_to(D)),'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid,'flags':s.st_flags,'mtimeNS':s.st_mtime_ns,'inode':s.st_ino,'device':s.st_dev}
   if stat.S_ISLNK(s.st_mode):row.update(kind='symlink',target=os.readlink(p))
   else:
    assert stat.S_ISREG(s.st_mode),str(p)
    row.update(kind='file',bytes=s.st_size,sha256=sha(p))
   rows.append(row)
 return sorted(rows,key=lambda x:x['path'])


def verify_preserved(require_out=True):
 for path,expected in ad['inputReceipts'].items():assert sha(path)==expected,path
 source=verify_source();pins=verify_pins()
 assert lease_snapshot()==CFG['expectedFinishedMatchingLeases'],'Current finished source/cache leases changed'
 baseline=json.loads((EV/'PRESERVED-DERIVED-OUTSIDE-INTERMEDIATES.json').read_text())
 assert baseline['root']==str(D) and len(baseline['files'])==7627
 assert protected_snapshot()==baseline['files'],'Local Products/source/checkouts/repositories changed'
 assert sha(EV/'SOURCE-METADATA.json')=='3d4bc08e200c7646d5b33061c0a06c1aaad8e3b0cc8445f221b8c88958a168a9'
 assert sha(EV/'RESTORE-METADATA.json')=='50ef74471b84ddd1508bc4d9c1e245678d297b73fc2fb1a746cf4a3236c1b7be'
 if require_out:
  assert TARGET.is_dir() and not TARGET.is_symlink() and TARGET.stat().st_ino==149790217 and TARGET.stat().st_dev==16777232
  reader=EV/'metadata-contract-reader.py'
  assert sha(reader)=='3b805f064ff7b227f221ffe02e5ac99b0607e0baca416ad4683643ae9dc8973a'
  spec=importlib.util.spec_from_file_location('c846_existing_metadata_contract',reader);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
  assert r.collect(TARGET)==json.loads((EV/'SOURCE-METADATA.json').read_text()),'Original full metadata changed'
 else:assert not TARGET.exists() and not TARGET.is_symlink()
 return {'sourceFiles':710,'fourPins':pins,'retainedOutsideTargetEntries':7627,'allProductsLocal':True,'leaseEvidenceUnchanged':True}


def storage_budget(additional=0,terminal=False):
    if not terminal:require_time()
    total=8192
    for root in (plan_path.parent,evidence):
        if root is not None and root.exists():
            for p in root.iterdir():
                s=p.lstat();assert stat.S_ISREG(s.st_mode),"Unexpected control/evidence entry"
                total+=s.st_blocks*512
    assert total+((additional+4095)//4096)*4096 <= OWN_NEW-(0 if terminal else 1024*1024)
    return total

def copy_snapshot(expected):
    p=Path(expected["path"]);m=metadata(p)
    assert m["type"]=="file" and m["nlink"]==1 and (m["uid"],m["gid"])==(501,20)
    for k in ("device","inode","mode","mtimeNS"):
        assert m[k]==expected[k],str(p)
    assert m["logicalBytes"]==expected["bytes"] and sha_file(p)==expected["sha256"],str(p)
    assert metadata(p)==m,"Copy metadata changed while hashing"
    return {**m,"sha256":expected["sha256"]}

def no_copy_holders():
    records=[]
    for p in (ZIP_COPY,ORIGINAL_ZIP):
        rc,out,err=run(["/usr/sbin/lsof","-n","-P","--",str(p)],4)
        assert rc==1 and out==err=="","Open/unavailable archive-copy handles"
        records.append({"path":str(p),"exitCode":rc,"stdout":"","stderr":""})
    return records

def immutable_custody():
    rows={k:bound_receipt(v) for k,v in CFG["immutableReceipts"].items()}
    prior=rows["priorRetirementResult"];full=rows["priorRetirementPhysical"]
    assert prior["status"]=="ARCHIVED_VERIFIED_RESTORED_INTERMEDIATES_RETIRED"
    assert prior["localZIPsDeleted"] is False and prior["allProductsRemainLocal"] is True
    assert full["retirementCompleted"] is True and full["bothLocalZIPsRetained"] is True
    assert full["resultSHA256"]==CFG["immutableReceipts"]["priorRetirementResult"]["sha256"]
    transfer=rows["transferResult"];restore=rows["restoreResult"]
    assert transfer["status"]=="VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE"
    assert rows["transferPhysical"]["nextPhaseAllocation"]==0
    assert restore["status"]=="VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE"
    assert restore["mtimeNSIncludedInStrictFinalComparison"] is True and restore["sourceEntries"]==5517
    assert restore["allTestProductsKeptLocalAndHashExact"] is True
    assert rows["restorePhysical"]["filesystemRestoreVerified"] is True
    assert restore["transferResultSHA256"]==CFG["immutableReceipts"]["transferResult"]["sha256"]
    assert prior["restoreResultSHA256"]==CFG["immutableReceipts"]["restoreResult"]["sha256"]
    assert prior["restorePhysicalSHA256"]==CFG["immutableReceipts"]["restorePhysical"]["sha256"]
    assert prior["localArchiveCopiesRetained"]==CFG["historicalCopies"]
    items=transfer["archiveObjects"]
    assert len(items)==2
    z=next(x for x in items if x["source"]==str(ORIGINAL_ZIP))
    assert z["restored"]==str(ZIP_COPY) and z["bytes"]==92603273 and z["sha256"]==CFG["archiveSHA256"]
    for x in items:
        assert x["put"]["status"]=="VERIFIED_OFFLOAD_OK" and x["get"]["status"]=="VERIFIED_RESTORE_OK"
        assert x["freshRestoreByteIdentical"] is True
    assert prior["durableRemoteObjects"]==CFG["verifiedRemoteObjects"]
    return {k:CFG["immutableReceipts"][k]["sha256"] for k in rows}

try:
    assert len(sys.argv)==5
    inputs_path,plan_path,admission_path=map(Path,sys.argv[1:4])
    assert sha_file(admission_path)==sys.argv[4]
    A=json.loads(admission_path.read_bytes());CFG=json.loads(plan_path.read_bytes())
    assert sha_file(plan_path)==A["planSHA256"] and CFG["helperSHA256"]==sha_file(__file__)
    assert sha_file(inputs_path)==CFG["inputsSHA256"] and json.loads(inputs_path.read_bytes())==CFG["selection"]
    assert CFG["schema"]=="NotebookC846FreshZipDuplicateRetirementPlan.v1"
    assert A["owner"]==CFG["owner"]=="/root/native_quality"
    assert A["rootConversation"]=="conv-3ffe18bd91cf4ed6903e9176b701739a"
    assert A["authorizedByRoot"] is True and A["authorizeExactC846FreshZipDuplicateRetirement"] is True
    assert A["authorizeRetirement"] is True and A["authorizeArchive"] is False
    assert A["rootConfirmsNoC846ArchiveWriter"] is True and A["rootConfirmsNoSelectedZipCopyConsumer"] is True
    assert A["currentConsumerEvidence"] and A["currentPeerEvidence"] and A["rootAdmissionReference"]
    assert CFG["selection"]["paths"]==[str(ZIP_COPY)] and CFG["selection"]["fileCount"]==1
    assert CFG["selection"]["directoryRemovalAuthorized"] is False
    assert (CFG["wholeSeconds"],CFG["activeSeconds"],CFG["closureSeconds"])==(60,40,20)
    assert CFG["ownNewDiskBytes"]==OWN_NEW and CFG["ownRSSBytes"]==OWN_RSS
    assert A["osDiskReserveBytes"]>=4294967296 and A["osRAMReserveBytes"]>=2684354560
    assert A["peerNewDiskBytes"]>=536870912 and A["peerRAMBytes"]>=536870912
    assert 0<=(now()-dt.datetime.fromisoformat(A["atUTC"])).total_seconds()<=120
    assert now()<dt.datetime.fromisoformat(A["startByUTC"])
    remaining=(dt.datetime.fromisoformat(A["hardDeadlineUTC"])-now()).total_seconds()
    assert 20<remaining<=60;active_deadline=min(active_deadline,time.monotonic()+remaining-20)
    require_time(25)
    assert os.getuid()==501 and os.getgid()==20 and socket.gethostname()==CFG["hostname"]
    assert run(["/bin/launchctl","print","gui/501"])[0]==0
    os.environ.update(GIT_OPTIONAL_LOCKS="0",GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
    r=resources();result["entryResources"]=r
    assert r["pressure"]<4 and r["freeDiskBytes"]>=A["osDiskReserveBytes"]+A["peerNewDiskBytes"]+OWN_NEW
    assert r["availableRAMBytes"]>=A["osRAMReserveBytes"]+A["peerRAMBytes"]+OWN_RSS
    result["producerCensusBefore"]=producer_census()
    evidence=Path(CFG["evidenceRoot"])
    assert evidence==ROOT/"c846-fresh-zip-duplicate-retirement-01" and not os.path.lexists(evidence)
    par=metadata(evidence.parent);assert par["type"]=="directory" and (par["uid"],par["gid"])==(501,20)
    evidence.mkdir(mode=0o700);evidence_owned=True
    journal=(evidence/"PATH-OUTCOMES.jsonl").open("x")
    result.update(startedUTC=now().isoformat(),planSHA256=A["planSHA256"],admissionSHA256=sys.argv[4])
    for item in CFG["locks"]:
        p=Path(item["path"]);m=metadata(p)
        assert m["type"]=="file" and (m["uid"],m["gid"],m["inode"])==(501,20,item["inode"])
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            s=os.fstat(fd);assert (s.st_dev,s.st_ino)==(m["device"],m["inode"])
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException:os.close(fd);raise
        locks.append(fd);result["locks"].append(m)
    assert sha_file(EV/"ADMISSION.json")==CFG["originalPackAdmissionSHA256"]
    ad=json.loads((EV/"ADMISSION.json").read_bytes())
    assert sha_file(EV/"PLAN.json")==CFG["originalPackPlanSHA256"]
    P=json.loads((EV/"PLAN.json").read_bytes())
    assert D==Path(P["scratch"]) and SOURCE==ROOT/"source" and EXPECTED_SOURCE==P["sourceSHA"]
    assert ad["normalLocks"]==CFG["locks"]
    result["immutableBefore"]=immutable_custody()
    result["preservedBefore"]=verify_preserved(require_out=False)
    assert not os.path.lexists(EV/"restore-only-01/FreshIntermediates/Intermediates.noindex")
    rows=[copy_snapshot(x) for x in CFG["historicalCopies"]]
    selected=next(x for x in rows if x["path"]==str(ZIP_COPY))
    original=next(x for x in rows if x["path"]==str(ORIGINAL_ZIP))
    assert (selected["device"],selected["inode"])!=(original["device"],original["inode"])
    assert selected["sha256"]==original["sha256"]==CFG["archiveSHA256"]
    retained=[x for x in rows if x["path"]!=str(ZIP_COPY)]
    result["copyCustodyBefore"]=rows
    result["openHandlesBefore"]=no_copy_holders()
    result["producerCensusAtMutation"]=producer_census()
    assert lease_snapshot()==CFG["expectedFinishedMatchingLeases"]
    selected_meta={k:v for k,v in selected.items() if k!="sha256"}
    assert same_file(ZIP_COPY,selected_meta)==selected_meta
    require_time(12);storage_budget(32768)
    checkpoint("EXACT-ONE-COPY-INTENT",{"path":str(ZIP_COPY),"metadata":selected,"retainedOriginal":original,
        "priorRetirementResultSHA256":CFG["immutableReceipts"]["priorRetirementResult"]["sha256"],
        "verifiedRemoteObjects":CFG["verifiedRemoteObjects"]},True)
    result["deletionStarted"]=True
    unlink_exact(selected_meta);result["deletedFiles"]=1
    checkpoint("FILE-UNLINKED",{"path":str(ZIP_COPY),"device":selected["device"],"inode":selected["inode"]},True)
    assert not os.path.lexists(ZIP_COPY)
    assert metadata(ZIP_COPY.parent)["type"]=="directory"
    after=[copy_snapshot(x) for x in CFG["historicalCopies"] if x["path"]!=str(ZIP_COPY)]
    assert after==retained
    result["preservedAfter"]=verify_preserved(require_out=False)
    assert result["preservedAfter"]==result["preservedBefore"]
    result["immutableAfter"]=immutable_custody();assert result["immutableAfter"]==result["immutableBefore"]
    result["producerCensusAfter"]=producer_census()
    result["copyCustodyAfter"]=after
    assert all(x["path"]!=str(ZIP_COPY) for x in after) and len(after)==3
    require_time()
    result.update(outcome="EXACT_FRESH_ZIP_DUPLICATE_RETIRED",retirementCompleted=True,protectedRetentionVerified=True,
        originalLocalZipPreserved=True,allProductsKeptLocal=True,selectedCopyAbsent=True,selectedCopyPath=str(ZIP_COPY),
        verifiedEncryptedCustodyPreserved=True,metadataSidecarsPreserved=True,allDirectoriesPreserved=True,
        finishedMatchingLeases=CFG["expectedFinishedMatchingLeases"])
    result["finalResources"]=resources()
    result["actualVolumeDeltaBytes"]=result["finalResources"]["freeDiskBytes"]-r["freeDiskBytes"]
    result["actualVolumeDeltaIsExclusiveReclaim"]=False
except BaseException as ex:
    result["error"]={"type":type(ex).__name__,"message":str(ex)}
    result["retirementCompleted"]=False
    if result["deletedFiles"] or result["deletionStarted"]:result["outcome"]="PARTIAL_REQUIRES_ROOT_RECONCILIATION"
finally:
    if journal is not None:journal.flush();os.fsync(journal.fileno());journal.close()
    for fd in reversed(locks):fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
    result.update(ownLocksReleased=True,children=children,endedUTC=now().isoformat(),elapsedSeconds=time.monotonic()-started)
    if evidence_owned:
        raw=(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
        storage_budget(len(raw),terminal=True)
        with (evidence/"RESULT.json").open("xb") as out:out.write(raw);out.flush();os.fsync(out.fileno())
    print(json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if result["outcome"]=="EXACT_FRESH_ZIP_DUPLICATE_RETIRED" and result["retirementCompleted"] else 1)
