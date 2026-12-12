# Root-executed exact adaptation of original Workspace14 e36f retirement.
# Original 9370 custody/source functions and aa8f metadata reader are imported unchanged.
# Source template only: current peer SHA must be bound by root before execution.
import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,importlib.util,stat,shutil,sys,re
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/hanlin-reviewed-mediab318-5d1c1ec6')
S=pathlib.Path('/Users/m1/builds/notebook-hanlin-appb318-5d1c1ec6')
E=R/'retire-original59-archived-products-01'
I=R/'retire-original59-archived-products-01-inputs'
D=pathlib.Path('/Users/m1/caches/managed/derived/35bc46f414164281a2585ee3')
P=D/'Build/Products'
TARGETS=[P/'Debug',P/'Debug-iphonesimulator']
HELPER=I/'original-9370-native-helper.py'
HELPER_SHA='9370af21f7bbac148251b9bc305e36c9846ea3e0ba1a201e56e4f061cf6167fa'
COLLECTOR=pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/archive-producer20-out-01/original-metadata-contract-reader.py')
COLLECTOR_SHA='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
PEER_EXPECTED_SHA='96c1d05e9901a581211722f8627031b314bc104c4e978d5293187ab227baebdb'
INPUT_SHA='bce13854c540a57f30864ee5a05bc3745c8229fe37f216594406150edce58459'
PLAN_SHA='7bf5701cbedd4c54e9583e114da54c871710f7270f5944c4826583b2cd75f49b'
PIN_SHA='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
STATE=pathlib.Path('/Users/m1/caches/managed/sources/35bc46f414164281a2585ee3/workspace-state.json')
STATE_SHA='cbad29b7aae0b01e59d77b923a4c21c9d22c7645c76061dc622b2284a6a965df'
DESCRIPTOR=P/'HanlinReviewedMediaPolicyNativeHost_iphonesimulator27.0-arm64.xctestrun'
DESCRIPTOR_SHA='294eec253be1b2b15d1e1e03067a88b94e024f2e25e4300821e7361d51d162fb'
LEASE=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/35bc46f414164281a2585ee3.json')
LOCKS=[R/'operation.lock',S/'operation.lock',
 pathlib.Path('/Users/m1/.local/state/mac-storage/locks/d31d589ce47bdf6e89138469.workspace.lock'),
 pathlib.Path('/Users/m1/.local/state/mac-storage/locks/35bc46f414164281a2585ee3.lock'),
 pathlib.Path('/Users/m1/.local/state/mac-storage/locks/384e31e70e439aa2cde56b91.packages.lock')]
assert sys.platform=='darwin' and os.getuid()==501 and os.uname().nodename=='109bcd84-6a7a-475f-9c53-0cf427912d04'
assert not E.exists()
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Original archived Products retirement active90/whole120 bound')
signal.signal(signal.SIGALRM,timeout)
whole_deadline_epoch=float(os.environ['ORIGINAL_RETIREMENT_WHOLE_DEADLINE'])
assert 0<whole_deadline_epoch-time.time()<=120
# The original90-active/120-whole values remain upper bounds. This small
# operation explicitly spends less active time to retain a usable independent
# closer interval. The actual interval is computed after control staging.
remaining_at_entry=whole_deadline_epoch-time.time()
assert remaining_at_entry>80,'Need actual60s closure reserve plus original20s owned-child cleanup reserve'
controller_deadline_epoch=min(time.time()+60,whole_deadline_epoch-60)
work_deadline_epoch=controller_deadline_epoch-20
assert work_deadline_epoch>time.time()
signal.alarm(max(1,int(work_deadline_epoch-time.time())))
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),
 'wholeDeadlineEpoch':whole_deadline_epoch,'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,
 'activeSeconds':90,'wholeSeconds':120,'controllerUpperSeconds':60,'controllerDeadlineEpoch':controller_deadline_epoch,'workDeadlineEpoch':work_deadline_epoch,'originalOwnedChildCleanupReserveSeconds':20,'independentCloserReserveSeconds':60,'remainingAtControllerEntrySeconds':remaining_at_entry,'pathsChanged':[],'deletionInvoked':False,'retiredPaths':[],
 'normalLocks':[],'normalLockIdentities':[],'protectedInputReceipts':{},
 'rootAuthorization':'Only archived old native59 Debug and Debug-iphonesimulator; no sibling descriptor/source/checkouts/raw/Mac2 mutation',
 'compilerInvoked':False,'GUIUsed':False,'current20CheckoutAcceptanceClaimed':False}
locks=[];m=None;lease_before=None;raw_before=None;inputs={}
try:
 assert re.fullmatch(r'[0-9a-f]{64}',PEER_EXPECTED_SHA) and re.fullmatch(r'[0-9a-f]{64}',INPUT_SHA),'Unbound source template'
 assert sha(I/'INPUTS.json')==INPUT_SHA
 input_manifest=json.loads((I/'INPUTS.json').read_text())
 assert input_manifest['scope']=='Exact original59 archived Products retirement inputs'
 for name,row in input_manifest['files'].items():
  p=I/name;assert p.is_file() and not p.is_symlink() and p.parent==I
  assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],p
  inputs[p]=row['sha256']
 inputs[I/'INPUTS.json']=INPUT_SHA
 inputs[I/'CURRENT-PEER-BINDING.json']=PEER_EXPECTED_SHA
 inputs.update({
  HELPER:HELPER_SHA,COLLECTOR:COLLECTOR_SHA,
  R/'original59-build-01/RESULT.json':'65728d77057e25a401727ad93ab38cbce40cd5b720a68abdd892178e2db454d6',
  R/'original59-build-01/PHYSICAL-CLOSURE.json':'91368bebd071548b9378e1d41d09f9e8222146b9af79e42c51005da37f33c8b8',
  R/'original59-build-01/MANAGED-PLAN.json':PLAN_SHA,
  R/'original59-checkout20-source-qualification-01/RESULT.json':'f9473ed28f7b9b7f7547c5638de902bab9d75cef40334383d5517af5b14aa251',
  R/'original59-checkout20-source-qualification-01/PHYSICAL-INDEPENDENT-01.json':'c3c715ed62246500f4899c9bf1ae1653dccaa6d4d807fbcf372b8d04161488fe',
  R/'original59-checkout20-source-qualification-01/SOURCE-qualification.json':'8305c6b2a98abf0d3eaf26f69c042769016e0d78f695076c47a8bd0ed264b76c',
  R/'original59-checkout20-source-qualification-01/KNOWN-CACHE-PRESENCE.json':'b75df08674cc4fd6561ee98591d2f796de1adcc2d4aec898252f082f85ad6ad7',
  STATE:STATE_SHA,DESCRIPTOR:DESCRIPTOR_SHA})
 for p,h in inputs.items():assert sha(p)==h,p
 result['protectedInputReceipts']={str(p):h for p,h in inputs.items()}
 peer=json.loads((I/'CURRENT-PEER-BINDING.json').read_text())
 assert peer['bound'] is True and peer['owner']=='agent-0e80c0871bea4a80bdf397acc3a9c03c'
 assert peer['createdAtUnix']<=time.time()<=peer['startByUnix']<=peer['createdAtUnix']+120
 assert peer['RAMGiB']>=0 and peer['NEWBytes']>=0 and peer['ownerDispositionReferences']
 spec=importlib.util.spec_from_file_location('original_native59_custody',HELPER)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.EV=E;m.PHASE='archived-products-retirement';m.ADMISSION={'swiftpmMirrorConfig':None}
 m.WHOLE_DEADLINE=time.monotonic()+max(0,controller_deadline_epoch-time.time())
 plan=json.loads((R/'original59-build-01/MANAGED-PLAN.json').read_text());m.PLAN=plan
 assert plan==json.loads((I/'ORIGINAL-MANAGED-PLAN.json').read_text())
 assert plan['workspace']==str(R) and plan['profile']==m.PROFILE and plan['project']=='HanlinPresentationSDK'
 assert plan['job_key']=='35bc46f414164281a2585ee3' and plan['package_key']=='384e31e70e439aa2cde56b91'
 assert pathlib.Path(plan['derived'])==D and plan['workspace_lock_key']=='d31d589ce47bdf6e89138469.workspace.lock'
 for p in LOCKS:
  assert p.is_file() and not p.is_symlink()
  fd=os.open(str(p),os.O_RDWR|os.O_NOFOLLOW);h=os.fdopen(fd,'r+')
  try:fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BaseException:h.close();raise
  locks.append(h);st=os.fstat(h.fileno());assert p.stat().st_ino==st.st_ino and p.stat().st_dev==st.st_dev
  result['normalLocks'].append(str(p));result['normalLockIdentities'].append({'path':str(p),'device':st.st_dev,'inode':st.st_ino,'uid':st.st_uid,'gid':st.st_gid,'mode':stat.S_IMODE(st.st_mode)})
 roots=set()
 for owner in peer['joinedProcessRoots']:
  assert m.same_process(owner['identity'],m.process_identity(owner['identity']['pid'])),owner
  roots.add(owner['identity']['pid'])
 census=m.phase('admission-process-census',['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],8)
 rows={}
 for line in census.splitlines():
  f=line.strip().split(None,3)
  if len(f)==4:
   pid,ppid,pgid=map(int,f[:3]);rows[pid]={'pid':pid,'ppid':ppid,'pgid':pgid,'executable':f[3]}
 unknown=[]
 for pid,row in rows.items():
  if pathlib.Path(row['executable']).name not in {'xcodebuild','swift-test','swift-frontend','clang','clang++','xctest','simctl'}:continue
  seen=set();current=pid
  while current in rows and current not in seen and current not in roots:seen.add(current);current=rows[current]['ppid']
  if current not in roots:unknown.append(row)
 assert not unknown,unknown
 pressure=m.phase('pressure',['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],3);assert pressure.strip()=='1'
 vm=m.phase('vm-stat',['/usr/bin/vm_stat'],3)
 page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
 values={x.group(1):int(x.group(2)) for x in re.finditer(r'^([^:]+):\s+(\d+)\.',vm,re.M)}
 ram=sum(values.get(k,0) for k in ['Pages free','Pages inactive','Pages speculative'])*page
 st=os.statvfs('/System/Volumes/Data');free=st.f_bavail*st.f_frsize
 disk_floor=max(5*1024**3,int((4+.5)*1024**3)+32*1024**2+peer['NEWBytes'])
 ram_floor=max(int(3.5*1024**3),int((2.5+.5+.25+peer['RAMGiB'])*1024**3))
 assert free>=disk_floor and ram>=ram_floor,(free,disk_floor,ram,ram_floor)
 result['freshReadAdmission']={'diskBytes':free,'availableRAMBytes':ram,'pressure':1,
  'diskFloorBytes':disk_floor,'RAMFloorBytes':ram_floor,'originalDiskFloorBytes':5*1024**3,
  'originalRAMFloorBytes':int(3.5*1024**3),'OSDiskGiB':4,'OSRAMGiB':2.5,'ordinaryDiskGiB':.5,
  'ordinaryRAMGiB':.5,'peer':peer,'unjoinedHeavyProcesses':unknown}
 result['entryQualified']=True;save('ENTRY.json',dict(result,at=utc(),phase='exact-original59-archived-products-retirement'))
 print(json.dumps({'event':'ENTRY','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'at':utc(),'path':str(E)}),flush=True)
 assert LEASE.is_file() and not LEASE.is_symlink()
 lease_before=LEASE.read_bytes();lj=json.loads(lease_before)
 assert lj['state']=='finished' and pathlib.Path(lj['derived'])==D
 # No archived lease hash exists. Match any ownership fields actually present,
 # then retain this exact current finished lease; do not relabel the plan as a lease.
 for key in ('workspace','project','profile','job_key','package_key','sources','packages'):
  if key in lj:assert lj[key]==plan[key],(key,lj[key],plan[key])
 result['finishedLeaseSHA256']=hashlib.sha256(lease_before).hexdigest();result['finishedLease']=lj
 (E/'CURRENT-FINISHED-LEASE.json').write_bytes(lease_before)
 m.verify_source('before')
 assert len(m.pin_map(m.LOCK))==20 and sha(m.LOCK)==sha(m.INPUT/'APP20-Package.resolved')==PIN_SHA
 qual=json.loads((I/'QUALIFICATION.json').read_text());uid=json.loads((I/'UID-GID-ADDENDUM.json').read_text())
 expected=json.loads((I/'NATIVE-EXPECTED-METADATA.json').read_text())
 assert qual['status']=='ARCHIVE_AND_SELECTED_FILESYSTEM_RESTORE_VERIFIED_NO_MAC_QUALIFICATION'
 assert qual['archive']['sha256']=='cd0f3a71de8936d8336548617cc1be46ce81449e5cc5922681697587426776db' and qual['archive']['bytes']==54243952
 assert qual['restore']['entries']==747 and qual['restore']['files']==590 and qual['restore']['logicalBytes']==185129727
 assert qual['restore']['everyRestoredTypeModeSizeAndHashRechecked'] and qual['restore']['noAddedOrMissingSelectedPaths']
 assert uid['everySelectedKindModeUIDGIDSizeSHA256Rechecked'] and uid['noMissingExtraSelectedPaths']
 assert uid['originalNumericOwners']=={'501:20':747} and uid['nativeExpected']['sha256']==sha(I/'NATIVE-EXPECTED-METADATA.json')
 assert expected['status']=='EXPECTED_NATIVE_COMPARISON_NOT_A_NATIVE_OBSERVATION' and expected['collectorSHA256']==COLLECTOR_SHA
 assert [x['root'] for x in expected['trees']]==list(map(str,TARGETS))
 cspec=importlib.util.spec_from_file_location('original_metadata_contract',COLLECTOR)
 cm=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(cm)
 handoff=json.loads((I/'ORIGINAL-HANDOFF-MANIFEST.json').read_text())
 assert handoff['sourceSHA']==m.SOURCE_SHA and handoff['buildResultSHA256']==sha(R/'original59-build-01/RESULT.json')
 prefix='builds/'+R.name+'/original59-build-01/'
 archived_raw=[x for x in handoff['records'] if x['path'].startswith(prefix)]
 assert len(archived_raw)==512 and sum(x['kind']=='file' for x in archived_raw)==510
 for row in archived_raw:
  path=R/'original59-build-01'/row['path'][len(prefix):]
  assert not path.is_symlink() and stat.S_IMODE(path.stat().st_mode)==row['mode'],path
  if row['kind']=='file':assert path.is_file() and path.stat().st_size==row['bytes'] and sha(path)==row['sha256'],path
  else:assert row['kind']=='directory' and path.is_dir(),path
 raw_before=cm.collect(R/'original59-build-01');save('ORIGINAL-BUILD-RAW-BEFORE.json',raw_before)
 app=TARGETS[1]/'HanlinReviewedMediaPolicyNativeHost.app'
 test=app/'PlugIns/HanlinReviewedMediaPolicyNativeTests.xctest'
 signatures=[]
 for n,path in enumerate([app,test]):
  output=m.phase('codesign-current-'+str(n),['/usr/bin/codesign','--verify','--strict','--verbose=3',path],10)
  signatures.append({'path':str(path),'exitCode':0,'output':output})
 save('CURRENT-STRICT-SIGNATURES.json',{'records':signatures})
 aliases={};current=[];identities={};allocated=[]
 assert D.resolve()==D and P.resolve()==P and not P.is_symlink()
 parent_identity=(P.stat().st_dev,P.stat().st_ino)
 assert sorted(x.name for x in P.iterdir())==sorted(['Debug','Debug-iphonesimulator',DESCRIPTOR.name])
 for n,path in enumerate(TARGETS):
  assert path.is_dir() and not path.is_symlink() and path.resolve()==path and path.parent==P
  data=cm.collect(path);assert data['entries']==expected['trees'][n]['entries'] and data['rootXattrs']==expected['trees'][n]['rootXattrs'],path
  current.append(data);save('PROTECTED-PRODUCTS-BEFORE-'+str(n)+'.json',data)
  for rel,row in data['entries'].items():
   p=path/rel;st=p.lstat()
   assert st.st_dev==D.stat().st_dev and st.st_uid==501 and st.st_gid==20
   key=(st.st_dev,st.st_ino);assert key not in aliases,('inode alias',p,aliases.get(key));aliases[key]=str(p)
   if row['kind']=='file':assert stat.S_ISREG(st.st_mode) and st.st_nlink==1,('file hardlink',p,st.st_nlink)
   else:assert row['kind']=='directory' and stat.S_ISDIR(st.st_mode)
   identities[str(p)]=(st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_gid,st.st_flags,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
  allocated.append(int(m.phase('allocated-'+str(n),['/usr/bin/du','-sk',path],8).split()[0])*1024)
 assert sum(len(x['entries']) for x in current)==747
 assert sum(v.get('bytes',0) for x in current for v in x['entries'].values())==185129727
 refs=m.phase('process-references',['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='],8)
 holders=[line for line in refs.splitlines() if any(x in line for x in [str(D),str(R/'source'),str(S/'Vendor/HanlinSDK')]) and int(line.split()[0])!=os.getpid()]
 assert not holders,holders
 for n,path in enumerate(TARGETS):
  rc,closed=m.run_owned(['/usr/sbin/lsof','-n','-P','+D',str(path)],m.SRC,m.ENV,timeout=15,phase='holders-'+str(n))
  assert rc==1 and (E/('holders-'+str(n)+'.log')).read_bytes()==b'' and closed['ownedGroupClosed'],(path,rc)
 assert LEASE.read_bytes()==lease_before and sha(STATE)==STATE_SHA and sha(DESCRIPTOR)==DESCRIPTOR_SHA
 assert time.monotonic()-start<70 and controller_deadline_epoch-time.time()>30 and whole_deadline_epoch-time.time()>60,'Preserve original70s delete limit plus actual post-check/owned-cleanup/independent-close reserves'
 for name,old in identities.items():
  p=pathlib.Path(name);st=p.lstat()
  assert not p.is_symlink() and p.resolve()==p
  now=(st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_gid,st.st_flags,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
  assert old==now,('changed identity',name)
 assert parent_identity==(P.stat().st_dev,P.stat().st_ino)
 for h,row in zip(locks,result['normalLockIdentities']):
  st=os.fstat(h.fileno());p=pathlib.Path(row['path'])
  assert (st.st_dev,st.st_ino)==(row['device'],row['inode'])==(p.stat().st_dev,p.stat().st_ino)
 before=os.statvfs('/System/Volumes/Data');before_free=before.f_bavail*before.f_frsize
 intent={'at':utc(),'paths':list(map(str,TARGETS)),'nativeEntryCount':747,'nativeRegularFiles':590,
  'logicalBytes':185129727,'allocatedBytesByDu':allocated,'liveNativeFullMetadataMatchesExpected':True,
  'flagsACLXattrsVerifiedOnDarwinNow':True,'archiveSHA256':qual['archive']['sha256'],
  'archiveQualificationSHA256':sha(I/'QUALIFICATION.json'),'uidGidAddendumSHA256':sha(I/'UID-GID-ADDENDUM.json'),
  'expectedNativeMetadataSHA256':sha(I/'NATIVE-EXPECTED-METADATA.json'),'strictSignatures':signatures,
  'sourceHostFiles':17,'sourceSDKFiles':736,'twentyPinsSHA256':PIN_SHA,'workspaceStateSHA256':STATE_SHA,
  'noProcessReferences':True,'lsofNoHolders':True,'noAliasOrLinkedFile':True,
  'normalExclusiveLocks':result['normalLocks'],'parentIdentity':parent_identity,'targetIdentities':{str(p):identities[str(p)] for p in TARGETS},
  'currentFinishedLeaseSHA256':result['finishedLeaseSHA256'],'descriptorPreservedAt':str(DESCRIPTOR),
  'descriptorSHA256':DESCRIPTOR_SHA,'freeBytesBefore':before_free,'noExclusiveReclaimClaim':True}
 save('DELETE-INTENT.json',intent);result['deleteIntent']=intent
 result['deletionInvoked']=True
 for path in TARGETS:
  result['pathsChanged'].append(str(path))
  shutil.rmtree(path)
  assert not path.exists() and not path.is_symlink()
  result['retiredPaths'].append(str(path))
 after=os.statvfs('/System/Volumes/Data');after_free=after.f_bavail*after.f_frsize
 m.verify_source('after')
 assert sha(m.LOCK)==sha(m.INPUT/'APP20-Package.resolved')==PIN_SHA and len(m.pin_map(m.LOCK))==20
 assert LEASE.read_bytes()==lease_before and sha(STATE)==STATE_SHA and sha(DESCRIPTOR)==DESCRIPTOR_SHA
 assert cm.collect(R/'original59-build-01')==raw_before
 for p,h in inputs.items():assert sha(p)==h,p
 assert sorted(x.name for x in P.iterdir())==[DESCRIPTOR.name] and parent_identity==(P.stat().st_dev,P.stat().st_ino)
 result.update(status='ARCHIVED_VERIFIED_NATIVE59_TWO_PRODUCTS_TREES_RETIRED',sourceSHA=m.SOURCE_SHA,
  hostFiles=17,sdkFiles=736,twentyPinsSHA256=PIN_SHA,workspaceStateSHA256=STATE_SHA,
  nativeProductEntries=747,nativeProductBytes=185129727,descriptorSHA256=DESCRIPTOR_SHA,
  descriptorPreservedAt=str(DESCRIPTOR),originalBuildRawEntries=len(raw_before['entries']),
  allInputBytesVerified=True,currentFullMetadataMatchedBeforeDeletion=True,sourceRawPinsAndLeaseUnchanged=True,
  otherDerivedPathsDeleted=False,freeBytesBefore=before_free,freeBytesImmediatelyAfter=after_free,
  observedGlobalFreeDelta=after_free-before_free,noPhysicalGainInferenceFromDu=True,noExclusiveReclaimClaim=True)
except BaseException as e:
 result['error']=repr(e)
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0)
 result['normalLocksReleased']=True
 result['originalPhases']=[] if m is None else m.PHASES
 result['endedAt']=utc();result['seconds']=time.monotonic()-start
 st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize
 result['targetsAfter']=[{'path':str(p),'exists':p.exists(),'symlink':p.is_symlink()} for p in TARGETS]
 save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
raise SystemExit(0 if result['status']=='ARCHIVED_VERIFIED_NATIVE59_TWO_PRODUCTS_TREES_RETIRED' else 1)
