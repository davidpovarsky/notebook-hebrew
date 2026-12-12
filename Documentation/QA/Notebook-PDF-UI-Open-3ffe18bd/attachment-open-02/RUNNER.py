#!/usr/bin/env python3
"""One bounded normal QA launch; no Shortcut or AppIntent invocation."""
import datetime,hashlib,json,os,pathlib,plistlib,re,signal,socket,subprocess,time
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-managed-notes-pdf-open-1102-02'
A=pathlib.Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01/restored/Notebook.app')
BID='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
ledger=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
managed=pathlib.Path('/Users/m1/Library/Application Support')/BID/'Imported Notes'
library=B/'library'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,value):
 p=E/name;data=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
 with p.open('xb') as h:h.write(data);h.flush();os.fsync(h.fileno())
 os.chown(p,501,20)
 return {'path':str(p),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
childDeadline=None
def call(a,timeout=8):
 limit=childDeadline
 budget=timeout if limit is None else min(timeout,max(0,limit-time.monotonic()-1.25))
 if budget<=0:return {'pid':None,'exitCode':None,'notLaunched':'Phase child deadline reached','stdout':'','stderr':''}
 p=subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  grace=1 if limit is None else min(1,max(0,limit-time.monotonic()-.25))
  try:o,e=p.communicate(timeout=grace)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL)
   final=.25 if limit is None else max(.01,min(.25,limit-time.monotonic()))
   o,e=p.communicate(timeout=final)
  return {'pid':p.pid,'exitCode':p.returncode,'timeout':budget,'stdout':o,'stderr':e,'ownHelperGroupOnly':True}
 return {'pid':p.pid,'exitCode':p.returncode,'stdout':o,'stderr':e}
def checked(a,timeout=8):
 r=call(a,timeout);assert r['exitCode']==0,r
 return r['stdout']
def running():
 code="ObjC.import('AppKit');var xs=$.NSRunningApplication.runningApplicationsWithBundleIdentifier($("+json.dumps(BID)+"));var a=[];for(var i=0;i<Number(xs.count);i++){var x=xs.objectAtIndex(i);a.push({pid:Number(x.processIdentifier),bundle:ObjC.unwrap(x.bundleIdentifier),path:ObjC.unwrap(x.bundleURL.path)});}JSON.stringify(a);"
 return json.loads(checked(pre+['/usr/bin/osascript','-l','JavaScript','-e',code],6))
def capacity():
 pressure=int(checked(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
 mem=checked(['/usr/bin/memory_pressure','-Q']);pct=int(re.search(r'free percentage:\s*(\d+)%',mem).group(1))
 total=int(checked(['/usr/sbin/sysctl','-n','hw.memsize']))
 free=int(checked(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
 return {'pressure':pressure,'memoryFreePercent':pct,'estimatedFreeRAMBytes':total*pct//100,'freeDiskBytes':free}
def state_bytes():
 out={}
 for key,p in [('library',library),('existingLedger',ledger),('qaApplicationSupport',managed.parent),('qaCache',pathlib.Path('/Users/m1/Library/Caches')/BID),('qaSavedState',pathlib.Path('/Users/m1/Library/Saved Application State')/(BID+'.savedState')),('phaseEvidence',E)]:
  out[key]=sum(x.stat().st_size for x in p.rglob('*') if x.is_file() and not x.is_symlink()) if p.exists() else 0
 return out
assert E.is_dir()
admission=json.loads((E/'PHASE-ADMISSION.json').read_text())
assert admission['phase']=='qa-managed-notes-pdf-open-1102-02' and admission['authorizedByRoot'] is True
assert admission['maxSeconds']==300 and admission['ownMaxRSSBytes']==1073741824 and admission['ownMaxNewDiskBytes']==134217728
assert 0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(admission['atUTC'])).total_seconds()<=120
for name in ['LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']:assert not (E/name).exists()
info=plistlib.loads((A/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']==BID and info['CFBundleVersion']=='2026121102'
assert hashlib.sha256((A/'Contents/Resources/Metadata.appintents/extract.actionsdata').read_bytes()).hexdigest()=='7655f56b31af59f033d4b99aeb11b7aba160753fd028e4169f3883fd70bfad35'
assert call(['/usr/bin/codesign','--verify','--deep','--strict',str(A)],12)['exitCode']==0
sig=call(['/usr/bin/codesign','-dvv',str(A)])
assert sig['exitCode']==0 and 'TeamIdentifier=NA6HPWARQ2' in sig['stderr']
pref=plistlib.loads(checked(pre+['/usr/bin/defaults','export',BID,'-']).encode())
assert type(pref['AppleNotesSync.configuration.v1']) is bytes
configuration=json.loads(pref['AppleNotesSync.configuration.v1'])
assert configuration['identifier']=='edd324e7-2d29-453a-8f02-740d0aff92e7' and configuration['automatically'] is False
assert pref['AppleNotesSync.direction.v2']=='both'
assert type(pref['AppleNotesSync.batchSize.v2']) is int and pref['AppleNotesSync.batchSize.v2']==1
assert not running()
plan=json.loads((E/'UI-PLAN.json').read_text())
def preserved_notes():
 fd=os.open(str(ledger/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  import fcntl
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  actual={}
  for n,h in plan['protectedState'].items():
   p=ledger/n;assert not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==h,n
   actual[n]=h
  current=[]
  for p in sorted((managed/'Apple Notes').rglob('*')):
   assert not p.is_symlink(),str(p)
   if p.is_file():current.append({'name':str(p.relative_to(managed/'Apple Notes')),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
  assert current==plan['managedFiles'],'Managed content changed'
  local=[]
  for expected in plan['protectedLocalFiles']:
   rel=pathlib.PurePosixPath(expected['name']);assert not rel.is_absolute() and '..' not in rel.parts
   p=library
   assert not p.is_symlink()
   for part in rel.parts:
    p=p/part;assert not p.is_symlink(),str(p)
   raw=p.read_bytes();assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256'],expected['name']
   local.append(dict(expected))
  assert all(not os.path.lexists(ledger/n)for n in ['pending.json','entry-window.json'])
  pref=plistlib.loads(checked(pre+['/usr/bin/defaults','export',BID,'-'],4).encode())
  configuration={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert configuration==plan['configuration'],'Sync configuration changed'
  return {'atUTC':now(),'sessionState':actual,'managedFiles':current,'configuration':configuration,'protectedLocalFiles':local,'existingLockReadOnly':True}
 finally:os.close(fd)
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()==admission['planSHA256']
assert hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()==admission['runnerSHA256']
assert admission['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a' and admission['exclusiveNativeGUI'] is True
beforeNotes=preserved_notes()
save('BEFORE-NOTES-PRESERVATION.json',beforeNotes)
baseline=state_bytes();before=capacity()
save('FRESH-ADMISSION-OBSERVATION.json',{'atUTC':now(),'capacity':before,'join':admission,'stateBytes':baseline})
assert before['pressure']==1
assert before['freeDiskBytes']>=admission['osDiskReserveBytes']+admission['peerFutureNewDiskBytes']+admission['ownMaxNewDiskBytes']
assert before['estimatedFreeRAMBytes']>=admission['osRAMReserveBytes']+admission['peerFutureRAMBytes']+admission['ownMaxRSSBytes']
argv=pre+['/usr/bin/open','-n',str(A),'--args','-NotebookLibrary',str(library),'-NotebookDemo','NO','-NotebookDemoExport','NO']
start=time.monotonic();deadline=start+270;wallDeadline=start+300;childDeadline=deadline
save('LAUNCH-INTENT.json',{'atUTC':now(),'argv':argv,'maximumLaunches':1,'phaseWallBudgetSeconds':300,'appObservationMaxSeconds':270,'normalClosureBudgetSeconds':30,'configuration':configuration,'sourceSHA':'57f8ff693807700e6dc9f177a845c5f1ebc38a91','noShortcutRun':True,'noAppIntentCall':True,'noSyncNowResumeWidget':True})
pid=None;reason=None;observations=[];launch=None;closureError=None
try:
 launch=call(argv,8);save('NORMAL-OPEN-RESULT.json',launch)
 assert launch['exitCode']==0,launch
 actual=[]
 for _ in range(15):
  actual=running()
  if actual:break
  time.sleep(.2)
 assert len(actual)==1 and actual[0]['path']==str(A) and actual[0]['bundle']==BID,actual
 pid=actual[0]['pid']
 save('LAUNCH-PROCESS.json',{'atUTC':now(),'appPID':pid,'appPath':str(A),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'deadlineUTC':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=max(0,deadline-time.monotonic()))).isoformat(),'actualApplication':actual[0]})
 while time.monotonic()<deadline:
  apps=running()
  if not apps:reason='OWN_APP_EXITED';break
  assert len(apps)==1 and apps[0]['pid']==pid and apps[0]['path']==str(A),apps
  ps=checked(['/bin/ps','-ww','-p',str(pid)+','+str(os.getpid()),'-o','pid=,rss=,args='],3)
  rows=[x.strip().split(None,2) for x in ps.splitlines() if x.strip()]
  app=[x for x in rows if int(x[0])==pid];assert len(app)==1 and app[0][2].startswith(str(A/'Contents/MacOS/Notebook')),app
  rss=sum(int(x[1])*1024 for x in rows)
  c=capacity();sizes=state_bytes();growth=sum(max(0,sizes[k]-baseline[k]) for k in baseline)
  sw=checked(['/usr/sbin/sysctl','-n','vm.swapusage'],3)
  match=re.search(r'used\s*=\s*([\d.]+)([MG])',sw)
  swap=int(float(match.group(1))*(1048576 if match.group(2)=='M' else 1073741824)) if match else None
  observations.append({'atUTC':now(),'measuredAppAndControllerRSSBytes':rss,'transientHelperRSSNotSampled':True,'ownStateGrowthBytes':growth,'stateBytes':sizes,'capacity':c,'swapUsedBytes':swap,'swapRaw':sw.strip()})
  if c['pressure']>=4:reason='CRITICAL_PRESSURE';break
  if rss>1006632960:reason='APP_AND_CONTROLLER_RSS_CAP_960MIB';break
  if growth>admission['ownMaxNewDiskBytes']:reason='OWN_STATE_GROWTH_CAP';break
  recent=[x['swapUsedBytes'] for x in observations[-3:]]
  if len(recent)==3 and all(x is not None for x in recent) and recent[0]<recent[1]<recent[2] and recent[-1]-recent[0]>=268435456:
   reason='MATERIAL_SYSTEM_SWAP_GROWTH_NO_CAUSAL_ATTRIBUTION';break
  if (E/'UI-DONE.json').exists():reason='OPERATOR_COMPLETED_NORMAL_UI';break
  time.sleep(min(5,max(0,deadline-time.monotonic())))
 if reason is None:reason='PHASE_DEADLINE'
except Exception as ex:
 reason='OBSERVER_OR_LAUNCH_GUARD_ERROR:'+repr(ex)
finally:
 childDeadline=wallDeadline
 save('MONITOR.json',{'atUTC':now(),'reason':reason,'observations':observations,'appPID':pid,'measurementScope':'App and controller only; transient helper RSS not sampled','phaseRAMForecastBytes':1073741824,'measuredAppControllerCapBytes':1006632960,'transientHelperForecastBytes':67108864})
 finalApps=None;absent=False;closePID=pid;notesAfter=None;notesPreservationError=None
 try:
  initialClose=running()
  targets=[x for x in initialClose if x['path']==str(A)]
  assert len(targets)<=1,targets
  if targets:
   if closePID is None:
    closePID=targets[0]['pid']
    save('CLOSURE-OWN-PID-RECOVERY.json',{'atUTC':now(),'afterLaunchObserverFailure':True,'observedExactPathAndPID':targets[0],'noRelaunch':True})
   assert targets[0]['pid']==closePID,targets
   code="ObjC.import('AppKit');var x=$.NSRunningApplication.runningApplicationWithProcessIdentifier("+str(closePID)+");if(!x||ObjC.unwrap(x.bundleIdentifier)!=="+json.dumps(BID)+"||ObjC.unwrap(x.bundleURL.path)!=="+json.dumps(str(A))+")throw Error('Own exact path or PID changed');JSON.stringify({pid:"+str(closePID)+",path:"+json.dumps(str(A))+",normalTerminateRequested:Boolean(x.terminate)});"
   terminated=call(pre+['/usr/bin/osascript','-l','JavaScript','-e',code],6)
   save('NORMAL-TERMINATE.json',terminated)
   if terminated['exitCode']!=0:closureError='Normal termination observation failed'
  else:
   save('NORMAL-TERMINATE.json',{'atUTC':now(),'requested':False,'exactOwnedPathAlreadyAbsent':True,'otherQAApplicationsUntouched':initialClose})
  while time.monotonic()<wallDeadline-1.25:
   finalApps=running()
   absent=not any(x['path']==str(A) for x in finalApps)
   if absent:break
   time.sleep(min(.5,max(0,wallDeadline-time.monotonic()-1.25)))
 except Exception as ex:
  closureError=repr(ex)
 try:
  notesAfter=preserved_notes();save('AFTER-NOTES-PRESERVATION.json',notesAfter)
 except Exception as ex:notesPreservationError=repr(ex)
 save('PHASE-RESULT.json',{'atUTC':now(),'reason':reason,'appPID':pid,'closureTargetPID':closePID,'appAbsent':absent,'closureError':closureError,'actualQAApplications':finalApps,'elapsedSeconds':round(time.monotonic()-start,3),'maxMeasuredAppAndControllerRSSBytes':max((x['measuredAppAndControllerRSSBytes'] for x in observations),default=0),'measurementScope':'Only app and controller sampled; transient helpers covered by separate64MiB forecast, not measured aggregate','phaseRSSForecastBytes':1073741824,'maxObservedOwnStateGrowthBytes':max((x['ownStateGrowthBytes'] for x in observations),default=0),'noShortcutRun':True,'noAppIntentCall':True,'noManualRegistryOrCacheMutation':True,'normalOpenMayUpdateOSRegistration':True,'physicalIndependentClosureStillRequired':True,'resourceReleaseClaim':False,'notesPreservationError':notesPreservationError,'notesPreserved':notesAfter is not None,'uiAcceptance':'EXTERNAL: actual screenshots and native UI observations required; no success inferred from launch.'})
print(json.dumps({'appPID':pid,'appAbsent':absent,'reason':reason,'evidence':str(E)}))
