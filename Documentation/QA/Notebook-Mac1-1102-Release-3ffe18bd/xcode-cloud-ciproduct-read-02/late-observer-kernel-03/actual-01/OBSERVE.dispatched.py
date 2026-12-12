import os,sys,json,time,datetime,hashlib,pathlib,importlib.util,socket,ctypes,errno,resource
sys.dont_write_bytecode=True
REQUEST=json.loads("{\"schema\":\"NotebookASCLateKernelObservationProfile.v1\",\"phase\":\"asc02-late-known-scope-kernel-03\",\"authorized\":true,\"rootAuthority\":\"ROOT-MAC1-ASC02-KERNEL-0D0C-3ffe18bd\",\"createdAtUTC\":\"2026-12-12T19:45:17.044+00:00\",\"absoluteDeadlineUTC\":\"2026-12-12T19:46:17.044+00:00\",\"wholeSeconds\":60,\"observationSeconds\":20,\"observationDeadlineUTC\":null,\"observationDeadlineSetOnceAtConfirmedEntry\":true,\"probeTimeoutSeconds\":4,\"sampleIntervalSeconds\":5,\"ownRAMBytes\":268435456,\"ownNEWBytes\":16777216,\"MacFilesystemWrites\":false,\"GCPFilesystemWrites\":false,\"signalsAllowed\":false,\"GETCalls\":0,\"NotesCalls\":0,\"UICalls\":0,\"automaticRetry\":false,\"automaticSuccessor\":false,\"originalDeadlineUTC\":\"2026-12-12T19:01:52.968+00:00\",\"priorLateDeadlineUTC\":\"2026-12-12T19:04:38.420+00:00\",\"providerJobID\":\"job_b54244ecf862\",\"providerStatus\":\"timeout\",\"providerExitCode\":-1,\"providerFinishedAt\":\"2026-12-12T19:01:55.857194+00:00\",\"sourceCommit\":\"bbbe3bf48627ce49378118bbf58a5392a1182198\",\"executionSHA256\":\"ad5572531eafaeea15b1d84c225aaf771c298231bc2317b62b5b86b05970ec7b\",\"providerReceiptSHA256\":\"9c263059b75348d3b102de679ede2be9fd18f827a6f14c8a5120e3cea7b93420\",\"priorLateProviderJobID\":\"job_f1d3b7d6fbfb\",\"priorLateProviderStatus\":\"failed\",\"priorLateProviderExitCode\":1,\"priorLateProviderFinishedAt\":\"2026-12-12T19:04:40.622947+00:00\",\"priorLateProviderReceiptSHA256\":\"f6bb9551be29afacc621b7b854b6fba5ceaf93fc846a3a0f8eaa98b913a65c3d\",\"actualCustodyCommit\":\"c3d576bbb0133f52b364e7497eb2b91ddc79dab5\",\"recordedPID\":18930,\"recordedPGID\":18930,\"birth\":[1797102056,117066],\"recordedParentPID\":18911,\"recordedPIDs\":[18930,18911,18974,19003,19400,21010,20953,29611,29607,29630],\"recordedPGIDs\":[18930,18974,19003,19400,21010,29611],\"recordedOtherBirths\":{\"18974\":[1797102065,852068],\"19400\":[1797102112,523096],\"21010\":[1797102271,938327],\"29611\":[1797103553,754128]},\"unrecordedBirthsRemainUnknown\":[18911,19003,20953,29607,29630],\"acceptanceScope\":\"New late observations of exactly the ten recorded numeric PIDs and six observed process groups; no original timely FULL, GET, global or escaped/other-group-descendant closure\",\"lastLateActualCommit\":\"3a67ff1e0fce2d0f20ed2982ad95b9dd5db348bd\",\"lastLateActualSHA256\":\"e44eb5d597e414a6b27a6401a2edb6c8a08cc37e8a1589f6925890c28a503e63\",\"lastLateProviderJobID\":\"job_1bc06421cb6c\",\"lastLateProviderReceiptSHA256\":\"14a1e42eb98f2ef1136406d20c60a40d4c94a54a987e78455ae4ddc32ff0b40a\",\"expectedButUnobservedPGIDs\":{\"29630\":29611},\"observationMethod\":\"LIBPROC_EXACT_PIDS_AND_PGRPS\",\"procPIDInfoFlavor\":3,\"procPIDInfoArgument\":1,\"procListPIDsType\":2,\"groupBufferBytes\":1024,\"maximumOutputBytes\":32768,\"maximumNewChildren\":0}")
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
output_bytes=0
def emit(record):
 global output_bytes
 raw=(json.dumps(record,sort_keys=True,separators=(",",":"))+"\n").encode()
 assert output_bytes+len(raw)<=32768,"Bounded stdout exceeded"
 output_bytes+=len(raw);sys.stdout.write(raw.decode());sys.stdout.flush()

samples=[];observer=None;end=None;mono_end=None;entry_epoch=None;qualified=False
result={"schema":"NotebookASCLateKernelKnownScopeReconciliation.v1","status":"HANDOFF_REQUIRED","request":REQUEST,"originalTimelyFULL":False,"originalProviderNaturalSuccess":False,"GETInvokedByObserver":False,"signalsSent":False,"MacFilesystemWrites":False,"GCPFilesystemWrites":False,"newChildren":0,"allHostIdleClaim":False,"globalClosureQualified":False,"escapedOrOtherGroupDescendantClosure":"UNKNOWN_NOT_CLAIMED","runRootAbsentAtObservation":None,"automaticRetry":False,"automaticSuccessor":False,"providerNaturalTerminalRequired":True}
try:
 assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
 assert REQUEST["authorized"] is True and isinstance(REQUEST["rootAuthority"],str) and REQUEST["rootAuthority"]
 assert REQUEST["phase"]=="asc02-late-known-scope-kernel-03"
 assert REQUEST["wholeSeconds"]==60 and REQUEST["observationSeconds"]==20 and REQUEST["sampleIntervalSeconds"]==5 and REQUEST["probeTimeoutSeconds"]==4
 assert REQUEST["ownRAMBytes"]==268435456 and REQUEST["ownNEWBytes"]==16777216
 assert REQUEST["maximumNewChildren"]==0 and REQUEST["maximumOutputBytes"]==32768 and REQUEST["groupBufferBytes"]==1024
 assert REQUEST["procPIDInfoFlavor"]==3 and REQUEST["procPIDInfoArgument"]==1 and REQUEST["procListPIDsType"]==2
 assert REQUEST["recordedPIDs"]==[18930,18911,18974,19003,19400,21010,20953,29611,29607,29630]
 assert REQUEST["recordedPGIDs"]==[18930,18974,19003,19400,21010,29611]
 assert REQUEST["signalsAllowed"] is False and REQUEST["MacFilesystemWrites"] is False and REQUEST["GCPFilesystemWrites"] is False
 assert REQUEST["GETCalls"]==REQUEST["NotesCalls"]==REQUEST["UICalls"]==0
 assert REQUEST["automaticRetry"] is False and REQUEST["automaticSuccessor"] is False
 transport_end=datetime.datetime.fromisoformat(REQUEST["absoluteDeadlineUTC"]).timestamp()
 assert transport_end-datetime.datetime.fromisoformat(REQUEST["createdAtUTC"]).timestamp()==60
 assert 0<transport_end-time.time()<=60
 emit({"phase":"LATE_KERNEL_PROVIDER_ENTRY","atUTC":now(),"pid":os.getpid(),"ppid":os.getppid(),"pgid":os.getpgrp(),"transportDeadlineUTC":REQUEST["absoluteDeadlineUTC"]})
 path="/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py"
 assert hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()=="cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059"
 spec=importlib.util.spec_from_file_location("original_asc_late_identity",path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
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
result.update(atUTC=now(),status="LATE_KNOWN_SCOPE_RETURN" if qualified else "HANDOFF_REQUIRED",knownTupleReturned=qualified,newLateKnownScopeReturn=qualified,observations=samples,probePIDs=[],observationElapsedSeconds=None if entry_epoch is None else finished_epoch-entry_epoch,withinNewObservationDeadline=within,ownMaxRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,scopeMeaning="Exactly the ten recorded numeric PIDs and six recorded process groups at two kernel observations; other groups, escaped descendants and global host state are not claimed")
emit({"phase":"LATE_RECONCILIATION_TERMINAL","result":result})
sys.exit(0 if qualified else 1)
