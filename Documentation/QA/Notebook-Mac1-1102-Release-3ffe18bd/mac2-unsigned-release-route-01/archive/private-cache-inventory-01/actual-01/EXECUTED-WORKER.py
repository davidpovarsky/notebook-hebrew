"""One read-only inventory/diff of the exact frozen57 private cache; no repair or build."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path, PurePosixPath
import os,json,time,datetime as dt,hashlib,stat,socket,subprocess,select,signal,resource,re,errno,fcntl,ctypes
PLAN=json.loads('{"acceptedArchive03Return":{"aggregateSHA256":"c27572fed1d1aea6ae584ace2ce08b8839d48a7cfbcaeabac02de91e5a81dcb4","commit":"95929ef84ac8285197fff16f73b64067d9602cab","directory":"Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/archive/direct-archive-03/actual-01","jobID":"job_1e340d111cd6","payloadQualified":false,"physicalSHA256":"25d7975c049c339fc2fc5cd799a11a42cc501f5f83148d68f497cf1c99b694e7","providerSHA256":"18607bc70a3a3110e7ac4fccf7306383ee532b9307ef4615d73bd6c7b9ffd91b","resultSHA256":"eab692bc6cf6457e88647110f11a9c7c6e4edee80653b00cd019bdf840615eab","sourceBeforeSHA256":"682fcbee2c5a5f40613e34450431bc1b8316fcbc39d69c9ba4927452ef6b6d52"},"allocationDisposition":"Read-only .25GiB/16MiB metadata phase; existing cache payload remains retained, never counted as reclaimed or new copy. Original OS and ordinary floors plus all actual peer/unknown allowances remain.","allowedGitCommands":["rev-parse --verify HEAD"],"automaticArchive":false,"automaticRetry":false,"bounds":{"activeSeconds":100,"catFileSeconds":10,"closureSeconds":20,"commandSeconds":4,"diagnosticNEWBytes":16777216,"independentClosureReservedSeconds":10,"independentSampleSeparationSeconds":2,"maximumSourceBytes":1530797,"metadataBytes":4194304,"minimumOrdinaryDiskBytes":536870912,"minimumOrdinaryRAMBytes":536870912,"operatingDiskBytes":4294967296,"operatingRAMBytes":2147483648,"ownRAMBytes":268435456,"reportBytes":1572864,"stdoutBytes":262144,"wholeSeconds":120},"cacheInventory":{"acceptedCopyAllocatedBytes":51093504,"acceptedCopyEntryCount":1633,"bytes":null,"field":"destinationAfter","path":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/ios-cache-source-stage-02/CACHE-FILES.json","publishedRawBytes":false,"sha256":"ebc5d5fcc23a9013f23ad83ca1cd210d3e2cd71fb1b84d9ba839be8abd9d86e3"},"cachePlan":{"derived":"/Users/m1/caches/managed/derived/b6d05440205f2e8c330f237e","job_key":"b6d05440205f2e8c330f237e","package_key":"7395facf8adaf75d2e6598e8","packages":"/Users/m1/caches/managed/packages/7395facf8adaf75d2e6598e8","profile":"ios-appstore-release-2026121102-3ffe18bd","project":"Notebook","sources":"/Users/m1/caches/managed/sources/b6d05440205f2e8c330f237e","workspace":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/source","workspace_lock_key":"89cc359ad5c3bda068dc0182.workspace.lock"},"cacheReceipt":{"bytes":4944,"commit":"fae81f7f7a22e3ffdeb2509c756f5f39cb9fbb5f","path":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/ios-cache-source-stage-02/RESULT.json","repository":"davidpovarsky/notebook-hebrew","repositoryPath":"Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/cache-copy-02/actual/native/RESULT.mac-raw.json","sha256":"7825293b8223e52bf4d0d5ae7ad6d33dbf1586eff8447abdf7ec986a4bb98e1f"},"controllerSHA256":"3704ea7e293ab631e1ccc90cbd94904e1591b689b2634d50870358a2a05a3119","directSupervisorSHA256":"0f11ca3979fba0d031c22572a3b4d85260c7c54f4b83700edf655c28b72be4ed","evidencePaths":{"inspect-cache":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/evidence/private-cache-inventory-01"},"failure":{"archiveDispatched":false,"commit":"95929ef84ac8285197fff16f73b64067d9602cab","resultPath":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/unsigned-archive-03/RESULT.json","resultSHA256":"eab692bc6cf6457e88647110f11a9c7c6e4edee80653b00cd019bdf840615eab"},"hostname":"b9c3396a-d75c-4700-870e-9cb7387c97ae","inventoryImplementation":{"controllerSHA256":"c2634d942e8b3c6d5c1dd86f79215e5ba4f499da782a3227da1eacc91fffe002","digestSHA256":"3280228707a0f0d8de7750eb8ac8e0704db33b01b7926a9bc66499f8a5e24287","exactFunctions":["digest","tree_manifest"],"rowComparison":"Original complete ordered rows; path/mode/kind/file bytes+SHA256 or contained relative symlink target; directory modes included.","treeManifestSHA256":"3f3c2a81bcc1850689d73d8829e5e24941cfdbc82e3b7c68f4c154520205635a"},"leasePath":"/Users/m1/.local/state/mac-storage/leases/b6d05440205f2e8c330f237e.json","locks":["/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/archive.operation.lock","/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/89cc359ad5c3bda068dc0182.workspace.lock","/Users/m1/.local/state/mac-storage/locks/7395facf8adaf75d2e6598e8.package.lock"],"manifest":{"bytes":235475,"count":710,"path":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/inputs/SOURCE-57f8ff69.json","sha256":"731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007","totalBytes":21030363},"noBuildOrAppOrNotesOrAuth":true,"noCacheWrites":true,"noOverwrite":true,"noProductFileScan":true,"noRefConfigIndexSparseWrites":true,"noSourceDeletion":true,"owner":"/root/apple_notes_sync","physicalSHA256":"a406c0d9cef9ddd39a60960889bd23715167925814e63333f2095cf969f46518","readOnly":true,"requiredRootAuthority":"ROOT-MAC2-FROZEN57-CACHE-INVENTORY-01","runtimeAdmission":false,"schema":"NotebookFrozen57PrivateCacheInventoryPlan.v1","sourceGitControls":["HEAD","config","config.worktree","index","info/sparse-checkout","objects/info/alternates"],"sourceOnly":true,"sourcePath":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/source","sourceSHA":"57f8ff693807700e6dc9f177a845c5f1ebc38a91","sourceTree":"f7d2566d2acd5d0f57c5d09408b44f6febe49b54","stageRoot":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03"}')
AD=json.loads('{"MainWindowDeadlineUTC":"2026-12-13T00:34:33.245+00:00","MainWindowReference":"Root selected ONE bounded120s read-only inventory after current00:30 coordination4975cd98/869f2c00/e21aedb4/095f0e25 and00:31 inbox join. This is the contemporaneous Root selected phase end, not a Main exclusive grant or standing reservation.","absoluteDeadlineUTC":"2026-12-13T00:34:33.245+00:00","authorized":true,"createdAtUTC":"2026-12-13T00:32:33.245+00:00","mode":"inspect-cache","owner":"/root/apple_notes_sync","peerAdditionalBudgetBytes":985661440,"peerAdditionalRAMBytes":2684354560,"peerJoinReference":"Root current forecasts: ordinary.5GiB/512MiB; both originalunknowns.25GiB/4MiB each; Niv source.5GiB/64MiB; SDK custody.25GiB/64MiB, no quantified RAM credit from closed devices; Main selected source.25GiB/164MiB ceca5a4a; Asaf selected source.5GiB/128MiB8b52. DBC remains unquantified, never zero. No heavy peer entry known; live original fit still required.","peerScopes":[{"NEWBytes":536870912,"RAMBytes":536870912,"owner":"ordinary host allowance","status":"PLANNING_MARGIN"},{"NEWBytes":4194304,"RAMBytes":268435456,"owner":"historical Mac2 SDK metadata scope","status":"UNRESOLVED_ORIGINAL_RESERVATION_RETAINED"},{"NEWBytes":4194304,"RAMBytes":268435456,"owner":"historical Mac2 Mini metadata scope","status":"UNRESOLVED_ORIGINAL_RESERVATION_RETAINED"},{"NEWBytes":null,"RAMBytes":null,"closureConfirmed":false,"forecastIsZero":false,"jobID":"job_dbc75c5d5779","knownProviderFinishedAtUTC":"2026-12-12T19:58:32.854100+00:00","knownProviderTimeoutExit":-1,"owner":"unattributed Mac2 DBC","purpose":null,"status":"UNRESOLVED_UNQUANTIFIED"},{"NEWBytes":67108864,"RAMBytes":536870912,"owner":"Niv Shani","reference":"Root00:30 current coordination","status":"SOURCE_ONLY_PRIOR03_HOLD_CONSUMED_NOT_EXTENDED"},{"NEWBytes":67108864,"RAMBytes":268435456,"ownedDevicesClosureReported":true,"owner":"SDK d14b","quantifiedRAMCredit":0,"reference":"d12ee014 / Root00:30 join","status":"EVIDENCE_CUSTODY_ONLY"},{"NEWBytes":171966464,"RAMBytes":268435456,"owner":"Main selected source continuation","reference":"ceca5a4a","status":"FULL_FORECAST_UNTIL_ACTUAL_RETURN"},{"NEWBytes":134217728,"RAMBytes":536870912,"owner":"Asaf OneBus selected source","reference":"8b52 / Root00:30 join","status":"FULL_FORECAST_UNTIL_ACTUAL_RETURN"}],"planSHA256":"8a4b5949774f5918384ae697a358d80a90bbba679f3c2a81e539bf4517c9fe31","priorKnownScopeReturn":{"acceptedByRootReference":"Root accepted Archive03 recorded-scope return and prospective3GiB/5GiB release, actual95929ef84ac8285197fff16f73b64067d9602cab. Failed private-cache comparison remains; no global or lease-absence claim.","aggregateSHA256":"c27572fed1d1aea6ae584ace2ce08b8839d48a7cfbcaeabac02de91e5a81dcb4","jobID":"job_1e340d111cd6","physicalSHA256":"25d7975c049c339fc2fc5cd799a11a42cc501f5f83148d68f497cf1c99b694e7","providerSHA256":"18607bc70a3a3110e7ac4fccf7306383ee532b9307ef4615d73bd6c7b9ffd91b","resultSHA256":"eab692bc6cf6457e88647110f11a9c7c6e4edee80653b00cd019bdf840615eab"},"rootAuthority":"ROOT-MAC2-FROZEN57-CACHE-INVENTORY-01","schema":"NotebookFrozen57PrivateCacheInventoryAdmission.v1","sourceReviewReference":"Storage FINAL scoped SOURCE_GO62bac84a8e8ed1fd76b2a8f791a62cc1d407cb91; Root independently read/rehashed worker/PLAN/AD/binder and canonical8a4b5949.","sourceSHA":"57f8ff693807700e6dc9f177a845c5f1ebc38a91"}')
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def write(path, obj):
    data = (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    return hashlib.sha256(data).hexdigest()

def bounded_timeout(deadline, cap, reserve=0):
    remaining = deadline - time.monotonic() - reserve
    if remaining <= 0:
        raise TimeoutError("No positive remaining operation budget")
    return min(cap, remaining)

def terminate_owned(proc, pgid, deadline):
    """Signal only this live Popen process group; waits share the hard deadline."""
    assert pgid == proc.pid and pgid > 1
    actions = []
    for sig, cap in [(signal.SIGTERM, 15), (signal.SIGKILL, 5)]:
        if proc.poll() is not None:
            break
        try:
            os.killpg(pgid, sig)
            actions.append({"signal": sig.name, "dispatched": True})
        except ProcessLookupError:
            actions.append({"signal": sig.name, "groupAbsentAtDispatch": True})
        try:
            proc.wait(timeout=bounded_timeout(deadline, cap))
        except (subprocess.TimeoutExpired, TimeoutError):
            actions.append({"waitCompleted": False, "remainingSeconds": max(0, deadline-time.monotonic())})
    return {"at": now(), "exitCode": proc.poll(), "terminalObserved": proc.poll() is not None, "actions": actions}

class ProcBSDInfo(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in (
        'flags', 'status', 'xstatus', 'pid', 'ppid', 'uid', 'gid', 'ruid', 'rgid', 'svuid', 'svgid', 'rfu')]
    _fields_ += [('comm', ctypes.c_char * 16), ('name', ctypes.c_char * 32)]
    _fields_ += [(name, ctypes.c_uint32) for name in ('nfiles', 'pgid', 'jobc', 'tdev', 'tpgid')]
    _fields_ += [('nice', ctypes.c_int32), ('start_sec', ctypes.c_uint64), ('start_usec', ctypes.c_uint64)]

def process_identity(pid):
    # Same public PROC_PIDTBSDINFO layout already checked against the installed Apple SDK.
    assert sys.platform == 'darwin' and ctypes.sizeof(ProcBSDInfo) == 136
    lib = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    if count == 0 and ctypes.get_errno() == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError('Unable to identify owned process: pid=%s bytes=%s errno=%s' % (pid, count, ctypes.get_errno()))
    return {'pid': int(value.pid), 'ppid': int(value.ppid), 'pgid': int(value.pgid),
            'birth': [int(value.start_sec), int(value.start_usec)]}


emit_bytes=0
def emit(value):
 global emit_bytes
 raw=(json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
 assert emit_bytes+len(raw)<=262144,"Terminal output bound"
 emit_bytes+=len(raw);sys.stdout.write(raw.decode());sys.stdout.flush()
def ident(s):
 return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
def same(a,b):
 return ident(a)==ident(b)
def raw_leaf(path,cap):
 p=Path(path);s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=cap
 fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  assert same(s,os.fstat(fd));out=bytearray()
  while True:
   alive()
   chunk=os.read(fd,min(65536,cap+1-len(out)))
   if not chunk:break
   out.extend(chunk);assert len(out)<=cap
  assert same(s,os.fstat(fd)) and same(s,p.lstat()) and len(out)==s.st_size
  return bytes(out),ident(s)
 finally:os.close(fd)
def safe_absolute_directory(path):
 p=Path(path);assert p.is_absolute()
 for q in [*reversed(p.parents),p]:
  t=q.lstat();assert stat.S_ISDIR(t.st_mode) and not stat.S_ISLNK(t.st_mode),str(q)
 return p
def allocation():
 total=0;count=0
 if ev is not None and os.path.lexists(ev):
  todo=[ev]
  while todo:
   p=todo.pop();s=p.lstat();count+=1
   assert count<=4096 and not stat.S_ISLNK(s.st_mode)
   assert s.st_uid==501 and s.st_gid==20 and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode))
   if stat.S_ISREG(s.st_mode):assert s.st_nlink==1
   total+=s.st_blocks*512
   if stat.S_ISDIR(s.st_mode):todo.extend(p.iterdir())
 for p in created:
  s=Path(p).lstat();assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode)
  total+=s.st_blocks*512
 return total
def alive():
 if hard_end is not None:
  assert time.monotonic()<work_end,"Original active deadline exhausted"
  assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss<=PLAN["bounds"]["ownRAMBytes"],"Sampled self plus maximum reaped-child RSS bound"
def save(name,obj):
 assert ev is not None and "/" not in name and name not in (".","..")
 raw=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
 assert len(raw)<=PLAN["bounds"]["reportBytes"] and metadata_bytes()+len(raw)<=PLAN["bounds"]["metadataBytes"]
 path=ev/name
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert allocation()<=new_cap
 return {"path":str(path),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
def metadata_bytes():
 return 0 if ev is None else sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def run(argv,cap=4,limit=65536):
 global child
 alive();allowance=bounded_timeout(work_end,cap)
 child=subprocess.Popen(argv,cwd=PLAN["sourcePath"],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 row={"atUTC":now(),"pid":child.pid,"pgid":child.pid,"argv":argv,"identity":None,"exitCode":None,"naturalTerminalObserved":False}
 children.append(row);emit({"phase":"CHILD_ENTRY","atUTC":row["atUTC"],"pid":row["pid"],"pgid":row["pgid"],"argvSHA256":hashlib.sha256(json.dumps(argv,separators=(",",":")).encode()).hexdigest()})
 try:
  row["identity"]=process_identity(child.pid)
  if ev is not None:save("CHILD-%03d-ENTRY.json"%len(children),row)
  deadline=min(work_end,time.monotonic()+allowance);buf={child.stdout:bytearray(),child.stderr:bytearray()};opened=set(buf)
  while opened:
   alive();assert time.monotonic()<deadline,"Owned child command deadline"
   ready,_,_=select.select(list(opened),[],[],min(.1,max(0,deadline-time.monotonic())))
   for stream in ready:
    chunk=os.read(stream.fileno(),65536)
    if not chunk:opened.remove(stream);continue
    buf[stream].extend(chunk)
    assert len(buf[child.stdout])<=limit and len(buf[child.stderr])<=32768,"Complete child output cap"
  child.wait(timeout=bounded_timeout(deadline,1))
  a,b=bytes(buf[child.stdout]),bytes(buf[child.stderr])
  row.update(exitCode=child.returncode,naturalTerminalObserved=True,stdoutBytes=len(a),stderrBytes=len(b),stdoutSHA256=hashlib.sha256(a).hexdigest(),stderrSHA256=hashlib.sha256(b).hexdigest(),stderrText=b.decode("utf-8","replace")[:1000],endedAtUTC=now())
  assert child.returncode==0,{"argv":argv,"exit":child.returncode,"stderr":row["stderrText"]}
  alive();return a
 except BaseException:
  if child.poll() is None:row["termination"]=terminate_owned(child,child.pid,min(hard_end-10,time.monotonic()+10))
  row.update(exitCode=child.poll(),endedAtUTC=now())
  raise
 finally:
  for stream in (child.stdout,child.stderr):stream.close()
  if ev is not None:save("CHILD-%03d-TERMINAL.json"%len(children),row)
  emit({"phase":"CHILD_TERMINAL","pid":row["pid"],"exitCode":row["exitCode"],"naturalTerminalObserved":row["naturalTerminalObserved"],"endedAtUTC":row["endedAtUTC"]})
def git(*args,limit=65536):
 return run(["/usr/bin/git","--no-optional-locks","-c","gc.auto=0","-C",PLAN["sourcePath"],*args],PLAN["bounds"]["catFileSeconds"] if args[0]=="cat-file" else 4,limit)
def git_controls():
 g=safe_absolute_directory(Path(PLAN["sourcePath"])/".git");rows={}
 for relative in PLAN["sourceGitControls"]:
  p=g/relative
  try:b,s=raw_leaf(p,4194304)
  except FileNotFoundError:rows[relative]={"exists":False};continue
  rows[relative]={"exists":True,"identity":s,"sha256":hashlib.sha256(b).hexdigest()}
 return rows
def lease_snapshot():
 p=Path(PLAN["leasePath"])
 try:b,s=raw_leaf(p,262144)
 except FileNotFoundError:return {"exists":False}
 j=json.loads(b);assert s["uid"]==501 and s["gid"]==20
 assert all(j.get(k)==v for k,v in PLAN["cachePlan"].items()),"Managed lease binding differs"
 assert j.get("state")=="finished","Managed build lease is not finished"
 ids=[]
 for k in ("pid","child_pid"):
  v=j.get(k)
  assert type(v) is int and v>1,"Missing finished lease process identity"
  current=process_identity(v);assert current is None,"Recorded managed process is still present"
  ids.append({"field":k,"pid":v,"identity":None})
 return {"exists":True,"identity":s,"sha256":hashlib.sha256(b).hexdigest(),"state":j["state"],"exit_code":j.get("exit_code"),"recordedProcesses":ids}
def lock_all():
 for path in PLAN["locks"]:
  p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_gid==20
  fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW);assert same(s,os.fstat(fd))
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BaseException:os.close(fd);raise
  locks.append((fd,p,ident(s)));emit({"phase":"LOCK_HELD","path":str(p),"identity":ident(s)})
def capacity():
 hw=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3).decode().strip())
 pressure=int(run(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"],3).decode().strip())
 mem=run(["/usr/bin/memory_pressure","-Q"],3).decode()
 match=re.search(r"free percentage:\s*(\d+)%",mem);assert match
 available=hw*int(match.group(1))//100
 v=os.statvfs(PLAN["stageRoot"]);free=v.f_bavail*v.f_frsize
 requiredDisk=PLAN["bounds"]["operatingDiskBytes"]+AD["peerAdditionalBudgetBytes"]+new_cap
 requiredRAM=PLAN["bounds"]["operatingRAMBytes"]+AD["peerAdditionalRAMBytes"]+PLAN["bounds"]["ownRAMBytes"]
 assert pressure!=4 and available>=requiredRAM and free>requiredDisk,"Fresh original operating floors plus actual peers do not fit"
 return {"atUTC":now(),"freeBytes":free,"requiredDiskBytes":requiredDisk,"availableRAMRoundedBytes":available,"requiredRAMBytes":requiredRAM,"pressure":pressure}
def digest(path, deadline=None):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            if deadline is not None:
                bounded_timeout(deadline, 1)
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def tree_manifest(base, deadline):
    rows = []
    if not base.exists():
        return rows
    for p in sorted(base.rglob("*")):
        bounded_timeout(deadline, 1)
        s = p.lstat()
        item = {"path":str(p.relative_to(base)), "mode":stat.S_IMODE(s.st_mode)}
        if stat.S_ISLNK(s.st_mode):
            item.update(kind="symlink",target=os.readlink(p))
            assert not os.path.isabs(item["target"]) and (p.parent / item["target"]).resolve().is_relative_to(base.resolve()), "External product/cache symlink"
        elif stat.S_ISREG(s.st_mode):
            item.update(kind="file",bytes=s.st_size,sha256=digest(p,deadline))
        elif stat.S_ISDIR(s.st_mode):
            item["kind"] = "directory"
        else:
            raise AssertionError("Unsupported product/cache entry")
        rows.append(item)
    return rows

R={"schema":"NotebookFrozen57PrivateCacheInventoryResult.v1","outcome":"FAILED","sourceSHA":PLAN["sourceSHA"],"sourceManifestSHA256":PLAN["manifest"]["sha256"],"mode":AD.get("mode"),"startedAtUTC":now(),"controllerPID":os.getpid(),"controllerPPID":os.getppid(),"controllerPGID":os.getpgrp(),"inspectionComplete":False,"cacheMatchesExpected":False,"sourceWrites":0,"cacheWrites":0,"sourceFilesScanned":0,"buildInvoked":False,"ArchiveInvoked":False,"appInvoked":False,"GitIndexConfigSparseRefWrites":False,"sourceDeletion":False,"automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False,"physicalClosureRequired":True}
ev=None;hard_end=None;work_end=None;root_fd=None;child=None;locks=[];children=[];created=[];new_cap=0
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",GIT_NO_REPLACE_OBJECTS="1")
emit({"phase":"MATERIALIZATION_PROVIDER_ENTRY","atUTC":now(),"pid":os.getpid(),"ppid":os.getppid(),"pgid":os.getpgrp(),"childDispatched":False})
try:
 assert os.getuid()==os.geteuid()==501 and os.getgid()==20 and os.environ.get("HOME")=="/Users/m1"
 assert sys.platform=="darwin" and socket.gethostname()==PLAN["hostname"]
 if os.getpgrp()!=os.getpid():os.setsid()
 R.update(controllerPGID=os.getpgrp(),controllerIdentity=process_identity(os.getpid()))
 emit({"phase":"MATERIALIZATION_ENTRY","atUTC":now(),"identity":R["controllerIdentity"],"mode":AD.get("mode")})
 assert AD["authorized"] is True and AD["rootAuthority"]==PLAN["requiredRootAuthority"] and AD["sourceReviewReference"] and AD["MainWindowReference"]
 assert AD["owner"]==PLAN["owner"]=="/root/apple_notes_sync" and AD["sourceSHA"]==PLAN["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
 assert AD["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 assert AD["mode"]=="inspect-cache" and PLAN["runtimeAdmission"] is False
 scope=AD["priorKnownScopeReturn"];assert scope["acceptedByRootReference"]
 assert all(scope.get(k)==v for k,v in PLAN["acceptedArchive03Return"].items() if k in ("jobID","resultSHA256","physicalSHA256","aggregateSHA256","providerSHA256"))
 start=dt.datetime.fromisoformat(AD["createdAtUTC"]);end=dt.datetime.fromisoformat(AD["absoluteDeadlineUTC"]);current=dt.datetime.now(dt.timezone.utc);window_end=dt.datetime.fromisoformat(AD["MainWindowDeadlineUTC"])
 assert start.tzinfo and end.tzinfo and window_end.tzinfo and (end-start).total_seconds()==120 and 20<(end-current).total_seconds()<=120 and end<=window_end
 hard_end=time.monotonic()+(end-current).total_seconds();work_end=hard_end-20
 for k in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(AD[k]) is int and AD[k]>=536870912
 assert AD["peerJoinReference"] and isinstance(AD["peerScopes"],list)
 new_cap=PLAN["bounds"]["diagnosticNEWBytes"];assert new_cap==16777216
 source=safe_absolute_directory(PLAN["sourcePath"]);base=safe_absolute_directory(PLAN["stageRoot"])
 root_fd=os.open(str(source),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);R["sourceRootIdentity"]=ident(os.fstat(root_fd))
 assert R["sourceRootIdentity"]["uid"]==501 and R["sourceRootIdentity"]["gid"]==20
 safe_absolute_directory(source/".git")
 R["freshCapacity"]=capacity()
 target_ev=Path(PLAN["evidencePaths"][AD["mode"]]);safe_absolute_directory(target_ev.parent);assert not os.path.lexists(target_ev)
 target_ev.mkdir(mode=0o700);ev=target_ev;save("ADMISSION.json",AD);save("PLAN.json",PLAN)
 lock_all();R["leaseBefore"]=lease_snapshot();R["gitControlsBefore"]=git_controls()
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 failure,failure_identity=raw_leaf(PLAN["failure"]["resultPath"],262144)
 assert hashlib.sha256(failure).hexdigest()==PLAN["failure"]["resultSHA256"]
 failed=json.loads(failure);assert failed["archiveDispatched"] is False and failed["error"]=="Prepared private cache changed"
 copy_raw,copy_identity=raw_leaf(PLAN["cacheReceipt"]["path"],262144)
 assert hashlib.sha256(copy_raw).hexdigest()==PLAN["cacheReceipt"]["sha256"]
 cr=json.loads(copy_raw)
 assert cr["outcome"]=="PASS" and cr["destination"]==PLAN["cachePlan"]["sources"] and cr["sourceSHA"]==PLAN["sourceSHA"]
 assert cr["sourceUnchanged"] and cr["independentFileInodes"] and cr["alternateTargetsOwned"]
 assert cr["manifestPath"]==PLAN["cacheInventory"]["path"] and cr["manifestSHA256"]==PLAN["cacheInventory"]["sha256"]
 expected_raw,expected_identity=raw_leaf(cr["manifestPath"],PLAN["bounds"]["metadataBytes"])
 assert hashlib.sha256(expected_raw).hexdigest()==cr["manifestSHA256"]
 expected=json.loads(expected_raw)["destinationAfter"];assert isinstance(expected,list)
 expected_by_path={x["path"]:x for x in expected};assert len(expected_by_path)==len(expected)
 cache_root=Path(PLAN["cachePlan"]["sources"]);safe_absolute_directory(cache_root.parent)
 root_before=None
 try:
  s=cache_root.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode)
  root_before=ident(s);assert s.st_uid==501 and s.st_gid==20
 except FileNotFoundError:pass
 R["expectedInventory"]={"path":cr["manifestPath"],"bytes":len(expected_raw),"sha256":cr["manifestSHA256"],"identity":expected_identity,"rowCount":len(expected),"acceptedCopyEntryCount":cr["entryCount"]}
 R["expectedRowsReceipt"]=save("EXPECTED-ROWS.json",{"sourceManifestSHA256":cr["manifestSHA256"],"root":str(cache_root),"rows":expected})
 actual=tree_manifest(cache_root,work_end)
 alive();actual_by_path={x["path"]:x for x in actual};assert len(actual_by_path)==len(actual)
 if root_before is None:
  assert not os.path.lexists(cache_root)
 else:
  s=cache_root.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode) and ident(s)==root_before
 missing=sorted(set(expected_by_path)-set(actual_by_path));extra=sorted(set(actual_by_path)-set(expected_by_path))
 changed=[{"path":p,"expected":expected_by_path[p],"actual":actual_by_path[p],"differingFields":[k for k in sorted(set(expected_by_path[p])|set(actual_by_path[p])) if expected_by_path[p].get(k)!=actual_by_path[p].get(k)]} for p in sorted(set(expected_by_path)&set(actual_by_path)) if expected_by_path[p]!=actual_by_path[p]]
 difference={"schema":"NotebookExactPrivateCacheDifference.v1","root":str(cache_root),"expectedRows":len(expected),"actualRows":len(actual),"expectedRowsSHA256":R["expectedRowsReceipt"]["sha256"],"originalListEqual":actual==expected,"missing":[expected_by_path[p] for p in missing],"extra":[actual_by_path[p] for p in extra],"changed":changed,"rowOrderOnlyDifference":not missing and not extra and not changed and actual!=expected,"cause":"NOT_ESTABLISHED","repairAuthorized":False}
 R["actualRowsReceipt"]=save("ACTUAL-ROWS.json",{"root":str(cache_root),"originalInventoryImplementation":"c263.tree_manifest","rows":actual})
 R["differenceReceipt"]=save("DIFFERENCE.json",difference)
 after_raw,after_identity=raw_leaf(cr["manifestPath"],PLAN["bounds"]["metadataBytes"]);assert after_raw==expected_raw and after_identity==expected_identity
 after_copy,after_copy_identity=raw_leaf(PLAN["cacheReceipt"]["path"],262144);assert after_copy==copy_raw and after_copy_identity==copy_identity
 after_failure,after_failure_identity=raw_leaf(PLAN["failure"]["resultPath"],262144);assert after_failure==failure and after_failure_identity==failure_identity
 R["gitControlsAfter"]=git_controls();assert R["gitControlsAfter"]==R["gitControlsBefore"]
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 R["leaseAfter"]=lease_snapshot();assert R["leaseAfter"]==R["leaseBefore"]
 assert ident(os.fstat(root_fd))==R["sourceRootIdentity"] and same(os.fstat(root_fd),source.lstat())
 R.update(outcome="READ_ONLY_CACHE_INVENTORY_COMPLETE",inspectionComplete=True,cacheMatchesExpected=actual==expected,expectedRows=len(expected),actualRows=len(actual),missingCount=len(missing),extraCount=len(extra),changedCount=len(changed),rowOrderOnlyDifference=difference["rowOrderOnlyDifference"],cacheRoot=str(cache_root),cacheRootIdentity=root_before,cacheRootAbsent=root_before is None,copyReceiptUnchanged=True,expectedInventoryUnchanged=True,existingGitControlsUnchanged=True,sourceRootUnchanged=True,originalFailureUnchanged=True,ownedAllocatedBytes=allocation(),noCauseInferred=True)
except BaseException as exc:
 R.update(outcome="FAILED",inspectionComplete=False,error={"type":type(exc).__name__,"detail":str(exc)[:1500]},automaticRepairRetry=False)
finally:
 if child is not None and child.poll() is None:
  try:R["finalOwnedStop"]=terminate_owned(child,child.pid,min(hard_end-10,time.monotonic()+10))
  except BaseException as exc:R["finalOwnedStopError"]=type(exc).__name__+": "+str(exc)
 release=[]
 for fd,p,original in reversed(locks):
  try:
   current=ident(os.fstat(fd));assert current==original and ident(p.lstat())==original
   fcntl.flock(fd,fcntl.LOCK_UN);release.append({"path":str(p),"identity":current,"released":True})
  except BaseException as exc:release.append({"path":str(p),"released":False,"error":str(exc)})
  finally:os.close(fd)
 if root_fd is not None:os.close(root_fd)
 R.update(endedAtUTC=now(),children=children,locksReleased=release,createdPaths=created,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,maximumReapedChildRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,maximumRSSIsSampledNotContinuous=True)
 if any(not x["released"] for x in release) or any(x["exitCode"] is None for x in children):R.update(outcome="HANDOFF_REQUIRED",inspectionComplete=False)
 if hard_end is not None and time.monotonic()>=hard_end:R.update(outcome="HANDOFF_REQUIRED",inspectionComplete=False,wholeDeadlineExceeded=True)
 receipt=None
 if ev is not None:
  try:receipt=save("RESULT.json",R)
  except BaseException as exc:R.update(outcome="HANDOFF_REQUIRED",inspectionComplete=False,persistenceError=str(exc)[:500])
 emit({"phase":"MATERIALIZATION_TERMINAL","outcome":R["outcome"],"mode":R["mode"],"identity":R.get("controllerIdentity"),"controllerPID":R["controllerPID"],"controllerPGID":R["controllerPGID"],"result":receipt,"sourceWrites":0,"cacheWrites":0,"inspectionComplete":R["inspectionComplete"],"physicalClosureRequired":True,"budgetsReleased":False,"error":R.get("error")})
sys.exit(0 if R["outcome"]=="READ_ONLY_CACHE_INVENTORY_COMPLETE" else 1)
