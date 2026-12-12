import os,sys,time,json,pathlib,hashlib,subprocess,fcntl,importlib.util,re,base64,ctypes,traceback,stat
sys.dont_write_bytecode=True
CONTROL=pathlib.Path(__file__).parent
CFG=json.loads((CONTROL/'PHASE-PLAN.json').read_text())
GRANT=json.loads((CONTROL/'PHASE-GRANT.json').read_text())
assert GRANT['rootAllocationConfirmed'] and GRANT['phase']=='FILESYSTEM_RESTORE_ONLY' and time.time()<=GRANT['startByEpoch']
assert GRANT['controllerSHA256']==hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
PEER_NEW_GIB=GRANT['peerExtraDiskBytes']/1024**3
PEER_RAM_GIB=GRANT['peerExtraRAMBytes']/1024**3
assert PEER_NEW_GIB>=0 and PEER_RAM_GIB>=0
deadline=GRANT['wholeDeadlineEpoch']
assert 0<deadline-time.time()<=600

ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd')
EV=ROOT/'archive-closed-intermediates-01'
TARGET=pathlib.Path('/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex')
CN=EV/'transfer-only-01'
COMPLETION=EV/'metadata-get-only-01'
RN=EV/'restore-only-01'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(n,x):
 with (RN/n).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def utc():
 import datetime
 return datetime.datetime.now(datetime.timezone.utc).isoformat()
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
def cmd(a,t=8):
 p=subprocess.run(a,capture_output=True,text=True,timeout=t,env=env);assert p.returncode==0,(a,p.returncode,p.stderr[:1000]);return p.stdout
md=cmd
P=json.loads((EV/'PLAN.json').read_text())
assert sha(EV/'PLAN.json')=='46e3ce1b3246dc646e6ff2fd41a3b12315c8b7d994a0a628916f30682c97cde6'
D=pathlib.Path(P['scratch']);SOURCE=ROOT/'source';EXPECTED_SOURCE=P['sourceSHA']
assert TARGET==pathlib.Path(P['target']) and EXPECTED_SOURCE=='c84682089f25ce6381a93765da13bb0c55dea557'
def budget(cap):
 remaining=deadline-time.time()-25
 assert remaining>0,'Finite separately admitted phase has no remaining operation time'
 return min(cap,remaining)
def lease_snapshot():
 def match(v):
  if isinstance(v,str):return any(v==x or v.startswith(x+'/') for x in [str(ROOT),str(D),P['packages']])
  if isinstance(v,list):return any(match(x) for x in v)
  if isinstance(v,dict):return any(match(x) for x in v.values())
  return False
 paths=list(pathlib.Path('/Users/m1/.local/state/mac-storage/leases').glob('*.json'));assert len(paths)<=2048
 rows=[];total=0
 for p in paths:
  budget(1);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=262144
  total+=s.st_size;assert total<=8*1024**2
  b=p.read_bytes();v=json.loads(b)
  if match(v):
   assert v.get('state')=='finished' and v.get('finished'),'Managed source/cache lease is not returned'
   rows.append({'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'state':v['state'],'finished':v['finished']})
 return sorted(rows,key=lambda r:r['path'])

def verify_source():
 manifest=json.loads((ROOT/'control-source-01/SOURCE-c8468208.json').read_bytes())
 assert manifest['sourceSHA']==EXPECTED_SOURCE and len(manifest['files'])==710
 for row in manifest['files']:
  budget(1);rel=pathlib.PurePosixPath(row['path']);assert not rel.is_absolute() and '..' not in rel.parts
  p=SOURCE/rel
  assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==(int(row['mode'],8)&0o777),row['path']
 return {'sourceSHA':EXPECTED_SOURCE,'files':710,'manifestSHA256':sha(ROOT/'control-source-01/SOURCE-c8468208.json')}

def verify_pins():
 workspace=json.loads((D/'workspace-state.json').read_bytes())
 actual={x['packageRef']['identity']:x['state']['checkoutState']['revision'] for x in workspace['object']['dependencies'] if x['state'].get('name')=='sourceControlCheckout'}
 assert actual=={x['identity']:x['revision'] for x in P['pins']}
 rows=[]
 for pin in P['pins']:
  p=D/'checkouts'/pin['directory'];assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501
  head=md(['/usr/bin/git','-C',str(p),'rev-parse','HEAD'],4).strip()
  clean=md(['/usr/bin/git','-C',str(p),'status','--porcelain=v1','--untracked-files=all'],4)
  assert head==pin['revision'] and not clean
  rows.append({'identity':pin['identity'],'path':str(p),'revision':head,'trackedAndUntrackedClean':True})
 return rows

def protected_snapshot():
 rows=[]
 for folder,dirs,files in os.walk(D,followlinks=False):
  parent=pathlib.Path(folder)
  for n in list(dirs):
   p=parent/n
   if p==TARGET:dirs.remove(n);continue
   if p.is_symlink():files.append(n);dirs.remove(n)
  for n in sorted(files):
   budget(1);p=parent/n;s=p.lstat();row={'path':str(p.relative_to(D)),'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid,'flags':s.st_flags,'mtimeNS':s.st_mtime_ns,'inode':s.st_ino,'device':s.st_dev}
   if stat.S_ISLNK(s.st_mode):row.update(kind='symlink',target=os.readlink(p))
   else:
    assert stat.S_ISREG(s.st_mode),str(p)
    row.update(kind='file',bytes=s.st_size,sha256=sha(p))
   rows.append(row)
 return sorted(rows,key=lambda x:x['path'])

def verify_preserved(require_out=True):
 for path,expected in ad['inputReceipts'].items():assert sha(path)==expected,path
 source=verify_source();pins=verify_pins()
 assert lease_snapshot()==ad['leaseEvidence'],'Finished source/cache leases changed'
 baseline=json.loads((EV/'PRESERVED-DERIVED-OUTSIDE-INTERMEDIATES.json').read_text())
 assert baseline['root']==str(D) and len(baseline['files'])==7627
 assert protected_snapshot()==baseline['files'],'Local Products/source/checkouts/repositories changed'
 assert sha(EV/'SOURCE-METADATA.json')=='3d4bc08e200c7646d5b33061c0a06c1aaad8e3b0cc8445f221b8c88958a168a9'
 assert sha(EV/'RESTORE-METADATA.json')=='50ef74471b84ddd1508bc4d9c1e245678d297b73fc2fb1a746cf4a3236c1b7be'
 if require_out:
  assert TARGET.is_dir() and not TARGET.is_symlink() and TARGET.stat().st_ino==149790217 and TARGET.stat().st_dev==16777232
  reader=EV/'metadata-contract-reader.py'
  assert sha(reader)=='3b805f064ff7b227f221ffe02e5ac99b0607e0baca416ad4683643ae9dc8973a'
  spec=importlib.util.spec_from_file_location('c846_existing_metadata_contract',reader);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
  assert r.collect(TARGET)==json.loads((EV/'SOURCE-METADATA.json').read_text()),'Original full metadata changed'
 else:assert not TARGET.exists() and not TARGET.is_symlink()
 return {'sourceFiles':710,'fourPins':pins,'retainedOutsideTargetEntries':7627,'allProductsLocal':True,'leaseEvidenceUnchanged':True}

assert os.getuid()==501 and sys.platform=='darwin'
assert isinstance(CFG['transferResultSHA256'],str) and sha(COMPLETION/'OFFLOAD-AND-FRESH-RESTORE.json')==CFG['transferResultSHA256']
assert isinstance(CFG['transferFullSHA256'],str) and sha(COMPLETION/'PHYSICAL-CLOSURE.json')==CFG['transferFullSHA256']
transfer=json.loads((COMPLETION/'OFFLOAD-AND-FRESH-RESTORE.json').read_text())
prior_full=json.loads((COMPLETION/'PHYSICAL-CLOSURE.json').read_text())
assert transfer['status']=='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
assert prior_full['outcome']=='FULL_RETURN_METADATA_GET_ONLY' and prior_full['normalLocksReleased'] and prior_full['nextPhaseAllocation']==0
assert len(transfer['archiveObjects'])==2 and {x['kind'] for x in transfer['archiveObjects']}=={'intermediates','rootmetadata'}
assert all(x['put']['status']=='VERIFIED_OFFLOAD_OK' and x['get']['status']=='VERIFIED_RESTORE_OK' and x['freshRestoreByteIdentical'] for x in transfer['archiveObjects'])
for x in transfer['archiveObjects']:assert sha(x['source'])==sha(x['restored'])==x['sha256']
ad=json.loads((EV/'ADMISSION.json').read_text())
assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
previous_continuation_deadline=json.loads((COMPLETION/'TRANSFER-ADMISSION.json').read_text())['wholeDeadlineEpoch']
assert sha(EV/'PACK-PHYSICAL-CLOSURE.json')=='286e14f4eb5873917a8d2dc7d8c1b3134ab08b5b8d38fcb3e5313939dfa597f6'
paths=[pathlib.Path(x['path']) for x in ad['normalLocks']]
assert not RN.exists() and not RN.is_symlink()

module=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
assert sha(module)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_archive_restore_custody',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=RN;m.PHASE='archive-restore'
if os.getpgrp()!=os.getpid():os.setsid()
locks=[];res={'status':'NOT_ENTERED','sourceAndProductsDeleted':False,'nativeCases':0};start=time.time()
def owned(a,phase,limit):
 remaining=deadline-time.time()-20;assert remaining>0
 rc,c=m.run_owned(a,ROOT,env,timeout=min(limit,remaining),phase=phase);assert rc==0,(phase,rc);return c
try:
 for path in paths:
  assert path.is_file() and not path.is_symlink() and path.stat().st_uid==501 and path.stat().st_ino==next(x['inode'] for x in ad['normalLocks'] if x['path']==str(path))
  f=path.open('r');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 mem=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 available=mem*int(re.search(r'System-wide memory free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1))//100
 assert free>=int((4+.5+1.125+PEER_NEW_GIB)*1024**3) and available>=int((2.5+.5+.5+PEER_RAM_GIB)*1024**3) and pressure<4,('capacity',free,available,pressure)
 heavy=[x for x in cmd(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines() if any(k in x for k in ['/xcodebuild','/swift-frontend','/XCTRunner','/xctest'])]
 assert not heavy,heavy
 metadata=json.loads((EV/'SOURCE-METADATA.json').read_text());assert sha(EV/'SOURCE-METADATA.json')=='3d4bc08e200c7646d5b33061c0a06c1aaad8e3b0cc8445f221b8c88958a168a9'
 sidecar=json.loads((COMPLETION/'FreshArchiveRestore/RESTORE-METADATA.json').read_text());assert sidecar['sourceMetadata']==metadata
 future=sum(x.get('bytes',0) for x in metadata['entries'].values())+128*1024**2;assert future<=int(1.125*1024**3)
 verify_preserved()
 assert GRANT['distinctPhaseAfterClosedTransfer'] and time.time()+140<deadline
 assert time.time()+140 < deadline,('Original deadline leaves no full restore and cleanup allowance',utc(),deadline)
 identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']
 entry={'at':utc(),'identity':identity,'freeDiskBytes':free,'availableRAMBytes':available,'pressure':pressure,'ownRAMGiB':.5,'ownNEWGiB':1.125,'requiredDiskBytes':int((4+.5+1.125+PEER_NEW_GIB)*1024**3),'requiredRAMBytes':int((2.5+.5+.5+PEER_RAM_GIB)*1024**3),'measuredFutureUpperBytes':future,'wholeDeadlineEpoch':deadline,'distinctRestoreOnlyContinuation':True,'priorContinuationDeadlineEpoch':previous_continuation_deadline,'initialArchiveDeadlineEpoch':ad['wholeArchiveDeadlineEpoch'],'priorTransferPhysicalSHA256':sha(COMPLETION/'PHYSICAL-CLOSURE.json'),'peerEvidence':GRANT['peerScopeEvidence'],'distinctRootGrant':GRANT,'initialPACKPeerJoinAccepted':False,'heavy':heavy}
 RN.mkdir(mode=0o755)
 write('RESTORE-ADMISSION.json',entry);(RN/'RESTORE-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes());print(json.dumps({'restoreEntered':entry}),flush=True)
 fresh=RN/'FreshIntermediates';assert not fresh.exists();fresh.mkdir()
 owned(['/usr/bin/ditto','-x','-k',str(CN/'FreshArchiveRestore/C846-INTERMEDIATES.zip'),str(fresh)],'extract-intermediates',45)
 restored=fresh/'Intermediates.noindex';assert restored.is_dir() and not restored.is_symlink()
 reader=EV/'metadata-contract-reader.py';assert sha(reader)=='3b805f064ff7b227f221ffe02e5ac99b0607e0baca416ad4683643ae9dc8973a'
 spec=importlib.util.spec_from_file_location('original_metadata_contract',reader);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
 # Authenticated root-only sidecar, as in the already-accepted original Workspace14 restoration.
 attrs=r.xattrs(restored);expected={x['name']:base64.b64decode(x['valueBase64']) for x in metadata['rootXattrs']}
 assert set(attrs).issubset(expected)
 for k,v in attrs.items():assert v==expected[k],k
 r.lib.setxattr.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint32,ctypes.c_int];r.lib.setxattr.restype=ctypes.c_int
 for k,v in expected.items():
  assert hashlib.sha256(v).hexdigest()==metadata['entries']['.']['xattrs'][k]
  if k not in attrs:
   buf=ctypes.create_string_buffer(v);assert r.lib.setxattr(os.fsencode(restored),k.encode(),buf,len(v),0,1)==0,(k,ctypes.get_errno())
 # ZIP timestamps are not assumed nanosecond-exact. Apply authenticated values only
 # after every other fresh-tree metadata field matches, then compare all fields strictly.
 preliminary=r.collect(restored)
 assert set(preliminary['entries'])==set(metadata['entries'])
 for k,expected_row in metadata['entries'].items():
  actual_row=preliminary['entries'][k]
  assert set(actual_row)==set(expected_row) and 'mtimeNS' in expected_row
  assert all(actual_row[f]==v for f,v in expected_row.items() if f!='mtimeNS'),('Fresh metadata before mtime restoration',k)
 changes=[]
 for k in sorted(metadata['entries'],key=lambda x:(len(pathlib.PurePosixPath(x).parts),x),reverse=True):
  expected_row=metadata['entries'][k];rel=pathlib.PurePosixPath(k)
  assert not rel.is_absolute() and '..' not in rel.parts
  q=restored/rel;s0=q.lstat()
  assert not q.is_symlink() and s0.st_uid==501 and (q==restored or restored in q.parents)
  assert expected_row['kind'] in ('file','directory')
  if s0.st_mtime_ns!=expected_row['mtimeNS']:
   os.utime(q,ns=(s0.st_atime_ns,expected_row['mtimeNS']),follow_symlinks=False)
   assert q.lstat().st_mtime_ns==expected_row['mtimeNS']
   changes.append({'path':k,'beforeMtimeNS':s0.st_mtime_ns,'restoredMtimeNS':expected_row['mtimeNS']})
 write('FRESH-MTIME-RESTORATION.json',{'sidecarSHA256':sha(COMPLETION/'FreshArchiveRestore/RESTORE-METADATA.json'),'sourceMetadataSHA256':sha(EV/'SOURCE-METADATA.json'),'freshRoot':str(restored),'onlyFreshTreeMutated':True,'changes':changes})
 owned(['/usr/bin/python3',str(reader),str(restored),str(RN/'INTERMEDIATES-RESTORED-FINAL-METADATA.json')],'restored-out-metadata',60)
 restoredmeta=json.loads((RN/'INTERMEDIATES-RESTORED-FINAL-METADATA.json').read_text());assert restoredmeta['entries']==metadata['entries'],'Restored complete metadata mismatch'
 owned(['/usr/bin/python3',str(reader),str(TARGET),str(RN/'INTERMEDIATES-SOURCE-AFTER-RESTORE-METADATA.json')],'source-out-final-metadata',60)
 after=json.loads((RN/'INTERMEDIATES-SOURCE-AFTER-RESTORE-METADATA.json').read_text());assert after['entries']==metadata['entries'],'Original out changed'
 # This archive contains compiler intermediates only; no signed test product is moved.
 assert not any(any(part.endswith('.xctest') for part in pathlib.PurePosixPath(k).parts) or k.startswith('Products/') for k in metadata['entries'])
 signatures=[]
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 preserved=verify_preserved()
 res.update(status='VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE',preservedC846Contract=preserved,sourceRoot=str(TARGET),restoredRoot=str(restored),sourceEntries=len(metadata['entries']),sourceMetadataSHA256=sha(EV/'SOURCE-METADATA.json'),restoredMetadataSHA256=sha(RN/'INTERMEDIATES-RESTORED-FINAL-METADATA.json'),sourceAfterMetadataSHA256=sha(RN/'INTERMEDIATES-SOURCE-AFTER-RESTORE-METADATA.json'),archivedSignedTestBundles=signatures,allTestProductsKeptLocalAndHashExact=True,mtimeNSRestoredOnlyOnFreshTree=True,mtimeNSIncludedInStrictFinalComparison=True,rootSidecarAppliedOnlyToFreshRoot=True,archiveSHA256='269da358af36c0e1ef10ebba65887b4c327e374e563b8ec0f8247f447ab6d419',transferResultSHA256=sha(COMPLETION/'OFFLOAD-AND-FRESH-RESTORE.json'))
except BaseException as e:
 res.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc());raise
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 res.update(finishedAt=utc(),elapsedSeconds=time.time()-start,normalLocksReleased=True,nextPhaseAllocation=0,freeBytesAfter=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize)
 
 if RN.exists():write('FILESYSTEM-FRESH-RESTORE.json',res)
 print(json.dumps(res),flush=True)
