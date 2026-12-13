#!/usr/bin/env python3
"""Enter one original resolve/build/test phase after fresh coordinated admission."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,os,re,subprocess,time
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c')
CONTROL=ROOT/'native-uikit-reload-ui01'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(path,value):
 with path.open('x') as f:json.dump(value,f,indent=2);f.write('\n')
def main():
 p=argparse.ArgumentParser()
 p.add_argument('phase',choices=['resolve','build','test']);p.add_argument('--attempt',type=int,default=1)
 p.add_argument('--resolver-attempt',type=int,default=1);p.add_argument('--build-attempt',type=int,default=1)
 p.add_argument('--forecast',required=True);p.add_argument('--simulator-ownership')
 args=p.parse_args()
 contract=json.loads((CONTROL/'CONTRACT.json').read_text())
 assert sha(CONTROL/'run_uikit4.py')==contract['runnerSHA256']
 assert sha(CONTROL/'submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
 spec=importlib.util.spec_from_file_location('original_reload',CONTROL/'run_uikit4.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.PHASE=args.phase;m.EV=m.phase_path(args.phase,args.attempt)
 m.MANIFEST=json.loads((ROOT/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text())
 assert os.getuid()==501 and not m.EV.exists()
 env=m.original_environment();forecast=json.loads(Path(args.forecast).read_text())
 assert forecast['hostname']==m.metadata(['/bin/hostname'],env)
 assert forecast['sourceSHA']==m.SOURCE_SHA and forecast['namespace']==str(ROOT)
 minimum={'resolve':(1.0,1.0),'build':(3.0,3.0),'test':(2.0,3.0)}[args.phase]
 assert forecast['ownNeedGiB']>=minimum[0] and forecast['ownRAMNeedGiB']>=minimum[1]
 assert forecast['osMarginGiB']>=4.0 and forecast['osRAMMarginGiB']>=2.5
 assert forecast['foreignMarginGiB']>=0.5 and forecast['foreignRAMMarginGiB']>=0.5
 admission=m.capacity(forecast,env)
 if args.phase=='test':
  assert forecast['legitimateUIAutomationAuthorizationConfirmed'] is True
  assert args.simulator_ownership
 plan=json.loads((CONTROL/'STORAGE-PLAN.json').read_text())
 binding=json.loads((CONTROL/'NAMESPACE-BINDING.json').read_text())
 assert sha(CONTROL/'STORAGE-PLAN.json')==binding['storagePlanSHA256']
 assert binding['sourceSHA']==m.SOURCE_SHA and binding['runnerSHA256']==sha(CONTROL/'run_uikit4.py')
 locks=[ROOT/'native-operation.lock',Path('/Users/m1/.local/state/mac-storage/locks')/plan['workspace_lock_key'],Path('/Users/m1/.local/state/mac-storage/locks')/(plan['job_key']+'.lock'),Path('/Users/m1/.local/state/mac-storage/locks')/(plan['package_key']+'.packages.lock')]
 handles=[]
 try:
  for path in locks:
   h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
  m.verify_source();m.expected_ledger()
  if args.phase in ['build','test']:
   prior,receipt=m.prerequisite('resolve',args.resolver_attempt,'PASS_STRICT_GRAPH')
   assert prior['plan']==plan
  if args.phase=='test':
   prior,receipt=m.prerequisite('build',args.build_attempt,'PASS_BFT_SIGNATURES_RESOURCES')
   assert prior['plan']==plan
  m.EV.mkdir()
  write(m.EV/'PHASE-FORECAST.json',forecast);write(m.EV/'ENTRY-ADMISSION.json',admission)
  if args.phase=='test':
   owner=json.loads(Path(args.simulator_ownership).read_text())
   assert owner['sourceSHA']==m.SOURCE_SHA and owner['rootAgentID']==m.ROOT_AGENT
   assert owner['workspaceRoot']==str(ROOT) and owner['exclusiveDeviceConfirmed'] is True
   write(m.EV/'SIMULATOR-OWNERSHIP.json',owner)
   # The original runner performs the actual fresh device gate once before boot.
  write(m.EV/'ENTRY.json',{'at':m.utc(),'sourceSHA':m.SOURCE_SHA,'bindingSHA256':sha(CONTROL/'NAMESPACE-BINDING.json'),'originalLocksFree':[str(x) for x in locks],'oldProductsRestored':False,'noAutochain':True})
 finally:
  for h in reversed(handles):h.close()
 name='notebook-reload-v3-3ebed39c-'+args.phase+'-'+str(args.attempt)
 command=['/usr/bin/python3',str(CONTROL/'submit_gui_job.py'),name,'/usr/bin/python3',str(CONTROL/'run_uikit4.py'),args.phase,'--attempt',str(args.attempt),'--resolver-attempt',str(args.resolver_attempt),'--build-attempt',str(args.build_attempt)]
 r=subprocess.run(command,capture_output=True,text=True,timeout=20,env=env)
 write(m.EV/'SUBMIT.json',{'command':command,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 assert r.returncode==0,r.stderr
 label=r.stdout.strip();assert label=='com.notebook.qa.1e6.'+name
 state=subprocess.run(['/bin/launchctl','print','gui/501/'+label],capture_output=True,text=True,timeout=10)
 (m.EV/'LAUNCHCTL-ENTRY.txt').write_text(state.stdout+state.stderr);assert state.returncode==0
 match=re.search(r'\bpid = (\d+)',state.stdout)
 identity=m.process_identity(int(match.group(1))) if match else None
 if identity is None and (m.EV/'RESULT.json').exists():identity=json.loads((m.EV/'RESULT.json').read_text()).get('runnerIdentity')
 assert identity is not None,'Actual owned runner identity unavailable'
 dispatch={'at':m.utc(),'sourceSHA':m.SOURCE_SHA,'phase':args.phase,'label':label,'pid':identity['pid'],'runnerIdentity':identity,'command':command,'outerObservationDeadlineEpoch':forecast['outerObservationDeadlineEpoch'],'noAutochain':True}
 write(m.EV/'DISPATCH.json',dispatch);print(json.dumps(dispatch))
if __name__=='__main__':main()
