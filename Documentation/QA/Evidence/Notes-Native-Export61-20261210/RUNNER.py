import subprocess,json,datetime,hashlib,time,os,shutil
from pathlib import Path
b=Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
p=b/'notes-evidence/shortcuts-raw-webarchive-v1';outdir=b/'notes-fixtures/raw-webarchive-export-v1-output'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def put(name,obj):
 f=p/name
 if f.exists():raise RuntimeError('Refuse overwrite '+name)
 f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');os.chown(f,501,20);return hashlib.sha256(f.read_bytes()).hexdigest()
if (p/'RUNNER.py').exists():raise RuntimeError('Runner already exists')
(p/'RUNNER.py').write_bytes(Path(__file__).read_bytes());os.chown(p/'RUNNER.py',501,20)
if not outdir.is_dir() or outdir.is_symlink() or list(outdir.iterdir()):raise RuntimeError('Output directory not fresh empty')
artifact=b/'notes-fixtures/shortcuts-raw-webarchive-v1/Notebook QA edd324e7 raw WebArchive export v1.shortcut'
assert hashlib.sha256(artifact.read_bytes()).hexdigest()=='5ffbaa301926fa1fa94bb18368b0ec27120843f7f2ce6ecc16e519418fb86a07'
s='''tell application "Shortcuts Events"
if name of shortcut id "35B80766-432A-4690-96C7-419AD7A90280" is not "Notebook QA edd324e7 raw WebArchive export v1" then error "Wrong shortcut"
if action count of shortcut id "35B80766-432A-4690-96C7-419AD7A90280" is not 61 then error "Wrong count"
end tell
tell application "Notes"
set f to folder id "x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p41"
if name of f is not "Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7" then error "Wrong source folder"
set ns to every note of f
set o to "count=" & (count of ns) & linefeed
repeat with n in ns
set o to o & id of n & "|" & name of n & linefeed
end repeat
return o
end tell'''
z=subprocess.run(pre+['/usr/bin/osascript','-e',s],capture_output=True,text=True,timeout=15)
expected={'x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p43':'NBQ edd324e7 01 English table','x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p45':'NBQ edd324e7 02 עברית ותמונה','x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p46':'NBQ edd324e7 03 PDF'}
rows={line.split('|',1)[0]:line.split('|',1)[1] for line in z.stdout.splitlines() if '|' in line}
if z.returncode or rows!=expected or not z.stdout.startswith('count=3\n'):raise RuntimeError('Fresh native scope differs')
pressure=int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=3))
if pressure>=4 or shutil.disk_usage(str(b)).free<4*1024**3+64*1024**2:raise RuntimeError('Critical native capacity')
files=['NATIVE-IMPORTED-IDENTITY.json','PRE-RUN-SCOPE-DESTINATION.json','NATIVE-AX-000.json','NATIVE-AX-014.json','NATIVE-AX-030.json','NATIVE-AX-046.json','NATIVE-AX-062.json','NATIVE-AX-078.json','NATIVE-AX-092.json','NATIVE-AX-100.json','NATIVE-AX-SAVE-EXPANDED.json','NATIVE-STABLE-000.png','NATIVE-STABLE-030.png','NATIVE-STABLE-062.png','NATIVE-STABLE-078.png','NATIVE-STABLE-092.png','NATIVE-STABLE-SAVE-EXPANDED.png']
gate={'atUTC':now(),'nativeUUID':'35B80766-432A-4690-96C7-419AD7A90280','actions':61,'sourceCommit':'a5a36f8539d60fe5223eaa7ba0e16ce24b2a9a71','artifactCommit':'7cfe7984b7f3a2ae67b4d3f024f1278f808761b4','signedSHA256':'5ffbaa301926fa1fa94bb18368b0ec27120843f7f2ce6ecc16e519418fb86a07','observedNativeGates':['Any over full three unique titles with Contains','Count3 and exact folder before content; exact title comparisons and Seen0/1/2 checks','Get file of type com.apple.webarchive from original Repeat Item','Set Name consumes File of Type and title.rich.webarchive metadata only','Batch files contains Renamed Item outputs','Count3 before Save','Save consumes Batch files; Ask Where to Save checked; Overwrite if File Exists unchecked','Count3 returned files required; final receipt demands independent byte inspection'],'files':[{'name':n,'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest()} for n in files],'sourceScope':rows,'outputDirectory':str(outdir),'outputEmpty':True,'pressure':pressure,'diskFreeBytes':shutil.disk_usage(str(b)).free}
gatehash=put('NATIVE-GATE.json',gate)
put('ONE-EXPORT-INTENT.json',{'atUTC':now(),'nativeUUID':gate['nativeUUID'],'gateSHA256':gatehash,'maxRuns':1,'maximumSeconds':180,'newOutputByteCap':64*1024**2,'exactDestination':str(outdir),'destinationSelection':'Normal native Ask Where to Save; exact fresh directory only','noNotesOrNotebookMutation':True,'automaticRetry':False,'status':'DISPATCHING_ONCE'})
output=p/'CLI-RETURN-TRANSIENT.txt';cmd=pre+['/usr/bin/shortcuts','run',gate['nativeUUID'],'--output-path',str(output),'--output-type','public.plain-text']
start=time.monotonic()
with (p/'RUN-STDOUT.txt').open('xb') as out,(p/'RUN-STDERR.txt').open('xb') as err:
 child=subprocess.Popen(cmd,stdout=out,stderr=err,start_new_session=True)
 put('RUN-PROCESS.json',{'atUTC':now(),'pid':child.pid,'pgid':os.getpgid(child.pid),'cmd':cmd,'deadlineUTC':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=180)).isoformat()})
 samples=[];reason=None
 while child.poll() is None:
  elapsed=time.monotonic()-start
  try:
   pressure=int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=3))
   rss=subprocess.run(['/bin/ps','-o','rss=','-p',str(child.pid)],capture_output=True,text=True,timeout=3).stdout.strip()
   entries=[f for f in outdir.iterdir() if f.is_file() and not f.is_symlink()]
   size=sum(f.stat().st_size for f in entries)
   samples.append({'atUTC':now(),'elapsedSeconds':round(elapsed,3),'pressure':pressure,'ownCLIRSSKiB':rss,'outputEntries':len(entries),'outputBytes':size})
   if pressure>=4:reason='CRITICAL_PRESSURE_UNCERTAIN';break
   if size>64*1024**2:reason='NEW_OUTPUT_CAP_UNCERTAIN';break
   if rss and int(rss)>256*1024:reason='OWN_CLI_RSS_CAP_UNCERTAIN';break
  except Exception as e:samples.append({'atUTC':now(),'monitorError':str(e)})
  if elapsed>=180:reason='TIMEOUT_UNCERTAIN';break
  time.sleep(2)
 if reason:
  child.terminate()
  try:child.wait(timeout=8)
  except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
 else:child.wait()
retained=None
if output.exists():
 raw=output.read_bytes()
 f=p/'CLI-RETURN-RETAINED.txt';f.write_bytes(raw);os.chown(f,501,20)
 retained={'originalPath':str(output),'retainedPath':str(f),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'retainedSHA256':hashlib.sha256(f.read_bytes()).hexdigest(),'capturedAtUTC':now()}
result={'atUTC':now(),'exitCode':child.returncode,'elapsedSeconds':round(time.monotonic()-start,3),'terminationReason':reason,'runCount':1,'nativeUUID':gate['nativeUUID'],'samples':samples,'retainedCLIText':retained,'stdout':(p/'RUN-STDOUT.txt').read_text(errors='replace'),'stderr':(p/'RUN-STDERR.txt').read_text(errors='replace'),'currentOutputFiles':[{'name':f.name,'bytes':f.stat().st_size,'isSymlink':f.is_symlink()} for f in outdir.iterdir()],'rawWebArchiveAcceptance':'PENDING independent file/plist/resource readback'}
rh=put('RUN-RESULT.json',result)
print(json.dumps({'resultSHA256':rh,'exitCode':result['exitCode'],'elapsedSeconds':result['elapsedSeconds'],'terminationReason':reason,'runCount':1,'retainedCLIText':retained,'currentOutputFiles':result['currentOutputFiles'],'stdout':result['stdout'],'stderr':result['stderr']},ensure_ascii=False))
