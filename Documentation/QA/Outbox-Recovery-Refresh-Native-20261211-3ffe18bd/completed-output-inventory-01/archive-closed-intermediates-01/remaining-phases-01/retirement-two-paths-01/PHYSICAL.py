import os,sys,time,json,pathlib,hashlib,subprocess,fcntl,stat,datetime,importlib.util
sys.dont_write_bytecode=True
ROOT=pathlib.Path('/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd')
CONTROL=ROOT/'control-archive-retirement-01';EV=ROOT/'archive-closed-intermediates-01';CN=ROOT/'retire-archived-c846-intermediates-01'
RN=EV/'restore-only-01';FRESH=RN/'FreshIntermediates/Intermediates.noindex'
P=json.loads((EV/'PLAN.json').read_text());D=pathlib.Path(P['scratch']);SOURCE=ROOT/'source';TARGET=pathlib.Path(P['target'])
EXPECTED_RESULT_SHA=sys.argv[1]
started=time.monotonic()
wholeDeadline=json.loads((CONTROL/'PHASE-GRANT.json').read_text())['wholeDeadlineEpoch']
def budget(cap):
 x=min(55-(time.monotonic()-started),wholeDeadline-time.time()-2)
 if x<=0:raise TimeoutError('Finite external transfer closure exhausted')
 return min(cap,x)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):
   budget(1);h.update(b)
 return h.hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cmd(a,t=8):
 r=subprocess.run(a,capture_output=True,text=True,timeout=budget(t),env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1'))
 assert r.returncode==0,(a[0],r.returncode,r.stderr[:1000])
 return r.stdout
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(CN/'RETIREMENT-RESULT.json')==EXPECTED_RESULT_SHA
assert sha(EV/'ADMISSION.json')=='7d9ae8e9c662419bfb8b6cedd77a24d9798019dbe5eabca12d29622519ad17f3'
result=json.loads((CN/'RETIREMENT-RESULT.json').read_text());ad=json.loads((EV/'ADMISSION.json').read_text())
tad=json.loads((CN/'RETIREMENT-ADMISSION.json').read_text())
assert result['normalLocksReleased'] and result['nextPhaseAllocation']==0
identity=tad['identity'];assert identity['pid']==identity['pgid'] and identity['pid']>1
pids={identity['pid']};groups={identity['pgid']};actual_phases=[]
phases=['retire-archived-c846-intermediates','retire-verified-fresh-intermediates']
for phase in phases:
 path=CN/('PROCESS-'+phase+'.json')
 if not path.exists():continue
 data=json.loads(path.read_text());assert data['runnerPID']==identity['pid']
 x=data['identity'];assert x['pid']==x['pgid'] and x['pid']>1
 pids.add(x['pid']);groups.add(x['pgid'])
 closed=json.loads((CN/('OWNED-PHASE-EXIT-'+phase+'.json')).read_text())
 assert closed['identity']==x and closed['childReaped'] and closed['ownedGroupClosed']
 actual_phases.append(phase)
if result['status']=='ARCHIVED_VERIFIED_RESTORED_INTERMEDIATES_RETIRED':assert actual_phases==phases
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

 retired=result['status']=='ARCHIVED_VERIFIED_RESTORED_INTERMEDIATES_RETIRED'
 allowed=[str(TARGET),str(FRESH)]
 assert tad['authorizedRetirementPaths']==allowed
 completed=result.get('completedRetirementPaths',[])
 attempted=[allowed[i] for i,phase in enumerate(phases) if phase in actual_phases]
 assert attempted==allowed[:len(attempted)]
 assert completed==[x for x in allowed if x in completed] and all(x in attempted for x in completed)
 rootStates=[]
 for q in (TARGET,FRESH):
  exists=q.exists() or q.is_symlink()
  state={'path':str(q),'attempted':str(q) in attempted,'recordedCompleted':str(q) in completed,'existsAfter':exists}
  if str(q) in completed:
   assert not exists
   state['metadataStatus']='ABSENT_AFTER_COMPLETED_OWNED_REMOVAL'
  elif str(q) in attempted:
   # A recorded owned rm can fail after deleting only part of its exact subtree.
   # Its closed PID/group and the protected outside trees are checked independently.
   assert result['status']=='FAILED_NO_AUTOMATIC_RETRY' and not retired
   state['metadataStatus']='PARTIAL_OR_UNVERIFIED_AFTER_FAILED_RECORDED_REMOVAL' if exists else 'ABSENT_AFTER_FAILED_RECORDED_REMOVAL'
   if exists:
    st=q.lstat()
    state['rootLstat']={'device':st.st_dev,'inode':st.st_ino,'uid':st.st_uid,'gid':st.st_gid,'mode':stat.S_IMODE(st.st_mode),'flags':st.st_flags,'mtimeNS':st.st_mtime_ns,'isDirectory':stat.S_ISDIR(st.st_mode),'isSymlink':stat.S_ISLNK(st.st_mode)}
    original=next(x for x in tad['retirementRoots'] if x['path']==str(q))
    state['rootIdentityMatchesAdmission']=(st.st_dev,st.st_ino,st.st_uid,st.st_gid)==(original['device'],original['inode'],original['uid'],original['gid'])
   state['fullOriginalMetadataVerified']=False
  else:
   assert q.is_dir() and not q.is_symlink()
   assert sha(EV/'metadata-contract-reader.py')==P['collectorSHA256']
   spec=importlib.util.spec_from_file_location('retirement_remaining_metadata',EV/'metadata-contract-reader.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
   assert c.collect(q)['entries']==json.loads((EV/'SOURCE-METADATA.json').read_text())['entries']
   state['metadataStatus']='NEVER_ATTEMPTED_STRICT_ORIGINAL_METADATA_VERIFIED'
   state['fullOriginalMetadataVerified']=True
  rootStates.append(state)
 if retired:
  assert completed==allowed and result['retiredPaths']==allowed
  assert result['allProductsRemainLocal'] and not result['sourceFilesDeleted'] and not result['rawEvidenceDeleted'] and not result['localZIPsDeleted']
 assert sha(RN/'FILESYSTEM-FRESH-RESTORE.json')=='3b85ed9b13fc3174da4d8a98768f1ae48df0ef7e0441180f6f1f9e054e79ba15'
 assert sha(RN/'RESTORE-PHYSICAL-CLOSURE.json')=='7ff4844c341d9f368b5a84e9868fecb80cfa35986c523e249bbed055e4ca2315'
 assert sha(EV/'metadata-get-only-01/OFFLOAD-AND-FRESH-RESTORE.json')=='efb0c33131680a1ab61e293596b1c8a485af7b68b7abcb9cbff57fe654a738c8'
 assert sha(EV/'metadata-get-only-01/PHYSICAL-CLOSURE.json')=='e2503afcf7bcb2b9d5f4c05d54e5fcf5b4871ba681135b9376d60be9f93571c0'
 for row in tad['localArchiveCopiesRetained']:
  budget(1);q=pathlib.Path(row['path']);st=q.lstat()
  assert stat.S_ISREG(st.st_mode) and not q.is_symlink()
  assert (st.st_dev,st.st_ino,st.st_size,stat.S_IMODE(st.st_mode),st.st_mtime_ns)==(row['device'],row['inode'],row['bytes'],row['mode'],row['mtimeNS'])
  assert sha(q)==row['sha256']
 assert FRESH.parent.is_dir() and not FRESH.parent.is_symlink()

 full={'outcome':'FULL_RETURN_ARCHIVED_C846_INTERMEDIATES_RETIREMENT','at':utc(),'phasePID':identity['pid'],'knownPIDs':sorted(pids),'recordedPrivatePGs':sorted(groups),'samples':samples,'allNormalLocksAvailable':True,'normalLocksReleased':True,'originalInputsUnchanged':True,'preservedContract':{'sourceFiles':710,'retainedDerivedEntries':len(baseline['files']),'pins':4,'leaseEvidenceUnchanged':True,'allProductsLocal':True},'resultSHA256':EXPECTED_RESULT_SHA,'actualResultStatus':result['status'],'returnedRAMGiB':.25,'returnedFutureNEWGiB':.0625,'nextPhaseAllocation':0,'sourceAndProductsDeleted':False,'filesystemRestoreVerified':True,'retirementCompleted':retired,'completedRetirementPaths':completed,'attemptedRetirementPaths':attempted,'retirementRootStates':rootStates,'bothLocalZIPsRetained':True,'nativeCompilerGUIOrDevice':False,'freeBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
assert time.time()<wholeDeadline,'Physical return did not meet the original whole deadline'
target=CN/'PHYSICAL-CLOSURE.json';assert not target.exists()
with target.open('x') as f:json.dump(full,f,indent=2);f.write('\n')
print(json.dumps({'path':str(target),'sha256':sha(target),'full':full}),flush=True)
