import datetime,hashlib,json,os,pathlib,re,resource,socket,stat,subprocess,sys,time
sys.dont_write_bytecode=True
start=time.monotonic();deadline=start+30
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
entryUTC=now()
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
B=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7")
prior=B/"notes-evidence/qa-managed-notes-pdf-open-1102-02"
E=B/"notes-evidence/pdf02-desktop-visibility-02"
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert h(prior/"PHYSICAL-CLOSURE.json")=="b969052e7a16ba8fd8a394ff915635b4255a35b808dd1e269faae3b9ede30d40"
assert h(prior/"LOCKED-AFTER-PHYSICAL.json")=="02fd46533c45c7e49a8728f703548c8d64b9a1197c8eb9680aeecd15cb9277dc"
failed=E.parent/"pdf02-desktop-visibility-01"
assert h(failed/"RESULT.json")=="f1c2e9c56105006cccc1282f38c03cc996a644557c2cd27e0b38a07f370d2a36"
assert h(failed/"PHYSICAL-CLOSURE.json")=="0831eb4e47c7bc3a6135979e48da63eb6ff6854ad897e7d851e8123a6eab677e"
assert not E.exists()and not E.is_symlink()
assert E.parent.is_dir()and not E.parent.is_symlink()and E.parent.stat().st_uid==501
children=[]
def run(argv,limit=3):
 assert deadline-time.monotonic()>limit+3
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);r={"pid":p.pid,"pgid":os.getpgid(p.pid),"argv":argv,"startedUTC":now()};children.append(r)
 try:o,e=p.communicate(timeout=limit)
 except subprocess.TimeoutExpired:
  p.terminate()
  try:o,e=p.communicate(timeout=1)
  except subprocess.TimeoutExpired:p.kill();o,e=p.communicate(timeout=1)
  r.update(exit=p.returncode,timeout=True);raise
 r.update(exit=p.returncode,endedUTC=now());assert p.returncode==0,(argv,p.returncode,e[:2048]);return o.decode()
rows=run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="])
producer=[]
for row in rows.splitlines():
 s=row.strip().split(None,4)
 if len(s)==5 and any(k in s[4].lower()for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang"]):producer.append(s)
assert not producer,{"unexpectedProducerRows":producer}
pct=int(re.search(r"free percentage:\s*(\d+)%",run(["/usr/bin/memory_pressure","-Q"])).group(1))
total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"]));pressure=int(run(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
free=int(run(["/bin/df","-k","/System/Volumes/Data"]).splitlines()[-1].split()[3])*1024
peerRAM=1342177280;peerNEW=1090519040
assert pressure==1 and free>=4294967296+peerNEW+4194304 and total*pct//100>=2684354560+peerRAM+268435456
protected=[(pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7/state.json"),"1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b"),(pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7/session-v2.json"),"2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067"),(B/"library/Inbox/NBQ S07 edd324e7 20261211 copy 01.md","3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2")]
for p,expected in protected:assert not p.is_symlink()and h(p)==expected,(str(p),h(p))
E.mkdir(mode=0o700);os.chown(E,501,20)
def write(name,v):
 b=(json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode();assert len(b)<=32768
 with (E/name).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(E/name,501,20)
ad={"atUTC":entryUTC,"phase":E.name,"rootAuthorization":"2026-12-12 explicit JXA preflight binding correction; separate root runtime grant required before dispatch","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"wholeSeconds":30,"ownMaxRAMBytes":268435456,"ownMaxNewBytes":4194304,"peerRAMBytes":peerRAM,"peerNEWBytes":peerNEW,"peers":[{"scope":"ordinary","RAMBytes":536870912,"NEWBytes":536870912},{"scope":"native_quality prospective Mac1 PACK, conservative, not yet entered","RAMBytes":536870912,"NEWBytes":536870912},{"scope":"PRIVATE02 exporter conservative pending local closure; no Mac entry reported","RAMBytes":268435456,"NEWBytes":16777216}],"fresh":{"freeDiskBytes":free,"estimatedAvailableRAMBytes":total*pct//100,"pressure":pressure,"producerRows":producer},"priorPhysicalSHA256":h(prior/"PHYSICAL-CLOSURE.json"),"priorLockedSHA256":h(prior/"LOCKED-AFTER-PHYSICAL.json"),"noAppLaunch":True,"noInput":True,"noAccessRequest":True}
write("ADMISSION.json",ad)
child="import datetime,hashlib,json,os,pathlib,resource,subprocess,time\nE=pathlib.Path(__E__)\ndeadline=float(__DEADLINE__)\ndef now():return datetime.datetime.now(datetime.timezone.utc).isoformat()\ndef remaining():return deadline-time.monotonic()\nassert os.getuid()==501 and os.geteuid()==501\nresult={\"phase\":E.name,\"atUTC\":now(),\"uid\":os.getuid(),\"euid\":os.geteuid(),\"pid\":os.getpid(),\"ppid\":os.getppid(),\"pgid\":os.getpgrp(),\"noInput\":True,\"noAppLaunch\":True,\"noRequestAccess\":True,\"helpers\":[],\"screenshot\":None}\ndef write(name,v):\n b=(json.dumps(v,ensure_ascii=False,indent=2)+\"\\n\").encode();assert len(b)<=32768\n with (E/name).open(\"xb\")as f:f.write(b);f.flush();os.fsync(f.fileno())\ndef run(argv,timeout):\n assert remaining()>timeout+2\n p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)\n rec={\"pid\":p.pid,\"pgid\":os.getpgid(p.pid),\"argv\":argv[:3],\"startedUTC\":now()};result[\"helpers\"].append(rec)\n try:o,e=p.communicate(timeout=timeout)\n except subprocess.TimeoutExpired:\n  rec[\"uncertainTimeout\"]=True;p.terminate()\n  try:o,e=p.communicate(timeout=1)\n  except subprocess.TimeoutExpired:p.kill();o,e=p.communicate(timeout=1)\n  rec.update(exit=p.returncode,endedUTC=now());raise\n rec.update(exit=p.returncode,endedUTC=now(),stderr=e.decode(errors=\"replace\")[:2048])\n assert p.returncode==0,rec\n assert len(o)<=32768 and len(e)<=4096\n return o\ntry:\n q=json.loads(run([\"/usr/bin/osascript\",\"-l\",\"JavaScript\",\"-e\",\"ObjC.import('CoreGraphics');ObjC.import('AppKit');ObjC.bindFunction('CGPreflightScreenCaptureAccess',['bool',[]]);var begin=(new Date()).toISOString();var ok=Boolean($.CGPreflightScreenCaptureAccess());var out={atUTC:begin,preflightGranted:ok,requestedAccess:false};if(ok){var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));out.screenCount=Number($.NSScreen.screens.count);out.mainDisplay={id:Number($.CGMainDisplayID()),pixelsWide:Number($.CGDisplayPixelsWide($.CGMainDisplayID())),pixelsHigh:Number($.CGDisplayPixelsHigh($.CGMainDisplayID()))};out.selectedWindows=a.map(function(w,i){return {order:i,number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName||'',name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),alpha:w.kCGWindowAlpha===undefined?null:Number(w.kCGWindowAlpha),bounds:w.kCGWindowBounds,onScreen:w.kCGWindowIsOnscreen,sharingState:w.kCGWindowSharingState,storeType:w.kCGWindowStoreType};}).filter(function(w){return [51,37,2991].indexOf(w.number)>=0;});out.missingRequestedIDs=[51,37,2991].filter(function(id){return !out.selectedWindows.some(function(w){return w.number===id;});});out.metadataCompletedUTC=(new Date()).toISOString();}JSON.stringify(out);\"],6))\n result[\"preflightAndSelectedCG\"]=q\n write(\"PREFLIGHT-CG.json\",q)\n if not q[\"preflightGranted\"]:\n  result[\"outcome\"]=\"SCREEN_CAPTURE_ACCESS_NOT_PREEXISTING\";result[\"captureSkipped\"]=True\n else:\n  assert q[\"screenCount\"]==1,{\"singleFullCompositeUnsupportedForScreenCount\":q[\"screenCount\"]}\n  p=E/\"DESKTOP-COMPOSITE.png\";assert not p.exists()\n  result[\"captureStartUTC\"]=now()\n  run([\"/usr/sbin/screencapture\",\"-x\",\"-m\",\"-t\",\"png\",str(p)],6)\n  result[\"captureEndUTC\"]=now()\n  st=p.lstat();assert p.is_file()and not p.is_symlink()and st.st_uid==501 and st.st_nlink==1 and 0<st.st_size<=3932160\n  b=p.read_bytes();assert b[:8]==b\"\\x89PNG\\r\\n\\x1a\\n\"\n  result[\"screenshot\"]={\"path\":str(p),\"bytes\":len(b),\"sha256\":hashlib.sha256(b).hexdigest(),\"width\":int.from_bytes(b[16:20],\"big\"),\"height\":int.from_bytes(b[20:24],\"big\"),\"scope\":\"one full on-screen composite of the sole active NSScreen; no window-only capture\"}\n  result[\"outcome\"]=\"CAPTURED_ONCE\"\nexcept BaseException as e:\n result[\"outcome\"]=\"READ_ONLY_DIAGNOSTIC_STOPPED\";result[\"error\"]=repr(e)[:4096]\nfinally:\n result[\"finishedUTC\"]=now();result[\"remainingSeconds\"]=remaining();result[\"selfMaxRSSBytes\"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;result[\"childMaxRSSBytes\"]=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss\n write(\"RESULT.json\",result);print(json.dumps({\"result\":result,\"resultSHA256\":hashlib.sha256((E/\"RESULT.json\").read_bytes()).hexdigest()},ensure_ascii=False),flush=True)\n".replace("__E__",repr(str(E))).replace("__DEADLINE__",repr(deadline))
p=E/"AQUA-READ.py"
with p.open("x")as f:f.write(child);f.flush();os.fsync(f.fileno())
os.chown(p,501,20);os.chmod(p,0o400)
def limit_file():resource.setrlimit(resource.RLIMIT_FSIZE,(3932160,3932160))
argv=["/bin/launchctl","asuser","501","/usr/bin/sudo","-n","-u","m1","/usr/bin/python3",str(p)]
assert deadline-time.monotonic()>18
proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit_file);rec={"pid":proc.pid,"pgid":os.getpgid(proc.pid),"argv":argv,"startedUTC":now()};children.append(rec)
write("ENTRY.json",{"atUTC":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"aquaTransport":rec})
try:o,e=proc.communicate(timeout=min(18,deadline-time.monotonic()-5))
except subprocess.TimeoutExpired:
 proc.terminate()
 try:o,e=proc.communicate(timeout=1)
 except subprocess.TimeoutExpired:proc.kill();o,e=proc.communicate(timeout=1)
 rec["timeout"]=True
rec.update(exit=proc.returncode,endedUTC=now())
assert len(o)<=65536 and len(e)<=4096
write("TRANSPORT.json",{"record":rec,"stdout":o.decode(errors="replace"),"stderr":e.decode(errors="replace")})
result=json.loads((E/"RESULT.json").read_text())if(E/"RESULT.json").exists()else{"outcome":"NO_CHILD_RESULT","exit":proc.returncode}
for p,expected in protected:assert h(p)==expected,(str(p),h(p))
pids=set(r["pid"]for r in children);groups=set(r["pgid"]for r in children)
if result.get("pid"):pids.add(result["pid"]);groups.add(result["pgid"])
for r in result.get("helpers",[]):pids.add(r["pid"]);groups.add(r["pgid"])
def absence():
 a=run(["/bin/ps","-axo","pid=,pgid="],1);pairs=[tuple(map(int,s.split()))for s in a.splitlines()if len(s.split())==2]
 return {"atUTC":now(),"remainingPIDs":sorted(set(p for p,g in pairs)&pids),"remainingPGIDs":sorted(set(g for p,g in pairs)&groups)}
samples=[absence()];assert not samples[0]["remainingPIDs"]and not samples[0]["remainingPGIDs"]
assert deadline-time.monotonic()>2.5
time.sleep(.6)
samples.append(absence());assert not samples[1]["remainingPIDs"]and not samples[1]["remainingPGIDs"]
new=sum(p.stat().st_size for p in E.iterdir()if p.is_file());assert new<4194304
closure={"atUTC":now(),"outcome":"OWN_CHILDREN_CLOSED_CONTROLLER_RETURN_PENDING","controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"recordedChildPIDs":sorted(pids),"recordedChildPGIDs":sorted(groups),"samples":samples,"children":children,"protectedHashesUnchanged":True,"allPriorScopesUnchanged":True,"noAppLaunch":True,"noInput":True,"noRequestAccess":True,"elapsedSeconds":time.monotonic()-start,"newBytesBeforeClosure":new,"resultSHA256":h(E/"RESULT.json")if(E/"RESULT.json").exists()else None,"providerNaturalExitRequiredForFull":True}
write("CLOSURE.json",closure)
out={"admission":ad,"result":result,"closure":closure,"macPaths":{"result":str(E/"RESULT.json"),"closure":str(E/"CLOSURE.json"),"capture":result.get("screenshot",{}).get("path")if result.get("screenshot")else None},"hashes":{"result":closure["resultSHA256"],"closure":h(E/"CLOSURE.json"),"admission":h(E/"ADMISSION.json"),"source":h(E/"AQUA-READ.py")}}
b=json.dumps(out,ensure_ascii=False);assert len(b.encode())<98304;print(b,flush=True)
