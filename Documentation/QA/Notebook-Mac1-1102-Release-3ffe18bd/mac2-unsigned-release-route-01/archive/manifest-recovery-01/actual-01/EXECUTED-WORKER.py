"""One explicitly admitted missing-only restoration of the original frozen57 control manifest.
Derived from 38d controls; no product scan, source repair, build, resolver or retry.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path, PurePosixPath
import os,json,time,datetime as dt,hashlib,stat,socket,subprocess,select,signal,resource,re,errno,fcntl,ctypes
PLAN=json.loads('{"acceptedArchive02Return":{"aggregateSHA256":"e076c58d124bd412fdf2711f627cac4d697da9acb9981b0057db94dc03d40b9a","commit":"7a4dbbcf047a0ad6fa6bda1ec1a320dc9f93685f","directory":"Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/archive/direct-archive-02/kernel-closeout-01/actual-02","jobID":"job_7188e1758840","leaseAbsenceInferred":false,"payloadQualified":false,"physicalSHA256":"c88ed4d659b109edfa69d32368c1c664031cf404a4617378eee8c2eae8c19308","providerSHA256":"58cee1c88d6f6c9461b82abefb1ea32ce0abef049b6870e0880a1bd43caafac5","resultSHA256":"c5414657b6a6dbc6b2328584010700fe27a4ccdb74904780e521d9dc70b405bb"},"allocationDisposition":"One retained upload plus the exclusive target manifest and all control/closure receipts share16MiB; actual peers and unknown scopes remain charged. Upload occurs once before the fresh120-second copy admission.","allowedGitCommands":["rev-parse --verify HEAD"],"automaticArchive":false,"automaticRetry":false,"bounds":{"activeSeconds":100,"catFileSeconds":10,"closureSeconds":20,"commandSeconds":4,"independentClosureReservedSeconds":10,"independentSampleSeparationSeconds":2,"maximumSourceBytes":1530797,"metadataBytes":4194304,"minimumOrdinaryDiskBytes":536870912,"minimumOrdinaryRAMBytes":536870912,"operatingDiskBytes":4294967296,"operatingRAMBytes":2147483648,"ownRAMBytes":268435456,"reportBytes":1572864,"restoreNEWBytes":16777216,"stdoutBytes":262144,"wholeSeconds":120},"cachePlan":{"derived":"/Users/m1/caches/managed/derived/b6d05440205f2e8c330f237e","job_key":"b6d05440205f2e8c330f237e","package_key":"7395facf8adaf75d2e6598e8","packages":"/Users/m1/caches/managed/packages/7395facf8adaf75d2e6598e8","profile":"ios-appstore-release-2026121102-3ffe18bd","project":"Notebook","sources":"/Users/m1/caches/managed/sources/b6d05440205f2e8c330f237e","workspace":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/source","workspace_lock_key":"89cc359ad5c3bda068dc0182.workspace.lock"},"controllerSHA256":"8517cff148a42b953e9d0958caf17dbe71b3befa9849bdca1a097b43531ccc38","directSupervisorSHA256":"842a7e6649bb96952a87b80da3f45ec1e6c258f290d509fdf4e9106b9ab9b87d","evidencePaths":{"restore-manifest":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/evidence/control-manifest-restoration-01"},"failure":{"archiveDispatched":false,"commit":"04a5327a93306b1f9c828856d595920ed12e6bc9","resultPath":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/unsigned-archive-01/RESULT.json","resultSHA256":"db775b8bd9d3075254ec01f3b890dd8fab3bf661004b772b9af4f9e802e0d93d"},"hostname":"b9c3396a-d75c-4700-870e-9cb7387c97ae","leasePath":"/Users/m1/.local/state/mac-storage/leases/b6d05440205f2e8c330f237e.json","locks":["/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/archive.operation.lock","/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/notebookkit.operation.lock","/Users/m1/.local/state/mac-storage/locks/89cc359ad5c3bda068dc0182.workspace.lock","/Users/m1/.local/state/mac-storage/locks/7395facf8adaf75d2e6598e8.package.lock"],"manifest":{"bytes":235475,"commit":"fae81f7f7a22e3ffdeb2509c756f5f39cb9fbb5f","count":710,"gitBlob":"e4796985728d24f2e51dca13501f43bf3ff864b6","path":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/inputs/SOURCE-57f8ff69.json","repositoryPath":"Documentation/QA/Stable-Release-1102-20261211-3ffe18bd/SOURCE-57f8ff69.json","sha256":"731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007","totalBytes":21030363},"newTargetMetadata":{"gid":20,"historicalInodeRestored":false,"mode":"0644","nlink":1,"originalModeOwnerReceiptAvailable":false,"uid":501},"noBuildOrAppOrNotesOrAuth":true,"noOverwrite":true,"noProductFileScan":true,"noRefConfigIndexSparseWrites":true,"noSourceDeletion":true,"noSourceWrites":true,"originalArchiveSourceGuardStillRequired":true,"owner":"/root/apple_notes_sync","physicalSHA256":"e42c922345d6c7e9834d6ee335e4b16010185c2ef66703a23a4ea6f216587451","requiredRootAuthority":"ROOT-MAC2-FROZEN57-MANIFEST-RESTORE-01","runtimeAdmission":false,"schema":"NotebookFrozen57ManifestRestorePlan.v1","sourceGitControls":["HEAD","config","config.worktree","index","info/sparse-checkout","objects/info/alternates"],"sourceOnly":true,"sourcePath":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/source","sourceSHA":"57f8ff693807700e6dc9f177a845c5f1ebc38a91","sourceTree":"f7d2566d2acd5d0f57c5d09408b44f6febe49b54","stageRoot":"/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03","upload":{"actualReturnedPath":null,"actualUploadReceipt":null,"host_id":"host_a7a5c99a2800101b","input":"content_base64 of the already verified exact original raw bytes; never reserialize JSON","link_id":"link_6b11909bc164819188351f827bd80d81","overwrite":false,"qualifiedLocalSourceIdentity":null,"shellInlinePayload":false,"target_path":"notebook-frozen57-manifest-3ffe18bd-731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007.json","tool":"sentinel_upload_file"}}')
AD=json.loads('{"MainWindowDeadlineUTC":"2026-12-13T00:11:34.760+00:00","MainWindowReference":"Root-coordinated ONE120-second tiny manifest phase under Shani d673b8d6 at23:56:51 and Root4b26fee0 at00:00:46; SDK166368b1212e4341b76c6c00a2b8b729 HOLD at00:05:13. Chosen phase end below bounds this one permission; no separate owner-authored absolute expiry claimed.","absoluteDeadlineUTC":"2026-12-13T00:11:34.760+00:00","authorized":true,"createdAtUTC":"2026-12-13T00:09:34.760+00:00","mode":"restore-manifest","owner":"/root/apple_notes_sync","peerAdditionalBudgetBytes":2764046336,"peerAdditionalRAMBytes":4831838208,"peerJoinReference":"Root\'s fresh tiny-phase join: selected Niv warmBFT3GiB/2GiB charged even if not yet entered; SDK166368 custody .25GiB/64MiB with resident apps not freed; Main unreturned read .25GiB/4MiB; ordinary .5GiB/.5GiB and both original .25GiB/4MiB reservations retained. DBC unquantified unknown remains explicit, not zero. No global compiler-idle condition.","peerScopes":[{"NEWBytes":536870912,"RAMBytes":536870912,"owner":"ordinary host allowance","status":"PLANNING_MARGIN"},{"NEWBytes":4194304,"RAMBytes":268435456,"owner":"historical Mac2 SDK metadata scope","status":"UNRESOLVED_ORIGINAL_RESERVATION_RETAINED"},{"NEWBytes":4194304,"RAMBytes":268435456,"owner":"historical Mac2 Mini metadata scope","status":"UNRESOLVED_ORIGINAL_RESERVATION_RETAINED"},{"NEWBytes":null,"RAMBytes":null,"closureConfirmed":false,"forecastIsZero":false,"jobID":"job_dbc75c5d5779","knownProviderFinishedAtUTC":"2026-12-12T19:58:32.854100+00:00","knownProviderTimeoutExit":-1,"owner":"unattributed Mac2 DBC","purpose":null,"status":"UNRESOLVED_UNQUANTIFIED"},{"NEWBytes":2147483648,"RAMBytes":3221225472,"actualEntryNotInvented":true,"futureNativeHold":true,"owner":"Niv Shani","reference":"d673b8d6 / Root4b26fee0","retainedFilesNotFreed":true,"status":"ONE_WARM_BFT_SELECTED_OR_ENTERED_FULL_FORECAST_RETAINED"},{"NEWBytes":67108864,"RAMBytes":268435456,"owner":"SDK d14b","reference":"166368b1212e4341b76c6c00a2b8b729","residentAppsNotFreed":true,"status":"NATIVE_ENTRY_HOLD_EVIDENCE_CUSTODY_ONLY"},{"NEWBytes":4194304,"RAMBytes":268435456,"nativeEntered":false,"owner":"Main own read","reference":"Root current join for0724","status":"RETURN_NOT_YET_CONFIRMED"}],"planSHA256":"ef15e364f78cf2687aa56c0f9337da4903cf12c5e852fe5c130860d47bc2bcfc","priorKnownScopeReturn":{"acceptedByRootReference":"Root accepted actual7188 recorded-scope return and prospective3GiB/5GiB release; immutable7a4dbbcf047a0ad6fa6bda1ec1a320dc9f93685f; no lease-absence or source qualification inferred.","aggregateSHA256":"e076c58d124bd412fdf2711f627cac4d697da9acb9981b0057db94dc03d40b9a","jobID":"job_7188e1758840","physicalSHA256":"c88ed4d659b109edfa69d32368c1c664031cf404a4617378eee8c2eae8c19308","providerSHA256":"58cee1c88d6f6c9461b82abefb1ea32ce0abef049b6870e0880a1bd43caafac5","resultSHA256":"c5414657b6a6dbc6b2328584010700fe27a4ccdb74904780e521d9dc70b405bb"},"rootAuthority":"ROOT-MAC2-FROZEN57-MANIFEST-RESTORE-01","schema":"NotebookFrozen57ManifestRestoreAdmission.v1","sourceReviewReference":"Storage FINAL scoped SOURCE_GO0724ea11505f62c2867db5ef60b5672a43e69cc3; Root exact plan/AD read and one-use authority confirmed.","sourceSHA":"57f8ff693807700e6dc9f177a845c5f1ebc38a91","upload":{"path":"/Users/m1/sentinelx/uploads/notebook-frozen57-manifest-3ffe18bd-731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007.json","rawReceipt":"{\\"ok\\":true,\\"mode\\":\\"single\\",\\"target_path\\":\\"/Users/m1/sentinelx/uploads/notebook-frozen57-manifest-3ffe18bd-731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007.json\\",\\"size\\":235475,\\"sha256\\":\\"731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007\\",\\"filename\\":null}","receiptSHA256":"af838116b3ab6ad5e1c8ecaf1e4bd69ae62663ea50f4cb2bd757771460eb73d2"}}')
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
 for p in created+([upload_path] if upload_path is not None else []):
  s=Path(p).lstat();assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode) and s.st_nlink==1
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
R={"schema":"NotebookFrozen57ManifestRestoreResult.v1","outcome":"FAILED","sourceSHA":PLAN["sourceSHA"],"sourceManifestSHA256":PLAN["manifest"]["sha256"],"mode":AD.get("mode"),"startedAtUTC":now(),"controllerPID":os.getpid(),"controllerPPID":os.getppid(),"controllerPGID":os.getpgrp(),"manifestRestored":False,"controlManifestWrites":0,"sourceWrites":0,"all710VerifiedAfterRepair":False,"buildInvoked":False,"ArchiveInvoked":False,"appInvoked":False,"GitIndexConfigSparseRefWrites":False,"sourceDeletion":False,"automaticRetry":False,"automaticSuccessor":False,"budgetsReleased":False,"physicalClosureRequired":True}
ev=None;hard_end=None;work_end=None;root_fd=None;target_fd=None;child=None;locks=[];children=[];created=[];upload_path=None;new_cap=0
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
 assert AD["mode"]=="restore-manifest" and PLAN["runtimeAdmission"] is False
 scope=AD["priorKnownScopeReturn"];assert scope["acceptedByRootReference"]
 assert all(scope.get(k)==v for k,v in PLAN["acceptedArchive02Return"].items() if k in ("jobID","resultSHA256","physicalSHA256","aggregateSHA256","providerSHA256"))
 start=dt.datetime.fromisoformat(AD["createdAtUTC"]);end=dt.datetime.fromisoformat(AD["absoluteDeadlineUTC"]);current=dt.datetime.now(dt.timezone.utc)
 window_end=dt.datetime.fromisoformat(AD["MainWindowDeadlineUTC"])
 assert start.tzinfo and end.tzinfo and window_end.tzinfo and (end-start).total_seconds()==120 and 20<(end-current).total_seconds()<=120 and end<=window_end
 hard_end=time.monotonic()+(end-current).total_seconds();work_end=hard_end-20
 for k in ("peerAdditionalBudgetBytes","peerAdditionalRAMBytes"):assert type(AD[k]) is int and AD[k]>=536870912
 assert AD["peerJoinReference"] and isinstance(AD["peerScopes"],list)
 new_cap=PLAN["bounds"]["restoreNEWBytes"];assert new_cap==16777216
 source=safe_absolute_directory(PLAN["sourcePath"]);base=safe_absolute_directory(PLAN["stageRoot"])
 root_fd=os.open(str(source),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);R["sourceRootIdentity"]=ident(os.fstat(root_fd))
 assert R["sourceRootIdentity"]["uid"]==501 and R["sourceRootIdentity"]["gid"]==20
 safe_absolute_directory(source/".git")
 target=Path(PLAN["manifest"]["path"]);parent=safe_absolute_directory(target.parent)
 assert str(target)==str(base/"inputs"/"SOURCE-57f8ff69.json")
 target_fd=os.open(str(parent),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);parent_before=ident(os.fstat(target_fd))
 assert parent_before["uid"]==501 and parent_before["gid"]==20
 try:os.stat(target.name,dir_fd=target_fd,follow_symlinks=False)
 except FileNotFoundError:pass
 else:raise AssertionError("Manifest target already exists; no overwrite or replay")
 up=AD["upload"];assert isinstance(up,dict) and isinstance(up["rawReceipt"],str) and len(up["rawReceipt"].encode())<=8192
 assert hashlib.sha256(up["rawReceipt"].encode()).hexdigest()==up["receiptSHA256"]
 receipt=json.loads(up["rawReceipt"])
 assert receipt["ok"] is True and receipt["target_path"]==up["path"] and receipt["size"]==PLAN["manifest"]["bytes"] and receipt["sha256"]==PLAN["manifest"]["sha256"]
 u=Path(up["path"]);assert u.is_absolute() and u.name==PLAN["upload"]["target_path"] and base!=u and base not in u.parents
 safe_absolute_directory(u.parent);upload_path=str(u)
 payload,upload_before=raw_leaf(u,235475)
 assert upload_before["nlink"]==1 and len(payload)==235475 and hashlib.sha256(payload).hexdigest()==PLAN["manifest"]["sha256"]
 assert hashlib.sha1(("blob %d\0"%len(payload)).encode()+payload).hexdigest()==PLAN["manifest"]["gitBlob"]
 manifest=json.loads(payload);assert manifest["sourceSHA"]==PLAN["sourceSHA"] and manifest["sourceTree"]==PLAN["sourceTree"] and len(manifest["files"])==710
 assert len({x["path"] for x in manifest["files"]})==710 and sum(x["bytes"] for x in manifest["files"])==21030363
 assert all(x["mode"] in ("100644","100755") and 0<=x["bytes"]<=1530797 and re.fullmatch("[0-9a-f]{64}",x["sha256"]) and re.fullmatch("[0-9a-f]{40}",x["gitBlob"]) for x in manifest["files"])
 R["uploadBefore"]={"path":str(u),"identity":upload_before,"sha256":PLAN["manifest"]["sha256"],"receiptSHA256":up["receiptSHA256"],"allocatedBytes":u.lstat().st_blocks*512}
 failure,_=raw_leaf(PLAN["failure"]["resultPath"],262144);assert hashlib.sha256(failure).hexdigest()==PLAN["failure"]["resultSHA256"] and json.loads(failure)["archiveDispatched"] is False
 R["freshCapacity"]=capacity()
 target_ev=Path(PLAN["evidencePaths"][AD["mode"]]);safe_absolute_directory(target_ev.parent);assert not os.path.lexists(target_ev)
 target_ev.mkdir(mode=0o700);ev=target_ev;save("ADMISSION.json",AD);save("PLAN.json",PLAN)
 lock_all();R["leaseBefore"]=lease_snapshot();R["gitControlsBefore"]=git_controls()
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 units=os.statvfs(base).f_frsize;assert 0<units<=65536
 forecast=allocation()+((len(payload)+units-1)//units+1)*units+PLAN["bounds"]["metadataBytes"]
 assert forecast<=new_cap,"Combined retained upload, one target and metadata cannot fit"
 R["restoreForecastBytes"]=forecast
 assert same(os.fstat(root_fd),source.lstat())
 current_parent=parent.lstat();assert (current_parent.st_dev,current_parent.st_ino)==(os.fstat(target_fd).st_dev,os.fstat(target_fd).st_ino)
 try:os.stat(target.name,dir_fd=target_fd,follow_symlinks=False)
 except FileNotFoundError:pass
 else:raise AssertionError("Target is no longer missing; no overwrite")
 save("RESTORE-MANIFEST-INTENT.json",{"atUTC":now(),"target":str(target),"upload":R["uploadBefore"],"sourceCommit":PLAN["manifest"]["commit"],"gitBlob":PLAN["manifest"]["gitBlob"],"sha256":PLAN["manifest"]["sha256"],"bytes":235475,"newMetadata":{"mode":420,"uid":501,"gid":20,"nlink":1},"historicalInodeRestored":False,"exclusiveMissingLeaf":True})
 alive()
 fd=os.open(target.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644,dir_fd=target_fd)
 created.append(str(target));R["controlManifestWrites"]=1
 try:
  offset=0
  while offset<len(payload):
   alive();wrote=os.write(fd,payload[offset:offset+65536]);assert wrote>0;offset+=wrote
  os.fchmod(fd,0o644);os.fsync(fd)
  s=os.fstat(fd);assert s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size==235475 and stat.S_IMODE(s.st_mode)==0o644
  restored_written=ident(s)
 finally:os.close(fd)
 os.fsync(target_fd)
 target_raw,target_identity=raw_leaf(target,235475)
 assert len(target_raw)==235475 and hashlib.sha256(target_raw).hexdigest()==PLAN["manifest"]["sha256"] and target_identity==restored_written
 upload_after_raw,upload_after=raw_leaf(u,235475);assert upload_after_raw==payload and upload_after==upload_before
 assert allocation()<=new_cap
 v=os.statvfs(base);assert v.f_bavail*v.f_frsize>PLAN["bounds"]["operatingDiskBytes"]+AD["peerAdditionalBudgetBytes"]+max(0,new_cap-allocation())
 R["gitControlsAfter"]=git_controls();assert R["gitControlsAfter"]==R["gitControlsBefore"]
 assert git("rev-parse","--verify","HEAD").decode().strip()==PLAN["sourceSHA"]
 R["leaseAfter"]=lease_snapshot();assert R["leaseAfter"]==R["leaseBefore"]
 assert ident(os.fstat(root_fd))==R["sourceRootIdentity"] and same(os.fstat(root_fd),source.lstat())
 parent_after=ident(os.fstat(target_fd));assert all(parent_after[k]==parent_before[k] for k in ("device","inode","mode","uid","gid"))
 assert (parent.lstat().st_dev,parent.lstat().st_ino)==(parent_after["device"],parent_after["inode"])
 assert hashlib.sha256(raw_leaf(PLAN["failure"]["resultPath"],262144)[0]).hexdigest()==PLAN["failure"]["resultSHA256"]
 R.update(outcome="EXACT_CONTROL_MANIFEST_RESTORED",manifestRestored=True,restored={"path":str(target),"identity":target_identity,"sha256":PLAN["manifest"]["sha256"],"allocatedBytes":target.lstat().st_blocks*512},uploadAfter={"path":str(u),"identity":upload_after,"sha256":PLAN["manifest"]["sha256"]},uploadUnchanged=True,targetParentBefore=parent_before,targetParentAfter=parent_after,parentFsyncCompleted=True,existingGitControlsUnchanged=True,sourceRootUnchanged=True,originalFailureUnchanged=True,ownedAllocatedBytes=allocation(),historicalInodeRestored=False,originalArchiveSourceGuardStillRequired=True)
except BaseException as exc:
 R.update(outcome="FAILED",manifestRestored=False,error={"type":type(exc).__name__,"detail":str(exc)[:1500]},partialNewLeavesPreserved=created,automaticRepairRetry=False)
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
 if target_fd is not None:os.close(target_fd)
 if root_fd is not None:os.close(root_fd)
 R.update(endedAtUTC=now(),children=children,locksReleased=release,createdPaths=created,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,maximumReapedChildRSSBytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,maximumRSSIsSampledNotContinuous=True)
 if any(not x["released"] for x in release) or any(x["exitCode"] is None for x in children):R.update(outcome="HANDOFF_REQUIRED",manifestRestored=False)
 if hard_end is not None and time.monotonic()>=hard_end:R.update(outcome="HANDOFF_REQUIRED",manifestRestored=False,wholeDeadlineExceeded=True)
 receipt=None
 if ev is not None:
  try:receipt=save("RESULT.json",R)
  except BaseException as exc:R.update(outcome="HANDOFF_REQUIRED",manifestRestored=False,persistenceError=str(exc)[:500])
 emit({"phase":"MATERIALIZATION_TERMINAL","outcome":R["outcome"],"mode":R["mode"],"identity":R.get("controllerIdentity"),"controllerPID":R["controllerPID"],"controllerPGID":R["controllerPGID"],"result":receipt,"sourceWrites":R["sourceWrites"],"controlManifestWrites":R["controlManifestWrites"],"manifestRestored":R["manifestRestored"],"physicalClosureRequired":True,"budgetsReleased":False,"error":R.get("error")})
sys.exit(0 if R["outcome"]=="EXACT_CONTROL_MANIFEST_RESTORED" else 1)
