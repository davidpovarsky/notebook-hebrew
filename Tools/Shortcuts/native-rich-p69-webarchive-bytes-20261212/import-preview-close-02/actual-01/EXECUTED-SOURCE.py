import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,hashlib,socket,ctypes,errno,resource,stat,pathlib,plistlib
from pathlib import Path
import ctypes as C
PLAN=json.loads("{\"schema\":\"NotebookP69OwnedPreviewClosePlan.v1\",\"sourceOnly\":true,\"runtimeAuthorized\":false,\"runtimeAuthority\":null,\"owner\":\"/root/apple_notes_sync\",\"phase\":\"p69-owned-preview-close-02\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"target\":{\"pid\":79088,\"number\":6084,\"bounds\":{\"X\":750,\"Height\":652,\"Y\":113,\"Width\":420},\"ownerName\":\"Shortcuts\",\"heading\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1\",\"processPath\":\"/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts\",\"uid\":501},\"predecessor\":{\"commit\":\"f9052a34aff2bd222abe6d35a7baddbe4aa0a796\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-execution-02/instrumented-transport-03/actual-window-02\",\"observationPath\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-02/IMPORT-OBSERVATION.json\",\"observationSHA256\":\"acb0830b8d276f038235b61900cb7a158aff6fb752b0b6eb8ea4b64551cdca73\",\"observationBytes\":4642,\"resultSHA256\":\"89dcbca39efee8e8f319375935691380c66a6ce69cedc327b4c0b902571d4a3a\",\"independentPhysicalSHA256\":\"c13259fe39e6893484df4424357857f9a2962550eaba833841a9d4e39108dad6\",\"aggregatePhysicalSHA256\":\"3f917b60766bf330f6dfca383c0d38fb65be90af8b237c3d0c60d5e9f00c64ce\",\"providerSHA256\":\"f6b75715ee6489eb249b90e79982339781cecf964c59068d10486df3af92dbc6\",\"AddDispatched\":false},\"AXHelperSHA256\":\"291745fe18050ab5b00b12f39c467448e09077e8c129246c08a8a8f86b970e89\",\"AXHelperBytes\":7089,\"wholeSeconds\":60,\"activeSeconds\":40,\"closureSeconds\":20,\"startBySeconds\":10,\"ownRAMBytes\":268435456,\"ownNEWBytes\":33554432,\"OSDiskReserveBytes\":4294967296,\"OSRAMReserveBytes\":2684354560,\"maximumOutputBytes\":32768,\"maximumReadBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"maximumBoundSourceBytes\":131072,\"maximumAXNodes\":320,\"maximumAXDepth\":12,\"maximumAXChildrenPerNode\":64,\"maximumCGWindowRecords\":1,\"maximumCGDataBytes\":65536,\"maximumKernelQuerySeconds\":4,\"maximumAXLocalSeconds\":8,\"maximumCloseActions\":1,\"postWindowSamples\":2,\"postWindowSampleIntervalSeconds\":0.25,\"newChildren\":0,\"controllerFilesystemWrites\":false,\"quit\":false,\"forceQuit\":false,\"signals\":false,\"activation\":false,\"keyboardEvents\":false,\"Open\":false,\"Add\":false,\"Replace\":false,\"Run\":false,\"Copy\":false,\"View\":false,\"NotesCalls\":0,\"NotebookActions\":0,\"TCCChanges\":false,\"automaticRetry\":false,\"automaticSuccessor\":false,\"resourceAdmission\":\"New targeted childless cleanup profile: Root current owner/peer admission is required; live disk and own RSS are checked. It does not claim a new global memory/pressure census or reuse an expired import clock.\",\"originalImportSourceUnchanged\":true,\"originalFilesWritten\":0,\"caller\":{\"provider\":\"Direct Mac1 root Python\",\"python\":\"/usr/bin/python3\",\"uid\":0,\"AXTrust\":\"Existing AXIsProcessTrusted only; no request or change\",\"children\":0},\"ordinaryRAMBytes\":536870912,\"ordinaryNEWBytes\":536870912,\"sourceAdmission\":\"A separate Root authority must explicitly accept this limited childless cleanup profile; original import grants are not reused.\",\"targetBirthProvenance\":\"No authenticated old Shortcuts birth is asserted. Fresh exact UID/path/birth and exact prior window/heading are joined before close and checked around the action.\",\"protectedStateClaim\":\"No original input, journal, artifact, or receipt is written by this controller. Only the exact observation file is rehashed before/after; no global protection postflight is claimed.\",\"returnSemantics\":\"CLOSE_CONFIRMED requires exactly one successful AXPress plus two exact-window empty observations and unchanged observation bytes; acceptance also requires complete natural provider success. Childless provider return is not global physical FULL.\",\"maximumNewFiles\":0,\"newControllerNamespace\":false,\"physicalObservation\":\"Two targeted CG absence observations; no process is signalled or enumerated.\",\"primarySources\":[\"https://developer.apple.com/documentation/coregraphics/cgwindowlistcreatedescriptionfromarray(_:).md\",\"https://developer.apple.com/documentation/corefoundation/cfpropertylistcreatedata(_:_:_:_:_:).md\",\"https://developer.apple.com/documentation/applicationservices/kaxclosebuttonattribute\",\"https://developer.apple.com/documentation/applicationservices/axuielementperformaction(_:_:)\"]}")
AD=json.loads("{\"schema\":\"NotebookP69OwnedPreviewCloseAdmission.v1\",\"phase\":\"p69-owned-preview-close-02\",\"authorized\":true,\"rootAuthority\":\"ROOT-MAC1-53B7-PREVIEW6084-CLOSE-02-3ffe18bd\",\"limitedProfileRootAccepted\":true,\"planCanonicalSHA256\":\"5eeb882133f766fb8578d19ff0271bd3c2caa014be913a9d63d1c1a7a8908124\",\"createdAtUTC\":\"2026-12-13T03:16:46.222+00:00\",\"startByUTC\":\"2026-12-13T03:16:56.222+00:00\",\"operationDeadlineUTC\":\"2026-12-13T03:17:26.222+00:00\",\"absoluteDeadlineUTC\":\"2026-12-13T03:17:46.222+00:00\",\"currentPeerCompatibility\":{\"ownerWindowMessage\":\"msg-0f92f753d15a499c9db15fa681a9110f\",\"actualOperatorReceiptUTC\":\"2026-12-13T03:11:22.765Z\",\"earliestStartUTC\":\"2026-12-13T03:13:22.765Z\",\"latestStartUTC\":\"2026-12-13T03:23:22.867483+00:00\",\"latestWholeEndUTC\":\"2026-12-13T03:24:22.867483+00:00\",\"rootGrant\":\"ROOT-MAC1-53B7-PREVIEW6084-CLOSE-02-3ffe18bd\",\"restore05RecordedReturnAccepted\":true,\"restore05Job\":\"job_77bb42ddd533\",\"restore05AggregateSHA256\":\"cc9e94ac9ec9ff3d5b3d482e804859e594454e57ae4c0933404cb3a9aae0aae4\",\"Mac2P2Inactive\":true,\"retainedPartialCachesNotFreed\":true,\"ordinary\":{\"RAMBytes\":536870912,\"NEWBytes\":536870912},\"MiniSharedPG78321\":{\"RAMBytes\":268435456,\"NEWBytes\":134217728,\"closureKnown\":false},\"metadata15\":{\"RAMBytes\":134217728,\"NEWBytes\":4194304,\"actualReturnHeld\":false},\"originalLimitedProfileAccepted\":true,\"noGlobalMemoryCensusClaim\":true,\"noOtherActualPeerEntryHeld\":true},\"noOtherP2MacPhase\":true,\"peerFutureRAMBytes\":939524096,\"peerFutureNewDiskBytes\":675282944}")
AX_SOURCE=json.loads("\"#!/usr/bin/env python3\\n\\\"\\\"\\\"Native Save picker adapter03: bounded public AX/CG, no System Events traversal.\\\"\\\"\\\"\\nimport argparse,datetime,hashlib,json,os,pathlib,signal,socket,subprocess,time\\nimport ctypes as C\\n\\n\\nclass NativeAX:\\n    \\\"\\\"\\\"Public, bounded AX calls in the already trusted Sentinel process.\\\"\\\"\\\"\\n\\n    class Point(C.Structure):\\n        _fields_ = [('x', C.c_double), ('y', C.c_double)]\\n\\n    class Size(C.Structure):\\n        _fields_ = [('width', C.c_double), ('height', C.c_double)]\\n\\n    def __init__(self, seconds_left):\\n        self.left = seconds_left\\n        self.refs = []\\n        self.a = C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices')\\n        self.f = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')\\n        self.g = C.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics')\\n        bindings = [\\n            (self.a, 'AXIsProcessTrusted', [], C.c_bool),\\n            (self.a, 'AXUIElementCreateApplication', [C.c_int], C.c_void_p),\\n            (self.a, 'AXUIElementSetMessagingTimeout', [C.c_void_p, C.c_float], C.c_int),\\n            (self.a, 'AXUIElementCopyAttributeValue', [C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)], C.c_int),\\n            (self.a, 'AXUIElementSetAttributeValue', [C.c_void_p, C.c_void_p, C.c_void_p], C.c_int),\\n            (self.a, 'AXUIElementPerformAction', [C.c_void_p, C.c_void_p], C.c_int),\\n            (self.a, 'AXValueGetValue', [C.c_void_p, C.c_int, C.c_void_p], C.c_bool),\\n            (self.f, 'CFStringCreateWithCString', [C.c_void_p, C.c_char_p, C.c_uint], C.c_void_p),\\n            (self.f, 'CFStringGetCString', [C.c_void_p, C.c_char_p, C.c_long, C.c_uint], C.c_bool),\\n            (self.f, 'CFArrayGetCount', [C.c_void_p], C.c_long),\\n            (self.f, 'CFArrayGetValueAtIndex', [C.c_void_p, C.c_long], C.c_void_p),\\n            (self.f, 'CFGetTypeID', [C.c_void_p], C.c_ulong),\\n            (self.f, 'CFArrayGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFStringGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFBooleanGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFBooleanGetValue', [C.c_void_p], C.c_bool),\\n            (self.f, 'CFRelease', [C.c_void_p], None),\\n            (self.g, 'CGEventCreateKeyboardEvent', [C.c_void_p, C.c_ushort, C.c_bool], C.c_void_p),\\n            (self.g, 'CGEventSetFlags', [C.c_void_p, C.c_ulonglong], None),\\n            (self.g, 'CGEventKeyboardSetUnicodeString', [C.c_void_p, C.c_ulong, C.POINTER(C.c_ushort)], None),\\n            (self.g, 'CGEventPost', [C.c_uint, C.c_void_p], None),\\n        ]\\n        for lib, name, arguments, result in bindings:\\n            fn = getattr(lib, name)\\n            fn.argtypes = arguments\\n            fn.restype = result\\n        assert self.a.AXIsProcessTrusted(), 'Existing AX trust absent; no permission change attempted'\\n\\n    def __enter__(self):\\n        return self\\n\\n    def __exit__(self, *_):\\n        for ref in reversed(self.refs):\\n            self.f.CFRelease(ref)\\n        self.refs.clear()\\n\\n    def hold(self, ref):\\n        assert ref, 'Native API returned no object'\\n        self.refs.append(ref)\\n        return ref\\n\\n    def string(self, text):\\n        return self.hold(self.f.CFStringCreateWithCString(None, text.encode('utf-8'), 0x08000100))\\n\\n    def limit(self, element):\\n        seconds = min(1.0, self.left() - 0.05)\\n        assert seconds > 0, 'Original observation deadline expired'\\n        assert self.a.AXUIElementSetMessagingTimeout(element, seconds) == 0\\n\\n    def application(self, pid):\\n        app = self.hold(self.a.AXUIElementCreateApplication(pid))\\n        self.limit(app)\\n        return app\\n\\n    def copy(self, element, attribute):\\n        self.limit(element)\\n        out = C.c_void_p()\\n        code = self.a.AXUIElementCopyAttributeValue(element, self.string(attribute), C.byref(out))\\n        assert code == 0, {'attribute': attribute, 'AXError': code}\\n        return self.hold(out.value)\\n\\n    def text(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFStringGetTypeID(), attribute\\n        data = C.create_string_buffer(16384)\\n        assert self.f.CFStringGetCString(value, data, len(data), 0x08000100), attribute\\n        return data.value.decode('utf-8')\\n\\n    def boolean(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFBooleanGetTypeID(), attribute\\n        return bool(self.f.CFBooleanGetValue(value))\\n\\n    def array(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFArrayGetTypeID(), attribute\\n        count = self.f.CFArrayGetCount(value)\\n        assert 0 <= count <= 64, {'attribute': attribute, 'unexpectedDirectChildCount': count}\\n        return [self.f.CFArrayGetValueAtIndex(value, index) for index in range(count)]\\n\\n    def geometry(self, window):\\n        position, size = self.Point(), self.Size()\\n        assert self.a.AXValueGetValue(self.copy(window, 'AXPosition'), 1, C.byref(position))\\n        assert self.a.AXValueGetValue(self.copy(window, 'AXSize'), 2, C.byref(size))\\n        return {'X': position.x, 'Y': position.y, 'Width': size.width, 'Height': size.height}\\n\\n    def focused_window(self, bound):\\n        app = self.application(bound['pid'])\\n        assert self.boolean(app, 'AXFrontmost'), 'Bound picker is not frontmost'\\n        window = self.copy(app, 'AXFocusedWindow')\\n        assert self.text(window, 'AXTitle') == 'Open', 'Focused native window is not Open'\\n        assert self.geometry(window) == bound['bounds'], 'Focused native window bounds differ'\\n        return window\\n\\n    def sheets(self, window):\\n        return [child for child in self.array(window, 'AXChildren') if self.text(child, 'AXRole') == 'AXSheet']\\n\\n    def path_field(self, window, require_focus=False):\\n        sheets = self.sheets(window)\\n        if not sheets:\\n            return None\\n        assert len(sheets) == 1, 'Expected one native Go To Folder sheet'\\n        fields = [child for child in self.array(sheets[0], 'AXChildren') if self.text(child, 'AXRole') == 'AXTextField']\\n        assert len(fields) == 1, 'Expected one native path text field'\\n        if require_focus:\\n            assert self.boolean(fields[0], 'AXFocused'), 'Native path text field is not focused'\\n        return self.text(fields[0], 'AXValue')\\n\\n    def keyboard(self, keycode, flags=0, text=None):\\n        assert self.left() > 0.1, 'Original observation deadline expired before keyboard dispatch'\\n        encoded = text.encode('utf-16-le') if text is not None else None\\n        units = (C.c_ushort * (len(encoded) // 2)).from_buffer_copy(encoded) if encoded else None\\n        events = [self.hold(self.g.CGEventCreateKeyboardEvent(None, keycode, down)) for down in (True, False)]\\n        for event in events:\\n            self.g.CGEventSetFlags(event, flags)\\n            if units is not None:\\n                self.g.CGEventKeyboardSetUnicodeString(event, len(units), units)\\n        for event in events:\\n            self.g.CGEventPost(0, event)\\n\\n\"")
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
