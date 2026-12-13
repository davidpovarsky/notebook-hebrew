import os,sys,time,pathlib,json,hashlib,subprocess,fcntl,importlib.util,stat,traceback
sys.dont_write_bytecode=True
CONTROL=pathlib.Path(__file__).parent
CFG=json.loads((CONTROL/'PHASE-PLAN.json').read_text())
GRANT=json.loads((CONTROL/'PHASE-GRANT.json').read_text())
assert GRANT['rootAllocationConfirmed'] and GRANT['phase']=='RETIRE_VERIFIED_INTERMEDIATES' and time.time()<=GRANT['startByEpoch']
assert GRANT['controllerSHA256']==hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
PEER_NEW_GIB=GRANT['peerExtraDiskBytes']/1024**3
PEER_RAM_GIB=GRANT['peerExtraRAMBytes']/1024**3
assert PEER_NEW_GIB>=0 and PEER_RAM_GIB>=0
deadline=GRANT['wholeDeadlineEpoch']
assert 0<deadline-time.time()<=120

ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd');EV=ROOT/'archive-closed-intermediates-01';TARGET=pathlib.Path('/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex')
CN=EV/'transfer-only-01'
RN=EV/'restore-only-01'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
RET=ROOT/'retire-archived-c846-intermediates-01'
assert not RET.exists(),'Reconcile existing retirement before action'

def write(n,x):
 with (RET/n).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
assert os.getuid()==501
assert isinstance(CFG['restoreFullSHA256'],str) and sha(RN/'RESTORE-PHYSICAL-CLOSURE.json')==CFG['restoreFullSHA256']
assert isinstance(CFG['restoreResultSHA256'],str) and sha(RN/'FILESYSTEM-FRESH-RESTORE.json')==CFG['restoreResultSHA256']
ad=json.loads((EV/'ADMISSION.json').read_text())
assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
# Original archive has actually completed and physically returned; this is separate authorized owner retirement, not an archive retry or extension.
archiveFull=json.loads((RN/'RESTORE-PHYSICAL-CLOSURE.json').read_text());assert archiveFull['filesystemRestoreVerified'] and archiveFull['nextPhaseAllocation']==0
assert GRANT['distinctPhaseAfterVerifiedRestore']
# Historical producer20 refusal remains in its original evidence; no such AppKit refusal is invented.
module=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py');assert sha(module)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_archive_retire_custody',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=RET;m.PHASE='post-archive-retirement'
if os.getpgrp()!=os.getpid():os.setsid()
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
locks=[];res={'status':'NOT_ENTERED','sourceFilesDeleted':False,'rawEvidenceDeleted':False};start=time.time()
paths=[pathlib.Path(x['path']) for x in ad['normalLocks']]
def md(a,t=8):
 r=subprocess.run(a,capture_output=True,text=True,timeout=t,env=env);assert r.returncode==0,(a,r.stderr);return r.stdout
def owned(a,p,limit):
 remaining=deadline-time.time()-12;assert remaining>0
 rc,_=m.run_owned(a,ROOT,env,timeout=min(limit,remaining),phase=p);assert rc==0,(p,rc)

# Exact original AppKit source/raw/retained-file contract, adapted from the closed AppKit verifier.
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


try:
 for p in paths:
  assert p.is_file() and not p.is_symlink() and p.stat().st_uid==501 and p.stat().st_ino==next(x['inode'] for x in ad['normalLocks'] if x['path']==str(p));f=p.open('r');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 assert TARGET.resolve()==TARGET and TARGET.stat().st_ino==ad['targetInode'] and TARGET.stat().st_dev==ad['targetDevice'] and TARGET.stat().st_uid==501
 verify_preserved()
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='])
 assert not [x for x in rows.splitlines() if str(TARGET) in x and int(x.split()[0])!=os.getpid()]
 check=subprocess.run(['/usr/sbin/lsof','-t','+RET',str(TARGET)],capture_output=True,text=True,timeout=15);assert check.returncode in (0,1) and not check.stdout.strip() and not check.stderr.strip(),check
 # Reverify authenticated source entry set/bytes and durable/verified fresh counterpart immediately before retirement.
 meta=json.loads((EV/'SOURCE-METADATA.json').read_text());restored=RN/'FreshIntermediates/Intermediates.noindex';assert restored.is_dir()
 originalentries={str(p.relative_to(TARGET)) for p in [TARGET]+list(TARGET.rglob('*'))};assert originalentries==set(meta['entries'])
 for k,v in meta['entries'].items():
  q=TARGET/k;s=q.lstat();assert s.st_uid==v['uid'] and s.st_gid==v['gid'] and s.st_flags==v['flags'] and stat.S_IMODE(s.st_mode)==v['mode'] and s.st_mtime_ns==v['mtimeNS'],k
  if v['kind']=='file':assert q.is_file() and s.st_nlink==1 and s.st_size==v['bytes'] and sha(q)==v['sha256'],k
  elif v['kind']=='symlink':assert q.is_symlink() and os.readlink(q)==v['symlink'],k
  else:assert q.is_dir() and not q.is_symlink(),k
 transfer=json.loads((CN/'OFFLOAD-AND-FRESH-RESTORE.json').read_text());assert transfer['status']=='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
 for x in transfer['archiveObjects']:assert sha(x['source'])==sha(x['restored'])==x['sha256']
 before=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 assert before>=int((4+.5+.0625+PEER_NEW_GIB)*1024**3),('retirement metadata admission',before)
 mem=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 import re
 available=mem*int(re.search(r'System-wide memory free percentage:\s*(\d+)%',md(['/usr/bin/memory_pressure','-Q'])).group(1))//100
 assert pressure<4 and available>=int((2.5+.5+.25+PEER_RAM_GIB)*1024**3),('retirement metadata RAM',available,pressure)
 entry={'at':m.utc(),'identity':m.process_identity(os.getpid()),'ownRAMGiB':.25,'ownNEWGiB':.0625,'beforeFreeBytes':before,'originalOutInode':TARGET.stat().st_ino,'originalOutDevice':TARGET.stat().st_dev,'archiveAndFullRestoreVerified':True,'leaseEvidenceUnchanged':True,'requiredDiskBytes':int((4+.5+.0625+PEER_NEW_GIB)*1024**3),'requiredRAMBytes':int((2.5+.5+.25+PEER_RAM_GIB)*1024**3),'availableRAMBytes':available,'pressure':pressure,'noHolders':True,'wholeDeadlineEpoch':deadline,'originalArchiveAlreadyFullyReturned':True,'actualPeerJoin':GRANT['peerScopeEvidence'],'distinctRootGrant':GRANT,'initialPACKPeerJoinAccepted':False}
 allowed=[str(TARGET),str(RN/'FreshIntermediates'),str(CN/'FreshArchiveRestore'),str(EV/'C846-INTERMEDIATES.zip')]
 assert GRANT['authorizedRetirementPaths']==allowed,'Exact final root retirement approval is required'
 RET.mkdir(mode=0o755)
 write('RETIREMENT-ADMISSION.json',entry);(RET/'RETIREMENT-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes());print(json.dumps({'retirementEntered':entry}),flush=True)
 owned(['/bin/rm','-rf',str(TARGET)],'retire-archived-c846-intermediates',45);assert not TARGET.exists()
 # Only own reconstructible transfer/restore scratch, after the genuine fresh restore above.
 scratch=[RN/'FreshIntermediates',CN/'FreshArchiveRestore',EV/'C846-INTERMEDIATES.zip']
 for q in scratch:assert q.parent in (EV,RN,CN) and q.exists() and not q.is_symlink() and q.lstat().st_uid==501
 owned(['/bin/rm','-rf']+[str(q) for q in scratch],'retire-verified-archive-scratch',30)
 assert all(not q.exists() for q in scratch)
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 preserved=verify_preserved(require_out=False)
 after=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 res.update(status='ARCHIVED_VERIFIED_RESTORED_INTERMEDIATES_RETIRED',retiredIntermediates=str(TARGET),allProductsRemainLocal=True,retiredScratch=[str(q) for q in scratch],beforeFreeBytes=before,afterFreeBytes=after,observedFreeDeltaBytes=after-before,deltaNotExclusiveAttribution=True,archivedEntryCount=len(meta['entries']),archivedZipBytes=json.loads((EV/'PACKAGING.json').read_text())['archiveBytes'],preservedC846Contract=preserved,durableRemoteObjects=[{'remote':x['remote'],'sha256':x['sha256'],'bytes':x['bytes']} for x in transfer['archiveObjects']],originalSourcePinsRawAndLeaseUnchanged=True,restoreResultSHA256=sha(RN/'FILESYSTEM-FRESH-RESTORE.json'),restorePhysicalSHA256=sha(RN/'RESTORE-PHYSICAL-CLOSURE.json'))
except BaseException as e:
 res.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc());raise
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 res.update(finishedAt=m.utc(),elapsedSeconds=time.time()-start,normalLocksReleased=True,nextPhaseAllocation=0)
 
 if RET.exists():write('RETIREMENT-RESULT.json',res)
 print(json.dumps(res),flush=True)
