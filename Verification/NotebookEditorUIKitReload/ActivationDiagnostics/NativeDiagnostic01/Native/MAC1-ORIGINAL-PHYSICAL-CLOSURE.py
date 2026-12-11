import pathlib,json,hashlib,os,stat,time,fcntl,subprocess,importlib.util,re
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');ev=root/'native-uikit4-diagnostic-test-01';control=root/'native-uikit4-diagnostic-format02';bft=root/'native-uikit4-diagnostic-build-02'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert not (ev/'PHYSICAL-CLOSURE.json').exists()
assert sha(control/'run_uikit4.py')=='e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a'
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='test';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json').read_text());env=m.original_environment()
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for path in locks:
  h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 result=json.loads((ev/'RESULT.json').read_text());assert sha(ev/'RESULT.json')=='9b2ba94957656380812dd697d91620dcae93d5468d4b7c8d630089976560ba02' and result['status']=='FAIL' and result['executedCases']==4
 assert result['shutdownExitCode']==0 and result['inputsUnchanged'] is True
 build=json.loads((bft/'RESULT.json').read_text());assert sha(bft/'RESULT.json')=='6bd3fe8034871a2bdd7274ba899a9a676e8f1a7c8c7fa88dd887f0b713264f12'
 assert sha(bft/'PHYSICAL-CLOSURE.json')=='42af41abde8f883fb1343852451c929ba476aa09bfeed034232ca9ec7d9aad38'
 dispatch=json.loads((ev/'DISPATCH.json').read_text());owner=json.loads((ev/'SIMULATOR-OWNERSHIP.json').read_text())
 assert sha(ev/'SIMULATOR-OWNERSHIP.json')=='f6be05d34ef8c080c80c26b6b6a2aa107cc258602f26f67d0fd54e8f2ea735c0'
 assert owner['udid']==result['simulator']=='2982A12E-3932-4539-AD74-80827F789A42' and owner['rootAgentID']==m.ROOT_AGENT and owner['sourceSHA']==m.SOURCE_SHA
 pids={dispatch['pid'],42043};groups={dispatch['runnerIdentity']['pgid']}
 phase_closures=[]
 for p in ev.glob('PROCESS-*.json'):
  d=json.loads(p.read_text());pids.update([d['identity']['pid'],d['runnerPID']]);groups.add(d['identity']['pgid'])
  c=ev/('OWNED-PHASE-EXIT-'+d['phase']+'.json');v=json.loads(c.read_text());assert v['childReaped'] is True and v['ownedGroupClosed'] is True
  phase_closures.append({'phase':d['phase'],'sha256':sha(c),'pid':v['pid'],'childReaped':True,'ownedGroupClosed':True})
 pids=sorted(pids);groups=sorted(groups);samples=[]
 for n in range(2):
  rows=[]
  for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
   row=line.strip().split(None,3)
   if len(row)==4 and (int(row[0]) in pids or int(row[2]) in groups):rows.append({'pid':int(row[0]),'ppid':int(row[1]),'pgid':int(row[2]),'comm':row[3]})
  devices=json.loads(m.metadata(['/usr/bin/xcrun','simctl','list','devices','-j'],env));matches=[d for rt,ds in devices['devices'].items() if rt==owner['runtime'] for d in ds if d['udid']==owner['udid']]
  assert len(matches)==1 and matches[0]['state']=='Shutdown' and matches[0]['name']==owner['name'] and matches[0]['deviceTypeIdentifier']==owner['deviceTypeIdentifier']
  samples.append({'at':m.utc(),'knownPIDs':pids,'recordedGroups':groups,'remaining':rows,'ownedDevice':matches[0]});assert not rows,rows
  if n==0:time.sleep(1.2)
 source=m.verify_source();pins={x['identity']:x for x in json.loads(m.BASELINE.read_text())['pins']};plan=result['plan'];checkouts=m.checkout_snapshot(plan,pins,env,True);cache=m.cache_snapshot(plan,pins,env)
 app=pathlib.Path(build['app']);app_manifest=json.loads((bft/'APP-BUNDLE-MANIFEST.json').read_text());assert sha(bft/'APP-BUNDLE-MANIFEST.json')==build['appBundleManifestSHA256'];assert m.bundle_manifest(app)==app_manifest['files'];assert sha(build['descriptor']['path'])==build['descriptor']['sha256']
 preserved_roots=[]
 for historical_name in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01']:
  oldroot=root/historical_name;preserved=json.loads((oldroot/'PRODUCTS-MANIFEST.json').read_text());bad=[]
  for row in preserved['files']:
   p=oldroot/'Products'/row['path']
   if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:bad.append(row['path'])
  assert len(preserved['files'])==301 and not bad,bad
  preserved_roots.append({'path':str(oldroot/'Products'),'members':301,'manifestSHA256':sha(oldroot/'PRODUCTS-MANIFEST.json')})
 lease_path=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/40468b72adab42877bc28607.json');lease=json.loads(lease_path.read_text());assert lease['state']=='finished'
 r=subprocess.run(['/bin/launchctl','bootout','gui/501/'+dispatch['label']],capture_output=True,text=True,timeout=10);(ev/'GUI-RETURN.json').write_text(json.dumps({'at':m.utc(),'label':dispatch['label'],'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
 for name,value in [('CLOSURE-SOURCE.json',source),('CLOSURE-CHECKOUTS.json',checkouts),('CLOSURE-CACHE.json',cache),('CLOSURE-EXISTING-BFT-LEASE.json',lease)]: (ev/name).write_text(json.dumps(value,indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
log=(ev/'test.log').read_text();test_rows=re.findall(r"Test Case '-\[.*? (test\w+)\]' (passed|failed) \(([^)]+)\)",log)
assert len(test_rows)==4 and sum(x[1]=='passed' for x in test_rows)==1 and sum(x[1]=='failed' for x in test_rows)==3
receipt={'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'phase':'test','resultSHA256':sha(ev/'RESULT.json'),'knownPIDs':pids,'knownGroups':groups,'absenceSamples':samples,'originalLocksFree':[str(p) for p in locks],'sourceFiles':source['entryCount'],'sourceMismatches':source['mismatches'],'checkoutsSHA256':sha(ev/'CLOSURE-CHECKOUTS.json'),'cacheSHA256':sha(ev/'CLOSURE-CACHE.json'),'nativeUsesManagedLease':False,'existingBFTLeaseState':lease['state'],'existingBFTLeaseSHA256':sha(ev/'CLOSURE-EXISTING-BFT-LEASE.json'),'appMembersUnchanged':len(app_manifest['files']),'appManifestSHA256':sha(bft/'APP-BUNDLE-MANIFEST.json'),'descriptorSHA256':sha(build['descriptor']['path']),'historicalProductsPreserved':preserved_roots,'originalFourPinsUnchanged':True,'nativeCasesExecuted':4,'observedTestRows':[{'method':x[0],'outcome':x[1],'duration':x[2]} for x in test_rows],'observedPassed':1,'observedFailed':3,'nativeAcceptance':False,'originalPhaseClosures':phase_closures,'returnedForecast':{'ownNeedGiB':.375,'ownRAMNeedGiB':3.0},'custodyScope':'Recorded original native/entry PIDs, appPID42043 from the actual current native test log, and only recorded private groups. No new device was created. No invented app group or global descendant claim.','noAutomaticSuccessor':True,'ownedDevicePreservedShutdown':owner['udid'],'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
with (ev/'PHYSICAL-CLOSURE.json').open('x') as h:h.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt':receipt,'sha256':sha(ev/'PHYSICAL-CLOSURE.json')}))
