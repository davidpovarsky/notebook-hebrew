"""Read only the existing possible p69 preview; never continue the failed import."""
import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,hashlib,socket,ctypes,errno,resource,stat,pathlib,subprocess,signal,shutil,re
from pathlib import Path
import ctypes as C
PLAN=json.loads("{\"schema\":\"NotebookP69ExistingPreviewDiagnosticPlan.v1\",\"sourceOnly\":true,\"runtimeAuthorized\":false,\"runtimeAuthority\":null,\"phase\":\"p69-existing-preview-diagnostic-02\",\"owner\":\"/root/apple_notes_sync\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"targetPID\":79088,\"targetWindowNumber\":6092,\"targetBirth\":[1796928405,190489],\"targetProcessPath\":\"/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts\",\"controlRoot\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03\",\"evidenceRoot\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03\",\"name\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1\",\"signedFilename\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1.shortcut\",\"signedBytes\":26383,\"signedSHA256\":\"c1435752259ccf2f7e5c55601ef8a75d0c0a70d99e4e5af6ddc601226df20003\",\"signingManifestSHA256\":\"b5c14ea6353a9bb1cb9dc4e7b2c403863756899d6ffeca2ff03937e3e42457df\",\"sourceSHA256\":\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\",\"unsignedSHA256\":\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\",\"unsignedBytes\":32357,\"predecessor\":{\"commit\":\"efaf51b1c23fc29242b41bd63acd2f3df0ceffa5\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-execution-03/actual-observe-01\",\"jobID\":\"job_5fa24c925428\",\"resultSHA256\":\"b4421bfe56515e7dbecaded158e185405751cea854c293f9d7746727ea115cb8\",\"physicalSHA256\":\"7316a3ca6e73599ee61cd3b3ab6fc4c34b6cb62a4d77f2262a82c86681646c6e\",\"aggregateSHA256\":\"87ee4423079ad60f5fd224ee24bcc15f0086d3a603122a3d7859673c6a65f12a\",\"providerSHA256\":\"354dd22969d28e1f5840b2a148dbca8c74da962f824eb63e8a2755ca30c16c02\",\"outcome\":\"FAILED_DO_NOT_RETRY_OPEN\",\"oneOpen\":1,\"Add\":0,\"consumed\":true,\"protectedPostflight\":false,\"currentWindowUnknown\":true},\"wholeSeconds\":60,\"activeSeconds\":40,\"closureSeconds\":20,\"startBySeconds\":10,\"ownRAMBytes\":268435456,\"ownNEWBytes\":33554432,\"osDiskReserveBytes\":4294967296,\"osRAMReserveBytes\":2684354560,\"ordinaryRAMBytes\":536870912,\"ordinaryNEWBytes\":536870912,\"maximumOutputBytes\":32768,\"maximumReadBytes\":131072,\"maximumBoundSourceBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"maximumAXSeconds\":8,\"maximumAXMessagingSeconds\":1,\"AXRowsMustRemainBelow\":320,\"maximumAXDepth\":12,\"maximumDirectChildren\":64,\"maximumDistinctAXErrorGroups\":32,\"maximumMetadataRows\":128,\"maximumCapturedMetadataBytes\":1048576,\"processCensusSeconds\":3,\"ordinaryProbeSeconds\":4,\"closureSamples\":2,\"closureSampleIntervalSeconds\":0.25,\"closureQuerySeconds\":4,\"producerVeto\":[\"xcodebuild\",\"swift-frontend\",\"xcbuildservice\",\"xctest\",\"notebook.app\",\"clang\",\"mac-storage\"],\"callerPrefix\":[\"/bin/launchctl\",\"asuser\",\"501\",\"/usr/bin/sudo\",\"-n\",\"-u\",\"m1\"],\"rootPythonPath\":\"/usr/bin/python3\",\"readOnlyAXSHA256\":\"6577d1109164052d1406f3eb7205361a1c129d4e3718a3e71dc134e0a35d2b5d\",\"originalAXSHA256\":\"291745fe18050ab5b00b12f39c467448e09077e8c129246c08a8a8f86b970e89\",\"originalOperatorSHA256\":\"036e188537854bfb9dd165324b3cc24f68916280bb5a3f2a9f885806b4726fd3\",\"frozenFiles\":[{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/IMPORT.template.py\",\"bytes\":18795,\"sha256\":\"036e188537854bfb9dd165324b3cc24f68916280bb5a3f2a9f885806b4726fd3\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/PHYSICAL.template.py\",\"bytes\":5485,\"sha256\":\"da1dd57f222f40d7ca73b462f46caad6c6853a7a27143c51a5581e2473067ef1\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/NATIVE-AX-ORIGINAL.py\",\"bytes\":7089,\"sha256\":\"291745fe18050ab5b00b12f39c467448e09077e8c129246c08a8a8f86b970e89\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/EXACT-FILE-SIGNING.json\",\"bytes\":904,\"sha256\":\"b5c14ea6353a9bb1cb9dc4e7b2c403863756899d6ffeca2ff03937e3e42457df\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/Notebook QA 283615b0 F-RICH WebArchive bytes v1.shortcut\",\"bytes\":26383,\"sha256\":\"c1435752259ccf2f7e5c55601ef8a75d0c0a70d99e4e5af6ddc601226df20003\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/PLAN.import.json\",\"bytes\":20448,\"sha256\":\"c2801df878912a6a2ec6231facacf8dc3558921729f4db2e9988d4c0d8fb9bd4\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-control-03/ADMISSION.actual.json\",\"bytes\":3121,\"sha256\":\"3cb10bc05ece71eaddd6c9a3d1fd8af1f0a53b200ac4a92df41dbf9b19525dbd\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/OBSERVE-DIRECT-SUPERVISOR.actual.py\",\"bytes\":124251,\"sha256\":\"b336460e717148caa40fa2c966e4efa1230f9dac9d29ba20860795ca3b0d4b65\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/OBSERVE-RESULT.json\",\"bytes\":912,\"sha256\":\"b4421bfe56515e7dbecaded158e185405751cea854c293f9d7746727ea115cb8\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/OBSERVE-PHYSICAL.mac-raw.json\",\"bytes\":1076,\"sha256\":\"7316a3ca6e73599ee61cd3b3ab6fc4c34b6cb62a4d77f2262a82c86681646c6e\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/OBSERVE-PROVIDER-CLOSURE.json\",\"bytes\":14374,\"sha256\":\"87ee4423079ad60f5fd224ee24bcc15f0086d3a603122a3d7859673c6a65f12a\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/OPEN-INTENT.json\",\"bytes\":376,\"sha256\":\"e956af4cc1dec15de5a547e37a97efb7073ec6dd5a33697736db462f88b17020\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/observe-CHILD-17.json\",\"bytes\":181,\"sha256\":\"5fb609dc622e0ed2f51aedfd03b876b7bafd8c8a1a027cf7751473ebc50f1005\"},{\"path\":\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/carrier-import-03/observe-CHILD-18.json\",\"bytes\":1092,\"sha256\":\"7810dc6e3598cf24b5c2091d3b5932affc834d8ad70592ed874b157cfa94fe4d\"}],\"currentWindowDiscovery\":\"Address only exact provisional CG number6092 from actual1b514; require fresh recorded PID/birth/UID/GID/path and exact number/bounds/owner/layer/onScreen continuity, then unchanged CG/frontmost/QA/overlap and bounded AX exact carrier/Add/Replace predicates. No fallback window or acceptance by number/geometry alone.\",\"sourceGuardFailure\":\"Record guard operands; skip UI. Read before/after original frozen files and signed carrier. No source or receipt mutation.\",\"originalBudgetOperands\":\"Q/E directory and every immediate leaf retain the original type, symlink, UID501:GID20 and leaf nlink1 predicates; exact failed values are retained.\",\"AXReadSemantics\":\"Original read subset only. Optional assertion exceptions are counted and grouped with AX codes/locations; mandatory errors refuse. No text outside exact carrier/Add/Replace comparisons is returned.\",\"returnSemantics\":\"Two targeted exact recorded metadata-child PID/PG samples plus genuine untruncated natural provider terminal are required. No independent import FULL, global closure, payload, protected-postflight or historical failure upgrade.\",\"controllerFilesystemWrites\":false,\"maximumNewFiles\":0,\"Open\":0,\"Add\":0,\"closeActions\":0,\"AXActions\":0,\"keyboardEvents\":0,\"captureCalls\":0,\"Run\":0,\"NotesCalls\":0,\"NotebookActions\":0,\"TCCChanges\":0,\"ownMetadataChildrenOnly\":true,\"foreignSignals\":0,\"ownTimeoutCleanup\":\"Exact original private Popen group only, bounded SIGTERM/SIGKILL with recorded targets; never target Shortcuts or foreign peers.\",\"automaticRetry\":false,\"automaticSuccessor\":false,\"assignedUUID\":null,\"GUILeaseOrAddClock\":false,\"targetUID\":501,\"targetGID\":20,\"targetBounds\":{\"Height\":652,\"Width\":420,\"X\":750,\"Y\":113},\"targetProvisionalObservationOnly\":true,\"observationPredecessor\":{\"commit\":\"1b514b8bccf3db3740f861e531cb4c54d66abb69\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-existing-preview-diagnostic-01/actual-01\",\"jobID\":\"job_eb6eeb2d5447\",\"resultFile\":\"RESULT.raw.json\",\"resultBytes\":18328,\"resultSHA256\":\"f2eed75a834503bf791fb82eac808b07651edd0a92712c27c7f7c325459b0600\",\"executedSourceFile\":\"READ.actual.py\",\"executedSourceBytes\":47343,\"executedSourceSHA256\":\"9b675dfb3cabfd7dbbd65cfe3419a96ed5c230f840d7b7763b864861692247d9\",\"providerFile\":\"PROVIDER-TERMINAL.raw.json\",\"providerBytes\":23881,\"providerSHA256\":\"73b44af63d34251f0fe6d34a2643fdded90b048f0dc3a6a16086e817617b525d\",\"outcome\":\"CURRENT_GUARD_OR_READ_REFUSED\",\"naturalProviderExitCode\":1,\"consumed\":true,\"CGObservationUTC\":\"2026-12-13T07:36:20.823385+00:00\",\"originalCandidateCount\":25,\"provisionalTuple\":{\"bounds\":{\"Height\":652,\"Width\":420,\"X\":750,\"Y\":113},\"layer\":0,\"number\":6092,\"onScreen\":true,\"owner\":\"Shortcuts\",\"pid\":79088},\"targetProcess\":{\"pid\":79088,\"uid\":501,\"gid\":20,\"birth\":[1796928405,190489],\"path\":\"/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts\"},\"AXReadReached\":false,\"carrierIdentified\":false,\"payloadAcceptance\":false,\"originalImportProtectedPostflight\":false,\"use\":\"Only address a future separately admitted read; no reuse of prior clock, window grant, peer forecast, or acceptance.\"}}")
AD=json.loads("{\"schema\":\"NotebookP69ExistingPreviewDiagnosticAdmission.v1\",\"phase\":\"p69-existing-preview-diagnostic-02\",\"authorized\":true,\"rootAuthority\":\"Root authorization of one original194c read under MainA courier msg-3d285f1d90e74fbcbb466efd35eb3eb3 created1797152469; enter by1797152589.\",\"readOnlyExistingPreview\":true,\"planCanonicalSHA256\":\"d491a01cf236c832e7cb1ceccd2ceb45f6067aee7ad6062de9888370f6547487\",\"createdAtUTC\":\"2026-12-13T09:02:22.525+00:00\",\"startByUTC\":\"2026-12-13T09:02:32.525+00:00\",\"operationDeadlineUTC\":\"2026-12-13T09:03:02.525+00:00\",\"absoluteDeadlineUTC\":\"2026-12-13T09:03:22.525+00:00\",\"currentPeerCompatibility\":{\"courier\":\"msg-3d285f1d90e74fbcbb466efd35eb3eb3\",\"ownerCreatedEpoch\":1797152469,\"entryDeadlineEpoch\":1797152589,\"operatorReceiptUTC\":\"2026-12-13T09:02:22.524Z\",\"SDK11Source\":{\"job\":\"job_484e519d310e\",\"PID\":96934,\"returnSHA256\":\"073ba0843ff84ecba6b80fe0b44997bd568bef650b9c417db175d3fcf4796170\",\"returnBytes\":255778,\"scope\":\"19 exact pairs and both locks; Main reports no own SDK native active\"},\"Core\":{\"RAMBytes\":1342177280,\"NEWBytes\":419430400,\"status\":\"Conservative distinct unknown scopes, retained once\"},\"ordinary\":{\"RAMBytes\":536870912,\"NEWBytes\":536870912,\"includedExactlyOnce\":true},\"Run43\":{\"futureRAMBytes\":null,\"futureNEWBytes\":null,\"status\":\"UNKNOWN growth; no foreign closure or idle claim; existing resident reflected in fresh live RAM\"},\"MainC24\":{\"scope\":\"Separate Mac2 source job_f165; no P2 Mac2 allocation\"},\"globalIdleClaim\":false,\"foreignClosureClaim\":false,\"GUIAdmissionForImport\":false},\"noOtherP2MacPhase\":true,\"peerFutureRAMBytes\":1879048192,\"peerFutureNewDiskBytes\":956301312}")
AX_SOURCE=json.loads("\"\\\"\\\"\\\"Read-only subset of authenticated NativeAX291745fe; no action bindings.\\\"\\\"\\\"\\nimport ctypes as C\\n\\nclass NativeAX:\\n    \\\"\\\"\\\"Public, bounded AX calls in the already trusted Sentinel process.\\\"\\\"\\\"\\n\\n    class Point(C.Structure):\\n        _fields_ = [('x', C.c_double), ('y', C.c_double)]\\n\\n    class Size(C.Structure):\\n        _fields_ = [('width', C.c_double), ('height', C.c_double)]\\n\\n    def __init__(self, seconds_left):\\n        self.left = seconds_left\\n        self.refs = []\\n        self.a = C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices')\\n        self.f = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')\\n        bindings = [\\n            (self.a, 'AXIsProcessTrusted', [], C.c_bool),\\n            (self.a, 'AXUIElementCreateApplication', [C.c_int], C.c_void_p),\\n            (self.a, 'AXUIElementSetMessagingTimeout', [C.c_void_p, C.c_float], C.c_int),\\n            (self.a, 'AXUIElementCopyAttributeValue', [C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)], C.c_int),\\n            (self.a, 'AXValueGetValue', [C.c_void_p, C.c_int, C.c_void_p], C.c_bool),\\n            (self.f, 'CFStringCreateWithCString', [C.c_void_p, C.c_char_p, C.c_uint], C.c_void_p),\\n            (self.f, 'CFStringGetCString', [C.c_void_p, C.c_char_p, C.c_long, C.c_uint], C.c_bool),\\n            (self.f, 'CFArrayGetCount', [C.c_void_p], C.c_long),\\n            (self.f, 'CFArrayGetValueAtIndex', [C.c_void_p, C.c_long], C.c_void_p),\\n            (self.f, 'CFGetTypeID', [C.c_void_p], C.c_ulong),\\n            (self.f, 'CFArrayGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFStringGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFBooleanGetTypeID', [], C.c_ulong),\\n            (self.f, 'CFBooleanGetValue', [C.c_void_p], C.c_bool),\\n            (self.f, 'CFRelease', [C.c_void_p], None),\\n        ]\\n        for lib, name, arguments, result in bindings:\\n            fn = getattr(lib, name)\\n            fn.argtypes = arguments\\n            fn.restype = result\\n        assert self.a.AXIsProcessTrusted(), 'Existing AX trust absent; no permission change attempted'\\n\\n    def __enter__(self):\\n        return self\\n\\n    def __exit__(self, *_):\\n        for ref in reversed(self.refs):\\n            self.f.CFRelease(ref)\\n        self.refs.clear()\\n\\n    def hold(self, ref):\\n        assert ref, 'Native API returned no object'\\n        self.refs.append(ref)\\n        return ref\\n\\n    def string(self, text):\\n        return self.hold(self.f.CFStringCreateWithCString(None, text.encode('utf-8'), 0x08000100))\\n\\n    def limit(self, element):\\n        seconds = min(1.0, self.left() - 0.05)\\n        assert seconds > 0, 'Original observation deadline expired'\\n        code = self.a.AXUIElementSetMessagingTimeout(element, seconds)\\n        assert code == 0, {'function': 'AXUIElementSetMessagingTimeout', 'AXError': code}\\n\\n    def application(self, pid):\\n        app = self.hold(self.a.AXUIElementCreateApplication(pid))\\n        self.limit(app)\\n        return app\\n\\n    def copy(self, element, attribute):\\n        self.limit(element)\\n        out = C.c_void_p()\\n        code = self.a.AXUIElementCopyAttributeValue(element, self.string(attribute), C.byref(out))\\n        assert code == 0, {'attribute': attribute, 'AXError': code}\\n        return self.hold(out.value)\\n\\n    def text(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFStringGetTypeID(), attribute\\n        data = C.create_string_buffer(16384)\\n        assert self.f.CFStringGetCString(value, data, len(data), 0x08000100), attribute\\n        return data.value.decode('utf-8')\\n\\n    def boolean(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFBooleanGetTypeID(), attribute\\n        return bool(self.f.CFBooleanGetValue(value))\\n\\n    def array(self, element, attribute):\\n        value = self.copy(element, attribute)\\n        assert self.f.CFGetTypeID(value) == self.f.CFArrayGetTypeID(), attribute\\n        count = self.f.CFArrayGetCount(value)\\n        assert 0 <= count <= 64, {'attribute': attribute, 'unexpectedDirectChildCount': count}\\n        return [self.f.CFArrayGetValueAtIndex(value, index) for index in range(count)]\\n\\n    def geometry(self, window):\\n        position, size = self.Point(), self.Size()\\n        assert self.a.AXValueGetValue(self.copy(window, 'AXPosition'), 1, C.byref(position))\\n        assert self.a.AXValueGetValue(self.copy(window, 'AXSize'), 2, C.byref(size))\\n        return {'X': position.x, 'Y': position.y, 'Width': size.width, 'Height': size.height}\\n\\n\"")
Q=Path(PLAN["controlRoot"]);E=Path(PLAN["evidenceRoot"])
NAME=PLAN["name"];SIGNED=PLAN["signedSHA256"]
MAX_BYTES=PLAN["ownNEWBytes"];MAX_RSS=PLAN["ownRAMBytes"]
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
output_bytes=0;captured_bytes=0;probes=[];probe_rows=[];whole_end=None;whole_mono=None;active_end=None;active_mono=None;lib=None;ax_end=None
stage="admission";first_files=None;first_metadata=None;actor=None;source_ready=False
result={"schema":"NotebookP69ExistingPreviewDiagnostic.v1","status":"HANDOFF_REQUIRED","sourceOnlyPlan":True,"currentStateOnly":True,"historicalFailingOperandIdentified":False,"originalImportOutcome":"FAILED_DO_NOT_RETRY_OPEN","originalImportConsumed":True,"originalProtectedPostflight":False,"assignedNativeUUID":None,"payloadAcceptance":False,"GUIAdmissionForImport":False,"Open":0,"Add":0,"closeActions":0,"AXActions":0,"keyboardEvents":0,"captureCalls":0,"Run":0,"NotesCalls":0,"NotebookActions":0,"TCCChanges":0,"controllerFilesystemWrites":0,"foreignSignals":0,"automaticRetry":False,"automaticSuccessor":False,"UIReadsStarted":False,"optionalAXErrors":[],"ownedProbeRows":probe_rows,"metadataChildReturn":None,"providerNaturalTerminalRequired":True}
def compact(value):return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("utf-8")
def emit(value):
 global output_bytes
 raw=compact(value)+b"\n"
 assert output_bytes+len(raw)<=32768,"Returned metadata exceeds original32KiB cap"
 output_bytes+=len(raw);sys.stdout.write(raw.decode("utf-8"));sys.stdout.flush()
def diagnostic_error(exc):
 frames=[];tb=exc.__traceback__
 while tb is not None:
  frames.append({"file":Path(tb.tb_frame.f_code.co_filename).name[:96],"function":tb.tb_frame.f_code.co_name[:64],"line":tb.tb_lineno})
  tb=tb.tb_next
 out={"type":type(exc).__name__,"stage":stage,"frames":frames[-8:],"localsIncluded":False}
 if isinstance(exc,AssertionError) and exc.args:
  arg=exc.args[0]
  if isinstance(arg,dict):
   for k in ("AXError","attribute","function","unexpectedDirectChildCount"):
    if k in arg and isinstance(arg[k],(str,int,bool)):out[k]=arg[k] if isinstance(arg[k],(int,bool)) else arg[k][:96]
  elif isinstance(arg,str):out["message"]=arg[:240]
 elif isinstance(exc,OSError):out["errno"]=exc.errno
 return out
def remaining(active=False):
 assert whole_end is not None,"Admission not established"
 value=min((active_end if active else whole_end)-time.time(),(active_mono if active else whole_mono)-time.monotonic())
 assert value>0,"Fixed deadline exhausted"
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert rss<=PLAN["ownRAMBytes"],"Own RSS ceiling exceeded"
 return value

class BSDInfo(ctypes.Structure):
 _fields_=[(n,ctypes.c_uint32) for n in ("flags","status","xstatus","pid","ppid","uid","gid","ruid","rgid","svuid","svgid","reserved")]+[("comm",ctypes.c_char*16),("name",ctypes.c_char*32)]+[(n,ctypes.c_uint32) for n in ("nfiles","pgid","jobc","tty","tty_pgid")]+[("nice",ctypes.c_int32),("start_sec",ctypes.c_uint64),("start_usec",ctypes.c_uint64)]
assert ctypes.sizeof(ctypes.c_int)==4 and ctypes.sizeof(BSDInfo)==136 and BSDInfo.pid.offset==12 and BSDInfo.pgid.offset==100 and BSDInfo.start_sec.offset==120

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

def recorded_kernel_presence(pids,groups,allowance,deadline):
 start=time.monotonic();limit=start+min(allowance,deadline-time.time())
 def check():
  assert time.time()<deadline and time.monotonic()<limit,"Recorded-scope kernel observation exceeded original allowance"
 check()
 assert ctypes.sizeof(ProcBSDInfo)==136 and ProcBSDInfo.pid.offset==12 and ProcBSDInfo.pgid.offset==100 and ProcBSDInfo.start_sec.offset==120
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_listpids.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];lib.proc_listpids.restype=ctypes.c_int
 proof={"method":"LIBPROC_EXACT_RECORDED_PID_OR_PGRP","pidFlavor":3,"pidArgument":1,"groupType":2,"includesZombies":True,"groupBufferBytes":1024,"pidQueries":[],"groupQueries":[]}
 def query(pid):
  check();old=process_identity(pid);info=ProcBSDInfo();ctypes.set_errno(0)
  n=lib.proc_pidinfo(pid,3,1,ctypes.byref(info),136);err=ctypes.get_errno();check()
  evidence={"id":pid,"returnBytes":n,"errno":err,"originalIdentityAbsent":old is None}
  if n==0 and err==errno.ESRCH and old is None:return None,evidence
  assert n==136 and err==0 and info.pid==pid,"Invalid or unavailable PID observation"
  current={"pid":int(info.pid),"ppid":int(info.ppid),"pgid":int(info.pgid),"birth":[int(info.start_sec),int(info.start_usec)]}
  assert old is None or current==old,"PID identity raced during observation"
  return current,evidence
 me,self_proof=query(os.getpid());assert me and not self_proof["originalIdentityAbsent"] and me["pid"]==os.getpid() and me["pgid"]==os.getpgrp()
 proof["observerIdentityVerified"]=True
 rows=[]
 for pid in sorted(pids):
  assert type(pid) is int and pid>1
  current,evidence=query(pid);proof["pidQueries"].append(evidence)
  if current is not None:rows.append({"pid":pid,"ppid":current["ppid"],"pgid":current["pgid"],"executable":None})
 for pgid in sorted(groups):
  assert type(pgid) is int and pgid>1
  check();buf=(ctypes.c_int*256)();ctypes.set_errno(0)
  n=lib.proc_listpids(2,pgid,ctypes.byref(buf),1024);err=ctypes.get_errno();check()
  assert err==0 and 0<=n<1024 and n%4==0,"Invalid, unavailable or saturated group observation"
  members=list(buf[:n//4]);assert all(x>0 for x in members) and len(set(members))==len(members)
  proof["groupQueries"].append({"id":pgid,"returnBytes":n,"errno":err,"memberCount":len(members)})
  for pid in members:rows.append({"pid":pid,"ppid":None,"pgid":pgid,"executable":None})
 check();proof.update(complete=True,elapsedSeconds=time.monotonic()-start)
 return rows,proof


def stat_row(p,root=False):
 s=os.lstat(p)
 return {"mode":s.st_mode,"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"allocatedBytes":s.st_blocks*512,
         "directory":stat.S_ISDIR(s.st_mode),"regular":stat.S_ISREG(s.st_mode),"symlink":p.is_symlink(),
         "device":str(s.st_dev),"inode":str(s.st_ino),"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
def png_operand():
 p=E/"BEFORE-ADD.png"
 parents=[str(q) for q in p.parents if q.is_symlink()]
 row={"path":str(p),"contentRead":False,"symlinkAncestors":parents}
 if parents:
  row.update(lexists=None,exists=None,originalShotAbsentPredicate=None,inspectionSkipped=True)
  return row
 row.update(lexists=os.path.lexists(p),exists=p.exists(),originalShotAbsentPredicate=not p.exists())
 if row["lexists"]:
  s=os.lstat(p);row.update(mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,symlink=p.is_symlink(),regular=stat.S_ISREG(s.st_mode))
 return row
def budget():
 total=0;rows=[]
 report={"atUTC":now(),"columns":["root","name","isDirectory","isRegular","symlink","uid","gid","nlink","mode","allocatedBytes"],"rows":rows,"allOriginalShapePredicates":False}
 result["lastBudget"]=report
 for root in (Q,E):
  rs=os.lstat(root)
  row=[root.name,".",stat.S_ISDIR(rs.st_mode),stat.S_ISREG(rs.st_mode),root.is_symlink(),rs.st_uid,rs.st_gid,rs.st_nlink,rs.st_mode,rs.st_blocks*512]
  rows.append(row)
  assert stat.S_ISDIR(rs.st_mode) and not root.is_symlink() and (rs.st_uid,rs.st_gid)==(501,20)
  total+=rs.st_blocks*512
  for p in sorted(root.iterdir()):
   remaining(True)
   assert len(rows)<128,"Bounded metadata row cap exceeded"
   s=os.lstat(p)
   rows.append([root.name,p.name,stat.S_ISDIR(s.st_mode),stat.S_ISREG(s.st_mode),p.is_symlink(),s.st_uid,s.st_gid,s.st_nlink,s.st_mode,s.st_blocks*512])
   assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and (s.st_uid,s.st_gid)==(501,20)
   total+=s.st_blocks*512
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 report.update(allocatedBytes=total,peakSelfPlusMaxChildRSSBytes=rss,remainingOperationSeconds=remaining(True),
               allocationFits=total<=MAX_BYTES,RSSFits=rss<=MAX_RSS)
 assert total<=MAX_BYTES and rss<=MAX_RSS and remaining(True)>1,{"allocatedBytes":total,"rss":rss}
 report["allOriginalShapePredicates"]=True
 result["budgetCheckCount"]=result.get("budgetCheckCount",0)+1
 return report

def read_raw(path,limit):
    p=Path(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)

_original_read_raw=read_raw
def read_raw(path,limit):
 p=Path(path)
 row={"path":str(p),"symlinkAncestors":[str(q) for q in (p,*p.parents) if q.is_symlink()]}
 result["currentFileGuard"]=row
 if os.path.lexists(p):row.update(stat_row(p))
 return _original_read_raw(path,limit)

def signed_input():
 b=read_raw(Q/PLAN["signedFilename"],PLAN["signedBytes"])
 assert len(b)==PLAN["signedBytes"] and hashlib.sha256(b).hexdigest()==SIGNED and b[:4]==b"AEA1"
 m=read_raw(Q/"EXACT-FILE-SIGNING.json",16384);assert hashlib.sha256(m).hexdigest()==PLAN["signingManifestSHA256"]
 x=json.loads(m)
 assert x["schemaVersion"]=="1.4" and x["signedArtifactSha256"]==SIGNED and x["signedByteSize"]==PLAN["signedBytes"]
 assert x["sourceSha256"]==PLAN["sourceSHA256"] and x["unsignedPlistSha256"]==PLAN["unsignedSHA256"] and x["unsignedByteSize"]==PLAN["unsignedBytes"]
 assert x["nativeActionCount"]==41 and x["shortcutName"]==NAME and x["signedFile"]==PLAN["signedFilename"] and x["verificationTier"]=="AEA1_HEADER_PASS"
 return {"signedSHA256":SIGNED,"bytes":len(b),"manifestSHA256":PLAN["signingManifestSHA256"]}


def source_bindings():
 rows=[]
 for item in PLAN["frozenFiles"]:
  remaining(True);p=Path(item["path"])
  parents=[str(q) for q in (p,*p.parents) if q.is_symlink()]
  result["currentFileGuard"]={"path":str(p),"symlinkAncestors":parents}
  if os.path.lexists(p):result["currentFileGuard"].update(stat_row(p))
  b=read_raw(p,131072)
  actual={"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
  result["currentFileGuard"].update(actual)
  assert not parents and len(b)==item["bytes"] and actual["sha256"]==item["sha256"],"Frozen source/receipt differs"
  rows.append(actual)
 original=json.loads(read_raw(Q/"PLAN.import.json",131072))
 assert original["phase"]=="p69-carrier-import-03" and original["name"]==NAME and original["signedSHA256"]==SIGNED
 assert original["controlRoot"]==str(Q) and original["evidenceRoot"]==str(E)
 prior=json.loads(read_raw(E/"OBSERVE-RESULT.json",131072))
 assert prior["outcome"]=="FAILED_DO_NOT_RETRY_OPEN" and prior["openDispatchAttempts"]==1 and prior["addDispatchAttempts"]==0
 assert prior["protectedPreservationVerified"] is False
 result["priorFailureVerified"]=True
 sign=signed_input()
 # The original bounded input/journal/plan checks read only their exact known paths.
 for name,item in original["originalInputFiles"].items():
  p=Path(original["inputRoot"])/name;b=read_raw(p,131072)
  assert len(b)==item["bytes"] and hashlib.sha256(b).hexdigest()==item["sha256"],"Original fixture changed"
  rows.append({"path":str(p),"bytes":len(b),"sha256":item["sha256"]})
 journal=Path(original["canonicalJournal"])
 assert journal.is_dir() and not journal.is_symlink() and sorted(p.name for p in journal.iterdir())==sorted(original["priorJournalFiles"])
 for name,item in original["priorJournalFiles"].items():
  b=read_raw(journal/name,131072)
  assert len(b)==item["bytes"] and hashlib.sha256(b).hexdigest()==item["sha256"],"Original journal changed"
  rows.append({"path":str(journal/name),"bytes":len(b),"sha256":item["sha256"]})
 for item in original["preservedOperationPlans"]:
  b=read_raw(item["path"],131072)
  assert hashlib.sha256(b).hexdigest()==item["sha256"]
  if "bytes" in item:assert len(b)==item["bytes"]
  rows.append({"path":item["path"],"bytes":len(b),"sha256":item["sha256"]})
 root=Path(original["inputRoot"])
 assert sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())==sorted(original["originalInputFiles"])
 # No ledger acquisition, content query, or protected-state acceptance is inferred.
 return {"fileCount":len(rows),"bindingSHA256":hashlib.sha256(compact(rows)).hexdigest(),"signed":sign}

def stop_local(p):
 # Identical original cleanup scope: only our live Popen child and its private group.
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  result.setdefault("ownCleanupSignals",[]).append({"pid":p.pid,"pgid":p.pid,"signal":int(sig),"atUTC":now()})
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,whole_end-time.time())))
  except subprocess.TimeoutExpired:pass

def md(args,t=4):
 global captured_bytes
 timeout=min(t,remaining(True)-1);assert timeout>0
 probe_end=time.monotonic()+timeout
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 probes.append(p)
 row={"pid":p.pid,"pgid":p.pid,"atUTC":now(),"command":Path(args[0]).name,"timeoutSeconds":timeout,"naturalTerminal":False}
 probe_rows.append(row)
 emit({"phase":"PREVIEW_DIAGNOSTIC_PROBE_ENTRY","probe":dict(row)})
 try:
  row["identity"]=process_identity(p.pid)
  if row["identity"] is not None:assert row["identity"]["pid"]==row["identity"]["pgid"]==p.pid
  allowance=probe_end-time.monotonic();assert allowance>0
  out,err=p.communicate(timeout=allowance)
  row.update(returncode=p.returncode,stdoutBytes=len(out),stderrBytes=len(err),stdoutSHA256=hashlib.sha256(out).hexdigest(),stderrSHA256=hashlib.sha256(err).hexdigest(),complete=True,naturalTerminal=True)
  cap=1048576 if args[:2]==["/bin/ps","-axo"] else 262144
  captured_bytes+=len(out)+len(err)
  assert p.returncode==0 and len(out)+len(err)<=cap and captured_bytes<=1048576,"Original complete-output bound failed"
  budget()
  return out.decode("utf-8","strict")
 finally:
  if p.poll() is None:stop_local(p)
  row.update(finishedAtUTC=now(),returncode=p.poll(),terminalObserved=p.poll() is not None)
  for stream in (p.stdout,p.stderr):
   if stream is not None:stream.close()

def live_guard():
 pressure=int(md(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
 total=int(md(["/usr/sbin/sysctl","-n","hw.memsize"]))
 q=md(["/usr/bin/memory_pressure","-Q"]);mt=re.search(r"free percentage:\s*(\d+)%",q);assert mt
 available=total*int(mt.group(1))//100;free=shutil.disk_usage("/System/Volumes/Data").free
 need_disk=PLAN["osDiskReserveBytes"]+AD["peerFutureNewDiskBytes"]+MAX_BYTES
 need_ram=PLAN["osRAMReserveBytes"]+AD["peerFutureRAMBytes"]+MAX_RSS
 row={"atUTC":now(),"pressure":pressure,"freeDiskBytes":free,"requiredDiskBytes":need_disk,"availableRAMBytes":available,"requiredRAMBytes":need_ram,
      "pressurePredicate":pressure==1,"diskPredicate":free>=need_disk,"RAMPredicate":available>=need_ram}
 result["lastLiveGuard"]=row
 assert pressure==1 and free>=need_disk and available>=need_ram,"Original live guard refused"
 return row

def producer_guard():
 raw=md(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="],3)
 assert raw.endswith("\n"),"Incomplete process row"
 rows=[]
 for line in raw.splitlines():
  x=line.strip().split(None,4);assert len(x)==5 and all(v.isdigit() for v in x[:4])
  rows.append({"pid":int(x[0]),"ppid":int(x[1]),"pgid":int(x[2]),"rss":int(x[3])*1024,"comm":x[4]})
 owned={os.getpid(),*(p.pid for p in probes)}
 changed=True
 while changed:
  more={x["pid"] for x in rows if x["ppid"] in owned or x["pgid"] in owned}
  changed=not more.issubset(owned);owned.update(more)
 rss=sum(x["rss"] for x in rows if x["pid"] in owned)
 veto=[{"pid":x["pid"],"ppid":x["ppid"],"pgid":x["pgid"],"rssBytes":x["rss"],"basename":Path(x["comm"]).name} for x in rows if x["pid"] not in owned and any(k in x["comm"].lower() for k in PLAN["producerVeto"])]
 summary={"atUTC":now(),"rowCount":len(rows),"complete":True,"stdoutBytes":len(raw.encode("utf-8")),"stdoutSHA256":hashlib.sha256(raw.encode("utf-8")).hexdigest(),"ownedRSSBytes":rss,"originalVetoMatches":veto}
 result["lastProducerGuard"]=summary
 assert rss<=MAX_RSS and not veto,"Original producer/RSS guard refused"
 return summary

CG="ObjC.import('AppKit');ObjC.import('CoreGraphics');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));var qa=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0');JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),qaAppCount:Number(qa.count),windows:a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName||'',name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"

def cg():
 return json.loads(md(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG],3))
def cg_operands(state,w):
 matches=[v for v in state["windows"] if v["number"]==w["number"] and v["pid"]==w["pid"] and v["bounds"]==w["bounds"] and v["onScreen"]]
 def intersects(a,b):
  return max(a["X"],b["X"])<min(a["X"]+a["Width"],b["X"]+b["Width"]) and max(a["Y"],b["Y"])<min(a["Y"]+a["Height"],b["Y"]+b["Height"])
 blockers=[v for v in state["windows"] if v["onScreen"] and v["name"]=="Force Quit Applications" and intersects(v["bounds"],w["bounds"])]
 return {"atUTC":now(),"targetWindow":w,"exactCGMatchCount":len(matches),"exactCGMatchPredicate":len(matches)==1,
         "frontmostPID":state["frontmostPID"],"frontmostPredicate":state["frontmostPID"]==w["pid"],
         "qaAppCount":state["qaAppCount"],"QAAbsentPredicate":state["qaAppCount"]==0,
         "overlappingForceQuitWindows":[v["number"] for v in blockers],"overlapPredicate":not blockers,
         "originalCombinedCGPredicate":len(matches)==1 and state["frontmostPID"]==w["pid"] and state["qaAppCount"]==0 and not blockers}

def axleft():return min(remaining(True)-1,ax_end-time.monotonic())
def optional_error(exc,where,attribute=None):
 item=diagnostic_error(exc);item.update(where=where,attribute=attribute)
 errors=result["optionalAXErrors"]
 result["optionalAXErrorCount"]=result.get("optionalAXErrorCount",0)+1
 key=hashlib.sha256(compact(item)).hexdigest()
 for old in errors:
  if old["errorSHA256"]==key:
   old["count"]+=1;return
 assert len(errors)<32,"Bounded distinct AX diagnostic error cap exceeded"
 item.update(errorSHA256=key,count=1);errors.append(item)
def optional(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError as exc:optional_error(exc,"optional",key);return None
def target(ax,w):
 app=ax.application(w["pid"]);wins=[]
 for win in ax.array(app,"AXWindows"):
  try:
   if ax.geometry(win)==w["bounds"]:wins.append(win)
  except AssertionError as exc:optional_error(exc,"target.geometry")
 result["AXWindowGeometryMatchCount"]=len(wins)
 assert len(wins)==1,"Original unique AX geometry predicate refused"
 return app,wins[0]
def scan(ax,node,rows=None,nodes=None,depth=0):
 if rows is None:rows=[];nodes=[]
 result["AXTraversalPosition"]={"rowsBefore":len(rows),"depth":depth}
 assert len(rows)<320 and depth<=12
 role=ax.text(node,"AXRole")
 row={"role":role,"title":optional(ax,node,"AXTitle"),"description":optional(ax,node,"AXDescription")}
 if role in ("AXStaticText","AXTextField","AXTextArea","AXButton"):row["value"]=optional(ax,node,"AXValue")
 try:row["bounds"]=ax.geometry(node)
 except AssertionError as exc:optional_error(exc,"scan.geometry")
 rows.append(row);nodes.append(node)
 if depth<12:
  try:xs=ax.array(node,"AXChildren")
  except AssertionError as exc:optional_error(exc,"scan.children","AXChildren");xs=[]
  for x in xs:scan(ax,x,rows,nodes,depth+1)
 return rows,nodes
def texts(rows):return [r[k] for r in rows for k in ["title","description","value"] if r.get(k)]

def ui_read():
 global ax_end,stage
 stage="current PID identity";before=identity(79088,True);result["targetBefore"]=before
 assert before["status"]=="PRESENT" and before["uid"]==PLAN["targetUID"] and before["gid"]==PLAN["targetGID"] and before["birth"]==PLAN["targetBirth"] and before["path"]==PLAN["targetProcessPath"],"Recorded provisional target identity differs or is absent"
 stage="current provisional CG address";state=cg()
 candidates=[w for w in state["windows"] if w["number"]==PLAN["targetWindowNumber"]]
 result["CGDiscovery"]={"atUTC":now(),"frontmostPID":state["frontmostPID"],"qaAppCount":state["qaAppCount"],
                        "targetCandidates":[{k:w[k] for k in ("number","pid","owner","layer","bounds","onScreen")} for w in candidates],"candidateCount":len(candidates),
                        "addressOnly":True,"carrierIdentityEstablished":False,"requestedWindowNumber":PLAN["targetWindowNumber"],"fallbackWindowAllowed":False}
 assert len(candidates)==1,"Recorded provisional window is absent or ambiguous; no fallback window"
 w=candidates[0]
 address={"PIDPredicate":w["pid"]==PLAN["targetPID"],"ownerPredicate":w["owner"]=="Shortcuts",
          "boundsPredicate":w["bounds"]==PLAN["targetBounds"],"onScreenPredicate":w["onScreen"] is True,"layerPredicate":w["layer"]==0}
 result["provisionalAddressPredicates"]=address
 assert all(address.values()),"Recorded provisional window tuple changed; no fallback window"
 ops=cg_operands(state,w);result["CGBefore"]=ops
 assert ops["exactCGMatchPredicate"] and ops["frontmostPredicate"] and ops["QAAbsentPredicate"] and ops["overlapPredicate"],"Original current CG predicate refused"
 stage="current AX read";ax_end=time.monotonic()+8
 with NativeAX(axleft) as ax:
  app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
  assert len(rows)<320,"Strict returned traversal node cap"
  adds=[(r,n) for r,n in zip(rows,nodes) if r["role"]=="AXButton" and "Add Shortcut" in [r.get("title"),r.get("description"),r.get("value")]]
  headings=[r for r in rows if r["role"]=="AXHeading" and NAME in [r.get("title"),r.get("description"),r.get("value")]]
  replacements=[r for r in rows if any("Replace Shortcut" in str(r.get(k) or "") for k in ("title","description","value"))]
  enabled=[]
  for r,n in adds:enabled.append(ax.boolean(n,"AXEnabled"))
  root_subrole=optional(ax,win,"AXSubrole")
  result["AXOperands"]={"nodeCount":len(rows),"exactCarrierPresent":NAME in ts,"exactHeadingCount":len(headings),"addButtonCount":len(adds),"addEnabled":enabled,
                        "replaceRowCount":len(replacements),"replaceAbsent":not any("Replace Shortcut" in t for t in ts),
                        "rootRole":rows[0]["role"],"rootSubrole":root_subrole,
                        "securityRolesPresent":sorted({r["role"] for r in rows if r["role"] in ("AXSheet","AXDialog","AXSystemDialog")}),
                        "originalCarrierAddReplacePredicate":NAME in ts and len(adds)==1 and not any("Replace Shortcut" in t for t in ts),
                        "singleAddEnabledPredicate":len(enabled)==1 and enabled[0] is True,
                        "allTextReturned":False,"unrelatedAXTextPublished":False,"optionalReadErrorCount":result.get("optionalAXErrorCount",0),"optionalErrorGroups":len(result["optionalAXErrors"])}
  assert NAME in ts and len(adds)==1 and not any("Replace Shortcut" in t for t in ts),"Original carrier/Add/Replace predicate refused"
 stage="current CG continuity";after=cg();result["CGAfter"]=cg_operands(after,w)
 assert result["CGAfter"]["originalCombinedCGPredicate"],"Current CG tuple changed"
 final=identity(79088);result["targetAfter"]=final
 assert same_identity(before,final),"Current target identity changed"
 # These are observations, never a new Add clock or a payload acceptance.
 result["status"]="CURRENT_PREVIEW_OBSERVED"

try:
 assert sys.platform=="darwin" and os.getuid()==os.geteuid()==0 and socket.gethostname()==PLAN["hostname"],"Host/caller mismatch"
 assert PLAN["phase"]=="p69-existing-preview-diagnostic-02" and PLAN["targetPID"]==79088 and PLAN["targetWindowNumber"]==6092 and PLAN["targetProvisionalObservationOnly"] is True
 assert AD["schema"]=="NotebookP69ExistingPreviewDiagnosticAdmission.v1" and AD["authorized"] is True
 assert AD["phase"]==PLAN["phase"] and isinstance(AD["rootAuthority"],str) and AD["rootAuthority"]
 assert AD["planCanonicalSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
 assert AD["currentPeerCompatibility"] and AD["noOtherP2MacPhase"] is True and AD["readOnlyExistingPreview"] is True
 assert type(AD["peerFutureRAMBytes"]) is int and type(AD["peerFutureNewDiskBytes"]) is int
 assert AD["peerFutureRAMBytes"]>=536870912 and AD["peerFutureNewDiskBytes"]>=536870912
 parse=lambda s:datetime.datetime.fromisoformat(s).timestamp()
 created=parse(AD["createdAtUTC"]);start=parse(AD["startByUTC"]);active_end=parse(AD["operationDeadlineUTC"]);whole_end=parse(AD["absoluteDeadlineUTC"])
 assert abs(start-created-10)<.001 and abs(active_end-created-40)<.001 and abs(whole_end-created-60)<.001
 at=time.time();assert created<=at<=start and whole_end-at>0,"Original startBy expired"
 whole_mono=time.monotonic()+whole_end-at;active_mono=time.monotonic()+active_end-at
 assert (PLAN["wholeSeconds"],PLAN["activeSeconds"],PLAN["closureSeconds"],MAX_RSS,MAX_BYTES)==(60,40,20,268435456,33554432)
 assert PLAN["maximumOutputBytes"]==32768 and PLAN["maximumAXSeconds"]==8
 assert hashlib.sha256(AX_SOURCE.encode()).hexdigest()==PLAN["readOnlyAXSHA256"]
 exec(compile(AX_SOURCE,"READONLY-AX.py","exec"),globals())
 lib=ctypes.CDLL("/usr/lib/libproc.dylib",use_errno=True)
 lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 lib.proc_pidpath.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32];lib.proc_pidpath.restype=ctypes.c_int
 if os.getpgrp()!=os.getpid():os.setsid()
 actor=identity(os.getpid());assert actor["pid"]==actor["pgid"] and actor["uid"]==0
 result.update(actor=actor,admission=AD,executedSourceSHA256=hashlib.sha256(ACTUAL_SOURCE.encode()).hexdigest())
 emit({"phase":"EXISTING_PREVIEW_DIAGNOSTIC_ENTRY","atUTC":now(),"identity":actor,"admission":AD})
 stage="original screenshot absence operand";result["beforeAddPNG"]=png_operand()
 stage="original source/ownership guards";first_metadata=budget();result["metadataBeforeSHA256"]=hashlib.sha256(compact(first_metadata["rows"])).hexdigest()
 first_files=source_bindings();result["sourceBefore"]=first_files;source_ready=True
 stage="original Aqua caller";aqua=md(PRE+["/bin/launchctl","managername"]).strip();result["AquaManagerName"]=aqua;assert aqua=="Aqua"
 stage="original live capacity";result["resourcesBefore"]=live_guard()
 stage="original producer veto";result["producersBefore"]=producer_guard()
 remaining(True);result["UIReadsStarted"]=True;ui_read()
 stage="source continuity";final_files=source_bindings();result["sourceAfter"]=final_files;assert final_files==first_files,"Frozen source/receipt continuity failed"
 last=budget();result["metadataAfterSHA256"]=hashlib.sha256(compact(last["rows"])).hexdigest()
 assert result["metadataAfterSHA256"]==result["metadataBeforeSHA256"],"Original Q/E shape changed during read"
 result["beforeAddPNGAfter"]=png_operand();assert result["beforeAddPNGAfter"]==result["beforeAddPNG"],"Original PNG existence operand changed"
 stage="original final live capacity";result["resourcesAfter"]=live_guard()
 stage="original final producer veto";result["producersAfter"]=producer_guard()
 remaining(True)
except BaseException as exc:
 result["error"]=diagnostic_error(exc);result["status"]="CURRENT_GUARD_OR_READ_REFUSED"
finally:
 if whole_end is not None and whole_mono is not None:
  try:
   for p in probes:
    if p.poll() is None:stop_local(p)
   checks=[]
   for i in range(2):
    remaining()
    if i:
     assert remaining()>.25;time.sleep(.25)
    rows,proof=recorded_kernel_presence({p.pid for p in probes},{p.pid for p in probes},min(4,remaining()),whole_end)
    checks.append({"atUTC":now(),"remainingRecordedOwnedRows":rows,"kernel":proof})
   complete=all(p.poll() is not None for p in probes) and len(checks)==2 and all(not x["remainingRecordedOwnedRows"] for x in checks)
   result["metadataChildReturn"]={"status":"RECORDED_METADATA_CHILDREN_RETURNED" if complete else "HANDOFF_REQUIRED","checks":checks,"providerNaturalTerminalStillRequired":True,"globalClosure":False}
   remaining()
  except BaseException as exc:result["closureError"]=diagnostic_error(exc)
 result["finishedAtUTC"]=now();result["capturedMetadataBytes"]=captured_bytes
 result["sourceGuardPassedBeforeUI"]=source_ready
 result["originalProtectedPostflight"]=False
 result["noHistoricalOperandConclusion"]=True
 result["readOnlyDiagnosticCompleted"]=result["status"]=="CURRENT_PREVIEW_OBSERVED"
 result["naturalProviderTerminalStillRequired"]=True
 terminal={"phase":"EXISTING_PREVIEW_DIAGNOSTIC_TERMINAL","result":result}
 if output_bytes+len(compact(terminal))+1>32768:
  digest=hashlib.sha256(compact(terminal)).hexdigest()
  terminal={"phase":"EXISTING_PREVIEW_DIAGNOSTIC_TERMINAL","result":{"schema":result["schema"],"status":"HANDOFF_REQUIRED","error":{"type":"ReturnedMetadataCap","bytes":len(compact(terminal)),"sha256":digest},"recordedProbePIDs":[p.pid for p in probes],"outputComplete":False,"originalImportUnchanged":True,"payloadAcceptance":False,"naturalProviderTerminalStillRequired":True}}
  result["status"]="HANDOFF_REQUIRED"
 emit(terminal)
ok=result["status"]=="CURRENT_PREVIEW_OBSERVED" and (result.get("metadataChildReturn") or {}).get("status")=="RECORDED_METADATA_CHILDREN_RETURNED" and "closureError" not in result
sys.exit(0 if ok else 1)
