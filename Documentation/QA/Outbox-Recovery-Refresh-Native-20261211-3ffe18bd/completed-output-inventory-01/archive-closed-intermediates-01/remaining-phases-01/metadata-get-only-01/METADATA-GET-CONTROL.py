import sys,os,time,json,hashlib,pathlib,importlib.util,fcntl,subprocess,re,stat,traceback
sys.dont_write_bytecode=True
CONTROL=pathlib.Path(__file__).parent
CFG=json.loads((CONTROL/'PHASE-PLAN.json').read_text())
GRANT=json.loads((CONTROL/'PHASE-GRANT.json').read_text())
assert GRANT['rootAllocationConfirmed'] and GRANT['phase']=='METADATA_FRESH_GET_ONLY'
assert GRANT['latePackPeerOmissionAcknowledged'] and time.time()<=GRANT['startByEpoch']
assert GRANT['controllerSHA256']==hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
PEER_NEW_GIB=GRANT['peerExtraDiskBytes']/1024**3
PEER_RAM_GIB=GRANT['peerExtraRAMBytes']/1024**3
assert PEER_NEW_GIB>=0 and PEER_RAM_GIB>=0
ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd');EV=ROOT/'archive-closed-intermediates-01'
PREV=EV/'transfer-only-01'
CN=EV/'metadata-get-only-01'
TARGET=pathlib.Path('/Users/m1/caches/managed/derived/65b99a3474ec5f2c7087f26a/out/Intermediates.noindex')
MODULE=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
HELPER=pathlib.Path('/Users/m1/.local/bin/archive-object.py');REMOTE='evidence/Notebook/c8468208-3ffe18bd/closed-intermediates-01'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(n,v):
 with (CN/n).open('x') as f:json.dump(v,f,indent=2);f.write('\n')
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
def md(cmd,timeout=10):
 r=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=timeout);assert r.returncode==0,(cmd,r.stderr[:1000]);return r.stdout
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(MODULE)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
assert sha(HELPER)=='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
pack=json.loads((EV/'PACKAGING.json').read_text());ad=json.loads((EV/'ADMISSION.json').read_text())
assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
assert pack['status']=='PACKED_CLOSED_INTERMEDIATES_NOT_UPLOADED'
assert sha(EV/'PACK-PHYSICAL-CLOSURE.json')=='286e14f4eb5873917a8d2dc7d8c1b3134ab08b5b8d38fcb3e5313939dfa597f6'
assert sha(EV/'PACKAGING.json')=='eb0ba56f7fa2f8c1ea489a8bd5a790007ad6c3a51fe7f64c9bd89caf0a82b9a2'
assert sha(pack['archive'])==pack['archiveSHA256']
initial_pack_deadline=ad['wholeArchiveDeadlineEpoch']
deadline=GRANT['wholeDeadlineEpoch']
assert GRANT['distinctPhaseAfterClosedTransfer'] and 150<deadline-time.time()<=600
assert not CN.exists() and not CN.is_symlink()
spec=importlib.util.spec_from_file_location('original_workspace_archive_custody',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=CN;m.PHASE='archive-transfer'
if os.getpgrp()!=os.getpid():os.setsid()
identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']==os.getpid()
locks=[];result={'status':'NOT_ENTERED','archiveObjects':[],'nativeCases':0,'sourceOrProductsDeleted':False,'wholeArchiveDeadlineEpoch':deadline}
def owned(cmd,phase,limit):
 remaining=deadline-time.time()-25
 assert remaining>0,'Original whole archive deadline leaves no cleanup reserve'
 rc,c=m.run_owned(cmd,ROOT,env,timeout=min(limit,remaining),phase=phase);assert rc==0,(phase,rc)
 return c
def parsed_log(phase):
 lines=[x for x in (CN/(phase+'.log')).read_text().splitlines() if x.strip()];assert lines
 value,end=json.JSONDecoder().raw_decode(lines[-1]);assert not lines[-1][end:].strip()
 assert isinstance(value,dict) and value.get('schema')==1
 return value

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


# Reconcile the exact completed PUT locally. No command repeats the ZIP transfer or metadata PUT.
assert sha(PREV/'OFFLOAD-AND-FRESH-RESTORE.json')=='d32be58d4db8036660d0fd2f99b11123fa222124014183c41f00d6176ceb0486'
assert sha(PREV/'PHYSICAL-CLOSURE.json')=='80ccb3ae75e6f71f0caa73f70462e05f65cd4e0ef3891120ad02546811b2aa1f'
assert sha(PREV/'TRANSFER-INTERMEDIATES-VERIFIED.json')=='d8a28bd4161b1f125b9e80408ea11afe3e5dbf30ac927481ab4818299ef28844'
assert sha(PREV/'put-rootmetadata.log')=='9526d7c24c4965ce0cfd7e56e72674012e2669f6135c9435058b67a5b7b25e6d'
assert sha(PREV/'OWNED-PHASE-EXIT-put-rootmetadata.json')=='39765eecb1f64b04892c8abebe1bbc174e2aa5ce132d4c88a659103e52668c83'
prior=json.loads((PREV/'OFFLOAD-AND-FRESH-RESTORE.json').read_text())
prior_full=json.loads((PREV/'PHYSICAL-CLOSURE.json').read_text())
assert prior['status']=='FAILED_NO_AUTOMATIC_RETRY' and len(prior['archiveObjects'])==1
assert prior_full['actualResultStatus']==prior['status'] and prior_full['allNormalLocksAvailable'] and prior_full['nextPhaseAllocation']==0
zipproof=json.loads((PREV/'TRANSFER-INTERMEDIATES-VERIFIED.json').read_text())
assert zipproof==prior['archiveObjects'][0] and zipproof['kind']=='intermediates'
assert zipproof['sha256']=='269da358af36c0e1ef10ebba65887b4c327e374e563b8ec0f8247f447ab6d419' and zipproof['bytes']==92603273
assert zipproof['freshRestoreByteIdentical'] and zipproof['put']['status']=='VERIFIED_OFFLOAD_OK' and zipproof['get']['status']=='VERIFIED_RESTORE_OK'
assert sha(zipproof['source'])==sha(zipproof['restored'])==zipproof['sha256']
assert not (PREV/'PROCESS-get-rootmetadata.json').exists()
putlines=[x for x in (PREV/'put-rootmetadata.log').read_text().splitlines() if x.strip()]
metadata_put=json.loads(putlines[-1])
assert metadata_put==CFG['verifiedMetadataPut']
closed=json.loads((PREV/'OWNED-PHASE-EXIT-put-rootmetadata.json').read_text())
assert closed['returncode']==0 and not closed['timedOut'] and closed['childReaped'] and closed['ownedGroupClosed']
assert closed['logSHA256']==sha(PREV/'put-rootmetadata.log')
assert metadata_put['status']=='VERIFIED_OFFLOAD_OK' and metadata_put['bytes']==2284744
assert metadata_put['sha256']=='50ef74471b84ddd1508bc4d9c1e245678d297b73fc2fb1a746cf4a3236c1b7be' and metadata_put['local_deleted'] is False
assert metadata_put['source']==str(EV/'RESTORE-METADATA.json') and metadata_put['remote']=='dev_archive_crypt:'+REMOTE+'/RESTORE-METADATA.json'
result['archiveObjects']=[zipproof]
result['priorFailurePreservedSHA256']=sha(PREV/'OFFLOAD-AND-FRESH-RESTORE.json')
result['priorPhysicalSHA256']=sha(PREV/'PHYSICAL-CLOSURE.json')
result['metadataPutReconciledFromExactRawLogSHA256']=sha(PREV/'put-rootmetadata.log')
result['newNetworkCommands']=['get-rootmetadata']
result['repeatedPUTOrZIPGET']=False
try:
 for item in ad['normalLocks']:
  p=pathlib.Path(item['path']);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==501 and s.st_ino==item['inode']
  f=p.open('r');fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append((f,str(p),'EX'))
 v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 mem=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 report=md(['/usr/bin/memory_pressure','-Q']);match=re.search(r'System-wide memory free percentage:\s*(\d+)%',report);assert match
 available=mem*int(match.group(1))//100
 required_disk=int((4+.5+.3125+PEER_NEW_GIB)*1024**3);required_ram=int((2.5+.5+.5+PEER_RAM_GIB)*1024**3)
 assert pressure<4 and free>=required_disk and available>=required_ram,('fresh capacity',free,required_disk,available,required_ram,pressure)
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],5)
 heavy=[x.strip() for x in rows.splitlines() if any(t in x for t in ['/xcodebuild','/swift-frontend','/XCTRunner','/xctest'])]
 assert not heavy,('Actual compiler/native requires rejoin',heavy)
 verify_preserved()
 source=EV/'RESTORE-METADATA.json';h=sha(source)
 assert h==metadata_put['sha256'] and source.stat().st_size==metadata_put['bytes']
 assert source.stat().st_size+64*1024**2<=int(.3125*1024**3)
 assert time.time()<=GRANT['startByEpoch'] and deadline-time.time()>100
 CN.mkdir(mode=0o755)
 write('TRANSFER-ADMISSION.json',{'at':m.utc(),'identity':identity,'freeDiskBytes':free,'availableRAMBytes':available,'pressure':pressure,'requiredDiskBytes':required_disk,'requiredRAMBytes':required_ram,'ownRAMGiB':.5,'ownNEWGiB':.3125,'wholeDeadlineEpoch':deadline,'priorPhysicalSHA256':sha(PREV/'PHYSICAL-CLOSURE.json'),'distinctPhaseGrant':GRANT,'peerEvidence':GRANT['peerScopeEvidence'],'heavy':heavy,'onlyMissingMetadataGET':True,'normalLocks':[{'path':p,'mode':n} for _,p,n in locks]})
 (CN/'METADATA-GET-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes())
 print(json.dumps({'entered':True,'phase':'only-missing-metadata-get','at':m.utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'deadlineEpoch':deadline,'ownRAMGiB':.5,'ownNEWGiB':.3125}),flush=True)
 fresh=CN/'FreshArchiveRestore';assert not fresh.exists();fresh.mkdir()
 dest=fresh/'RESTORE-METADATA.json';remote=REMOTE+'/RESTORE-METADATA.json'
 owned(['/usr/bin/python3',str(HELPER),'get','--remote',remote,'--sha256',h,'--dest',str(dest)],'get-rootmetadata',55)
 get=parsed_log('get-rootmetadata')
 assert get['status']=='VERIFIED_RESTORE_OK' and get['sha256']==h and get['bytes']==source.stat().st_size and get['remote']=='dev_archive_crypt:'+remote and get['destination']==str(dest)
 assert sha(dest)==h and dest.stat().st_size==source.stat().st_size
 record={'kind':'rootmetadata','source':str(source),'remote':'dev_archive_crypt:'+remote,'restored':str(dest),'bytes':source.stat().st_size,'sha256':h,'put':metadata_put,'get':get,'freshRestoreByteIdentical':True,'putReusedFromPriorClosedCommand':True}
 result['archiveObjects'].append(record);write('TRANSFER-ROOTMETADATA-VERIFIED.json',record)
 result['preservedC846Contract']=verify_preserved()
 assert sha(zipproof['source'])==sha(zipproof['restored'])==zipproof['sha256']
 result['status']='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
 result['sourceMetadataSHA256']=sha(EV/'SOURCE-METADATA.json')
except BaseException as e:
 result.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc())
 raise
finally:
 for f,p,n in reversed(locks):fcntl.flock(f.fileno(),fcntl.LOCK_UN);f.close()
 result.update(normalLocksReleased=True,finishedAt=m.utc(),nextPhaseAllocation=0,ownRAMGiB=.5,ownFutureNEWGiB=.3125,freeBytesAfter=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize)
 if CN.exists():write('OFFLOAD-AND-FRESH-RESTORE.json',result);print(json.dumps(result),flush=True)
