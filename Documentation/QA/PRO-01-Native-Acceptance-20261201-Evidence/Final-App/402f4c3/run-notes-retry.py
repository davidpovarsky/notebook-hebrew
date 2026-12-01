from pathlib import Path
import sys,json,hashlib,datetime,subprocess,os,signal,time,shutil,traceback,re
root=Path(__file__).parent
source=root.parent.parent/'source'
sha='402f4c3fc5c2e48c2e639e91b720e4159edae7e4'
method='testOutboxRetryRequiresExactUTF8AndPreservesOriginalQueue'
receipt=root/'notes-retry-run.json'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
if '--launch' in sys.argv:
 assert not receipt.exists() and not (root/'notes-retry-launch.json').exists(),'Inspect existing run before dispatch'
 with (root/'notes-retry-runner.log').open('x') as output:
  p=subprocess.Popen(['/usr/bin/python3',str(Path(__file__)),'--run'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
 launch={'owner':'PRO-01-native-acceptance','sourceSHA':sha,'runnerPID':p.pid,'launchedAt':now(),'driverSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 (root/'notes-retry-launch.json').write_text(json.dumps(launch,indent=2)+'\n')
 print(json.dumps(launch));sys.exit(0)
assert '--run' in sys.argv
assert not receipt.exists(),'Existing receipt must not be overwritten'
r={'owner':'PRO-01-native-acceptance','conversationID':'conv-3b3f1c5888e048daa80dd707b6a202fc','sourceSHA':sha,'state':'PREFLIGHT','startedAt':now(),'jobs':2,'selectedMethod':method,'scope':'one targeted NotesSyncKit regression; no native Notes or simulator producer'}
def save():receipt.write_text(json.dumps(r,indent=2)+'\n')
def verify():
 manifest=json.loads((root/'source-manifest.json').read_text())
 assert json.loads((root.parent.parent/'CURRENT_SOURCE.json').read_text())['sourceSHA']==sha
 for item in manifest:
  f=source/item['path']
  assert f.is_file() and not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256'],item['path']
 return len(manifest)
save()
try:
 r['trackedFilesBefore']=verify()
 scratch=Path('/Users/m1/caches/DerivedData/notebook-pro01-native-notes-retry-402f4c3')
 assert not scratch.exists(),'New owned scratch already exists: inspect before reuse'
 scratch.mkdir(parents=True)
 r['scratchPath']=str(scratch);r['freeDiskBytesBefore']=shutil.disk_usage(root).free
 cmd=['/usr/bin/xcrun','swift','test','--package-path',str(source/'Packages/NotesSyncKit'),'--scratch-path',str(scratch),'--jobs','2','--filter','NotesSyncBatchTests.'+method]
 r['command']=cmd;r['state']='RUNNING_TARGETED_TEST';r['testStartedAt']=now();save()
 start=time.monotonic()
 with (root/'notes-retry.log').open('x') as output:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
  r['testPID']=p.pid;save()
  try:r['exitCode']=p.wait(timeout=1200)
  except subprocess.TimeoutExpired:
   r['timedOut']=True;os.killpg(p.pid,signal.SIGTERM)
   try:r['exitCode']=p.wait(timeout=20)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);r['exitCode']=p.wait(timeout=10)
 r['wallSeconds']=time.monotonic()-start
 log=(root/'notes-retry.log').read_bytes();text=log.decode(errors='replace')
 r['logSHA256']=hashlib.sha256(log).hexdigest()
 passed=[line for line in text.splitlines() if line.startswith('Test Case ') and ' passed (' in line]
 failed=[line for line in text.splitlines() if line.startswith('Test Case ') and ' failed (' in line]
 counts=[{'executed':int(n),'failures':int(f)} for n,f in re.findall(r'Executed (\d+) tests?, with (\d+) failures?',text)]
 r['passedCaseLines']=passed;r['failedCaseLines']=failed;r['reportedCounts']=counts
 r['selectedCaseCount']=len(passed)+len(failed)
 r['exactOnePassed']=len(passed)==1 and method in passed[0] and not failed and bool(counts) and all(c=={'executed':1,'failures':0} for c in counts)
 r['trackedFilesAfter']=verify();r['sourceZeroMismatches']=True
 r['state']='TARGETED_TEST_PASSED' if r['exitCode']==0 and r['exactOnePassed'] else 'TARGETED_TEST_FAILED'
 r['finishedAt']=now();r['freeDiskBytesAfter']=shutil.disk_usage(root).free;save()
 print(json.dumps(r));sys.exit(0 if r['state']=='TARGETED_TEST_PASSED' else 1)
except Exception as e:
 r['state']='PREFLIGHT_OR_RUNNER_FAILED';r['error']=str(e);r['traceback']=traceback.format_exc();r['finishedAt']=now();save();raise
