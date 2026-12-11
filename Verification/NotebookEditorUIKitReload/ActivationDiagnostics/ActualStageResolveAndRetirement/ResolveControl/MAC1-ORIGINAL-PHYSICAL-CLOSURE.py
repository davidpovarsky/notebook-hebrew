import pathlib,json,hashlib,os,stat,time,fcntl,subprocess,importlib.util
root=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');ev=root/'native-uikit4-diagnostic-resolve-01';control=root/'native-uikit4-diagnostic'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert not (ev/'PHYSICAL-CLOSURE.json').exists()
assert sha(control/'run_uikit4.py')=='6fd1f74ed5a78111368e8f1d8d15ebb58bf5f98a951faf5f4e1142b55c8a85ff'
spec=importlib.util.spec_from_file_location('original_uikit4',control/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='resolve';m.EV=ev;m.MANIFEST=json.loads((root/'SOURCE-MANIFEST-RELOAD4-DIAGNOSTIC.json').read_text());env=m.original_environment()
result=json.loads((ev/'RESULT.json').read_text());assert sha(ev/'RESULT.json')=='4ebd4e903da297c436a527c06e7f85143094f081a48ce83bc27eebb61b32a61e';assert result['status']=='PASS_STRICT_GRAPH'
dispatch=json.loads((ev/'DISPATCH.json').read_text());proc=json.loads((ev/'PROCESS-resolve.json').read_text());lease_path=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/40468b72adab42877bc28607.json');lease=json.loads(lease_path.read_text());assert lease['state']=='finished' and lease['pid']==proc['identity']['pid'] and lease['exit_code']==0
pids=sorted({dispatch['pid'],proc['identity']['pid'],lease['child_pid']});groups=sorted({dispatch['runnerIdentity']['pgid'],proc['identity']['pgid']})
samples=[]
for n in range(2):
 rows=[]
 for line in m.metadata(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env).splitlines():
  row=line.strip().split(None,3)
  if len(row)==4 and (int(row[0]) in pids or int(row[2]) in groups):rows.append({'pid':int(row[0]),'ppid':int(row[1]),'pgid':int(row[2]),'comm':row[3]})
 sample={'at':m.utc(),'knownPIDs':pids,'recordedGroups':groups,'remaining':rows};samples.append(sample);assert not rows,rows
 if n==0:time.sleep(1.2)
locks=[root/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')];handles=[]
try:
 for path in locks:
  h=path.open('a');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 source=m.verify_source();pins={x['identity']:x for x in json.loads(m.BASELINE.read_text())['pins']};plan=result['plan'];checkouts=m.checkout_snapshot(plan,pins,env,True);cache=m.cache_snapshot(plan,pins,env)
 products=pathlib.Path(plan['derived'])/'Build/Products';preserved=json.loads((root/'native-uikit4-diagnostic-source-stage-01/PRESERVED-UIKIT4-PRODUCTS.json').read_text());mismatches=[]
 for row in preserved['files']:
  p=products/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:mismatches.append(row['path'])
 assert len(preserved['files'])==301 and not mismatches,mismatches
 historical=root/'historical-uikit3-accepted-49242';oldmanifest=json.loads((historical/'PRODUCTS-MANIFEST.json').read_text());oldbad=[]
 for row in oldmanifest['files']:
  p=historical/'Products'/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or oct(stat.S_IMODE(p.stat().st_mode))!=row['mode'] or sha(p)!=row['sha256']:oldbad.append(row['path'])
 assert len(oldmanifest['files'])==301 and not oldbad,oldbad
 assert json.loads(lease_path.read_text())==lease
 label=dispatch['label'];r=subprocess.run(['/bin/launchctl','bootout','gui/501/'+label],capture_output=True,text=True,timeout=10)
 (ev/'GUI-RETURN.json').write_text(json.dumps({'at':m.utc(),'label':label,'exitCode':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'signalToForeignProcess':False},indent=2)+'\n');assert r.returncode==0,r.stderr
 for name,value in [('CLOSURE-SOURCE.json',source),('CLOSURE-CHECKOUTS.json',checkouts),('CLOSURE-CACHE.json',cache),('CLOSURE-LEASE.json',lease)]: (ev/name).write_text(json.dumps(value,indent=2)+'\n')
finally:
 for h in reversed(handles):h.close()
receipt={'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'phase':'resolve','resultSHA256':sha(ev/'RESULT.json'),'knownPIDs':pids,'knownGroups':groups,'absenceSamples':samples,'originalLocksFree':[str(p) for p in locks],'sourceFiles':source['entryCount'],'sourceMismatches':source['mismatches'],'checkoutsSHA256':sha(ev/'CLOSURE-CHECKOUTS.json'),'cacheSHA256':sha(ev/'CLOSURE-CACHE.json'),'leaseState':lease['state'],'leaseSHA256':sha(ev/'CLOSURE-LEASE.json'),'currentSignedProductMembersUnchanged':301,'historicalUIKit3ProductMembersUnchanged':301,'originalFourPinsUnchanged':True,'nativeCasesExecuted':0,'returnedForecast':{'ownNeedGiB':0.5,'ownRAMNeedGiB':0.75},'custodyScope':'Original known runner, direct managed wrapper and recorded Xcode child PIDs; only recorded runner/wrapper private PGs. Two full public ps presence checks; no unrecorded PG or global descendant coverage claim.','noAutomaticSuccessor':True,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
(ev/'PHYSICAL-CLOSURE.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'receipt':receipt,'sha256':sha(ev/'PHYSICAL-CLOSURE.json')}))
