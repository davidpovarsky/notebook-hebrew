#!/usr/bin/env python3
"""Bind one new Notebook reload namespace to the original managed storage helper."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,os,shutil,subprocess,time,datetime
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c')
CONTROL=ROOT/'native-uikit-reload-ui01'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def record(name,value):
 with (CONTROL/name).open('x') as f:json.dump(value,f,indent=2);f.write('\n')
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--seed-cache',required=True)
 parser.add_argument('--owner-evidence',required=True)
 args=parser.parse_args()
 assert os.getuid()==501 and len(args.owner_evidence.strip())>15
 contract=json.loads((CONTROL/'CONTRACT.json').read_text())
 assert sha(CONTROL/'run_uikit4.py')==contract['runnerSHA256']
 assert not (CONTROL/'NAMESPACE-BINDING.json').exists()
 spec=importlib.util.spec_from_file_location('original_reload',CONTROL/'run_uikit4.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.MANIFEST=json.loads((ROOT/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text())
 env=m.original_environment()
 source=m.verify_source();m.expected_ledger()
 assert source['entryCount']==446
 plan=json.loads(m.metadata([m.HELPER,'plan',*m.allocation()],env))
 assert plan['workspace']==str(ROOT/'source') and plan['project']=='NotebookEditorSDK' and plan['profile']==m.PROFILE
 assert Path(plan['derived']).parent==Path('/Users/m1/caches/managed/derived')
 assert Path(plan['sources']).parent==Path('/Users/m1/caches/managed/sources')
 assert Path(plan['packages']).parent==Path('/Users/m1/caches/managed/packages')
 assert not Path(plan['derived']).exists() and not Path(plan['sources']).exists(),'Fresh namespace would reuse existing products'
 pins={p['identity']:p for p in json.loads(m.BASELINE.read_text())['pins']}
 seed_input=Path(args.seed_cache)
 assert seed_input.is_dir() and not seed_input.is_symlink()
 seed=seed_input.resolve()
 assert seed!=Path(plan['packages']).resolve()
 assert not any(p.is_symlink() for p in (seed/'repositories').rglob('*'))
 assert not any((p/'objects/info/alternates').exists() for p in (seed/'repositories').iterdir() if p.is_dir()),'Seed cache requires separate alternate-object custody'
 seed_plan={**plan,'packages':str(seed)}
 original=m.cache_snapshot(seed_plan,pins,env)
 locks=[Path('/Users/m1/.local/state/mac-storage/locks')/plan['workspace_lock_key'],Path('/Users/m1/.local/state/mac-storage/locks')/(plan['job_key']+'.lock'),Path('/Users/m1/.local/state/mac-storage/locks')/(plan['package_key']+'.packages.lock')]
 handles=[]
 try:
  for p in locks:
   h=p.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
  destination=Path(plan['packages'])
  if destination.exists() and (destination/'repositories').exists():
   m.cache_snapshot(plan,pins,env);method='reuse-compatible-existing-package-cache'
  else:
   if destination.exists():assert destination.is_dir() and not any(destination.iterdir()),'Unqualified pre-existing cache content'
   else:destination.mkdir(parents=True,exist_ok=False)
   shutil.copytree(seed/'repositories',destination/'repositories',symlinks=False)
   method='copy-only-verified-bare-repositories'
  current=m.cache_snapshot(plan,pins,env)
  assert m.cache_snapshot(seed_plan,pins,env)==original
  record('STORAGE-PLAN.json',plan)
  binding={'schema':1,'at':m.utc(),'sourceSHA':m.SOURCE_SHA,'rootAgentID':m.ROOT_AGENT,'workspaceRoot':str(ROOT),'profile':m.PROFILE,'storagePlanSHA256':sha(CONTROL/'STORAGE-PLAN.json'),'runnerSHA256':sha(CONTROL/'run_uikit4.py'),'manifestSHA256':m.MANIFEST_SHA,'sourceFiles':source['entryCount'],'oldProductsRestored':False,'oldNamespaceModified':False,'freshDerivedAndCheckoutsAbsentAtBinding':True,'seedCache':str(seed),'seedOwnerEvidence':args.owner_evidence,'cacheMethod':method,'fourPins':pins,'originalCache':original,'currentCache':current,'helperSHA256':sha(m.HELPER),'helperImplementationSHA256':sha('/Users/m1/.local/share/mac-storage/mac_storage.py'),'compilerStarted':False}
  record('NAMESPACE-BINDING.json',binding)
  print(json.dumps(binding))
 finally:
  for h in reversed(handles):h.close()
if __name__=='__main__':main()
