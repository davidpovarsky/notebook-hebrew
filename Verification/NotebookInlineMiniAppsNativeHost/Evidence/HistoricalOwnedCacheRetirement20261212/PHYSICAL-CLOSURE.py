import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,importlib.util,stat,sys
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439');E=R/'closed-workspace14-five-caches-retirement-01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert not (E/'PHYSICAL-CLOSURE.json').exists();assert sha(E/'RESULT.json')=='f712ad459f537aac45be2507e42c6bd4fb2818fe78d56c24ff89ab407e2092b0'
j=json.loads((E/'RESULT.json').read_text());assert j['status']=='EXACT_FIVE_OWNED_COMPILER_CACHES_RETIRED' and j['controllerPID']==j['privatePG']==1703 and j['deletionInvoked'] and len(j['pathsChanged'])==len(j['retiredPaths'])==5 and j['allProtectedBytesUnchanged']
samples=[]
for n in range(2):
 lines=subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=8).splitlines();matched=[]
 for line in lines:
  f=line.strip().split(None,3)
  if len(f)==4 and (int(f[0])==j['controllerPID'] or int(f[2])==j['privatePG']):matched.append(f)
 samples.append({'at':utc(),'matched':matched});assert not matched,matched
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 assert sha(R/'native-workspace14-b0f404c/run_workspace14.py')=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
 spec=importlib.util.spec_from_file_location('original_workspace14',R/'native-workspace14-b0f404c/run_workspace14.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.MANIFEST=json.loads((m.CONTROL/'SOURCE-MANIFEST-b0f404c.json').read_text())
 s=m.verify_source();assert s['entryCount']==591 and not s['mismatches']
 lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/fddd7ec0c358609bbf733708.json');assert sha(lease)==j['finishedLeaseSHA256'] and json.loads(lease.read_text())['state']=='finished'
 collector=pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/archive-producer20-out-01/original-metadata-contract-reader.py');assert sha(collector)=='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
 cspec=importlib.util.spec_from_file_location('original_metadata_contract',collector);cm=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(cm)
 original=R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json';assert sha(original)==j['protectedProductsMetadataSHA256']
 products=json.loads(original.read_text());assert len(products['entries'])==517
 assert cm.collect(pathlib.Path(products['root']))['entries']==products['entries']
 assert sha(m.BASELINE)==sha(m.PROJECT_LOCK)==j['sevenPinsSHA256']
 for path,h in j['protectedInputReceipts'].items():assert sha(path)==h,path
 bft=json.loads((R/'native-workspace14-b0f404c-build-01/RESULT.json').read_text());assert sha(bft['descriptor']['path'])==j['descriptorSHA256']
 assert set(j['retiredPaths'])=={str(pathlib.Path('/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708')/name) for name in ['SDKExplicitPrecompiledModules','Index.noindex','ModuleCache.noindex','SDKStatCaches.noindex','CompilationCache.noindex']}
 assert set(j['retiredPaths'])=={x['path'] for x in j['knownCandidateRows']}
 for p in map(pathlib.Path,j['retiredPaths']):assert not p.exists() and not p.is_symlink()
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
st=os.statvfs('/System/Volumes/Data');v={'at':utc(),'closed':True,'resultSHA256':sha(E/'RESULT.json'),'controllerPID':j['controllerPID'],'recordedPrivatePG':j['privatePG'],'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'sourceFiles':591,'sevenPinsUnchanged':True,'currentProductEntriesPreserved':517,'allBuildProductsPreserved':True,'finishedLeaseUnchanged':True,'qualifiedCandidateBytesAsDuOnly':j['totalObservedCandidateDuBytes'],'exactFiveRetiredPaths':j['retiredPaths'],'allFiveAbsent':True,'deletionInvoked':True,'observedImmediateGlobalFreeDelta':j['observedGlobalFreeDelta'],'noExclusiveReclaimOrDuGainClaim':True,'futureAllocation':0,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,'custodyScope':'Recorded metadata controller/private group; synchronous metadata returned. No invented child/group inventory and no foreign signals.'}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}))
