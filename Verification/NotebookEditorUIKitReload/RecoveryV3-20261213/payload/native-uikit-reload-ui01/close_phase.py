#!/usr/bin/env python3
"""Close only the recorded namespace phase; native status remains in its original result."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,os,subprocess,time
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c')
CONTROL=ROOT/'native-uikit-reload-ui01'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(path,value):
 with path.open('x') as f:json.dump(value,f,indent=2);f.write('\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['resolve','build','test']);p.add_argument('--attempt',type=int,default=1);p.add_argument('--build-attempt',type=int,default=1)
 args=p.parse_args()
 contract=json.loads((CONTROL/'CONTRACT.json').read_text());assert sha(CONTROL/'run_uikit4.py')==contract['runnerSHA256']
 spec=importlib.util.spec_from_file_location('original_reload',CONTROL/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.PHASE=args.phase;m.EV=m.phase_path(args.phase,args.attempt);m.MANIFEST=json.loads((ROOT/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text())
 env=m.original_environment();assert os.getuid()==501 and not (m.EV/'PHYSICAL-CLOSURE.json').exists()
 result=json.loads((m.EV/'RESULT.json').read_text());dispatch=json.loads((m.EV/'DISPATCH.json').read_text())
 assert result['sourceSHA']==dispatch['sourceSHA']==m.SOURCE_SHA and result['phase']==args.phase
 assert result['runnerIdentity']==dispatch['runnerIdentity']
 plan=json.loads((CONTROL/'STORAGE-PLAN.json').read_text())
 locks=[ROOT/'native-operation.lock',Path('/Users/m1/.local/state/mac-storage/locks')/plan['workspace_lock_key'],Path('/Users/m1/.local/state/mac-storage/locks')/(plan['job_key']+'.lock'),Path('/Users/m1/.local/state/mac-storage/locks')/(plan['package_key']+'.packages.lock')]
 handles=[]
 try:
  for path in locks:
   h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
  pids={dispatch['pid']};groups={dispatch['runnerIdentity']['pgid']};phases=[]
  for path in sorted(m.EV.glob('PROCESS-*.json')):
   phase=json.loads(path.read_text());identity=phase['identity']
   pids.update([identity['pid'],phase['runnerPID']]);groups.add(identity['pgid'])
   end=m.EV/('OWNED-PHASE-EXIT-'+phase['phase']+'.json');value=json.loads(end.read_text())
   assert value['identity']==identity and value['ownedGroupClosed'] and value['childReaped'] and not value['ownedGroupStillExists']
   phases.append({'phase':phase['phase'],'identity':identity,'closureSHA256':sha(end)})
  lease_path=Path('/Users/m1/.local/state/mac-storage/leases')/(plan['job_key']+'.json')
  lease=json.loads(lease_path.read_text()) if lease_path.exists() else None
  if args.phase in ['resolve','build'] and result.get('command'):
   assert lease and lease['state']=='finished' and lease['exit_code']==result['exitCode']
   pids.update([lease['pid'],lease['child_pid']])
  samples=[]
  for i in range(2):
   matches=[]
   for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
    row=line.strip().split(None,3)
    if len(row)==4 and (int(row[0]) in pids or int(row[2]) in groups):matches.append(row)
   samples.append({'at':m.utc(),'remaining':matches});assert not matches,matches
   if i==0:time.sleep(1.2)
  source=m.verify_source();pins={x['identity']:x for x in json.loads(m.BASELINE.read_text())['pins']}
  checkouts=m.checkout_snapshot(plan,pins,env,True);cache=m.cache_snapshot(plan,pins,env)
  product_check=None
  bft=result if args.phase=='build' else None
  bft_folder=m.EV
  if args.phase=='test':
   bft_folder=m.phase_path('build',args.build_attempt);bft=json.loads((bft_folder/'RESULT.json').read_text())
   ownership=json.loads((m.EV/'SIMULATOR-OWNERSHIP.json').read_text())
   devices=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env))
   matched=[d for runtime,rows in devices['devices'].items() for d in rows if d['udid']==ownership['udid']]
   assert len(matched)==1 and matched[0]['state']=='Shutdown','Owned simulator has not returned'
  if bft and bft.get('frameworkResourcesVerified'):
   for path_key,hash_key in [('APP-BUNDLE-MANIFEST.json','appBundleManifestSHA256'),('UI-RUNNER-BUNDLE-MANIFEST.json','uiRunnerBundleManifestSHA256')]:
    path=bft_folder/path_key;assert sha(path)==bft[hash_key]
    manifest=json.loads(path.read_text());assert m.bundle_manifest(Path(manifest['app']))==manifest['files']
   descriptor=Path(bft['descriptor']['path']);assert sha(descriptor)==bft['descriptor']['sha256']
   current=m.bundle_manifest(Path(plan['derived'])/'Build/Products')
   write(m.EV/'CLOSURE-CURRENT-PRODUCTS.json',{'sourceSHA':m.SOURCE_SHA,'files':current,'descriptorSHA256':sha(descriptor)})
   product_check={'members':len(current),'manifestSHA256':sha(m.EV/'CLOSURE-CURRENT-PRODUCTS.json')}
  if lease:assert json.loads(lease_path.read_text())==lease
  state=subprocess.run(['/bin/launchctl','print','gui/501/'+dispatch['label']],capture_output=True,text=True,timeout=10)
  (m.EV/'LAUNCHCTL-TERMINAL.txt').write_text(state.stdout+state.stderr)
  assert state.returncode==0 and 'state = not running' in state.stdout
  bootout=subprocess.run(['/bin/launchctl','bootout','gui/501/'+dispatch['label']],capture_output=True,text=True,timeout=10)
  write(m.EV/'GUI-RETURN.json',{'label':dispatch['label'],'returncode':bootout.returncode,'stdout':bootout.stdout,'stderr':bootout.stderr})
  assert bootout.returncode==0
  absent=subprocess.run(['/bin/launchctl','print','gui/501/'+dispatch['label']],capture_output=True,text=True,timeout=10)
  assert absent.returncode!=0
  write(m.EV/'CLOSURE-SOURCE.json',source);write(m.EV/'CLOSURE-CHECKOUTS.json',checkouts);write(m.EV/'CLOSURE-CACHE.json',cache)
  if lease:write(m.EV/'CLOSURE-LEASE.json',lease)
  receipt={'schema':1,'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'phase':args.phase,'resultSHA256':sha(m.EV/'RESULT.json'),'originalResultStatus':result['status'],'actualNativeCases':result.get('executedCases',0),'knownPIDs':sorted(pids),'knownGroups':sorted(groups),'absenceSamples':samples,'ownedPhases':phases,'sourceFiles':source['entryCount'],'sourceMismatches':source['mismatches'],'fourPinsUnchanged':True,'currentProducts':product_check,'oldProductsRestored':False,'oldNamespaceModified':False,'historical301ManifestSHA256':'4af6d8fd403d1ed11ef8d10d8c1461711d08d96bc2a9609ac3c86868e3bf2ff5','historicalCustodyClaim':'Original old301 payload is unresolved; no old product was overwritten or replaced by this namespace.','futureOwnRAMBytes':0,'futureOwnNewBytes':0,'retainedOutputsNotDeleted':True,'noAutomaticSuccessor':True}
  write(m.EV/'PHYSICAL-CLOSURE.json',receipt);print(json.dumps(receipt))
 finally:
  for h in reversed(handles):h.close()
if __name__=='__main__':main()
