import os,sys,json,time,datetime,hashlib,socket,ctypes,errno,resource
sys.dont_write_bytecode=True
REQUEST=json.loads("{\"schema\":\"NotebookMac2ArchiveKernelObservationProfile.v1\",\"phase\":\"archive625e-known-scope-kernel-01\",\"authorized\":true,\"rootAuthority\":\"ROOT-MAC2-625E-KNOWN-SCOPE-A8C5197-01\",\"createdAtUTC\":\"2026-12-12T22:21:54.652+00:00\",\"absoluteDeadlineUTC\":\"2026-12-12T22:22:54.652+00:00\",\"wholeSeconds\":60,\"observationSeconds\":20,\"observationDeadlineUTC\":null,\"observationDeadlineSetOnceAtConfirmedEntry\":true,\"probeTimeoutSeconds\":4,\"sampleIntervalSeconds\":5,\"ownRAMBytes\":268435456,\"ownNEWBytes\":16777216,\"MacFilesystemWrites\":false,\"GCPFilesystemWrites\":false,\"signalsAllowed\":false,\"GETCalls\":0,\"NotesCalls\":0,\"UICalls\":0,\"ArchiveCalls\":0,\"automaticRetry\":false,\"automaticSuccessor\":false,\"originalDeadlineUTC\":\"2026-12-12T22:54:41.721+00:00\",\"providerJobID\":\"job_b3722bad995e\",\"providerStatus\":\"failed\",\"providerExitCode\":1,\"providerFinishedAt\":\"2026-12-12T22:02:31.430462+00:00\",\"sourceCommit\":\"625e0c14d40aff2569183f65cdf2adbaa3cf6c08\",\"executionSHA256\":\"4bf097d9ce72c212e45abdda7a8e16641e291e6a7a1e2451315cc06eb1a43470\",\"providerReceiptSHA256\":\"316a51f36b5ce94d8ce70c4a28e2caa6844a653ca7ba25d176f6b783d5334697\",\"actualCustodyCommit\":\"04a5327a93306b1f9c828856d595920ed12e6bc9\",\"actualDirectory\":\"Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/archive/direct-archive-01/actual-01\",\"rawEvidence\":{\"RESULT.mac-raw.json\":{\"bytes\":1917,\"sha256\":\"db775b8bd9d3075254ec01f3b890dd8fab3bf661004b772b9af4f9e802e0d93d\",\"gitBlob\":\"219262db405ce1750b00744162c235435a330c0b\"},\"TRANSPORT-RESULT.mac-raw.json\":{\"bytes\":1738,\"sha256\":\"a3b6a61ecd92dd7343590d8fd7d5c974e88182684d4a188a9a80b7056a1266f6\",\"gitBlob\":\"9a6a2992a974a9e17d49740de37c6e1e93d9f640\"},\"PHYSICAL-CLOSURE.provider.mac-raw.json\":{\"bytes\":982,\"sha256\":\"33977c72318b5fe3af051c4584ba9f059aa88dd615c7886d48477d81491045cf\",\"gitBlob\":\"4f165685df589b91d5425891d487ed96dd15c8f3\"},\"PROVIDER-TERMINAL.raw.json\":{\"bytes\":1693,\"sha256\":\"316a51f36b5ce94d8ce70c4a28e2caa6844a653ca7ba25d176f6b783d5334697\",\"gitBlob\":\"d9abc595b2f4bc09bf81553a6fc23a0dcf177b36\"},\"PROVIDER-ENTRY.json\":{\"bytes\":349,\"sha256\":\"a7c7cd609af20082b33cec09a4cf28cd20346b1e12267bd2793cb38a3571c9dc\",\"gitBlob\":\"eff46fcd1f95dd4a66e29ad20d45a78e7f92e04c\"},\"ARCHIVE-LAUNCHER-PROCESS.json\":{\"bytes\":195,\"sha256\":\"4689ea358fa273b8fcc3f00ac48a9c559ab05ec85a68a71f57279a791ebb3177\",\"gitBlob\":\"7e81a0980acd8e41743167ecb7ad420dd57603e6\"},\"PHYSICAL-PROCESS.mac-raw.json\":{\"bytes\":176,\"sha256\":\"3399105f0c84978255b45f9912f0014c06905951ce50b60064a732826d3084bb\",\"gitBlob\":\"c55555301ea22c8a0dd7e01d47b1e67e4615ef48\"}},\"recordedPID\":89936,\"recordedPGID\":89936,\"birth\":[1797112904,451857],\"recordedParentPID\":89931,\"recordedPIDs\":[89931,89936,89975,90007,90018,90271],\"recordedPGIDs\":[89936,89975,90007,90271],\"recordedOtherBirths\":{\"89975\":[1797112912,8319],\"90271\":[1797112945,675778]},\"unrecordedBirthsRemainUnknown\":[89931,90007,90018],\"unrecordedProbePIDs\":null,\"unrecordedProbePIDsDisposition\":\"UNKNOWN_NOT_RECONSTRUCTED\",\"acceptanceScope\":\"New observations of exactly six recorded numeric PIDs and four recorded process groups. No original FULL, source/lease/lock acceptance, global/escaped-descendant closure or automatic resource release.\",\"observationMethod\":\"LIBPROC_EXACT_PIDS_AND_PGRPS\",\"procPIDInfoFlavor\":3,\"procPIDInfoArgument\":1,\"procListPIDsType\":2,\"groupBufferBytes\":1024,\"maximumOutputBytes\":32768,\"maximumNewChildren\":0,\"originalArchiveDispatched\":false,\"originalPhysicalOutcome\":\"HANDOFF_REQUIRED\",\"originalSourceFailurePreserved\":true,\"managedLeaseAndLocksRead\":false,\"originalBudgetsReleased\":false,\"expectedButUnobservedPGIDs\":{}}")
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

class OriginalIdentity:
 process_identity=staticmethod(process_identity)
m=OriginalIdentity
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
output_bytes=0
def emit(record):
 global output_bytes
 raw=(json.dumps(record,sort_keys=True,separators=(",",":"))+"\n").encode()
 assert output_bytes+len(raw)<=32768,"Bounded stdout exceeded"
 output_bytes+=len(raw);sys.stdout.write(raw.decode());sys.stdout.flush()

samples=[];observer=None;end=None;mono_end=None;entry_epoch=None;qualified=False
result={"schema":"NotebookMac2ArchiveKernelKnownScopeReconciliation.v1","status":"HANDOFF_REQUIRED","request":REQUEST,"originalTimelyFULL":False,"originalProviderNaturalSuccess":False,"GETInvokedByObserver":False,"ArchiveInvokedByObserver":False,"sourceQualifiedByObserver":False,"managedLeaseAndLocksQualified":False,"budgetsReleased":False,"signalsSent":False,"MacFilesystemWrites":False,"GCPFilesystemWrites":False,"newChildren":0,"allHostIdleClaim":False,"globalClosureQualified":False,"escapedOrOtherGroupDescendantClosure":"UNKNOWN_NOT_CLAIMED","runRootAbsentAtObservation":None,"automaticRetry":False,"automaticSuccessor":False,"providerNaturalTerminalRequired":True}
try:
 assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae"
 assert REQUEST["authorized"] is True and isinstance(REQUEST["rootAuthority"],str) and REQUEST["rootAuthority"]
 assert REQUEST["phase"]=="archive625e-known-scope-kernel-01"
 assert REQUEST["wholeSeconds"]==60 and REQUEST["observationSeconds"]==20 and REQUEST["sampleIntervalSeconds"]==5 and REQUEST["probeTimeoutSeconds"]==4
 assert REQUEST["ownRAMBytes"]==268435456 and REQUEST["ownNEWBytes"]==16777216
 assert REQUEST["maximumNewChildren"]==0 and REQUEST["maximumOutputBytes"]==32768 and REQUEST["groupBufferBytes"]==1024
 assert REQUEST["procPIDInfoFlavor"]==3 and REQUEST["procPIDInfoArgument"]==1 and REQUEST["procListPIDsType"]==2
 assert REQUEST["recordedPIDs"]==[89931,89936,89975,90007,90018,90271]
 assert REQUEST["recordedPGIDs"]==[89936,89975,90007,90271]
 assert REQUEST["signalsAllowed"] is False and REQUEST["MacFilesystemWrites"] is False and REQUEST["GCPFilesystemWrites"] is False
 assert REQUEST["GETCalls"]==REQUEST["NotesCalls"]==REQUEST["UICalls"]==0
 assert REQUEST["automaticRetry"] is False and REQUEST["automaticSuccessor"] is False
 transport_end=datetime.datetime.fromisoformat(REQUEST["absoluteDeadlineUTC"]).timestamp()
 assert transport_end-datetime.datetime.fromisoformat(REQUEST["createdAtUTC"]).timestamp()==60
 assert 0<transport_end-time.time()<=60
 emit({"phase":"LATE_KERNEL_PROVIDER_ENTRY","atUTC":now(),"pid":os.getpid(),"ppid":os.getppid(),"pgid":os.getpgrp(),"transportDeadlineUTC":REQUEST["absoluteDeadlineUTC"]})
 if os.getpgrp()!=os.getpid():os.setsid()
 observer=m.process_identity(os.getpid());assert observer and observer["pid"]==observer["pgid"]==os.getpid()
 entry_epoch=time.time();end=min(entry_epoch+20,transport_end);mono_end=time.monotonic()+max(0,end-entry_epoch)
 assert entry_epoch<transport_end,"Whole transport window exhausted before confirmed observer entry"
 result.update(observer=observer,transportDeadlineUTC=REQUEST["absoluteDeadlineUTC"],observationDeadlineUTC=datetime.datetime.fromtimestamp(end,datetime.timezone.utc).isoformat(),observationWindowStartsOnce=True)
 emit({"phase":"LATE_KERNEL_OBSERVATION_ENTRY","atUTC":now(),"identity":observer,"transportDeadlineUTC":REQUEST["absoluteDeadlineUTC"],"observationDeadlineUTC":result["observationDeadlineUTC"],"recordedPIDs":REQUEST["recordedPIDs"],"recordedPGIDs":REQUEST["recordedPGIDs"]})
 def left():
  value=min(end-time.time(),mono_end-time.monotonic())
  assert value>0,"Fixed observation deadline exhausted"
  assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=REQUEST["ownRAMBytes"],"Own RAM bound exceeded"
  return value
 class BSDInfo(ctypes.Structure):
  _fields_=[(n,ctypes.c_uint32) for n in ("flags","status","xstatus","pid","ppid","uid","gid","ruid","rgid","svuid","svgid","reserved")]+[("comm",ctypes.c_char*16),("name",ctypes.c_char*32)]+[(n,ctypes.c_uint32) for n in ("nfiles","pgid","jobc","tty","tty_pgid")]+[("nice",ctypes.c_int32),("start_sec",ctypes.c_uint64),("start_usec",ctypes.c_uint64)]
 assert ctypes.sizeof(ctypes.c_int)==4 and ctypes.sizeof(BSDInfo)==136 and BSDInfo.pid.offset==12 and BSDInfo.pgid.offset==100 and BSDInfo.start_sec.offset==120
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
 def pid_row(pid,original=None):
  allowance=min(4,left());started=time.monotonic()
  identity=m.process_identity(pid) if original is None else original
  info=BSDInfo();ctypes.set_errno(0)
  count=lib.proc_pidinfo(pid,3,1,ctypes.byref(info),ctypes.sizeof(info));err=ctypes.get_errno()
  elapsed=time.monotonic()-started;left()
  assert elapsed<=allowance,{"pid":pid,"reason":"KERNEL_QUERY_LATE","seconds":elapsed}
  row={"pid":pid,"returnBytes":count,"errno":err,"elapsedSeconds":elapsed,"includesZombies":True,"originalIdentity":identity,"status":"UNKNOWN"}
  if count==ctypes.sizeof(info) and err==0 and info.pid==pid:
   native={"pid":int(info.pid),"ppid":int(info.ppid),"pgid":int(info.pgid),"birth":[int(info.start_sec),int(info.start_usec)]}
   row["currentIdentity"]=native
   if identity is not None and any(identity.get(k)!=native[k] for k in ("pid","ppid","pgid","birth")):
    row["reason"]="IDENTITY_CHANGED_DURING_QUERY"
   else:
    row["status"]="PRESENT"
    expected=REQUEST["birth"] if pid==REQUEST["recordedPID"] else REQUEST["recordedOtherBirths"].get(str(pid))
    row["recordedBirth"]=expected;row["recordedBirthMatches"]=None if expected is None else native["birth"]==expected
  elif count==0 and err==errno.ESRCH and identity is None:
   row["status"]="ABSENT_INCLUDING_ZOMBIES"
  else:row["reason"]="INVALID_OR_UNAVAILABLE_PID_QUERY"
  return row
 def group_row(pgid):
  allowance=min(4,left());started=time.monotonic()
  buf=(ctypes.c_int*256)();ctypes.set_errno(0)
  count=lib.proc_listpids(2,pgid,ctypes.byref(buf),ctypes.sizeof(buf));err=ctypes.get_errno()
  elapsed=time.monotonic()-started;left()
  assert elapsed<=allowance,{"pgid":pgid,"reason":"KERNEL_QUERY_LATE","seconds":elapsed}
  row={"pgid":pgid,"returnBytes":count,"errno":err,"elapsedSeconds":elapsed,"bufferBytes":ctypes.sizeof(buf),"includesZombies":True,"status":"UNKNOWN"}
  if count==0 and err==0:
   row.update(status="EMPTY_COMPLETE",memberCount=0,memberPIDs=[])
  elif err==0 and 0<count<ctypes.sizeof(buf) and count%ctypes.sizeof(ctypes.c_int)==0:
   members=list(buf[:count//ctypes.sizeof(ctypes.c_int)])
   if all(p>0 for p in members) and len(set(members))==len(members):
    row.update(status="NONEMPTY",memberCount=len(members),memberPIDs=members[:32],memberIDsOutputLimited=len(members)>32,returnedBytesSHA256=hashlib.sha256(bytes(buf)[:count]).hexdigest())
  return row
 self_check=pid_row(os.getpid(),observer)
 assert self_check["status"]=="PRESENT" and self_check["currentIdentity"]==observer,"Original identity/kernel ABI disagreement"
 result["observerKernelIdentityVerified"]=True
 for i in range(2):
  left();sample={"index":i,"startedAtUTC":now(),"pidQueries":[],"groupQueries":[],"complete":False,"empty":False};samples.append(sample)
  for pid in REQUEST["recordedPIDs"]:
   row=pid_row(pid);sample["pidQueries"].append(row);assert row["status"]!="UNKNOWN",row
  for pgid in REQUEST["recordedPGIDs"]:
   row=group_row(pgid);sample["groupQueries"].append(row);assert row["status"]!="UNKNOWN",row
  left();sample.update(complete=True,finishedAtUTC=now(),empty=all(r["status"]=="ABSENT_INCLUDING_ZOMBIES" for r in sample["pidQueries"]) and all(r["status"]=="EMPTY_COMPLETE" for r in sample["groupQueries"]))
  raw=json.dumps(sample,sort_keys=True,separators=(",",":")).encode()
  emit({"phase":"LATE_KERNEL_OBSERVATION_COMPLETE","index":i,"atUTC":now(),"complete":True,"empty":sample["empty"],"rawObservationBytes":len(raw),"rawObservationSHA256":hashlib.sha256(raw).hexdigest()})
  if i==0:
   assert left()>5,"No reset or extension for the second sample"
   separation_start=time.monotonic();time.sleep(5)
   assert time.monotonic()-separation_start>=5;left()
 left()
 qualified=len(samples)==2 and all(s["complete"] and s["empty"] for s in samples)
except BaseException as exc:
 result["error"]={"type":type(exc).__name__,"detail":str(exc)[:1000]}
finished_epoch=time.time();within=end is not None and mono_end is not None and finished_epoch<end and time.monotonic()<mono_end
qualified=qualified and within
result.update(atUTC=now(),status="KNOWN_SCOPE_RETURN" if qualified else "HANDOFF_REQUIRED",knownTupleReturned=qualified,newKnownScopeReturn=qualified,observations=samples,probePIDs=[],observationElapsedSeconds=None if entry_epoch is None else finished_epoch-entry_epoch,withinNewObservationDeadline=within,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,scopeMeaning="Exactly the six recorded numeric PIDs and four recorded process groups at two kernel observations; unrecorded probes, other groups, escaped descendants, source integrity, managed lease/locks and global host state are not claimed")
emit({"phase":"LATE_RECONCILIATION_TERMINAL","result":result})
sys.exit(0 if qualified else 1)
