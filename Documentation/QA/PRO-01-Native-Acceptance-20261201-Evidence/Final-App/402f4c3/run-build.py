from pathlib import Path
import sys,json,hashlib,datetime,subprocess,os,signal,time,plistlib,shutil,traceback
root=Path(__file__).parent;source=Path('/Users/m1/builds/notebook-pro01-native-718d21f-20261201/source');sha='402f4c3fc5c2e48c2e639e91b720e4159edae7e4'
if '--launch' in sys.argv:
 assert not (root/'build-run.json').exists() and not (root/'build-launch.json').exists(),'Inspect existing build before dispatch'
 gate=json.loads((root/'notes-retry-run.json').read_text())
 assert gate['sourceSHA']==sha and gate['state']=='TARGETED_TEST_PASSED' and gate['exitCode']==0 and gate['exactOnePassed'] and gate['selectedCaseCount']==1,gate
 with (root/'build-runner.log').open('x') as output:
  p=subprocess.Popen(['/usr/bin/python3',str(Path(__file__)),'--run'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
 launch={'owner':'PRO-01-native-acceptance','sourceSHA':sha,'runnerPID':p.pid,'launchedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'driverSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 (root/'build-launch.json').write_text(json.dumps(launch,indent=2)+'\n')
 print(json.dumps(launch));sys.exit(0)
assert '--run' in sys.argv
assert not (root/'build-run.json').exists(),'Existing receipt must not be overwritten'

r={'owner':'PRO-01-native-acceptance','conversationID':'conv-3b3f1c5888e048daa80dd707b6a202fc','sourceSHA':sha,'state':'PREFLIGHT','startedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'jobs':2}
receipt=root/'build-run.json'
def save():receipt.write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 gate=json.loads((root/'notes-retry-run.json').read_text())
 assert gate['sourceSHA']==sha and gate['state']=='TARGETED_TEST_PASSED' and gate['exitCode']==0 and gate['exactOnePassed'] and gate['selectedCaseCount']==1
 r['notesRegressionReceiptSHA256']=hashlib.sha256((root/'notes-retry-run.json').read_bytes()).hexdigest()
 check=json.loads((root/'source-readback.json').read_text())
 assert check['sourceSHA']==sha and check['zeroMismatches']
 for item in json.loads((root/'source-manifest.json').read_text()):
  f=source/item['path'];b=os.readlink(f).encode() if f.is_symlink() else f.read_bytes()
  assert hashlib.sha256(b).hexdigest()==item['sha256'],item['path']
 r['buildKind']='incremental-sdk-draft-and-notes-utf8';r['baseSourceSHA']='9c7df14b4281919d281388bf7cb0e12509e96161'
 for args,name in [(['/usr/bin/xcodebuild','-version'],'xcode'),(['/usr/bin/xcrun','swift','--version'],'swift')]:
  q=subprocess.run(args,capture_output=True,text=True,timeout=30);assert q.returncode==0,q.stderr
  r[name]=q.stdout.strip()
 planargs=['/Users/m1/.local/bin/mac-storage','plan','--workspace',str(source),'--project','Notebook','--profile','ios-simulator-release-candidate']
 q=subprocess.run(planargs,capture_output=True,text=True,timeout=35);assert q.returncode==0,q.stderr
 plan=json.loads(q.stdout)
 preseed=json.loads((root/'dependency-cache-preseed.json').read_text())
 assert plan==preseed['storagePlan'] and preseed['sourceSHA']==sha
 for item in preseed['ownedDestinations']:
  v=subprocess.run(['git','-C',item['path'],'rev-parse',preseed['originalPrivatePin']+'^{commit}',preseed['originalPrivatePin']+'^{tree}'],capture_output=True,text=True,timeout=10)
  assert v.returncode==0 and v.stdout.split()==[preseed['originalPrivatePin'],preseed['originalPrivateTree']],v.stderr
 r['privateCacheVerifiedBeforeResolver']=True
 r['trackedFilesBefore']=check['trackedFiles'];r['sourceZeroMismatches']=True
 r['storagePlan']=plan;(root/'storage-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
 r['loadBefore']=os.getloadavg();r['freeDiskBytesBefore']=shutil.disk_usage(root).free
 try:
  q=subprocess.run(['/usr/bin/pgrep','-x','xcodebuild'],capture_output=True,text=True,timeout=5)
  r['otherXcodebuildPIDs']=[int(x) for x in q.stdout.split()];r['targetedProcessProbeExitCode']=q.returncode
 except subprocess.TimeoutExpired:
  r['targetedProcessProbe']='TIMEOUT; optional observation only; Xcode/Swift/toolchain/storage preflight succeeded'

 cmd=['/Users/m1/.local/bin/mac-storage','build','--workspace',str(source),'--project','Notebook','--profile','ios-simulator-release-candidate','--need-gib','4','--','-hideShellScriptEnvironment','-project',str(source/'Notebook.xcodeproj'),'-scheme','NotebookUITests','-configuration','Debug','-destination','generic/platform=iOS Simulator','-disableAutomaticPackageResolution','-onlyUsePackageVersionsFromResolvedFile','-skipPackageUpdates','-resultBundlePath',str(root/'Build-402f4c3-sdk-notes.xcresult'),'-jobs','2','CODE_SIGN_IDENTITY=-','CODE_SIGNING_ALLOWED=YES','CODE_SIGNING_REQUIRED=YES','ONLY_ACTIVE_ARCH=YES','ARCHS=arm64','build-for-testing']
 r['command']=cmd;r['state']='RUNNING_BUILD';r['buildStartedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 with (root/'build.log').open('w') as f:
  p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,start_new_session=True);r['buildPID']=p.pid;save()
  start=time.monotonic()
  try:r['exitCode']=p.wait(timeout=2700)
  except subprocess.TimeoutExpired:
   r['timedOut']=True;os.killpg(p.pid,signal.SIGTERM)
   try:r['exitCode']=p.wait(timeout=20)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);r['exitCode']=p.wait(timeout=10)
  r['wallSeconds']=time.monotonic()-start
 r['logSHA256']=hashlib.sha256((root/'build.log').read_bytes()).hexdigest()
 r['state']='BUILD_PASSED' if r['exitCode']==0 else 'BUILD_FAILED'
 if r['exitCode']==0:
  products=Path(plan['derived'])/'Build/Products'
  r['xctestrun']=[str(p) for p in products.glob('NotebookUITests*.xctestrun')]
  app=products/'Debug-iphonesimulator/Notebook.app';r['app']=str(app)
  v=plistlib.loads((app/'Info.plist').read_bytes());r['appIdentifier']=v.get('CFBundleIdentifier');r['version']=v.get('CFBundleShortVersionString');r['build']=v.get('CFBundleVersion')
  r['binaryHashes']={}
  for rel in ['Notebook','Notebook.debug.dylib','Frameworks/NotebookKit.framework/NotebookKit']:
   f=app/rel
   if f.is_file():r['binaryHashes'][rel]=hashlib.sha256(f.read_bytes()).hexdigest()
 for item in json.loads((root/'source-manifest.json').read_text()):
  f=source/item['path'];assert f.is_file() and not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256'],item['path']
 r['trackedFilesAfter']=check['trackedFiles'];r['sourceZeroMismatches']=True
 r['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();r['freeDiskBytesAfter']=shutil.disk_usage(root).free;save()
except BaseException as e:
 r['state']='PREFLIGHT_OR_RUNNER_FAILED';r['error']=str(e);r['traceback']=traceback.format_exc();r['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();raise
print(json.dumps(r),flush=True)
