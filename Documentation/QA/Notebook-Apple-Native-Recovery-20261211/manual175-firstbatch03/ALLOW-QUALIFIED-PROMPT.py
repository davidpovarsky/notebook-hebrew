import pathlib,json,hashlib,datetime,time,subprocess,os,signal,plistlib
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-manual175-firstbatch-03'
A=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
NAME='Notebook QA edd324e7 scoped manual v2'
UUID='F6041994-99B3-4FC9-BFDA-F5500C6CB23A'
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
r=json.loads((E/'RUN-PROCESS.json').read_text())
deadline=datetime.datetime.fromisoformat(r['nativeDeadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def save(n,data):
 p=E/n
 with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
assert left()>10 and not (E/'RUN-RESULT.json').exists()
assert json.loads((E/'ONE-RUN-INTENT.json').read_text())['nativeUUID']==UUID
fresh=json.loads((E/'FRESH-ADMISSION-SCOPE.json').read_text())
assert fresh['nativeShortcut']==[{'id':UUID,'name':NAME,'actionCount':175}]
admission=fresh['admission']
assert admission['phase']=='qa-manual175-firstbatch-03' and admission['exclusiveNativeRunCustody'] is True
assert admission['appSourceSHA']=='f0b1de974750e5430bdfc747a3568e60aaba4f57'
graph=B/'notes-evidence/qa-manual175-copy-items01/CURRENT-NATIVE-GRAPH.json'
assert hashlib.sha256(graph.read_bytes()).hexdigest()=='3e38b2ec3103bb6604708d63b6a3f629adf3986d640fa7333e91c6ef5e4de044'
assert admission['currentNativeGraphSHA256']=='3e38b2ec3103bb6604708d63b6a3f629adf3986d640fa7333e91c6ef5e4de044'
assert fresh['configuration']['direction']=='importOnly' and fresh['configuration']['batchSize']==1
assert fresh['sourceScope']['wholeFolderCount']==3
os.kill(r['cliPID'],0)
children=[]
def run(argv,limit=3):
 seconds=min(limit,left()-2);assert seconds>0
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=seconds)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise
 assert p.returncode==0,(p.returncode,e)
 return o
pinfo=run(['/bin/ps','-p',str(r['appPID']),'-o','uid=,comm=']).strip().split(None,1)
assert pinfo==['501',str(A/'Contents/MacOS/Notebook')],pinfo
info=plistlib.loads((A/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']=='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0' and info['CFBundleVersion']=='2026121001'
old=B/'notes-evidence/qa-manual175-firstbatch-01/POSTRUN-PUBLIC-WINDOW-STATE.json'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='b1f958931991d1d835ef5003b499484db1a35726ea22ac22e05fd6405e44ee6b'
oldids={w['number'] for w in json.loads(old.read_text())['state']['windows']}
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0||Number(w.kCGWindowOwnerPID)==="+str(r['appPID'])+";}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName||'',layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds};})});"
state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
candidates=[w for w in state['windows'] if 'Shortcut' in w['owner'] and w['name']=='Privacy' and w['number'] not in oldids]
assert len(candidates)<=1,candidates
helper=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-2,local_end-time.monotonic())
def text_if(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None
def scan(ax,node,level=0,rows=None):
 if rows is None:rows=[]
 assert len(rows)<120 and level<=7
 role=ax.text(node,'AXRole')
 row={'role':role,'title':text_if(ax,node,'AXTitle'),'description':text_if(ax,node,'AXDescription')}
 if role in ('AXStaticText','AXTextField','AXTextArea','AXButton'):row['value']=text_if(ax,node,'AXValue')
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row)
 if level<7:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError:xs=[]
  for child in xs:scan(ax,child,level+1,rows)
 return rows

review=json.loads((E/'OPERATOR-PROMPT-REVIEW.json').read_text())
obs_path=E/'CURRENT-SMART-PROMPT-OBSERVATION.json'
assert hashlib.sha256(obs_path.read_bytes()).hexdigest()==review['observationSHA256']
obs=json.loads(obs_path.read_text())
assert review['reviewedActualCurrentImageAndText'] is True and review['exactOwnedF604AndQATargetQualified'] is True
assert review['nativeUUID']==UUID and review['nativeCLI_PID']==r['cliPID'] and review['qaAppPID']==r['appPID']
assert review['buttonTitle']=='Allow' and review['buttonTextAttribute']=='AXDescription'
assert not (E/'ALLOW-ONCE-INTENT.json').exists()
selected=[x for x in obs['candidates'] if x['CG']['number']==review['windowNumber']]
assert len(selected)==1
candidate=selected[0];w=candidate['CG']
assert candidate['screenshot']['sha256']==review['reviewedScreenshotSHA256']
assert hashlib.sha256(pathlib.Path(candidate['screenshot']['path']).read_bytes()).hexdigest()==review['reviewedScreenshotSHA256']
assert w in state['windows'],'Observed owned dialog no longer visible unchanged'
assert NAME in '\n'.join(candidate['text'])
expected_prompt='Allow “'+NAME+'” to run actions from “Notebook”?'
assert review['visibleTargetLabel']=='Notebook' and expected_prompt in candidate['text']
assert review['currentQARouteIdentityQualified'] is True
assert w['name']=='Privacy' and w['owner']=='Shortcuts'
assert left()>5 and not (E/'RUN-RESULT.json').exists()
identity=run(['/bin/ps','-p',str(w['pid']),'-o','uid=,comm=']).strip().split(None,1)
assert identity==candidate['ownerIdentity']
local_end=time.monotonic()+6
with NativeAX(axleft) as ax:
 app=ax.application(w['pid'])
 wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds']:wins.append(win)
  except AssertionError:pass
 assert len(wins)==1
 win=wins[0]
 if w['number']==5320:
  assert text_if(ax,win,'AXTitle')==NAME
  sheets=[x for x in ax.array(win,'AXChildren') if ax.text(x,'AXRole') in ('AXSheet','AXDialog')]
  assert len(sheets)==1
  root=sheets[0]
 else:root=win
 rows=scan(ax,root)
 current_text=[x[key] for x in rows for key in ('title','description','value') if x.get(key)]
 assert sorted(current_text)==sorted(candidate['text']),'Prompt scope/text changed'
 nodes=[]
 def visit(node,depth=0):
  assert len(nodes)<120 and depth<=7
  nodes.append(node)
  if depth<7:
   try:xs=ax.array(node,'AXChildren')
   except AssertionError:xs=[]
   for child in xs:visit(child,depth+1)
 visit(root)
 buttons=[node for node in nodes if ax.text(node,'AXRole')=='AXButton' and text_if(ax,node,'AXDescription')==review['buttonTitle']]
 assert len(buttons)==1 and ax.boolean(buttons[0],'AXEnabled')
 save('ALLOW-ONCE-INTENT.json',{'atUTC':now(),'window':w,'buttonTitle':review['buttonTitle'],'buttonTextAttribute':'AXDescription','currentQARouteIdentityQualified':True,'actualPromptText':current_text,'reviewedScreenshotSHA256':review['reviewedScreenshotSHA256'],'visibleTargetLabel':review['visibleTargetLabel'],'nativeRunProcess':r,'maximumAllowActions':1,'remainingNativeSeconds':left(),'normalPerShortcutPermissionOnly':True,'noGlobalPermissionAuthOrTCCChanges':True})
 ax.limit(buttons[0]);error=ax.a.AXUIElementPerformAction(buttons[0],ax.string('AXPress'))
 action=save('ALLOW-ONCE-ACTION-RESULT.json',{'atUTC':now(),'AXError':error,'maximumAllowActions':1,'noRetryEvenIfResultUnclear':True,'remainingNativeSeconds':left(),'nativeRunProcess':r})
 assert error==0,{'AXPressError':error,'actionReceipt':action}
after=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
manual=[x for x in after['windows'] if x['pid']==79088 and x['number']==5320 and x['name']==NAME]
shot=None
if len(manual)==1:
 p=E/'SHORTCUTS-AFTER-ALLOW.png';assert not p.exists()
 run(PRE+['/usr/sbin/screencapture','-x','-o','-l','5320',str(p)],3)
 shot={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
receipt=save('ALLOW-ONCE-AFTER.json',{'atUTC':now(),'actionResult':action,'afterCG':after,'sameDialogWindowStillPresent':w in after['windows'],'afterScreenshot':shot,'remainingNativeSeconds':left(),'controllerResultExists':(E/'RUN-RESULT.json').exists(),'allowActions':1,'noWorkflowRerunOrSuccessor':True,'noAppIntentSuccessClaimFromPermissionAction':True,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children})
print(json.dumps({'receipt':receipt,'actionResult':action,'afterScreenshot':shot,'remainingNativeSeconds':left(),'sameDialogWindowStillPresent':w in after['windows']},ensure_ascii=False))
