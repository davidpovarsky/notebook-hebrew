#!/usr/bin/env python3
"""One separately authorized Save61 attempt into a new owned destination."""
import datetime,hashlib,json,os,pathlib,re,signal,socket,stat,subprocess,time
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03'
D=B/'notes-fixtures/wa-edd324e7-save03'
UUID='35B80766-432A-4690-96C7-419AD7A90280'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
SCOPE_JXA="var app=Application('Notes'); var fid='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p41'; var prefix='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/'; var wanted={'p43':'NBQ edd324e7 01 English table','p45':'NBQ edd324e7 02 עברית ותמונה','p46':'NBQ edd324e7 03 PDF'}; var f=app.folders.byId(fid); var folderName=f.name(); if(folderName!=='Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7')throw Error('Exact source folder mismatch'); var ids=f.notes.id(); if(ids.length!==3)throw Error('Whole source folder count changed'); var rows=[]; Object.keys(wanted).forEach(function(k){var nid=prefix+k;if(ids.indexOf(nid)<0)throw Error('Known source note absent');var title=f.notes.byId(nid).name();if(title!==wanted[k])throw Error('Source title changed');rows.push({id:nid,title:title});}); JSON.stringify({folderID:fid,folderName:folderName,wholeFolderCount:ids.length,notes:rows,bodyReads:0,mutations:0});"
deadline=None
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def call(a,t=6):
 budget=t if deadline is None else min(t,max(0,deadline-time.monotonic()-1.25))
 if budget<=0:return {'pid':None,'exitCode':None,'notLaunched':'deadline','stdout':'','stderr':''}
 p=subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:o,e=p.communicate(timeout=.5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);o,e=p.communicate(timeout=.5)
  return {'pid':p.pid,'exitCode':p.returncode,'timeout':budget,'stdout':o,'stderr':e}
 return {'pid':p.pid,'exitCode':p.returncode,'stdout':o,'stderr':e}
def checked(a,t=6):
 r=call(a,t);assert r['exitCode']==0,r;return r['stdout']
def entries():
 rows=[]
 for p in sorted(D.iterdir()):
  s=p.lstat();rows.append({'name':p.name,'bytes':s.st_size,'regular':stat.S_ISREG(s.st_mode),'symlink':p.is_symlink(),'mode':stat.S_IMODE(s.st_mode),'mtime_ns':s.st_mtime_ns})
 return rows
ad=json.loads((E/'PHASE-ADMISSION.json').read_text())
assert ad['phase']=='save61-attempt03' and ad['authorizedByRoot'] is True and ad['maxSeconds']==180
assert ad['ownMaxNewDiskBytes']==8388608 and ad['ownMaxRSSBytes']==268435456
assert 0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(ad['atUTC'])).total_seconds()<=120
assert not (E/'ONE-RUN-INTENT.json').exists()
assert D.is_dir() and not D.is_symlink() and not list(D.iterdir())
artifact=B/'notes-fixtures/shortcuts-raw-webarchive-v1/Notebook QA edd324e7 raw WebArchive export v1.shortcut'
assert hashlib.sha256(artifact.read_bytes()).hexdigest()=='5ffbaa301926fa1fa94bb18368b0ec27120843f7f2ce6ecc16e519418fb86a07'
assert checked(pre+['/usr/bin/osascript','-e','tell application "Shortcuts Events" to return (name of shortcut id "'+UUID+'") & "|" & (action count of shortcut id "'+UUID+'")']).strip()=='Notebook QA edd324e7 raw WebArchive export v1|61'
gate=json.loads((E/'NATIVE-GATE.json').read_text())
assert gate['nativeUUID']==UUID and gate['freshNativeSaveOptionsQualified'] is True and gate['exactFreshDestination']==str(D)
for f,sha in [('shortcuts-raw-webarchive-v1/PHYSICAL-CLOSURE.json','17f423e5e8507142c4cef4fa4efa067efcdd5ed8af80a2e35ff109ba645378a9'),('shortcuts-raw-webarchive-zip-v2/PHYSICAL-CLOSURE.json','48ee0776b9f57cf98442012ba34144c88047d4ed5979e090e26fe3528750a74f'),('shortcuts-append-existing-v1/PHYSICAL-CLOSURE.json','a66bcdc56dfb938726f24ac683a95dd004df63a706ab555ce4d70ccb336c587b')]:
 assert hashlib.sha256((B/'notes-evidence'/f).read_bytes()).hexdigest()==sha
assert hashlib.sha256((B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt02/PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='9ee37e29edaeca63b3b759639657ef41ba16166c9b5e3c4e79a39ea39e6a25da'
scope=json.loads(checked(pre+['/usr/bin/osascript','-l','JavaScript','-e',SCOPE_JXA],8))
save('PRE-RUN-PUBLIC-WINDOWS-ALL.json',json.loads(checked(pre+['/usr/bin/osascript','-l','JavaScript','-e',"ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return w.kCGWindowName==='Open'||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName,layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"],6)))
pressure=int(checked(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
free=int(checked(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
mem=checked(['/usr/bin/memory_pressure','-Q']);pct=int(re.search(r'free percentage:\s*(\d+)%',mem).group(1));total=int(checked(['/usr/sbin/sysctl','-n','hw.memsize']))
obs={'atUTC':now(),'sourceScope':scope,'outputEntries':entries(),'pressure':pressure,'freeDiskBytes':free,'estimatedFreeRAMBytes':total*pct//100,'admission':ad}
save('FRESH-ADMISSION-SCOPE.json',obs)
assert pressure<4 and free>=ad['osDiskReserveBytes']+ad['peerFutureNewDiskBytes']+ad['ownMaxNewDiskBytes']
assert total*pct//100>=ad['osRAMReserveBytes']+ad['peerFutureRAMBytes']+ad['ownMaxRSSBytes']
output=E/'CLI-OUTPUT.txt';retained=E/'CLI-OUTPUT-RETAINED.txt'
for n in ['CLI-OUTPUT.txt','CLI-OUTPUT-RETAINED.txt','RUN-STDOUT.txt','RUN-STDERR.txt','RUN-RESULT.json']:assert not (E/n).exists()
argv=pre+['/usr/bin/shortcuts','run',UUID,'--output-path',str(output),'--output-type','public.plain-text']
save('ONE-RUN-INTENT.json',{'atUTC':now(),'attempt':'save61-attempt03','nativeUUID':UUID,'maxDispatches':1,'activeSeconds':180,'exactDestination':str(D),'nativeSaveConfirmation':'Only new owned destination picker; exact folder readback before one Open click','noNotesOrNotebookWrites':True,'priorFailuresPreserved':True,'noAutomaticRetry':True,'argv':argv})
start=time.monotonic();deadline=start+180;p=None;reason=None;samples=[];error=None
with (E/'RUN-STDOUT.txt').open('xb') as stdout,(E/'RUN-STDERR.txt').open('xb') as stderr:
 try:
  p=subprocess.Popen(argv,stdout=stdout,stderr=stderr,start_new_session=True)
  save('RUN-PROCESS.json',{'atUTC':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'cliPID':p.pid,'cliPGID':os.getpgid(p.pid),'deadlineUTC':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=180)).isoformat(),'argv':argv})
  while p.poll() is None:
   if time.monotonic()>=deadline:reason='TIMEOUT_UNCERTAIN';break
   pressure=int(checked(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],3))
   rss=call(['/bin/ps','-p',str(p.pid),'-o','rss='],3);kb=int(rss['stdout'].strip() or '0')
   files=entries();size=sum(x['bytes'] for x in files if x['regular'])
   proof=sum(x.stat().st_size for x in E.iterdir() if x.is_file() and not x.is_symlink())
   samples.append({'atUTC':now(),'seconds':round(time.monotonic()-start,3),'pressure':pressure,'measuredCLIRSSKiB':kb,'rawOutputBytes':size,'evidenceBytes':proof,'outputNames':[x['name'] for x in files]})
   if pressure>=4:reason='CRITICAL_PRESSURE_UNCERTAIN';break
   if size+proof>8388608:reason='OWN_PHASE_NEW_DISK_CAP_UNCERTAIN';break
   if kb>131072:reason='MEASURED_CLI_RSS_CAP_128MIB_UNCERTAIN';break
   if any(not x['regular'] or x['symlink'] for x in files):reason='UNEXPECTED_OUTPUT_ENTITY_UNCERTAIN';break
   time.sleep(min(1,max(0,deadline-time.monotonic())))
 except Exception as ex:error=repr(ex);reason='OBSERVER_ERROR_UNCERTAIN'
 finally:
  if p is not None and p.poll() is None:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=2)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=2)
 rc=p.returncode if p else None
custody={'originalExists':output.exists(),'originalUnmodified':True,'retained':False}
if output.exists():
 s=output.lstat();assert stat.S_ISREG(s.st_mode) and not output.is_symlink() and s.st_size<1048576
 data=output.read_bytes()
 with retained.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chown(retained,501,20)
 custody.update({'retained':True,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'copyEqual':retained.read_bytes()==data,'text':data.decode('utf-8',errors='replace')})
save('OUTPUT-CUSTODY.json',custody)
raw=[]
for f in sorted(D.iterdir()):
 if f.is_file() and not f.is_symlink():
  data=f.read_bytes();raw.append({'name':f.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'rawUnmodified':True})
r={'atUTC':now(),'nativeUUID':UUID,'attempt':'save61-attempt03','runCountThisAttempt':1,'exitCode':rc,'elapsedSeconds':round(time.monotonic()-start,3),'terminationReason':reason,'observerError':error,'samples':samples,'custody':custody,'rawFileManifest':raw,'originalOutputDirectoryUntouched':True,'NotesOrNotebookWrites':0,'rawWebArchiveAcceptance':'REQUIRES independent original-file/plist/resource/fidelity readback','noRetry':True,'physicalClosureRequired':True}
print(json.dumps({'receipt':save('RUN-RESULT.json',r),'exitCode':rc,'reason':reason,'files':raw,'custody':custody},ensure_ascii=False))
