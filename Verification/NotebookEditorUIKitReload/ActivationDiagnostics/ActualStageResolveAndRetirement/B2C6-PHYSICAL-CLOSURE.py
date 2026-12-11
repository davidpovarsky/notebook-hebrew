import pathlib,json,hashlib,os,stat,time,fcntl,subprocess,datetime
R=pathlib.Path('/Users/m1/builds/hanlin-reviewed-mediab318-5d1c1ec6');E=R/'retire-closed-native06-b2c6-01';OLD=R/'original59-native-mac1-06';U='B2C6B650-63D7-42D3-AA7C-BE48F569AD58'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert sha(E/'RESULT.json')=='8d0573b595d586aeb6795af88df25963b120fc12376c0210a46797d50de84ca1'
j=json.loads((E/'RESULT.json').read_text());assert j['status']=='OWNED_SHUTDOWN_DEVICE_RETIRED' and j['deviceDeleted']
pids={j['controllerPID']};groups={j['privatePG']}
for p in E.glob('PROCESS-*.json'):
 row=json.loads(p.read_text());pids.add(row['identity']['pid']);groups.add(row['identity']['pgid'])
assert pids==groups=={13914,13939}
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=10).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and (int(f[0])in pids or int(f[2])in groups):rows.append(f)
 samples.append({'at':utc(),'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 before=json.loads((E/'BEFORE.json').read_text());assert {str(p.relative_to(OLD)):sha(p)for p in sorted(OLD.rglob('*'))if p.is_file()and not p.is_symlink()}==before['rawFiles']
 mp=R/'inputs/B318-NATIVE59-SOURCE.json';assert sha(mp)=='8ef220bc4ce8d0659a8eb2f3c44f44fb95728175b4a5df3e4ff42c096ab94865'
 m=json.loads(mp.read_text())
 for row in m['files']:
  p=R/'source'/row['path'];assert p.is_file()and sha(p)==row['sha256']and stat.S_IMODE(p.stat().st_mode)==row['permissionMode']
 product=json.loads((OLD/'PRODUCTS-FULL-BEFORE.json').read_text())
 records=product if isinstance(product,list)else next(v for v in product.values()if isinstance(v,list)and v and all(isinstance(x,dict)and'path'in x and'kind'in x for x in v))
 assert len(records)==267
 for row in records:
  p=pathlib.Path(row['path'])
  assert (p.is_file()and sha(p)==row['sha256']and stat.S_IMODE(p.stat().st_mode)==row['mode'])if row['kind']=='file'else(p.is_symlink()and os.readlink(p)==row['target'])
 assert sha('/Users/m1/caches/managed/derived/35bc46f414164281a2585ee3/Build/Products/HanlinReviewedMediaPolicyNativeHost_iphonesimulator27.0-arm64.xctestrun')=='294eec253be1b2b15d1e1e03067a88b94e024f2e25e4300821e7361d51d162fb'
 assert sha(R/'native-original59/HanlinReviewedMediaPolicyNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved')=='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
 env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer')
 inventory=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=env,text=True,timeout=15));rows=[d for values in inventory['devices'].values()for d in values]
 assert not any(d['udid']==U for d in rows)and not os.path.lexists(pathlib.Path('/Users/m1/Library/Developer/CoreSimulator/Devices')/U)
 uikit=[d for d in rows if d['udid']=='2982A12E-3932-4539-AD74-80827F789A42'];assert len(uikit)==1 and uikit[0]['state']=='Shutdown'
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
full={'at':utc(),'closed':True,'recordedPIDs':sorted(pids),'recordedPGs':sorted(groups),'samples':samples,'normalLocksFree':j['normalLocks'],'resultSHA256':sha(E/'RESULT.json'),'retiredUUID':U,'exactUUIDAndPathAbsent':True,'retainedUIKit4':{'uuid':uikit[0]['udid'],'state':uikit[0]['state'],'name':uikit[0]['name']},'sourceFilesUnchanged':len(m['files']),'appMembersUnchanged':len(records),'originalRawFilesUnchanged':len(before['rawFiles']),'descriptorAnd20PinsUnchanged':True,'returned':{'RAMGiB':.25,'NEWBytes':64*1024**2},'noAutomaticSuccessor':True,'nativeCasesExecuted':0,'freeDiskBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize,'observedDeletionIntervalDeltaBytes':j['observedGlobalDeltaBytes'],'exclusiveDeltaAttribution':False}
p=E/'PHYSICAL-CLOSURE.json';assert not p.exists();p.write_text(json.dumps(full,indent=2)+'\n')
print(json.dumps({'physical':full,'physicalSHA256':sha(p)}))
