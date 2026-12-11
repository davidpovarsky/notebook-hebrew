import pathlib,json,hashlib,os,datetime,subprocess,signal,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-01')
start=time.monotonic();deadline=start+60
assert hashlib.sha256((E/'PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='b80ab7d270680c00172212d819ad605b267cbd2a77afc05b3a60a234157d8d3b'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
def run(argv,seconds=3):
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=p.communicate(timeout=min(seconds,deadline-time.monotonic()-1))
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  o,e=p.communicate(timeout=.3);raise
 assert p.returncode==0,(p.returncode,e)
 return o,p.pid
actual,pspid=run(['/bin/ps','-p','79088','-o','uid=,comm='])
assert actual.strip().split(None,1)==['501','/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts']
code="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));var q=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0');JSON.stringify({qaAppCount:Number(q.count),frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return Number(w.kCGWindowOwnerPID)===79088||Number(w.kCGWindowOwnerPID)===25310||Number(w.kCGWindowOwnerPID)===25320||String(w.kCGWindowOwnerName||'').indexOf('Shortcuts')>=0;}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
o,cgpid=run(pre+['/usr/bin/osascript','-l','JavaScript','-e',code]);state=json.loads(o)
helper=E.parent/'shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+5
with NativeAX(lambda:min(deadline-time.monotonic(),local_end-time.monotonic())) as ax:
 app=ax.application(79088)
 matches=[w for w in ax.array(app,'AXWindows') if ax.text(w,'AXTitle')=='Notebook QA edd324e7 scoped manual v2']
 assert len(matches)==1
 w=matches[0];roles=[ax.text(x,'AXRole') for x in ax.array(w,'AXChildren')]
 window={'title':ax.text(w,'AXTitle'),'role':ax.text(w,'AXRole'),'bounds':ax.geometry(w),'immediateChildRoles':roles}
data={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rootAuthorizedReadOnlyOwnedWindowObservation':True,'maximumSeconds':60,'elapsedSeconds':time.monotonic()-start,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'finishedHelperPIDs':[pspid,cgpid],'state':state,'exactManualWindow':window,'noOwnQAAppRunning':state['qaAppCount']==0,'noImmediateOwnedEditorSheet':not any(x in ('AXSheet','AXDialog') for x in roles),'noFocusClickKeyPermissionOrAppRun':True,'qualification':'Current post-cancellation state only; cannot reconstruct unseen prompt text from original running interval.'}
p=E/'POSTRUN-PUBLIC-WINDOW-STATE.json'
with p.open('x') as f:json.dump(data,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'data':data},ensure_ascii=False))
