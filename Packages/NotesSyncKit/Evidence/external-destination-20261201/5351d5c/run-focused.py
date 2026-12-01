from pathlib import Path
import os,sys,subprocess,hashlib,json,time,datetime,signal
root=Path('/Users/m1/builds/notebook-notes-external-5351d5c')
manifest=json.loads((root/'source-manifest.json').read_text())
for f,h in manifest['files'].items(): assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
scratch=Path('/Users/m1/caches/DerivedData/notes-external-5351d5c')
cmd=['xcrun','swift','test','--package-path',str(root/'Packages/NotesSyncKit'),'--scratch-path',str(scratch),'--jobs','2','--filter','NotesSyncExternalDestinationTests|NotesSyncCancellationTests|NotesSyncEntryWindowTests|NotesSyncBatchTests.testLostAckReplayReturnsSameReceiptAndRejectsDifferentContent|NotesSyncBatchTests.testAllBatchBoundariesAndReorderedInventory|NotesSyncBatchTests.testFilesCommittedBeforeSessionAckRecoverExactly']
report={'source_sha':manifest['source_sha'],'package_tree':manifest['package_tree'],'command':cmd,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'running','toolchain':subprocess.check_output(['xcrun','swift','--version'],text=True),'source_manifest_sha256':hashlib.sha256((root/'source-manifest.json').read_bytes()).hexdigest(),'runner_pid':os.getpid()}
(root/'run.json').write_text(json.dumps(report,indent=2))
start=time.monotonic()
with (root/'focused-tests.log').open('w') as log:
 p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 report['swift_pid']=p.pid;(root/'run.json').write_text(json.dumps(report,indent=2))
 try: result=p.wait(timeout=300)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
  result=124
report.update({'status':'finished','exit_code':result,'elapsed_seconds':time.monotonic()-start,'finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'log_sha256':hashlib.sha256((root/'focused-tests.log').read_bytes()).hexdigest(),'source_unchanged':all(hashlib.sha256((root/f).read_bytes()).hexdigest()==h for f,h in manifest['files'].items()),'disk_after':subprocess.check_output(['df','-k','/System/Volumes/Data'],text=True)})
(root/'run.json').write_text(json.dumps(report,indent=2))
