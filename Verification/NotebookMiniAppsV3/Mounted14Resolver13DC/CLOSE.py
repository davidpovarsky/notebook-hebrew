"""Independent closure for this exact original mounted14 resolver invocation."""
from pathlib import Path
import os,sys,json,hashlib,fcntl,importlib.util,subprocess,plistlib,re,stat,time,traceback
sys.dont_write_bytecode=True
ROOT=Path('/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c')
CONTROL=ROOT/'original-resolver13dc-control';EV=ROOT/'evidence-resolve-controller13dc-01';CHILD=ROOT/'evidence-resolve-sdk-13dc-01'
SHA=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=CONTROL/'BFT_CONTROLLER.bound-resolver.py'
assert SHA(p)=='ba5f8a11881f6d0e432af8d5147fe1b6a09aafb1524c2d5804f7ba8a5ce6ada9'
spec=importlib.util.spec_from_file_location('original_custody',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert SHA(CONTROL/'native_common.py')=='689df1c7f4fb3ded1052ae9ef9f23b8c55d8ff9a95f41eb4b6b77bd4808ad2f3'
spec=importlib.util.spec_from_file_location('original_common',CONTROL/'native_common.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
def main():
 started=time.monotonic();result={'phase':'mounted14-resolve13dc-independent-closure','at':m.utc(),'native59':'NOT_RUN','native14':'NOT_RUN','BFT':'NOT_RUN'}
 locks=[]
 try:
  assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
  assert not (EV/'PHYSICAL-CLOSURE.json').exists()
  actual=json.loads((EV/'RESULT.json').read_text())
  assert actual['phase']=='original-mounted14-resolve13dc' and actual['ownerAgentID']=='agent-01487939bbb644a78cd91b7d62ec829b'
  controller=json.loads((EV/'CONTROLLER-IDENTITY.json').read_text());pids={controller['pid']};groups={controller['pgid']}
  leader=EV/'PROCESS-original-bft.json'
  if leader.exists():
   row=json.loads(leader.read_text());assert row['runnerPID']==controller['pid'];ident=row['identity'];pids.add(ident['pid']);groups.add(ident['pgid'])
   assert Path(row['command'][2])==CONTROL/'RESOLVE.py'
   for p in CHILD.glob('PROCESS-*.json'):
    assert p.name=='PROCESS-resolve.json';phase=json.loads(p.read_text())
    assert phase['runnerPID']==ident['pid'] and phase['pid']==phase['processGroup']
    pids.add(phase['pid']);groups.add(phase['processGroup'])
  samples=[]
  for i in range(2):
   samples.append({'at':m.utc(),'identities':{str(p):m.process_identity(p) for p in sorted(pids)},'groups':{str(p):m.group_exists(p) for p in sorted(groups)}})
   if not i:time.sleep(1)
  assert all(all(x is None for x in s['identities'].values()) and not any(s['groups'].values()) for s in samples)
  result.update(knownPIDs=sorted(pids),knownGroups=sorted(groups),samples=samples)
  gui=json.loads((ROOT/'resolver-entry13dc-01/GUI-BINDING.json').read_text())
  label='com.notebook.qa.1e6.mounted14-resolve13dc-yoav3ebed39c-01';plist=CONTROL/'GUI/mounted14-resolve13dc-yoav3ebed39c-01.plist'
  assert gui['label']==label and gui['plist']==str(plist) and SHA(plist)==gui['plistSHA256']
  actual_plist=plistlib.loads(plist.read_bytes());assert actual_plist['Label']==label and actual_plist['ProgramArguments']==gui['programArguments']
  domain='gui/501/'+label
  def query(command,allowed):
   cp=subprocess.run(command,capture_output=True,text=True,timeout=10)
   assert cp.returncode in allowed,(command,cp.returncode,cp.stdout,cp.stderr)
   return {'command':command,'exitCode':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr}
  before=query(['/bin/launchctl','print',domain],{0,113});raw=before['stdout']+before['stderr'];actions=[before]
  if before['exitCode']==0:
   assert str(plist) in raw and not re.search(r'^\s*pid\s*=\s*[1-9]\d*\s*$',raw,re.M)
   actions.append(query(['/bin/launchctl','bootout',domain],{0}))
  else:assert 'Could not find service' in raw and label in raw
  after=query(['/bin/launchctl','print',domain],{113});assert 'Could not find service' in after['stdout']+after['stderr'] and label in after['stdout']+after['stderr'];actions.append(after)
  result['ownGUI']=actions
  assert SHA('/Users/m1/.local/share/mac-storage/mac_storage.py')=='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
  plan=json.loads((ROOT/'RESOLVE-STORAGE-PLAN.json').read_text());assert plan['workspace']==str(ROOT/'source') and plan['job_key']=='4cf105aaefd46276d4e14471' and plan['package_key']=='384e31e70e439aa2cde56b91'
  managed=(CHILD/'PROCESS-resolve.json').exists();base=Path('/Users/m1/.local/state/mac-storage/locks')
  paths=[ROOT/'mounted14-resolve-operation.lock',c.SDK_OPERATION,base/plan['workspace_lock_key'],base/(plan['package_key']+'.packages.lock')]
  legacy=base/(plan['job_key']+'.lock')
  if legacy.exists():paths.append(legacy)
  lock_records=[]
  for p in paths:
   if not p.exists():assert not managed and p not in paths[:2];lock_records.append({'path':str(p),'exists':False,'managedNeverEntered':True});continue
   st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink() and st.st_uid==501
   f=p.open('r+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f);lock_records.append({'path':str(p),'exists':True,'normalExclusiveLockAcquired':True})
  result['locks']=lock_records
  if managed:
   lease_path=Path('/Users/m1/.local/state/mac-storage/leases')/(plan['job_key']+'.json');lease=json.loads(lease_path.read_text())
   assert lease['state']=='finished' and lease['workspace']==str(ROOT/'source') and lease['profile']=='ios-mounted14-sdk-13dc-xcode27.0-yoav3ebed39c'
   result['managedLease']={'path':str(lease_path),'sha256':SHA(lease_path),'contents':lease}
  source=c.verify_inputs();assert not source['changed'] and c.sha(c.LOCK)==c.LOCK_SHA
  result.update(state='PHYSICALLY_CLOSED_SOURCE_REVERIFIED',source=source,resultSHA256=SHA(EV/'RESULT.json'),controllerState=actual['state'],normalOwnLocksFree=True,ownGUIAbsent=True,futureRAMGiB=0,futureNewGiB=0,sourceRetained=True)
  result['newBFTAdmissionEligible']=actual['state']=='ORIGINAL_RESOLVE_PASS_PENDING_INDEPENDENT_PHYSICAL_CLOSURE'
 except BaseException as error:result.update(state='PHYSICAL_RETURN_UNQUALIFIED',error=repr(error),traceback=traceback.format_exc(),newBFTAdmissionEligible=False)
 finally:
  for f in reversed(locks):f.close()
  result.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-started)
  m.save(EV,'PHYSICAL-CLOSURE.json',result);print(json.dumps(result),flush=True)
 return 0 if result['state']=='PHYSICALLY_CLOSED_SOURCE_REVERIFIED' else 1
if __name__=='__main__':sys.exit(main())
