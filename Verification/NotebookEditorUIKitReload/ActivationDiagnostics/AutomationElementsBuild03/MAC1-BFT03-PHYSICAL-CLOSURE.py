import pathlib,json,hashlib,os,stat,time,fcntl,subprocess,importlib.util
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');ev=root/'native-uikit4-diagnostic-build-03';control=root/'native-uikit4-automation01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert not (ev/'PHYSICAL-CLOSURE.json').exists()
assert sha(control/'run_uikit4.py')=='98332beb9c7230a11bcc5131ba555f378f4a0526434acadefe7ce013eac96b3e'
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='build';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json').read_text());env=m.original_environment()
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for path in locks:
  h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 result=json.loads((ev/'RESULT.json').read_text());assert sha(ev/'RESULT.json')=='65bdec2ee237305ccb999a3338cd48c0b09382b9bfd8742fd635f734c96a1469' and result['status']=='PASS_BFT_SIGNATURES_RESOURCES' and result['exitCode']==0 and result['ownedPhaseClosure']['ownedGroupClosed']
 dispatch=json.loads((ev/'DISPATCH.json').read_text());lease_path=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/40468b72adab42877bc28607.json');lease=json.loads(lease_path.read_text());assert lease['state']=='finished' and lease['exit_code']==0
 pids={dispatch['pid'],lease['pid'],lease['child_pid']};groups={dispatch['runnerIdentity']['pgid']}
 phases=[]
 for p in sorted(ev.glob('PROCESS-*.json')):
  d=json.loads(p.read_text());pids.update([d['identity']['pid'],d['runnerPID']]);groups.add(d['identity']['pgid'])
  ep=ev/('OWNED-PHASE-EXIT-'+d['phase']+'.json');v=json.loads(ep.read_text());assert v['identity']==d['identity'] and v['ownedGroupClosed'] and v['childReaped'] and not v['ownedGroupStillExists'];phases.append({'phase':d['phase'],'exitSHA256':sha(ep)})
 pids=sorted(pids);groups=sorted(groups);samples=[]
 for n in range(2):
  rows=[]
  for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
   row=line.strip().split(None,3)
   if len(row)==4 and (int(row[0])in pids or int(row[2])in groups):rows.append({'pid':int(row[0]),'ppid':int(row[1]),'pgid':int(row[2]),'comm':row[3]})
  samples.append({'at':m.utc(),'knownPIDs':pids,'recordedGroups':groups,'remaining':rows});assert not rows,rows
  if n==0:time.sleep(1.2)
 source=m.verify_source();pins={x['identity']:x for x in json.loads(m.BASELINE.read_text())['pins']};plan=result['plan'];checkouts=m.checkout_snapshot(plan,pins,env,True);cache=m.cache_snapshot(plan,pins,env)
 app,descriptor,app_manifest=m.test_host_admission(plan,result,ev,env)
 current_products=m.bundle_manifest(pathlib.Path(plan['derived'])/'Build/Products')
 (ev/'CURRENT-PRODUCTS-MANIFEST.json').write_text(json.dumps({'sourceSHA':m.SOURCE_SHA,'files':current_products,'BFTResultSHA256':sha(ev/'RESULT.json')},indent=2)+'\n')
 preserved_roots=[]
 for name in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01','historical-uikit4-5e-diagnostic-native01']:
  oldroot=root/name;preserved=json.loads((oldroot/'PRODUCTS-MANIFEST.json').read_text());bad=[]
  for row in preserved['files']:
   p=oldroot/'Products'/row['path']
   if not p.is_file()or p.stat().st_size!=row['bytes']or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode']or sha(p)!=row['sha256']:bad.append(row['path'])
  assert len(preserved['files'])==301 and not bad,bad;preserved_roots.append({'path':str(oldroot/'Products'),'members':301,'manifestSHA256':sha(oldroot/'PRODUCTS-MANIFEST.json')})
 assert json.loads(lease_path.read_text())==lease
 r=subprocess.run(['/bin/launchctl','bootout','gui/501/'+dispatch['label']],capture_output=True,text=True,timeout=10);(ev/'GUI-RETURN.json').write_text(json.dumps({'at':m.utc(),'label':dispatch['label'],'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2)+'\n');assert r.returncode==0,r.stderr
 for name,value in [('CLOSURE-SOURCE.json',source),('CLOSURE-CHECKOUTS.json',checkouts),('CLOSURE-CACHE.json',cache),('CLOSURE-LEASE.json',lease)]:(ev/name).write_text(json.dumps(value,indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
receipt={'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'phase':'build','resultSHA256':sha(ev/'RESULT.json'),'actualStatus':'PASS_BFT_SIGNATURES_RESOURCES; original Xcode natural0 for published public automationElements fixture','knownPIDs':pids,'knownGroups':groups,'absenceSamples':samples,'originalOwnedPhases':phases,'originalLocksFree':[str(p)for p in locks],'sourceFiles':source['entryCount'],'sourceMismatches':source['mismatches'],'checkoutsSHA256':sha(ev/'CLOSURE-CHECKOUTS.json'),'cacheSHA256':sha(ev/'CLOSURE-CACHE.json'),'leaseState':lease['state'],'leaseSHA256':sha(ev/'CLOSURE-LEASE.json'),'historicalProductsPreserved':preserved_roots,'currentDerivedProducts':{'members':len(current_products),'appMembers':len(app_manifest['files']),'manifestSHA256':sha(ev/'CURRENT-PRODUCTS-MANIFEST.json'),'descriptorSHA256':sha(descriptor),'nativeAcceptanceClaim':False},'originalFourPinsUnchanged':True,'nativeCasesExecuted':0,'returnedForecast':{'remainingOwnNEWBytes':289779712,'ownRAMNeedGiB':3.0,'newVerifiedRetentionReservationBytes':247091200,'totalEntryOwnNEWBytes':536870912},'custodyScope':'Recorded original BFT runner/child PIDs and recorded private groups, plus lease Xcode child PID. New current5e retention ran through the original recorded retain-uikit4-products phase before build; historical0374 was not reused as completion. No invented unrecorded group or global descendant claim.','noAutomaticSuccessor':True,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
with (ev/'PHYSICAL-CLOSURE.json').open('x')as h:h.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'path':str(ev/'PHYSICAL-CLOSURE.json'),'sha256':sha(ev/'PHYSICAL-CLOSURE.json'),'at':receipt['at'],'PIDs':len(pids),'PGs':len(groups),'sourceFiles':source['entryCount'],'historicalProducts':301*3,'freeDiskBytes':receipt['freeDiskBytes'],'returned':receipt['returnedForecast'],'nativeCasesExecuted':0}))
