import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,importlib.util
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'closed-build03-compiler-cache-qualification-01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert not (E/'PHYSICAL-CLOSURE.json').exists();assert sha(E/'RESULT.json')=='3a29b9ea5401af8719ee45c010e7571a742d6fdcfbcfe2346661ac77f994c175'
j=json.loads((E/'RESULT.json').read_text());assert j['status']=='READ_ONLY_QUALIFICATION_COMPLETE' and j['controllerPID']==j['privatePG']==65778 and not j['deletionInvoked'] and j['pathsChanged']==[]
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
 spec=importlib.util.spec_from_file_location('original_uikit4',R/'native-uikit4-automation01/run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json').read_text())
 s=m.verify_source();assert s['entryCount']==436 and not s['mismatches']
 lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/40468b72adab42877bc28607.json');assert sha(lease)==j['finishedLeaseSHA256']
 products=json.loads((R/'native-uikit4-diagnostic-build-03/CURRENT-PRODUCTS-MANIFEST.json').read_text());assert m.bundle_manifest(pathlib.Path('/Users/m1/caches/managed/derived/40468b72adab42877bc28607/Build/Products'))==products['files']
 for row in j['historicalProducts']:assert sha(pathlib.Path(row['path'])/'PRODUCTS-MANIFEST.json')==row['manifestSHA256']
 for row in j['knownCandidateRows']:
  p=pathlib.Path(row['path']);assert p.exists()==row['exists'] and p.is_symlink()==row['symlink']
  if 'inode'in row:assert p.stat().st_ino==row['inode'] and p.stat().st_uid==row['UID']
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
st=os.statvfs('/System/Volumes/Data');v={'at':utc(),'closed':True,'resultSHA256':sha(E/'RESULT.json'),'controllerPID':j['controllerPID'],'recordedPrivatePG':j['privatePG'],'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'sourceFiles':436,'fourPinsUnchanged':True,'currentProductsPreserved':301,'historicalProductsPreserved':903,'finishedLeaseUnchanged':True,'qualifiedCandidateBytesAsDuOnly':j['totalObservedCandidateDuBytes'],'allCandidateInodesUnchanged':True,'deletionInvoked':False,'futureAllocation':0,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,'custodyScope':'Recorded metadata controller/private group; synchronous metadata returned. No invented child/group inventory and no foreign signals.'}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}))
