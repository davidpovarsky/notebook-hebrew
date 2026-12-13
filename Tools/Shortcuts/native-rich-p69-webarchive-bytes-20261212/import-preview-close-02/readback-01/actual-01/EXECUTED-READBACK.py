import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,hashlib,socket,ctypes,errno,resource,stat,pathlib,plistlib
from pathlib import Path
import ctypes as C
PLAN=json.loads("{\"schema\":\"NotebookP69OwnedPreviewReadbackPlan.v1\",\"sourceOnly\":true,\"runtimeAuthorized\":false,\"runtimeAuthority\":null,\"owner\":\"/root/apple_notes_sync\",\"phase\":\"p69-owned-preview-close-readback-02\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"target\":{\"pid\":79088,\"number\":6084,\"bounds\":{\"X\":750,\"Height\":652,\"Y\":113,\"Width\":420},\"ownerName\":\"Shortcuts\",\"heading\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1\",\"processPath\":\"/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts\",\"uid\":501,\"birth\":[1796928405,190489]},\"predecessor\":{\"commit\":\"f9052a34aff2bd222abe6d35a7baddbe4aa0a796\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-execution-02/instrumented-transport-03/actual-window-02\",\"observationPath\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-02/IMPORT-OBSERVATION.json\",\"observationSHA256\":\"acb0830b8d276f038235b61900cb7a158aff6fb752b0b6eb8ea4b64551cdca73\",\"observationBytes\":4642,\"resultSHA256\":\"89dcbca39efee8e8f319375935691380c66a6ce69cedc327b4c0b902571d4a3a\",\"independentPhysicalSHA256\":\"c13259fe39e6893484df4424357857f9a2962550eaba833841a9d4e39108dad6\",\"aggregatePhysicalSHA256\":\"3f917b60766bf330f6dfca383c0d38fb65be90af8b237c3d0c60d5e9f00c64ce\",\"providerSHA256\":\"f6b75715ee6489eb249b90e79982339781cecf964c59068d10486df3af92dbc6\",\"AddDispatched\":false},\"wholeSeconds\":60,\"activeSeconds\":40,\"closureSeconds\":20,\"startBySeconds\":10,\"ownRAMBytes\":268435456,\"ownNEWBytes\":33554432,\"OSDiskReserveBytes\":4294967296,\"OSRAMReserveBytes\":2684354560,\"maximumOutputBytes\":32768,\"maximumReadBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"maximumBoundSourceBytes\":131072,\"maximumCGWindowRecords\":1,\"maximumCGDataBytes\":65536,\"maximumKernelQuerySeconds\":4,\"maximumCloseActions\":0,\"postWindowSamples\":2,\"postWindowSampleIntervalSeconds\":0.25,\"newChildren\":0,\"controllerFilesystemWrites\":false,\"quit\":false,\"forceQuit\":false,\"signals\":false,\"activation\":false,\"keyboardEvents\":false,\"Open\":false,\"Add\":false,\"Replace\":false,\"Run\":false,\"Copy\":false,\"View\":false,\"NotesCalls\":0,\"NotebookActions\":0,\"TCCChanges\":false,\"automaticRetry\":false,\"automaticSuccessor\":false,\"resourceAdmission\":\"New targeted childless cleanup profile: Root current owner/peer admission is required; live disk and own RSS are checked. It does not claim a new global memory/pressure census or reuse an expired import clock.\",\"originalImportSourceUnchanged\":true,\"originalFilesWritten\":0,\"caller\":{\"provider\":\"Direct Mac1 root Python\",\"python\":\"/usr/bin/python3\",\"uid\":0,\"AXTrust\":\"Existing AXIsProcessTrusted only; no request or change\",\"children\":0},\"ordinaryRAMBytes\":536870912,\"ordinaryNEWBytes\":536870912,\"sourceAdmission\":\"Separate Root read-only authority under the accepted limited childless profile; no close or import authority is inferred.\",\"targetBirthProvenance\":\"Exact fresh birth [1796928405,190489], UID501 and executable path are authenticated by the new6084 close job_e306b8fc16e3 intent/result at b08a9cdc. Current presence must match this recorded identity or be a complete ESRCH result. Equal historical values are not a substitute for these new receipts.\",\"protectedStateClaim\":\"No original input, journal, artifact, or receipt is written by this controller. Only the exact observation file is rehashed before/after; no global protection postflight is claimed.\",\"returnSemantics\":\"EXACT_WINDOW_ABSENT_CONFIRMED requires two empty exact-ID CG observations, stable expected process identity when present, unchanged observation file and natural complete provider0. This new read does not alter either old close result.\",\"maximumNewFiles\":0,\"newControllerNamespace\":false,\"physicalObservation\":\"Two read-only exact-window observations. NULL/errors are unknown. No AX, process signals, or child creation.\",\"primarySources\":[\"https://developer.apple.com/documentation/coregraphics/cgwindowlistcreatedescriptionfromarray(_:).md\",\"https://developer.apple.com/documentation/corefoundation/cfpropertylistcreatedata(_:_:_:_:_:).md\",\"https://developer.apple.com/documentation/applicationservices/kaxclosebuttonattribute\",\"https://developer.apple.com/documentation/applicationservices/axuielementperformaction(_:_:)\"],\"maximumAXActions\":0,\"maximumOpen\":0,\"AXUsed\":false,\"closeAttempt\":{\"commit\":\"b08a9cdc32f7c89141a050a210a7b7584c79afa2\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-preview-close-02/actual-01\",\"jobID\":\"job_e306b8fc16e3\",\"providerSHA256\":\"7c9e6f49fe05c37a46f65db66d557c0f1ef2af762307420d3a660cde7befed58\",\"terminalSHA256\":\"6dcf9ec9b239712b8ed325280cc2fe335aa54eb11a42de9a241ad9259e16531b\",\"actualSHA256\":\"9f3a35f914ce0a953798b257273a81455c0acff2425878c8319db651ac781ecc\",\"AXPressReturn\":0,\"closeDispatchAttempts\":1,\"status\":\"UNCERTAIN_DO_NOT_RETRY_CLOSE\",\"immediateSampleCount\":1,\"naturalProviderExit\":1,\"targetBirth\":[1796928405,190489],\"targetPath\":\"/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts\",\"unchangedHistoricalOutcome\":true}}")
AD=json.loads("{\"schema\":\"NotebookP69OwnedPreviewReadbackAdmission.v1\",\"phase\":\"p69-owned-preview-close-readback-02\",\"authorized\":true,\"rootAuthority\":\"ROOT-MAC1-E022-PREVIEW6084-READBACK-02-3ffe18bd\",\"limitedProfileRootAccepted\":true,\"planCanonicalSHA256\":\"aaaf1eff9ce52ac1ab52af217facdbb4e805cf048093d3a82e0891aadcd2b2d8\",\"createdAtUTC\":\"2026-12-13T03:36:36.874+00:00\",\"startByUTC\":\"2026-12-13T03:36:46.874+00:00\",\"operationDeadlineUTC\":\"2026-12-13T03:37:16.874+00:00\",\"absoluteDeadlineUTC\":\"2026-12-13T03:37:36.874+00:00\",\"currentPeerCompatibility\":{\"window\":{\"kind\":\"Root-issued targeted read-only phase\",\"issuedAtUTC\":\"2026-12-13T03:33:46.000+00:00\",\"actualOperatorReceiptUTC\":\"2026-12-13T03:34:09.939Z\",\"earliestUTC\":\"2026-12-13T03:36:09.939Z\",\"latestStartUTC\":\"2026-12-13T03:48:46.000+00:00\",\"wholeFinishByUTC\":\"2026-12-13T03:49:46.000+00:00\",\"notNewMainACK\":true,\"ownerNoticeReferences\":[\"c06f50ad4f194dbc84d4664e4f845b39\",\"8195a8dcdea8434097c8f8efa5e187b0\"]},\"currentOwnerEvidence\":{\"mainARevision\":268,\"mainAUpdatedAtUTC\":\"2026-12-13T03:24:19+00:00\",\"rootInboxReadAtUTC\":\"2026-12-13T03:32:56+00:00\"},\"ordinary\":{\"RAMBytes\":536870912,\"NEWBytes\":536870912},\"MiniOldSharedScope\":{\"PG\":78321,\"RAMBytes\":268435456,\"NEWBytes\":134217728,\"status\":\"UNKNOWN\",\"closureKnown\":false},\"metadata15\":{\"RAMBytes\":134217728,\"NEWBytes\":4194304,\"status\":\"No actual return held\"},\"otherActualMac1EntryHeld\":false,\"noGlobalIdleClaim\":true,\"noResidentMemoryReturnClaim\":true,\"originalE306UncertainCloseUnchanged\":true,\"limitedChildlessProfileRootAccepted\":true},\"noOtherP2MacPhase\":true,\"peerFutureRAMBytes\":939524096,\"peerFutureNewDiskBytes\":675282944}")
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
output_bytes=0
def emit(value):
 global output_bytes
 raw=(json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")
 assert output_bytes+len(raw)<=32768,"Bounded stdout exceeded"
 output_bytes+=len(raw);sys.stdout.write(raw.decode("utf-8"));sys.stdout.flush()

class BSDInfo(ctypes.Structure):
 _fields_=[(n,ctypes.c_uint32) for n in ("flags","status","xstatus","pid","ppid","uid","gid","ruid","rgid","svuid","svgid","reserved")]+[("comm",ctypes.c_char*16),("name",ctypes.c_char*32)]+[(n,ctypes.c_uint32) for n in ("nfiles","pgid","jobc","tty","tty_pgid")]+[("nice",ctypes.c_int32),("start_sec",ctypes.c_uint64),("start_usec",ctypes.c_uint64)]
assert ctypes.sizeof(ctypes.c_int)==4 and ctypes.sizeof(BSDInfo)==136 and BSDInfo.pid.offset==12 and BSDInfo.pgid.offset==100 and BSDInfo.start_sec.offset==120

whole_end=None;whole_mono=None;active_end=None;active_mono=None;lib=None
def remaining(active=False):
 assert whole_end is not None,"Admission not established"
 value=min((active_end if active else whole_end)-time.time(),(active_mono if active else whole_mono)-time.monotonic())
 assert value>0,"Fixed deadline exhausted"
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert rss<=PLAN["ownRAMBytes"],"Own RSS ceiling exceeded"
 return value


def identity(pid,allow_absent=False):
 remaining()
 buf=BSDInfo();ctypes.set_errno(0);t=time.monotonic()
 n=lib.proc_pidinfo(pid,3,1,ctypes.byref(buf),ctypes.sizeof(buf));err=ctypes.get_errno();elapsed=time.monotonic()-t
 assert elapsed<=4,"Exact PID kernel query exceeded four seconds"
 remaining()
 if n==0 and err==errno.ESRCH and allow_absent:
  return {"pid":pid,"status":"ABSENT_ESRCH","errno":err,"elapsedSeconds":elapsed}
 assert n==136 and err==0 and buf.pid==pid and buf.status!=5,{"pid":pid,"bytes":n,"errno":err,"status":buf.status}
 pathbuf=ctypes.create_string_buffer(4096);ctypes.set_errno(0);t=time.monotonic()
 pn=lib.proc_pidpath(pid,pathbuf,len(pathbuf));pe=ctypes.get_errno();path_elapsed=time.monotonic()-t
 assert path_elapsed<=4 and 0<pn<len(pathbuf) and pe==0,"Exact executable path unavailable"
 remaining()
 return {"pid":pid,"ppid":int(buf.ppid),"pgid":int(buf.pgid),"uid":int(buf.uid),"gid":int(buf.gid),"birth":[int(buf.start_sec),int(buf.start_usec)],"path":pathbuf.value.decode("utf-8"),"status":"PRESENT","kernelSeconds":elapsed,"pathSeconds":path_elapsed}


def same_identity(a,b):
 return all(a[k]==b[k] for k in ("pid","pgid","uid","gid","birth","path"))


def read_observation():
 p=Path(PLAN["predecessor"]["observationPath"])
 assert all(not q.is_symlink() for q in (p,*p.parents)),"Observation ancestor is a symlink"
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd)
  assert stat.S_ISREG(a.st_mode) and a.st_uid==501 and a.st_gid==20 and a.st_nlink==1
  assert a.st_size==PLAN["predecessor"]["observationBytes"]<=131072
  b=os.read(fd,a.st_size+1);z=os.fstat(fd)
  key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_uid,s.st_gid,s.st_nlink)
  assert key(a)==key(z) and len(b)==a.st_size
  digest=hashlib.sha256(b).hexdigest();assert digest==PLAN["predecessor"]["observationSHA256"]
  x=json.loads(b);w=x["window"];expected=PLAN["target"]
  assert w["number"]==expected["number"] and w["pid"]==expected["pid"] and w["bounds"]==expected["bounds"] and w["owner"]==expected["ownerName"]
  assert x["name"]==expected["heading"] and x["nativeNameCountBefore"]==0
  assert x["signedSHA256"]=="c1435752259ccf2f7e5c55601ef8a75d0c0a70d99e4e5af6ddc601226df20003" and x["actionCountExpectedAfterAdd"]==41
  return {"path":str(p),"bytes":len(b),"sha256":digest,"device":str(a.st_dev),"inode":str(a.st_ino),"mtimeNS":str(a.st_mtime_ns),"ctimeNS":str(a.st_ctime_ns),"uid":a.st_uid,"gid":a.st_gid,"mode":a.st_mode,"nlink":a.st_nlink}
 finally:os.close(fd)


def exact_window(ax):
 remaining()
 f=ax.f;g=ax.g
 bindings=[
  (f,"CFArrayCreate",[C.c_void_p,C.POINTER(C.c_void_p),C.c_long,C.c_void_p],C.c_void_p),
  (f,"CFPropertyListCreateData",[C.c_void_p,C.c_void_p,C.c_long,C.c_ulong,C.POINTER(C.c_void_p)],C.c_void_p),
  (f,"CFDataGetLength",[C.c_void_p],C.c_long),
  (f,"CFDataGetBytePtr",[C.c_void_p],C.POINTER(C.c_ubyte)),
  (g,"CGWindowListCreateDescriptionFromArray",[C.c_void_p],C.c_void_p)]
 for dll,name,args,out in bindings:
  fn=getattr(dll,name);fn.argtypes=args;fn.restype=out
 ids=(C.c_void_p*1)(PLAN["target"]["number"])
 arr=None;rows=None;data=None;error=C.c_void_p()
 try:
  arr=f.CFArrayCreate(None,ids,1,None);assert arr,"Exact window ID array unavailable"
  t=time.monotonic();rows=g.CGWindowListCreateDescriptionFromArray(arr);elapsed=time.monotonic()-t
  assert elapsed<=4,"Exact window query exceeded four seconds"
  remaining();assert rows,"WindowServer result unavailable; absence is not established"
  assert f.CFGetTypeID(rows)==f.CFArrayGetTypeID()
  count=f.CFArrayGetCount(rows);assert count in (0,1),"Unexpected exact-window result count"
  sample={"atUTC":now(),"monotonic":time.monotonic(),"windowNumber":PLAN["target"]["number"],"querySeconds":elapsed,"count":count,"windowServerAvailable":True}
  if count==0:return sample
  data=f.CFPropertyListCreateData(None,rows,100,0,C.byref(error))
  assert data and not error.value,"Exact-window metadata serialization failed"
  length=f.CFDataGetLength(data);assert 0<length<=65536
  raw=C.string_at(f.CFDataGetBytePtr(data),length);v=plistlib.loads(raw)
  assert isinstance(v,list) and len(v)==1 and isinstance(v[0],dict)
  w=v[0];expected=PLAN["target"]
  assert w["kCGWindowNumber"]==expected["number"]
  sample["window"]={"number":w["kCGWindowNumber"],"pid":w["kCGWindowOwnerPID"],"owner":w["kCGWindowOwnerName"],"bounds":w["kCGWindowBounds"],"layer":w["kCGWindowLayer"],"onScreen":w.get("kCGWindowIsOnscreen")}
  return sample
 finally:
  for ref in (error.value,data,rows,arr):
   if ref:f.CFRelease(ref)


def assert_target_sample(sample):
 assert sample["count"]==1,"Owned preview is absent; no close dispatched"
 w=sample["window"];e=PLAN["target"]
 assert w["pid"]==e["pid"] and w["owner"]==e["ownerName"] and w["bounds"]==e["bounds"] and w["layer"]==0 and w["onScreen"] is True,"Owned preview tuple differs"


def disk_and_rss():
 remaining()
 fs=os.statvfs("/System/Volumes/Data");free=fs.f_bavail*fs.f_frsize
 required=PLAN["OSDiskReserveBytes"]+PLAN["ownNEWBytes"]+AD["peerFutureNewDiskBytes"]
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert free>=required and rss<=PLAN["ownRAMBytes"],"Original reserved disk/own RSS ceiling fails"
 return {"atUTC":now(),"freeDiskBytes":free,"requiredDiskBytes":required,"ownRSSBytes":rss,"ownRAMCeilingBytes":PLAN["ownRAMBytes"],"peerFutureRAMBytes":AD["peerFutureRAMBytes"],"requiredRAMBytes":PLAN["OSRAMReserveBytes"]+PLAN["ownRAMBytes"]+AD["peerFutureRAMBytes"],"globalAvailableRAMMeasured":False,"memoryPressureMeasured":False,"limitedProfileRootAccepted":True}


class CGOnly:
 def __init__(self):
  self.f=C.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
  self.g=C.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
  bindings=[
   (self.f,'CFArrayGetCount',[C.c_void_p],C.c_long),
   (self.f,'CFGetTypeID',[C.c_void_p],C.c_ulong),
   (self.f,'CFArrayGetTypeID',[],C.c_ulong),
   (self.f,'CFRelease',[C.c_void_p],None)]
  for dll,name,args,out in bindings:
   fn=getattr(dll,name);fn.argtypes=args;fn.restype=out

result={"schema":"NotebookP69OwnedPreviewReadbackResult.v1","status":"HANDOFF_REQUIRED","closeDispatchAttempts":0,"newChildren":0,"controllerFilesystemWrites":False,"signalsSent":False,"AXCalls":0,"Open":0,"Add":0,"Run":0,"NotesCalls":0,"NotebookActions":0,"automaticRetry":False,"automaticSuccessor":False,"globalClosureQualified":False,"originalCloseOutcomeUnchanged":True,"postWindowSamples":[],"providerNaturalTerminalRequired":True}
try:
 assert sys.platform=="darwin" and os.getuid()==os.geteuid()==0 and socket.gethostname()==PLAN["hostname"],"Host/caller mismatch"
 assert PLAN["phase"]=="p69-owned-preview-close-readback-02" and PLAN["target"]["pid"]==79088 and PLAN["target"]["number"]==6084
 assert PLAN["target"]["birth"]==[1796928405,190489] and PLAN["closeAttempt"]["jobID"]=="job_e306b8fc16e3" and PLAN["closeAttempt"]["closeDispatchAttempts"]==1 and PLAN["closeAttempt"]["AXPressReturn"]==0
 assert PLAN["maximumCloseActions"]==0 and PLAN["maximumAXActions"]==0 and PLAN["AXUsed"] is False
 assert AD["authorized"] is True and AD["limitedProfileRootAccepted"] is True and isinstance(AD["rootAuthority"],str) and AD["rootAuthority"]
 assert AD["phase"]==PLAN["phase"] and AD["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")).hexdigest()
 assert AD["currentPeerCompatibility"] and AD["noOtherP2MacPhase"] is True
 assert type(AD["peerFutureRAMBytes"]) is int and type(AD["peerFutureNewDiskBytes"]) is int
 assert AD["peerFutureRAMBytes"]>=PLAN["ordinaryRAMBytes"] and AD["peerFutureNewDiskBytes"]>=PLAN["ordinaryNEWBytes"]
 parse=lambda value:datetime.datetime.fromisoformat(value).timestamp()
 created=parse(AD["createdAtUTC"]);startby=parse(AD["startByUTC"]);active_end=parse(AD["operationDeadlineUTC"]);whole_end=parse(AD["absoluteDeadlineUTC"])
 assert abs(startby-created-10)<.001 and abs(active_end-created-40)<.001 and abs(whole_end-created-60)<.001
 at=time.time();assert created<=at<=startby and whole_end-at>0,"Original startBy expired"
 whole_mono=time.monotonic()+whole_end-at;active_mono=time.monotonic()+active_end-at
 remaining(True)
 assert PLAN["wholeSeconds"]==60 and PLAN["activeSeconds"]==40 and PLAN["closureSeconds"]==20 and PLAN["ownRAMBytes"]==268435456 and PLAN["ownNEWBytes"]==33554432
 assert PLAN["newChildren"]==0 and PLAN["controllerFilesystemWrites"] is False
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_pidpath.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32];lib.proc_pidpath.restype=ctypes.c_int
 if os.getpgrp()!=os.getpid():os.setsid()
 actor=identity(os.getpid());assert actor["pgid"]==actor["pid"] and actor["uid"]==0
 result.update(actor=actor,admission=AD,executedSourceSHA256=hashlib.sha256(ACTUAL_SOURCE.encode("utf-8")).hexdigest(),priorCloseAttempt=PLAN["closeAttempt"])
 emit({"phase":"OWNED_PREVIEW_READBACK_ENTRY","atUTC":now(),"identity":actor,"admission":AD})
 result["resourcesBefore"]=disk_and_rss()
 before=read_observation();result["observationBefore"]=before
 prior=identity(79088,True);result["targetBefore"]=prior
 if prior["status"]=="PRESENT":
  assert prior["uid"]==501 and prior["path"]==PLAN["target"]["processPath"] and prior["birth"]==PLAN["target"]["birth"],"Recorded target identity differs"
 cg=CGOnly()
 for i in range(2):
  remaining(True)
  if i:
   assert remaining(True)>.25,"No fixed active sample allowance"
   time.sleep(.25)
  sample=exact_window(cg);result["postWindowSamples"].append(sample);remaining(True)
  if sample["count"]==1:
   assert_target_sample(sample)
   assert prior["status"]=="PRESENT","Window present without recorded process identity"
 assert result["postWindowSamples"][1]["monotonic"]-result["postWindowSamples"][0]["monotonic"]>=.25
 after=read_observation();result["observationAfter"]=after;assert before==after,"Original observation changed"
 final=identity(79088,True);result["targetAfter"]=final
 if final["status"]=="PRESENT":
  assert final["uid"]==501 and final["path"]==PLAN["target"]["processPath"] and final["birth"]==PLAN["target"]["birth"],"Recorded target identity changed"
  assert prior["status"]=="PRESENT" and same_identity(prior,final),"Target identity continuity unavailable"
 result["resourcesAfter"]=disk_and_rss();remaining()
 result["windowAbsentBothSamples"]=all(s["count"]==0 for s in result["postWindowSamples"])
 result["status"]="EXACT_WINDOW_ABSENT_CONFIRMED" if result["windowAbsentBothSamples"] else "WINDOW_PRESENT_AT_READ"
except Exception as e:
 result["error"]={"type":type(e).__name__,"message":str(e)[:1800]}
 result["status"]="HANDOFF_REQUIRED"
finally:
 result["finishedAtUTC"]=now()
 result["naturalProviderTerminalStillRequired"]=True
 result["controllerReturnSemantics"]="Childless worker and natural provider terminal only; no global FULL or historical result upgrade"
 emit({"phase":"OWNED_PREVIEW_READBACK_TERMINAL","result":result})
sys.exit(0 if result["status"] in ("EXACT_WINDOW_ABSENT_CONFIRMED","WINDOW_PRESENT_AT_READ") else 1)
