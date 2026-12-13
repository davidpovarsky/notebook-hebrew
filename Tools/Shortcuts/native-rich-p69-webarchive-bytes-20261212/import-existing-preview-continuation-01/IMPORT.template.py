"""P69 exact signed import only. Original public-AX/Aqua operations; no Shortcut run."""
import pathlib,json,hashlib,datetime,time,os,sys,subprocess,signal,socket,resource,ctypes as C,base64,plistlib,fcntl,re,stat
from pathlib import Path
Q=Path(__file__).parent
PLAN=json.loads((Q/"PLAN.import.json").read_text())
E=Path(PLAN["evidenceRoot"]);NAME=PLAN["name"];PHASE=PLAN["phase"];SIGNED=PLAN["signedSHA256"]
MAX_BYTES=PLAN["ownMaxNewDiskBytes"];MAX_RSS=PLAN["ownMaxRSSBytes"]
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
MODE=sys.argv[1];assert MODE in ("observe","add")
reviewedImageSHA256=sys.argv[2] if len(sys.argv)==3 else None
assert len(sys.argv) in (2,3) and (MODE=="add")==bool(reviewedImageSHA256)
assert socket.gethostname()==PLAN["hostname"] and os.getuid()==0
assert str(Q)==PLAN["controlRoot"] and E.is_dir() and not E.is_symlink() and E.stat().st_uid==501
auth=json.loads((Q/"ADMISSION.actual.json").read_text())
assert auth["rootAllocationConfirmed"] is True and auth["owner"]==PLAN["owner"] and auth["phase"]==PHASE and auth["exclusiveNativeGUI"] is True
assert auth["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
assert auth["rootAdmissionReference"] and auth["peerJoinReference"]
assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==PLAN["operatorSHA256"]
deadline=datetime.datetime.fromisoformat(auth["operationDeadlineUTC"])
whole_deadline=datetime.datetime.fromisoformat(auth["absoluteDeadlineUTC"])
assert (whole_deadline-datetime.datetime.fromisoformat(auth["createdAtUTC"])).total_seconds()==60 and (whole_deadline-deadline).total_seconds()==20
children=[];counter=0

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}

def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def budget():
 total=0
 for root in (Q,E):
  rs=os.lstat(root);assert stat.S_ISDIR(rs.st_mode) and not root.is_symlink() and (rs.st_uid,rs.st_gid)==(501,20)
  total+=rs.st_blocks*512
  for p in root.iterdir():
   s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and (s.st_uid,s.st_gid)==(501,20)
   total+=s.st_blocks*512
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert total<=MAX_BYTES and rss<=MAX_RSS and left()>1,{"allocatedBytes":total,"rss":rss,"left":left()}
 return {"allocatedBytes":total,"peakSelfPlusMaxChildRSSBytes":rss,"remainingOperationSeconds":left()}

def call(argv,limit=3):
 global counter
 timeout=min(limit,left()-1);assert timeout>0;counter+=1
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 children.append(p.pid);save(MODE+'-CHILD-%02d.json'%counter,{'atUTC':now(),'pid':p.pid,'pgid':p.pid,'argv':argv,'timeout':timeout})
 try:o,e=p.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise RuntimeError({'ownHelper':p.pid,'timeout':timeout,'exit':p.returncode})
 assert p.returncode==0,{'ownHelper':p.pid,'exit':p.returncode,'stderr':e[:2000]}
 budget();return o

def jxa(c,limit=3):return json.loads(call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',c],limit))

def native(name=NAME):
 return jxa("var a=Application('Shortcuts Events').shortcuts.whose({name:{_equals:"+json.dumps(name)+"}})();JSON.stringify(a.map(function(s){return {id:s.id(),name:s.name(),actionCount:s.actionCount()};}));",4)

def old_shortcuts():return {n:native(n) for n in PLAN["protectedShortcutNames"]}

CG="ObjC.import('AppKit');ObjC.import('CoreGraphics');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));var qa=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0');JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),qaAppCount:Number(qa.count),windows:a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName||'',name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"
def cg():return jxa(CG)

def process_identity(pid):
 assert call(['/bin/ps','-p',str(pid),'-o','uid=,comm=']).strip().split(None,1)==['501','/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts']

def shot(n,w):
 p=E/n;assert not p.exists();call(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(p)],3)
 assert p.is_file() and not p.is_symlink()
 return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}

ax_path=Q/"NATIVE-AX-ORIGINAL.py"
assert sha(ax_path)==PLAN["AXPrefixSHA256"]
exec(ax_path.read_text())
local_end=time.monotonic()+8
def axleft():return min(left()-1,local_end-time.monotonic())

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

def exact_window(w):
 state=cg();matches=[v for v in state['windows'] if v['number']==w['number'] and v['pid']==w['pid'] and v['bounds']==w['bounds'] and v['onScreen']]
 assert len(matches)==1 and state['frontmostPID']==w['pid'] and state['qaAppCount']==0
 def intersects(a,b):
  return max(a['X'],b['X'])<min(a['X']+a['Width'],b['X']+b['Width']) and max(a['Y'],b['Y'])<min(a['Y']+a['Height'],b['Y']+b['Height'])
 blockers=[v for v in state['windows'] if v['onScreen'] and v['name']=='Force Quit Applications' and intersects(v['bounds'],w['bounds'])]
 assert not blockers,{'actualTargetOverlap':blockers}
 return state

B=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7")
ledger=Path(PLAN["ledgerLock"]).parent
managed=Path("/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes")
plan=PLAN["protectedExistingCohort"]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():
    out={}
    for n,expected in plan["protectedState"].items():
        p=ledger/n;assert not p.is_symlink() and h(p)==expected,n;out[n]=expected
    current=[]
    for p in sorted(managed.rglob("*")):
        assert not p.is_symlink(),str(p)
        if p.is_file():current.append({"name":str(p.relative_to(managed)),"bytes":p.stat().st_size,"sha256":h(p)})
    assert current==plan["managedFiles"],"Managed files changed"
    for v in plan["protectedLocalFiles"]:
        p=B/"library"
        for part in pathlib.PurePosixPath(v["name"]).parts:p=p/part;assert not p.is_symlink()
        assert p.stat().st_size==v["bytes"] and h(p)==v["sha256"]
    assert all(not os.path.lexists(ledger/n) for n in ["pending.json","entry-window.json"])
    pre=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1"]
    pref=plistlib.loads(call(pre+["/usr/bin/defaults","export","com.davidpovarsky.NotebookHebrew.QA.d2f85ca0","-"]).encode())
    config={"configuration":json.loads(pref["AppleNotesSync.configuration.v1"]),"direction":pref["AppleNotesSync.direction.v2"],"batchSize":pref["AppleNotesSync.batchSize.v2"]}
    assert config==plan["configuration"]
    return {"protectedState":out,"managedFiles":current,"protectedLocalFiles":plan["protectedLocalFiles"],"configuration":config}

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

def preservation():
 lock=Path(PLAN["ledgerLock"]);assert all(not p.is_symlink() for p in (lock,*lock.parents))
 fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  state=snapshot();assert state==PLAN["protectedSnapshotExpected"]
 finally:os.close(fd)
 original={}
 root=Path(PLAN["inputRoot"])
 for name,row in PLAN["originalInputFiles"].items():
  b=read_raw(root/name,131072);assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
  original[name]=row
 assert sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())==sorted(original)
 journal=Path(PLAN["canonicalJournal"]);assert journal.is_dir() and not journal.is_symlink()
 assert sorted(p.name for p in journal.iterdir())==sorted(PLAN["priorJournalFiles"])
 for name,row in PLAN["priorJournalFiles"].items():
  b=read_raw(journal/name,131072);assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 for row in PLAN["preservedOperationPlans"]:
  b=read_raw(row["path"],131072);assert hashlib.sha256(b).hexdigest()==row["sha256"]
  if "bytes" in row:assert len(b)==row["bytes"]
 return {"protectedSnapshot":state,"originalInputFiles":original,"priorJournalFiles":PLAN["priorJournalFiles"],"preservedOperationPlans":PLAN["preservedOperationPlans"]}
def signed_input():
 b=read_raw(Q/PLAN["signedFilename"],PLAN["signedBytes"])
 assert len(b)==PLAN["signedBytes"] and hashlib.sha256(b).hexdigest()==SIGNED and b[:4]==b"AEA1"
 m=read_raw(Q/"EXACT-FILE-SIGNING.json",16384);assert hashlib.sha256(m).hexdigest()==PLAN["signingManifestSHA256"]
 x=json.loads(m)
 assert x["schemaVersion"]=="1.4" and x["signedArtifactSha256"]==SIGNED and x["signedByteSize"]==PLAN["signedBytes"]
 assert x["sourceSha256"]==PLAN["sourceSHA256"] and x["unsignedPlistSha256"]==PLAN["unsignedSHA256"] and x["unsignedByteSize"]==PLAN["unsignedBytes"]
 assert x["nativeActionCount"]==41 and x["shortcutName"]==NAME and x["signedFile"]==PLAN["signedFilename"] and x["verificationTier"]=="AEA1_HEADER_PASS"
 return {"signedSHA256":SIGNED,"bytes":len(b),"manifestSHA256":PLAN["signingManifestSHA256"]}
def resources():
 pressure=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
 disk=int(call(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
 percent=int(re.search(r'free percentage:\s*(\d+)%',call(['/usr/bin/memory_pressure','-Q'])).group(1))
 physical=int(call(['/usr/sbin/sysctl','-n','hw.memsize']))
 requiredDisk=PLAN["osDiskReserveBytes"]+auth["peerFutureNewDiskBytes"]+MAX_BYTES
 requiredRAM=PLAN["osRAMReserveBytes"]+auth["peerFutureRAMBytes"]+MAX_RSS
 save(MODE+"-CAPACITY.json",{"atUTC":now(),"pressure":pressure,"freeDiskBytes":disk,"estimatedFreeRAMBytes":physical*percent//100,"requiredDiskBytes":requiredDisk,"requiredRAMBytes":requiredRAM})
 assert pressure==1 and disk>=requiredDisk and physical*percent//100>=requiredRAM
 return budget()


result={"schema":"NotebookP69ImportResult.v1","mode":MODE,"outcome":"FAILED","atUTC":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"name":NAME,"signedSHA256":SIGNED,"openDispatchAttempts":0,"addDispatchAttempts":0,"workflowRuns":0,"NotesCalls":0,"NotebookActions":0,"CopyCalls":0,"ViewCalls":0,"protectedPreservationVerified":False,"automaticRetry":False,"automaticSuccessor":False}
before=None;old_before=None
try:
 assert left()>1
 if MODE=="observe":
  assert not (E/"ENTRY.json").exists() and not (E/"OPEN-INTENT.json").exists() and not (E/"ADD-INTENT.json").exists()
  save("ENTRY.json",{"atUTC":now(),"phase":PHASE,"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"wholeDeadlineUTC":auth["absoluteDeadlineUTC"],"operationDeadlineUTC":auth["operationDeadlineUTC"],"wholeSeconds":60,"operationSeconds":40,"closureSeconds":20,"noWorkflowRun":True})
 else:
  ent=json.loads(read_raw(E/"ENTRY.json",16384));assert ent["wholeDeadlineUTC"]==auth["absoluteDeadlineUTC"] and ent["operationDeadlineUTC"]==auth["operationDeadlineUTC"]
  prior=json.loads(read_raw(E/"OBSERVE-PROVIDER-CLOSURE.json",65536))
  assert prior["outcome"]=="FULL_RECORDED_CHILD_RETURN" and prior["workerNaturalExit"]==0 and prior["independentPhysicalNaturalExit"]==0
  assert prior["payloadOutcome"]=="PREVIEW_READY_FOR_REVIEW" and not (E/"ADD-INTENT.json").exists()
 signed_before=signed_input()
 resources()
 with NativeAX(axleft):pass
 before=preservation();save(MODE+"-PROTECTED-BEFORE.json",before)
 old_before=old_shortcuts();save(MODE+"-OLD-SHORTCUTS-BEFORE.json",old_before)
 if MODE=="observe":
  assert native()==[],{"exactNewName":NAME}
  expected=PLAN["existingPreview"]
  assert sha(Path(PLAN["identityModulePath"]))==PLAN["identityModuleSHA256"]
  import importlib.util
  spec=importlib.util.spec_from_file_location("existing_preview_identity",PLAN["identityModulePath"]);ident=importlib.util.module_from_spec(spec);spec.loader.exec_module(ident)
  current=ident.process_identity(expected["pid"])
  assert current and all(current[k]==expected[k] for k in ("pid","pgid","birth")),{"existingPreviewIdentity":current}
  process_identity(expected["pid"])
  state=cg();assert state["qaAppCount"]==0
  candidates=[w for w in state["windows"] if w["number"]==expected["number"] and w["pid"]==expected["pid"] and w["bounds"]==expected["bounds"] and w["owner"]=="Shortcuts" and w["onScreen"] and w["layer"]==0]
  assert len(candidates)==1,{"exactExistingPreviewMatches":len(candidates)}
  w=candidates[0];process_identity(w["pid"]);exact_window(w);local_end=time.monotonic()+8
  save("EXISTING-PREVIEW-IDENTITY.json",{"atUTC":now(),"identity":current,"window":w,"predecessorResultSHA256":PLAN["existingPreview"]["resultSHA256"],"Open":0})
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   adds=[r for r in rows if r["role"]=="AXButton" and "Add Shortcut" in [r.get("title"),r.get("description"),r.get("value")]]
   assert NAME in ts and len(adds)==1 and not any("Replace Shortcut" in t for t in ts),{"text":ts,"addButtonCount":len(adds)}
  image=shot("BEFORE-ADD.png",w)
  obs={"atUTC":now(),"window":w,"AX":rows,"text":ts,"screenshot":image,"nativeNameCountBefore":0,"name":NAME,"signedSHA256":SIGNED,"maximumAddShortcut":1,"actionCountExpectedAfterAdd":41}
  save("IMPORT-OBSERVATION.json",obs)
  result.update(outcome="PREVIEW_READY_FOR_REVIEW",preview=obs,nativeImported=False)
 else:
  obs=json.loads(read_raw(E/"IMPORT-OBSERVATION.json",131072))
  assert reviewedImageSHA256==obs["screenshot"]["sha256"]==sha(E/"BEFORE-ADD.png")
  assert obs["name"]==NAME and obs["signedSHA256"]==SIGNED and obs["nativeNameCountBefore"]==0
  assert not (E/"ADD-INTENT.json").exists() and native()==[] and left()>=18
  w=obs["window"];exact_window(w);process_identity(w["pid"]);local_end=time.monotonic()+6
  with NativeAX(axleft) as ax:
   app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
   assert NAME in ts and ts==obs["text"] and not any("Replace Shortcut" in t for t in ts)
   buttons=[node for row,node in zip(rows,nodes) if row["role"]=="AXButton" and "Add Shortcut" in [row.get("title"),row.get("description"),row.get("value")]]
   assert len(buttons)==1
   save("ADD-INTENT.json",{"atUTC":now(),"reviewedImageSHA256":reviewedImageSHA256,"window":w,"nativeName":NAME,"signedSHA256":SIGNED,"maximumInputs":1})
   result["addDispatchAttempts"]=1
   err=press(ax,buttons[0]);save("ADD-ACTION-RESULT.json",{"atUTC":now(),"AXError":err,"noRetry":True});assert err==0
  found=[]
  for _ in range(8):
   found=native()
   if found:break
   time.sleep(min(.15,max(0,left()-2)))
  save("POST-ADD-IDENTITY-RAW.json",{"atUTC":now(),"rows":found,"signedSHA256":SIGNED})
  assert len(found)==1 and found[0]["name"]==NAME and found[0]["actionCount"]==41 and isinstance(found[0]["id"],str) and found[0]["id"]
  identity=found[0]
  save("NATIVE-IMPORTED-IDENTITY.json",{"atUTC":now(),"nativeShortcut":identity,"signedSHA256":SIGNED,"sourceSHA256":PLAN["sourceSHA256"],"unsignedSHA256":PLAN["unsignedSHA256"],"noWorkflowRun":True})
  result.update(outcome="IMPORTED_EXACT_NAME_AND_ACTION_COUNT",nativeShortcut=identity,nativeImported=True,nativeGraphAccepted=False,NotesExportAccepted=False,NotebookAcceptance=False)
 after=preservation();save(MODE+"-PROTECTED-AFTER.json",after)
 old_after=old_shortcuts();save(MODE+"-OLD-SHORTCUTS-AFTER.json",old_after)
 assert after==before and old_after==old_before and signed_input()==signed_before
 if MODE=="add":
  original=json.loads(read_raw(E/"observe-OLD-SHORTCUTS-BEFORE.json",65536));assert old_after==original
 result["protectedPreservationVerified"]=True
 result["originalInputsAndJournalUnchanged"]=True
 budget()
except BaseException as exc:
 result["error"]=type(exc).__name__+": "+str(exc)[:2000]
 if (E/"ADD-INTENT.json").exists():result["outcome"]="UNCERTAIN_DO_NOT_RETRY_ADD"
 else:result["outcome"]="FAILED_DO_NOT_RETRY_OPEN" if (E/"OPEN-INTENT.json").exists() else "REFUSED_BEFORE_OPEN"
finally:
 result.update(atUTC=now(),ownChildrenRecorded=children,remainingOperationSeconds=left())
 try:save(MODE.upper()+"-RESULT.json",result)
 except BaseException as exc:result["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
 print(json.dumps(result,ensure_ascii=False),flush=True)
ok=result["outcome"] in ("PREVIEW_READY_FOR_REVIEW","IMPORTED_EXACT_NAME_AND_ACTION_COUNT") and result["protectedPreservationVerified"] and "persistenceError" not in result
sys.exit(0 if ok else 1)
