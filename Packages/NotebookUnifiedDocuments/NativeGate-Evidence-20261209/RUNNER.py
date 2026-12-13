from pathlib import Path
import json,subprocess,os,time,hashlib,signal,fcntl,shutil,re
root=Path('/Users/m1/builds/notebook-recovery-unified-f19b6fc7');ev=root/'evidence-native-01';plan=json.loads((root/'inputs/FINAL-STORAGE-PLAN.json').read_text());env=os.environ.copy();assert not any(x.startswith('PINKHA_') for x in env);env['NOTEBOOK_UNIFIED_DOCUMENTS_ROOT']=str(root/'original-b849')
lock=(root/'native-operation.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);assert shutil.disk_usage(root).free>=4*1024**3
cmd=['swift','test','--jobs','2','--package-path',str(root/'resolution-source/Packages/NotebookUnifiedDocuments'),'--scratch-path',plan['derived'],'--cache-path',plan['packages'],'--disable-automatic-resolution','--skip-update','--filter','NotebookUnified(EditorStorage|ScopedOperation)Tests']
expected=[]
for f in (root/'resolution-source/Packages/NotebookUnifiedDocuments/Tests/NotebookUnifiedDocumentsTests').glob('*Tests.swift'):
 expected+=re.findall(r'func (test\w+)\(',f.read_text())
assert len(expected)==21
run={'source_sha':'74a7d49cec5f31a6f19c5738fa394a790b7f28b6','sdk_sha':'b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599','command':cmd,'at_start':time.time(),'expected_test_methods':expected,'producer_acceptance_flags':'absent','storage_plan':plan,'manual_SwiftPM_reason':'Original mac-storage build only dispatches xcodebuild; original plan used with explicit byte budget and unique lock.'};(ev/'RUN.json').write_text(json.dumps(run,indent=2)+'\n');shutil.copyfile(__file__,ev/'RUNNER.py')
with (ev/'native.log').open('wb') as log:
 p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True);(ev/'PROCESS.json').write_text(json.dumps({'pid':p.pid,'at':time.time(),'command':cmd},indent=2)+'\n')
 try:code=p.wait(timeout=900);timed_out=False
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
  code=p.returncode;timed_out=True
changed=[];checked=0
for receipt,target in [('NOTEBOOK-SOURCE-74a7d49.json','resolution-source'),('B849-SOURCE.json','original-b849')]:
 data=json.loads((root/'inputs'/receipt).read_text())
 for row in data['files']:
  f=root/target/row['path'];b=f.read_bytes();blob=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest();checked+=1
  if blob!=row['blob'] or (f.stat().st_mode&0o777)!=int(row['mode'][-3:],8):changed.append({'target':target,'path':row['path'],'expected_blob':row['blob'],'actual_blob':blob})
text=(ev/'native.log').read_text(errors='replace');passed=[name for name in expected if any(name in line and ' passed (' in line for line in text.splitlines())];failed=[line for line in text.splitlines() if (' failed ' in line or 'error:' in line)];summary=[line for line in text.splitlines() if 'Executed ' in line or 'Test Suite' in line]
result={'exit_code':code,'timed_out':timed_out,'duration_seconds':time.time()-run['at_start'],'test_count_expected':21,'test_count_passed':len(passed),'passed_methods':passed,'missing_passes':sorted(set(expected)-set(passed)),'failure_lines':failed,'summary':summary,'source_files_verified':checked,'source_changes':changed,'log_bytes':(ev/'native.log').stat().st_size,'log_sha256':hashlib.sha256((ev/'native.log').read_bytes()).hexdigest(),'available_bytes_after':shutil.disk_usage(root).free};result['status']='PASS' if code==0 and not timed_out and len(passed)==21 and not changed and not failed else 'FAIL';(ev/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(0 if result['status']=='PASS' else 1)
