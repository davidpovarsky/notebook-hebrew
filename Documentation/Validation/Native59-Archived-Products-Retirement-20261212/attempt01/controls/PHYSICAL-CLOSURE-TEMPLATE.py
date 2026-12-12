# Exact independent physical-return adaptation of original 22bc.
# Never turns a failed/partial deletion into retirement success.
import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,importlib.util,sys,signal,stat
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/hanlin-reviewed-mediab318-5d1c1ec6')
S=pathlib.Path('/Users/m1/builds/notebook-hanlin-appb318-5d1c1ec6')
E=R/'retire-original59-archived-products-01'
I=R/'retire-original59-archived-products-01-inputs'
D=pathlib.Path('/Users/m1/caches/managed/derived/35bc46f414164281a2585ee3')
P=D/'Build/Products';TARGETS=[P/'Debug',P/'Debug-iphonesimulator']
HELPER=I/'original-9370-native-helper.py'
HELPER_SHA='9370af21f7bbac148251b9bc305e36c9846ea3e0ba1a201e56e4f061cf6167fa'
COLLECTOR=pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/archive-producer20-out-01/original-metadata-contract-reader.py')
COLLECTOR_SHA='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
INPUT_SHA='bce13854c540a57f30864ee5a05bc3745c8229fe37f216594406150edce58459'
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
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def timeout(sig,frame):raise TimeoutError('Original independent closure within remaining120s whole bound')
assert sys.platform=='darwin' and os.getuid()==501 and os.uname().nodename=='109bcd84-6a7a-475f-9c53-0cf427912d04'
assert len(sys.argv)==2 and not (E/'PHYSICAL-CLOSURE.json').exists()
assert sha(E/'RESULT.json')==sys.argv[1]
j=json.loads((E/'RESULT.json').read_text())
assert j['controllerPID']==j['privatePG'] and j['controllerPID']!=os.getpid()
assert set(j['pathsChanged'])<=set(map(str,TARGETS)) and set(j['retiredPaths'])<=set(j['pathsChanged'])
deadline=float(os.environ['ORIGINAL_RETIREMENT_WHOLE_DEADLINE'])
assert deadline==j['wholeDeadlineEpoch'] and deadline>time.time()
signal.signal(signal.SIGALRM,timeout);signal.alarm(max(1,min(60,int(deadline-time.time()))))
handles=[];samples=[];target_state=[];raw_exact=None;lease_unchanged=None;all_inputs_exact=False
try:
 assert sha(HELPER)==HELPER_SHA and sha(COLLECTOR)==COLLECTOR_SHA and sha(I/'INPUTS.json')==INPUT_SHA
 im=json.loads((I/'INPUTS.json').read_text())
 for name,row in im['files'].items():
  p=I/name;assert p.parent==I and p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
 for p,h in j['protectedInputReceipts'].items():assert sha(p)==h,p
 all_inputs_exact=True
 expected_lock_rows={x['path']:x for x in j['normalLockIdentities']}
 for p in LOCKS:
  assert p.is_file() and not p.is_symlink()
  fd=os.open(str(p),os.O_RDWR|os.O_NOFOLLOW);h=os.fdopen(fd,'r+')
  try:fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BaseException:h.close();raise
  handles.append(h);st=os.fstat(h.fileno());assert (st.st_dev,st.st_ino)==(p.stat().st_dev,p.stat().st_ino)
  if str(p) in expected_lock_rows:
   old=expected_lock_rows[str(p)]
   assert (st.st_dev,st.st_ino,st.st_uid,st.st_gid,stat.S_IMODE(st.st_mode))==(old['device'],old['inode'],old['uid'],old['gid'],old['mode'])
 spec=importlib.util.spec_from_file_location('original_native59_closure',HELPER)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 ce=E/'physical-source-01';ce.mkdir()
 m.EV=ce;m.PHASE='physical-source';m.ADMISSION={'swiftpmMirrorConfig':None}
 m.WHOLE_DEADLINE=time.monotonic()+max(0,deadline-time.time())
 # Original phase still reserves20s. A real remaining interval up to60s covers\n # source checks, bounded metadata, and the two8s census reads plus1s separation.
 m.verify_source('physical')
 assert sha(m.LOCK)==sha(m.INPUT/'APP20-Package.resolved')==PIN_SHA and len(m.pin_map(m.LOCK))==20
 assert sha(STATE)==STATE_SHA and sha(DESCRIPTOR)==DESCRIPTOR_SHA
 assert LEASE.is_file() and not LEASE.is_symlink()
 lease=json.loads(LEASE.read_text());assert lease['state']=='finished' and pathlib.Path(lease['derived'])==D
 if j.get('finishedLeaseSHA256'):
  assert sha(LEASE)==j['finishedLeaseSHA256']==sha(E/'CURRENT-FINISHED-LEASE.json');lease_unchanged=True
 cspec=importlib.util.spec_from_file_location('original_metadata_contract',COLLECTOR)
 cm=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(cm)
 if (E/'ORIGINAL-BUILD-RAW-BEFORE.json').is_file():
  assert cm.collect(R/'original59-build-01')==json.loads((E/'ORIGINAL-BUILD-RAW-BEFORE.json').read_text());raw_exact=True
 expected=json.loads((I/'NATIVE-EXPECTED-METADATA.json').read_text())
 for n,p in enumerate(TARGETS):
  assert not p.is_symlink()
  row={'path':str(p),'exists':p.exists(),'symlink':False,'attempted':str(p) in j['pathsChanged'],'reportedRetired':str(p) in j['retiredPaths']}
  if p.exists():
   assert p.is_dir() and p.resolve()==p
   actual=cm.collect(p);row['remainingEntries']=len(actual['entries'])
   row['fullMetadataStillMatchesArchiveContract']=actual['entries']==expected['trees'][n]['entries'] and actual['rootXattrs']==expected['trees'][n]['rootXattrs']
  if row['reportedRetired']:assert not row['exists']
  target_state.append(row)
 assert P.is_dir() and P.resolve()==P
 assert set(x.name for x in P.iterdir())=={DESCRIPTOR.name}|{p.name for p in TARGETS if p.exists()}
 process_rows=[];unstarted_rows=[];pids={j['controllerPID']};groups={j['privatePG']}
 for directory,owner_pid in [(E,j['controllerPID']),(ce,os.getpid())]:
  process_files={f.name[len('PROCESS-'):-len('.json')]:f for f in directory.glob('PROCESS-*.json')}
  exit_files={f.name[len('OWNED-PHASE-EXIT-'):-len('.json')]:f for f in directory.glob('OWNED-PHASE-EXIT-*.json')}
  for phase_name in sorted(set(process_files)|set(exit_files)):
   assert phase_name in exit_files,('Missing original child exit receipt',phase_name)
   exit_file=exit_files[phase_name];end=json.loads(exit_file.read_text())
   assert end['phase']==phase_name
   process_file=process_files.get(phase_name)
   row=None if process_file is None else json.loads(process_file.read_text())
   if end['pid'] is None:
    assert row is None and end['identity'] is None and end['returncode'] is None and not end['childReaped'] and not end['ownedGroupClosed']
    unstarted_rows.append({'phase':phase_name,'exitReceipt':str(exit_file),'exitSHA256':sha(exit_file),'spawnedChild':False})
    continue
   pid=end['pid']
   assert isinstance(pid,int) and not isinstance(pid,bool) and pid>0
   # A started child may fail before PROCESS is written. It is never omitted:
   # the unchanged helper's EXIT must still carry a qualified private identity.
   # No identity or an unqualified group fails closed; it is not called harmless.
   identity=end['identity']
   assert isinstance(identity,dict) and identity['pid']==identity['pgid']==pid and identity['ppid']==owner_pid,('Unqualified started child',phase_name,pid)
   assert end['childReaped'] and end['ownedGroupClosed'] and end['ownedGroupStillExists'] is False and end['leaderIdentityAfter'] is None
   if row is not None:
    assert row['phase']==phase_name and row['identity']==identity and row['runnerPID']==owner_pid
   pids.add(pid);groups.add(identity['pgid'])
   process_rows.append({'phase':phase_name,'processReceipt':None if process_file is None else str(process_file),'processSHA256':None if process_file is None else sha(process_file),'exitReceipt':str(exit_file),'exitSHA256':sha(exit_file),'identity':identity,'exitOnlyStartedChild':row is None})
 for n in range(2):
  lines=subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=8).splitlines();matched=[]
  for line in lines:
   f=line.strip().split(None,3)
   if len(f)==4 and (int(f[0]) in pids or int(f[2]) in groups):matched.append(f)
  samples.append({'at':utc(),'matched':matched});assert not matched,matched
  if n==0:time.sleep(1)
 succeeded=j['status']=='ARCHIVED_VERIFIED_NATIVE59_TWO_PRODUCTS_TREES_RETIRED'
 if succeeded:
  assert j['deletionInvoked'] and j['pathsChanged']==j['retiredPaths']==list(map(str,TARGETS))
  assert not any(x['exists'] for x in target_state)
  assert j['sourceRawPinsAndLeaseUnchanged'] and raw_exact and lease_unchanged
  assert j['currentFullMetadataMatchedBeforeDeletion'] and j['nativeProductEntries']==747
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0)
st=os.statvfs('/System/Volumes/Data')
v={'at':utc(),'state':'PHYSICAL_FULL_RETURN','closed':True,'resultSHA256':sha(E/'RESULT.json'),
 'operationStatus':j['status'],'retirementSucceeded':succeeded,'deletionInvoked':j['deletionInvoked'],
 'actualTargetStates':target_state,'recordedPIDs':sorted(pids),'recordedPrivatePGIDs':sorted(groups),
 'absenceSamples':samples,'originalOwnedPhaseReceipts':process_rows,'originalNoChildSpawnRefusals':unstarted_rows,'normalLocksFree':list(map(str,LOCKS)),
 'normalLocksReleased':True,'allNormalLocksAvailable':True,'currentOriginalSourceExact':True,'hostFiles':17,'sdkFiles':736,
 'twentyPinsUnchanged':True,'current20CheckoutsValidated':False,'workspaceStateUnchanged':True,
 'currentFinishedLease':True,'leaseComparedWithEntryUnchanged':lease_unchanged,
 'originalBuildRawComparedWithEntryUnchanged':raw_exact,'allBoundInputsExact':all_inputs_exact,
 'descriptorPreservedAt':str(DESCRIPTOR),'descriptorSHA256':DESCRIPTOR_SHA,
 'noMac2OrOtherTreeMutationClaimed':True,'observedImmediateGlobalFreeDelta':j.get('observedGlobalFreeDelta'),
 'noExclusiveReclaimOrDuGainClaim':True,'futureAllocation':0,'nextPhaseAllocation':0,
 'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,
 'wholeDeadlineEpoch':deadline,'withinWholeDeadline':time.time()<=deadline,
 'custodyScope':'Independent absent controller/private groups plus all recorded unchanged-original-helper child groups. Return does not imply successful or complete deletion.'}
assert v['withinWholeDeadline']
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}),flush=True)
