import pathlib,json,hashlib,os,stat,time,fcntl,subprocess,datetime,importlib.util
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'retire-closed-uikit4-2982-01';OLD=R/'native-uikit4-diagnostic-test-01';ATT=R/'native-uikit4-diagnostic-attachments-01';BFT=R/'native-uikit4-diagnostic-build-02';CONTROL=R/'native-uikit4-diagnostic-format02';U='2982A12E-3932-4539-AD74-80827F789A42'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==501 and not(E/'PHYSICAL-CLOSURE.json').exists()
assert sha(E/'RESULT.json')=='85f1a3bf5188e2d54739972371c1828d647005e51b216336f5130dd5e4703ac8'
j=json.loads((E/'RESULT.json').read_text());assert j['status']=='OWNED_SHUTDOWN_DEVICE_RETIRED'and j['deviceDeleted']
pids={j['controllerPID']};groups={j['privatePG']}
for p in E.glob('PROCESS-*.json'):
 row=json.loads(p.read_text());pids.add(row['identity']['pid']);groups.add(row['identity']['pgid'])
 exitrow=json.loads((E/('OWNED-PHASE-EXIT-'+row['phase']+'.json')).read_text());assert exitrow['identity']==row['identity']and exitrow['childReaped']and exitrow['ownedGroupClosed']and not exitrow['ownedGroupStillExists']
assert pids==groups=={44329,44365}
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=10).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and(int(f[0])in pids or int(f[2])in groups):rows.append(f)
 samples.append({'at':utc(),'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 before=json.loads((E/'BEFORE.json').read_text())
 assert {str(p.relative_to(R)):sha(p)for folder in[OLD,ATT]for p in sorted(folder.rglob('*'))if p.is_file()and not p.is_symlink()}==before['rawFiles']
 assert sha(CONTROL/'run_uikit4.py')=='e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a'
 spec=importlib.util.spec_from_file_location('original_uikit4',CONTROL/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json').read_text())
 source=m.verify_source();assert source['entryCount']==436 and not source['mismatches']
 build=json.loads((BFT/'RESULT.json').read_text());products=pathlib.Path(build['plan']['derived'])/'Build/Products';records=json.loads((E/'CURRENT-PRODUCTS-BEFORE.json').read_text());assert len(records)==301 and m.bundle_manifest(products)==records
 app=pathlib.Path(build['app']);app_manifest=json.loads((BFT/'APP-BUNDLE-MANIFEST.json').read_text());assert len(app_manifest['files'])==131 and m.bundle_manifest(app)==app_manifest['files']
 assert sha(build['descriptor']['path'])==build['descriptor']['sha256']=='511d9646acc26a29f5435ef3eb4fba0db622a6eac839e1b8a7be0de1adac01d5'
 assert sha(m.BASELINE)=='35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660'
 for name in['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01']:
  base=R/name;manifest=json.loads((base/'PRODUCTS-MANIFEST.json').read_text());assert len(manifest['files'])==301
  for row in manifest['files']:
   p=base/'Products'/row['path'];assert p.is_file()and p.stat().st_size==row['bytes']and oct(stat.S_IMODE(p.stat().st_mode))==row['mode']and sha(p)==row['sha256']
 env=m.original_environment()
 inventory=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=env,text=True,timeout=15));rows=[d for values in inventory['devices'].values()for d in values]
 assert not any(d['udid']==U for d in rows)and not os.path.lexists(pathlib.Path('/Users/m1/Library/Developer/CoreSimulator/Devices')/U)
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
full={'at':utc(),'closed':True,'recordedPIDs':sorted(pids),'recordedPGs':sorted(groups),'samples':samples,'normalLocksFree':j['normalLocks'],'resultSHA256':sha(E/'RESULT.json'),'retiredUUID':U,'exactUUIDAndPathAbsent':True,'sourceFilesUnchanged':436,'appMembersUnchanged':131,'currentProductsUnchanged':301,'historicalProductsUnchanged':602,'originalRawFilesUnchanged':len(before['rawFiles']),'descriptorAndFourPinsUnchanged':True,'returned':{'RAMGiB':.25,'NEWBytes':64*1024**2},'noAutomaticSuccessor':True,'nativeCasesExecuted':0,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize,'observedDeletionIntervalDeltaBytes':j['observedGlobalDeltaBytes'],'exclusiveDeltaAttribution':False}
p=E/'PHYSICAL-CLOSURE.json';p.write_text(json.dumps(full,indent=2)+'\n')
print(json.dumps({'physical':full,'physicalSHA256':sha(p)}))
