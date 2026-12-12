import pathlib,json,hashlib,os,time,fcntl,subprocess,importlib.util
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'native-uikit-reload-ui01-source-stage-01';C=R/'native-uikit-reload-ui01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
j=json.loads((E/'RESULT.json').read_text())
assert j['status']=='SOURCE_STAGE_PASS' and j['controllerPID']==j['privatePG'] and j['controllerPID']>1 and j['nativeExecuted']==0
assert not (E/'PHYSICAL-CLOSURE.json').exists()
controller=j['controllerPID']
assert sha(E/'RESULT.json')=='712d53f5749c9fd6b5313839bda9d2951a2a3bd0ea13c9eceb2d3a063c7cc694'
spec=importlib.util.spec_from_file_location('original_uikit4_diagnostic',C/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text());env=m.original_environment()
assert sha(C/'run_uikit4.py')=='b06485698cf0274ebe5705e14379e099e972cc08f2a169b04c5785132746f5fa'
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env=env,text=True,timeout=10).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and (int(f[0])==controller or int(f[2])==controller):rows.append(f)
 samples.append({'at':m.utc(),'recordedPID':controller,'recordedPrivatePG':controller,'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
locks=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(h)
 source=m.verify_source();assert source['entryCount']==440 and not source['mismatches']
 pins={p['identity']:p for p in json.loads(m.BASELINE.read_text())['pins']};plan=json.loads((C/'STORAGE-PLAN.json').read_text())
 graph=json.loads((E/'ORIGINAL-GRAPH.json').read_text())
 assert m.cache_snapshot(plan,pins,env)==graph['bare'] and m.checkout_snapshot(plan,pins,env,True)==graph['checkouts']
 products=json.loads((E/'PRESERVED-CURRENT-PRODUCTS.json').read_text());base=pathlib.Path(plan['derived'])/'Build/Products'
 assert m.bundle_manifest(base)==products['files']
 assert products['status']=='Retained originald2 BFT03 Products; native1PASS3FAIL preserved, no component acceptance'
 old=json.loads((E/'SOURCE-DELTA.json').read_text());assert len(old['changes'])==6 and sum(row['before'] is not None for row in old['changes'])==2
 for row in old['changes']:
  if row['before'] is not None:assert sha(E/'old-preimages'/row['path'])==row['before']['sha256']
  else:assert not (E/'old-preimages'/row['path']).exists()
 assert sha(R/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json')=='eb5b4f9277582176fe90ac5a7bbda8e3795109733e42281fa2c7f5b07886645e'
 for dirname in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01','historical-uikit4-5e-diagnostic-native01']:
  hist=R/dirname;hm=json.loads((hist/'PRODUCTS-MANIFEST.json').read_text());assert len(hm['files'])==301
  for row in hm['files']:
   p=hist/'Products'/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and oct(p.stat().st_mode&0o777)==row['mode'] and sha(p)==row['sha256']
 assert sha(R/'native-uikit4-diagnostic-build-01/HISTORICAL-PRODUCT-RETENTION.json')=='0374fbcee52bf449bbb3589f3019cd581684bb0bfa4eacc4238d2cf1b79a90a1'
 assert sha(R/'native-uikit4-diagnostic-build-03/PHYSICAL-CLOSURE.json')=='849eab8662457e3c0957f654b9479130db5aef7e7f854866508b27d6b2550df1'
 assert sha(R/'native-uikit4-diagnostic-test-02/RESULT.json')=='2b933380b22ec0249e7ab31e5fd74842bc6ac690501dbd691f064420b46262e7'
 assert sha(R/'native-uikit4-diagnostic-test-02/PHYSICAL-CLOSURE.json')=='14e05c71d687463de77419464ef225d59e564650cce3afaab5bd755ea2ba8a77'
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
full={'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'stageResultSHA256':sha(E/'RESULT.json'),'recordedPIDs':[controller],'recordedPGs':[controller],'absenceSamples':samples,'normalLocksAvailable':j['normalLocks'],'sourceFiles':440,'sourceMismatches':[],'oldChangedFilePreimagesPreserved':2,'newSourcePathsPreviouslyAbsent':4,'oldManifestPreserved':True,'currentPriorBuildProductMembersUnchanged':len(products['files']),'priorProductsNewAcceptanceClaim':False,'historicalProductsMembersPreserved':903,'originalFourPinsUnchanged':True,'nativeExecuted':0,'returned':{'RAMGiB':.25,'NEWBytes':16*1024**2},'custodyScope':'Original stage controller and recorded private process group; synchronous metadata completed. No invented process/group inventory or foreign signals.','noAutomaticSuccessor':True,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(full,indent=2)+'\n')
print(json.dumps({'physical':full,'physicalSHA256':sha(E/'PHYSICAL-CLOSURE.json'),'resultSHA256':sha(E/'RESULT.json')}))
