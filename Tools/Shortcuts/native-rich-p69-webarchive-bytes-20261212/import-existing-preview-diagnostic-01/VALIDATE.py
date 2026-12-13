"""Offline source validation only. Parses sources; never imports or executes them."""
import ast,json,hashlib,pathlib
D=pathlib.Path(__file__).parent
w=(D/"READ.template.py").read_text();a=(D/"READONLY-AX.py").read_text()
p=json.loads((D/"PLAN.read.json").read_text());ad=json.loads((D/"ADMISSION.read.example.json").read_text())
proof=json.loads((D/"SOURCE-PROOF.json").read_text())
wt=ast.parse(w,"READ.template.py");at=ast.parse(a,"READONLY-AX.py")
for source in (w,a):compile(source,"static-only","exec")
names=("AXUIElementPerformAction","AXUIElementSetAttributeValue","CGEventCreateKeyboardEvent","CGEventSetFlags","CGEventKeyboardSetUnicodeString","CGEventPost","screencapture","/usr/bin/open")
checks={"pythonSyntax":True,"forbiddenActionSymbolsAbsent":all(s not in w+a for s in names),
 "noLocalsCapture":"f_locals" not in w+a,"falseAD":ad["authorized"] is False and ad["rootAuthority"] is None,
 "noOldWindowBinding":p["targetWindowNumber"] is None and p["targetBirth"] is None and "6084" not in w and "6047" not in w,
 "bounds":(p["wholeSeconds"],p["activeSeconds"],p["closureSeconds"],p["startBySeconds"],p["maximumAXSeconds"],p["maximumAXMessagingSeconds"],p["AXRowsMustRemainBelow"],p["maximumAXDepth"],p["maximumDirectChildren"],p["maximumOutputBytes"])==(60,40,20,10,8,1,320,12,64,32768),
 "sourceGatePrecedesUI":w.index('first_files=source_bindings()')<w.index('remaining(True);result["UIReadsStarted"]=True;ui_read()'),
 "originalShapeDirectoryAssertion":'assert stat.S_ISDIR(rs.st_mode) and not root.is_symlink() and (rs.st_uid,rs.st_gid)==(501,20)' in w,
 "originalShapeLeafAssertion":'assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and (s.st_uid,s.st_gid)==(501,20)' in w,
 "originalCarrierAssertion":'assert NAME in ts and len(adds)==1 and not any("Replace Shortcut" in t for t in ts)' in w,
 "pressureCapacityPredicates":'assert pressure==1 and free>=need_disk and available>=need_ram' in w,
 "producerPredicate":'assert rss<=MAX_RSS and not veto' in w,
 "sourcePostflightFalse":'result["originalProtectedPostflight"]=False' in w,
 "boundedTraceback":"frames[-8:]" in w,
 "AXErrorRecorded":"'AXError': code" in a,
 "readOnlySourceHash":hashlib.sha256(a.encode()).hexdigest()==p["readOnlyAXSHA256"]}
cls=next(x for x in at.body if isinstance(x,ast.ClassDef) and x.name=="NativeAX")
methods={x.name for x in cls.body if isinstance(x,ast.FunctionDef)}
checks["onlyAXReadMethods"]=methods=={"__init__","__enter__","__exit__","hold","string","limit","application","copy","text","boolean","array","geometry"}
calls=[x for x in ast.walk(wt) if isinstance(x,ast.Call)]
writes=[]
for call in calls:
 if isinstance(call.func,ast.Attribute) and call.func.attr in ("write_text","write_bytes","mkdir","makedirs","unlink","rename","replace","chmod","chown","flock"):
  writes.append(call.func.attr)
checks["noControllerFileWrites"]=not writes
checks["onlyReadonlyOSOpen"]=all(any(isinstance(n,ast.Attribute) and n.attr=="O_RDONLY" for n in ast.walk(call)) for call in calls if isinstance(call.func,ast.Attribute) and isinstance(call.func.value,ast.Name) and call.func.value.id=="os" and call.func.attr=="open")
assert all(checks.values()),checks
print(json.dumps({"schema":"NotebookP69ExistingPreviewStaticChecks.v1","checks":checks,"count":len(checks),"sourceExecuted":False,"hostOrUIRead":False},sort_keys=True))
