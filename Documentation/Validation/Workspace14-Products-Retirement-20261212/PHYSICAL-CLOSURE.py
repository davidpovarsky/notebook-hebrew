import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,importlib.util,sys
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439')
E=R/'retire-archived-workspace14-products-01'
P=pathlib.Path('/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/Build/Products')
EXPECTED_RESULT_SHA='ae060b9841013a733a62ae806c7f469d0c2abcb6553cfb895b63065cf9ebb65e'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==501 and not (E/'PHYSICAL-CLOSURE.json').exists()
assert sha(E/'RESULT.json')==EXPECTED_RESULT_SHA
j=json.loads((E/'RESULT.json').read_text())
assert j['status']=='ARCHIVED_VERIFIED_WORKSPACE14_PRODUCTS_RETIRED'
assert j['controllerPID']==j['privatePG'] and j['deletionInvoked']
assert j['pathsChanged']==j['retiredPaths']==[str(P)] and j['sourceRawPinsAndLeaseUnchanged']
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
 expected=[str(R/'native-operation.lock'),'/Users/m1/.local/state/mac-storage/locks/d23e592e545e6b56021efaf3.workspace.lock','/Users/m1/.local/state/mac-storage/locks/531d350288f23d256d9f2e49.packages.lock']
 assert j['normalLocks']==expected
 for p in expected:
  path=pathlib.Path(p);assert path.is_file() and not path.is_symlink()
  h=path.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 module=R/'native-workspace14-b0f404c/run_workspace14.py'
 assert sha(module)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
 spec=importlib.util.spec_from_file_location('original_workspace14',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.MANIFEST=json.loads((m.CONTROL/'SOURCE-MANIFEST-b0f404c.json').read_text())
 source=m.verify_source();assert source['entryCount']==591 and not source['mismatches']
 assert sha(m.BASELINE)==sha(m.PROJECT_LOCK)==j['sevenPinsSHA256']=='b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189'
 lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/fddd7ec0c358609bbf733708.json')
 assert sha(lease)==j['finishedLeaseSHA256'] and json.loads(lease.read_text())['state']=='finished'
 for p,h in j['protectedInputReceipts'].items():assert sha(p)==h,p
 assert sha(j['descriptorPreservedAt'])==j['descriptorSHA256']=='3796b778a7a63cc0cf1f173d1f45eb880778c105b65ce1654662d50539d448cb'
 assert pathlib.Path(j['descriptorPreservedAt']).parent==E
 assert not P.exists() and not P.is_symlink() and P.parent.is_dir()
 assert j['deleteIntent']['currentAndArchivedFullFilesystemMetadataEqual'] and j['deleteIntent']['originalFreshRestoreProofReused']
 assert j['archivedProductsEntries']==517 and not j['otherDerivedPathsDeleted']
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
st=os.statvfs('/System/Volumes/Data')
v={'at':utc(),'closed':True,'resultSHA256':sha(E/'RESULT.json'),'controllerPID':j['controllerPID'],'recordedPrivatePG':j['privatePG'],'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'normalLocksReleased':True,'sourceFiles':591,'sevenPinsUnchanged':True,'finishedLeaseUnchanged':True,'archivedProductEntries':517,'archivedFilesystemMetadataVerified':True,'archiveFinalSHA256':j['deleteIntent']['archiveFinalSHA256'],'archivePhysicalSHA256':j['deleteIntent']['archivePhysicalSHA256'],'exactRetiredPath':str(P),'targetAbsent':True,'descriptorPreservedAt':j['descriptorPreservedAt'],'descriptorSHA256':j['descriptorSHA256'],'sourcePinsRawAndOtherPathsPreserved':True,'deletionInvoked':True,'observedImmediateGlobalFreeDelta':j['observedGlobalFreeDelta'],'noExclusiveReclaimOrDuGainClaim':True,'futureAllocation':0,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,'custodyScope':'Original bounded synchronous metadata controller/private group; each command returned before RESULT; no invented child inventory or foreign signals.'}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}))
