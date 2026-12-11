import pathlib,json,hashlib,os,time,fcntl,subprocess,importlib.util
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'native-uikit4-diagnostic-source-stage-01';C=R/'native-uikit4-diagnostic'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
j=json.loads((E/'RESULT.json').read_text())
assert j['status']=='SOURCE_STAGE_PASS' and j['controllerPID']==j['privatePG']==12249 and j['nativeExecuted']==0
assert not (E/'PHYSICAL-CLOSURE.json').exists()
spec=importlib.util.spec_from_file_location('original_uikit4_diagnostic',C/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD4-DIAGNOSTIC.json').read_text());env=m.original_environment()
assert sha(C/'run_uikit4.py')=='6fd1f74ed5a78111368e8f1d8d15ebb58bf5f98a951faf5f4e1142b55c8a85ff'
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],env=env,text=True,timeout=10).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and (int(f[0])==12249 or int(f[2])==12249):rows.append(f)
 samples.append({'at':m.utc(),'recordedPID':12249,'recordedPrivatePG':12249,'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
locks=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(h)
 source=m.verify_source();assert source['entryCount']==436 and not source['mismatches']
 pins={p['identity']:p for p in json.loads(m.BASELINE.read_text())['pins']};plan=json.loads((C/'STORAGE-PLAN.json').read_text())
 graph=json.loads((E/'ORIGINAL-GRAPH.json').read_text())
 assert m.cache_snapshot(plan,pins,env)==graph['bare'] and m.checkout_snapshot(plan,pins,env,True)==graph['checkouts']
 products=json.loads((E/'PRESERVED-UIKIT4-PRODUCTS.json').read_text());base=pathlib.Path(plan['derived'])/'Build/Products'
 assert m.bundle_manifest(base)==products['files'] and len(products['files'])==301
 app=base/'Debug-iphonesimulator/NotebookEditorSDKNativeHost.app';assert len(m.bundle_manifest(app))==131
 bft=json.loads((R/'native-uikit4-build-01/RESULT.json').read_text());assert sha(bft['descriptor']['path'])==bft['descriptor']['sha256']
 old=json.loads((E/'SOURCE-DELTA.json').read_text());assert len(old['changes'])==1
 for row in old['changes']:assert sha(E/'old-preimages'/row['path'])==row['before']['sha256']
 assert sha(R/'SOURCE-MANIFEST-RELOAD4.json')=='0915c09009a348cdf3025997e756ebe922458529e0d5e19d8b80d26a713c12e8'
 hist=R/'historical-uikit3-accepted-49242';hm=json.loads((hist/'PRODUCTS-MANIFEST.json').read_text());assert len(hm['files'])==301
 for row in hm['files']:
  p=hist/'Products'/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and oct(p.stat().st_mode&0o777)==row['mode'] and sha(p)==row['sha256']
 assert sha(R/'native-uikit4-test-01/RESULT.json')=='24be27408fca7b3ff17067ea33b7a3d85585e4ffba2f6971b651a5a3162058e3'
 assert sha(R/'native-uikit4-test-01/PHYSICAL-CLOSURE.json')=='347f7ae6abcf400779a07c0769d6f36fc4883aac6d650c2a5c32ba26360f4bee'
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
full={'at':m.utc(),'closed':True,'rootAgentID':m.ROOT_AGENT,'sourceSHA':m.SOURCE_SHA,'stageResultSHA256':sha(E/'RESULT.json'),'recordedPIDs':[12249],'recordedPGs':[12249],'absenceSamples':samples,'normalLocksAvailable':j['normalLocks'],'sourceFiles':436,'sourceMismatches':[],'oldFixturePreimagePreserved':True,'oldManifestPreserved':True,'currentProductMembersUnchanged':301,'currentAppMembersUnchanged':131,'historicalUIKit3MembersPreserved':301,'originalFourPinsUnchanged':True,'nativeExecuted':0,'returned':{'RAMGiB':.25,'NEWBytes':16*1024**2},'custodyScope':'Original stage controller and recorded private process group; synchronous metadata completed. No invented process/group inventory or foreign signals.','noAutomaticSuccessor':True,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(full,indent=2)+'\n')
print(json.dumps({'physical':full,'physicalSHA256':sha(E/'PHYSICAL-CLOSURE.json'),'resultSHA256':sha(E/'RESULT.json'),'cacheSizes':json.loads((E/'OWNED-CACHE-SIZE-READ.json').read_text())}))
