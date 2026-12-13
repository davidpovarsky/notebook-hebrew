import os,sys,time,json,pathlib,hashlib,subprocess,fcntl,stat,datetime,importlib.util
sys.dont_write_bytecode=True
ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd')
CONTROL=ROOT/'control-archive-filesystem-restore-01';EV=ROOT/'archive-closed-intermediates-01';CN=EV/'restore-only-01'
P=json.loads((EV/'PLAN.json').read_text());D=pathlib.Path(P['scratch']);SOURCE=ROOT/'source';TARGET=pathlib.Path(P['target'])
EXPECTED_RESULT_SHA=sys.argv[1]
started=time.monotonic()
def budget(cap):
 x=55-(time.monotonic()-started)
 if x<=0:raise TimeoutError('Finite external transfer closure exhausted')
 return min(cap,x)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cmd(a,t=8):
 r=subprocess.run(a,capture_output=True,text=True,timeout=budget(t),env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1'))
 assert r.returncode==0,(a[0],r.returncode,r.stderr[:1000])
 return r.stdout
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(CN/'FILESYSTEM-FRESH-RESTORE.json')==EXPECTED_RESULT_SHA
assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
result=json.loads((CN/'FILESYSTEM-FRESH-RESTORE.json').read_text());ad=json.loads((EV/'ADMISSION.json').read_text())
tad=json.loads((CN/'RESTORE-ADMISSION.json').read_text())
assert result['normalLocksReleased'] and result['nextPhaseAllocation']==0
identity=tad['identity'];assert identity['pid']==identity['pgid'] and identity['pid']>1
pids={identity['pid']};groups={identity['pgid']};actual_phases=[]
phases=['extract-intermediates','restored-out-metadata','source-out-final-metadata']
for phase in phases:
 path=CN/('PROCESS-'+phase+'.json')
 if not path.exists():continue
 data=json.loads(path.read_text());assert data['runnerPID']==identity['pid']
 x=data['identity'];assert x['pid']==x['pgid'] and x['pid']>1
 pids.add(x['pid']);groups.add(x['pgid'])
 closed=json.loads((CN/('OWNED-PHASE-EXIT-'+phase+'.json')).read_text())
 assert closed['identity']==x and closed['childReaped'] and closed['ownedGroupClosed']
 actual_phases.append(phase)
if result['status']=='VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE':assert actual_phases==phases
outer=json.loads((CONTROL/'OUTER-EXIT.json').read_text())
assert outer['childReaped'] and outer['ownedGroupClosed']
pids.add(outer['identity']['pid']);groups.add(outer['identity']['pgid'])
entry=json.loads((CONTROL/'OUTER-ENTRY.json').read_text())
pids.add(entry['identity']['pid']);groups.add(entry['identity']['pgid'])
samples=[]
for i in range(2):
 rows=[x.split(None,3) for x in cmd(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines()]
 matches=[x for x in rows if len(x)>=3 and (int(x[0]) in pids or int(x[2]) in groups)]
 assert not matches,matches
 samples.append({'at':utc(),'matched':matches,'groupIDsPresent':[]})
 if i==0:time.sleep(1)
locks=[]
try:
 for item in ad['normalLocks']:
  p=pathlib.Path(item['path']);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_ino==item['inode'] and not p.is_symlink()
  f=p.open('r');fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 manifest=json.loads(pathlib.Path(ad['sourceManifestPath']).read_text());assert manifest['sourceSHA']==P['sourceSHA'] and len(manifest['files'])==710
 for row in manifest['files']:
  budget(1);p=SOURCE/row['path'];s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and s.st_size==row['bytes'] and stat.S_IMODE(s.st_mode)==(int(row['mode'],8)&0o777) and sha(p)==row['sha256'],row['path']
 baseline=json.loads((EV/'PRESERVED-DERIVED-OUTSIDE-INTERMEDIATES.json').read_text())
 assert baseline['root']==str(D)
 for row in baseline['files']:
  budget(1);p=D/row['path'];s=p.lstat()
  assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_flags,s.st_mtime_ns)==(row['device'],row['inode'],row['uid'],row['gid'],row['mode'],row['flags'],row['mtimeNS']),row['path']
  if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target']
  else:assert stat.S_ISREG(s.st_mode) and s.st_size==row['bytes'] and sha(p)==row['sha256']
 actual=set()
 for folder,dirs,files in os.walk(D,followlinks=False):
  parent=pathlib.Path(folder)
  for n in list(dirs):
   p=parent/n
   if p==TARGET:dirs.remove(n);continue
   if p.is_symlink():actual.add(str(p.relative_to(D)));dirs.remove(n)
  for n in files:actual.add(str((parent/n).relative_to(D)))
 assert actual=={r['path'] for r in baseline['files']}
 for pin in P['pins']:
  p=D/'checkouts'/pin['directory'];assert cmd(['/usr/bin/git','-C',str(p),'rev-parse','HEAD'],4).strip()==pin['revision']
  assert not cmd(['/usr/bin/git','-C',str(p),'status','--porcelain=v1','--untracked-files=all'],4)
 for row in ad['leaseEvidence']:
  p=pathlib.Path(row['path']);assert sha(p)==row['sha256'] and json.loads(p.read_text())['state']=='finished'
 if result['status']=='VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE':
  before=json.loads((EV/'SOURCE-METADATA.json').read_text())
  after=json.loads((CN/'INTERMEDIATES-SOURCE-AFTER-RESTORE-METADATA.json').read_text())
  restored=json.loads((CN/'INTERMEDIATES-RESTORED-FINAL-METADATA.json').read_text())
  assert before['entries']==after['entries']==restored['entries']
  assert all('mtimeNS' in row for row in before['entries'].values())
  assert result['allTestProductsKeptLocalAndHashExact'] and result['archivedSignedTestBundles']==[]
  assert result['mtimeNSRestoredOnlyOnFreshTree'] and result['mtimeNSIncludedInStrictFinalComparison']
  assert sha(EV/'SOURCE-METADATA.json')==result['sourceMetadataSHA256']
  assert sha(CN/'INTERMEDIATES-RESTORED-FINAL-METADATA.json')==result['restoredMetadataSHA256']
  assert sha(CN/'INTERMEDIATES-SOURCE-AFTER-RESTORE-METADATA.json')==result['sourceAfterMetadataSHA256']
  completed=EV/'metadata-get-only-01/OFFLOAD-AND-FRESH-RESTORE.json'
  assert sha(completed)=='efb0c33131680a1ab61e293596b1c8a485af7b68b7abcb9cbff57fe654a738c8'
  transfer=json.loads(completed.read_text())
  assert transfer['status']=='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
  for item in transfer['archiveObjects']:assert sha(item['source'])==sha(item['restored'])==item['sha256']
  assert sha(EV/'metadata-contract-reader.py')==P['collectorSHA256']
  spec=importlib.util.spec_from_file_location('owned_metadata_contract',EV/'metadata-contract-reader.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
  assert c.collect(TARGET)==json.loads((EV/'SOURCE-METADATA.json').read_text())
  fresh=pathlib.Path(result['restoredRoot']);assert fresh==CN/'FreshIntermediates/Intermediates.noindex'
  assert c.collect(fresh)['entries']==before['entries']
 full={'outcome':'FULL_RETURN_ARCHIVE_FILESYSTEM_RESTORE_PHASE','at':utc(),'phasePID':identity['pid'],'knownPIDs':sorted(pids),'recordedPrivatePGs':sorted(groups),'samples':samples,'allNormalLocksAvailable':True,'normalLocksReleased':True,'originalInputsUnchanged':True,'preservedContract':{'sourceFiles':710,'retainedDerivedEntries':len(baseline['files']),'pins':4,'leaseEvidenceUnchanged':True,'allProductsLocal':True},'resultSHA256':EXPECTED_RESULT_SHA,'actualResultStatus':result['status'],'returnedRAMGiB':.5,'returnedFutureNEWGiB':1.125,'nextPhaseAllocation':0,'sourceAndProductsDeleted':False,'filesystemRestoreVerified':result['status']=='VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE','nativeCompilerGUIOrDevice':False,'freeBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
target=CN/'RESTORE-PHYSICAL-CLOSURE.json';assert not target.exists()
with target.open('x') as f:json.dump(full,f,indent=2);f.write('\n')
print(json.dumps({'path':str(target),'sha256':sha(target),'full':full}),flush=True)
