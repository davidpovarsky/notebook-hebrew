import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,hashlib,socket,ctypes,errno,resource,stat,pathlib,plistlib
from pathlib import Path
import ctypes as C
PLAN=json.loads(ROOT_FILL_PLAN)
AD=json.loads(ROOT_FILL_AD)
AX_SOURCE=json.loads(ROOT_FILL_NATIVE_AX)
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

def optional(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None

def target(ax,w):
 app=ax.application(w['pid']);wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds']:wins.append(win)
  except AssertionError:pass
 assert len(wins)==1,{'window':w,'matches':len(wins)}
 return app,wins[0]

def scan(ax,node,rows=None,nodes=None,depth=0):
 if rows is None:rows=[];nodes=[]
 assert len(rows)<320 and depth<=12
 role=ax.text(node,'AXRole');row={'role':role,'title':optional(ax,node,'AXTitle'),'description':optional(ax,node,'AXDescription')}
 if role in ('AXStaticText','AXTextField','AXTextArea','AXButton'):row['value']=optional(ax,node,'AXValue')
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row);nodes.append(node)
 if depth<12:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError:xs=[]
  for x in xs:scan(ax,x,rows,nodes,depth+1)
 return rows,nodes

def texts(rows):return [r[k] for r in rows for k in ['title','description','value'] if r.get(k)]

def press(ax,node):
 assert ax.boolean(node,'AXEnabled')
 ax.a.AXUIElementPerformAction.argtypes=[C.c_void_p,C.c_void_p];ax.a.AXUIElementPerformAction.restype=C.c_int
 ax.limit(node);return ax.a.AXUIElementPerformAction(node,ax.string('AXPress'))

result={"schema":"NotebookP69OwnedPreviewCloseResult.v1","status":"REFUSED_BEFORE_CLOSE","closeDispatchAttempts":0,"AXPressReturn":None,"newChildren":0,"controllerFilesystemWrites":False,"signalsSent":False,"Open":0,"Add":0,"Replace":0,"Run":0,"NotesCalls":0,"NotebookActions":0,"TCCChanges":0,"automaticRetry":False,"automaticSuccessor":False,"allHostIdleClaim":False,"originalImportFULLUpgrade":False,"assignedNativeUUID":None,"providerNaturalTerminalRequired":True,"postWindowSamples":[]}
whole_end=None;whole_mono=None;active_end=None;active_mono=None;before=None;actor=None;target_before=None;ax_end=None;lib=None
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

try:
 assert sys.platform=="darwin" and os.getuid()==os.geteuid()==0 and socket.gethostname()==PLAN["hostname"],"Host/caller mismatch"
 assert PLAN["phase"]=="p69-owned-preview-close-02" and PLAN["target"]["pid"]==79088 and PLAN["target"]["number"]==6084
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
 assert PLAN["maximumCloseActions"]==1 and PLAN["newChildren"]==0 and PLAN["controllerFilesystemWrites"] is False
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_pidpath.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32];lib.proc_pidpath.restype=ctypes.c_int
 if os.getpgrp()!=os.getpid():os.setsid()
 actor=identity(os.getpid());assert actor["pgid"]==actor["pid"] and actor["uid"]==0
 result["actor"]=actor;result["admission"]=AD;result["executedSourceSHA256"]=hashlib.sha256(ACTUAL_SOURCE.encode("utf-8")).hexdigest()
 emit({"phase":"OWNED_PREVIEW_CLOSE_ENTRY","atUTC":now(),"identity":actor,"admission":AD})
 result["resourcesBefore"]=disk_and_rss()
 before=read_observation();result["observationBefore"]=before
 assert len(AX_SOURCE.encode("utf-8"))==PLAN["AXHelperBytes"] and hashlib.sha256(AX_SOURCE.encode("utf-8")).hexdigest()==PLAN["AXHelperSHA256"]
 ax_namespace={"__name__":"original_bounded_ax"}
 exec(compile(AX_SOURCE,"<original-NativeAX-291745fe>","exec"),ax_namespace)
 NativeAX=ax_namespace["NativeAX"]
 target_before=identity(PLAN["target"]["pid"])
 assert target_before["uid"]==501 and target_before["path"]==PLAN["target"]["processPath"]
 result["targetBefore"]=target_before
 ax_end=min(active_mono,time.monotonic()+8)
 def ax_left():
  return min(remaining(True),ax_end-time.monotonic())
 with NativeAX(ax_left) as ax:
  pre=exact_window(ax);assert_target_sample(pre);result["windowBefore"]=pre
  app,window=target(ax,{"pid":PLAN["target"]["pid"],"bounds":PLAN["target"]["bounds"]})
  rows,nodes=scan(ax,window)
  assert rows and rows[0]["role"]=="AXWindow"
  assert not any(r["role"] in ("AXSheet","AXDialog","AXSystemDialog") for r in rows),"Dialog or sheet found"
  assert optional(ax,window,"AXSubrole")!="AXDialog","Dialog is not a cleanup target"
  headings=[i for i,r in enumerate(rows) if r["role"]=="AXHeading" and PLAN["target"]["heading"] in (r.get("title"),r.get("description"),r.get("value"))]
  adds=[i for i,r in enumerate(rows) if r["role"]=="AXButton" and "Add Shortcut" in (r.get("title"),r.get("description"),r.get("value"))]
  assert len(headings)==1 and len(adds)==1 and ax.boolean(nodes[adds[0]],"AXEnabled"),"Exact owned carrier preview not qualified"
  assert not any(s in ("Replace","Replace Shortcut","Allow","Allow Once","Don't Allow") for s in texts(rows)),"Unexpected approval/replacement UI"
  close=ax.copy(window,"AXCloseButton")
  assert ax.text(close,"AXRole")=="AXButton" and ax.text(close,"AXSubrole")=="AXCloseButton" and ax.boolean(close,"AXEnabled"),"Public close button unavailable"
  result["AXQualification"]={"rowCount":len(rows),"rowsSHA256":hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest(),"uniqueHeading":PLAN["target"]["heading"],"addEnabled":True,"closeRole":"AXButton","closeSubrole":"AXCloseButton","closeEnabled":True,"noDialogObserved":True}
  target_again=identity(PLAN["target"]["pid"]);assert same_identity(target_before,target_again),"Target process identity changed"
  latest=exact_window(ax);assert_target_sample(latest);result["windowImmediatelyBeforeClose"]=latest
  remaining(True);assert ax_left()>1,"Insufficient original AX allowance"
  result["resourcesImmediatelyBeforeClose"]=disk_and_rss()
  result["intentAtUTC"]=now()
  emit({"phase":"OWNED_PREVIEW_CLOSE_INTENT","atUTC":result["intentAtUTC"],"actor":actor,"target":target_again,"window":latest,"qualification":result["AXQualification"],"maximumCloseActions":1,"automaticRetry":False})
  result["closeDispatchAttempts"]=1
  rc=press(ax,close);result["AXPressReturn"]=rc;result["closeReturnedAtUTC"]=now()
  assert rc==0,{"AXCloseButtonPressReturn":rc,"outcome":"UNCERTAIN_DO_NOT_RETRY"}
  for i in range(2):
   if i:
    assert remaining()>.25,"No fixed closure sample allowance"
    time.sleep(.25)
   sample=exact_window(ax);result["postWindowSamples"].append(sample)
   assert sample["count"]==0,"Owned window remains; no repeated close"
  assert result["postWindowSamples"][1]["monotonic"]-result["postWindowSamples"][0]["monotonic"]>=.25
 after=read_observation();result["observationAfter"]=after
 assert before==after,"Original observation bytes/identity changed"
 target_after=identity(PLAN["target"]["pid"],True);result["targetAfter"]=target_after
 assert target_after["status"]=="ABSENT_ESRCH" or same_identity(target_before,target_after),"Target identity changed after close"
 result["resourcesAfter"]=disk_and_rss()
 remaining();result["status"]="CLOSE_CONFIRMED"
except Exception as e:
 result["error"]={"type":type(e).__name__,"message":str(e)[:1800]}
 result["status"]="UNCERTAIN_DO_NOT_RETRY_CLOSE" if result["closeDispatchAttempts"] else "REFUSED_BEFORE_CLOSE"
finally:
 result["finishedAtUTC"]=now();result["noNewChildrenBySource"]=True
 result["naturalProviderTerminalStillRequired"]=True
 result["controllerReturnSemantics"]="Childless provider natural terminal only; no global process/lock/lease FULL is claimed"
 emit({"phase":"OWNED_PREVIEW_CLOSE_TERMINAL","result":result})
sys.exit(0 if result["status"]=="CLOSE_CONFIRMED" else 1)
