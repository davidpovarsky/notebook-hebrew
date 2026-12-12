import os,sys,time,json,pathlib,hashlib,subprocess,fcntl,stat,datetime
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
E=R/'archive-closed-appkit5-out-01'
P=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/out')
F=E
RESULT_NAME='PACKAGING.json'
ADMISSION_NAME='ADMISSION.json'
PHASES=['archive-status', 'source-out-metadata', 'pack-products']
EXPECTED_RESULT_SHA='08797486bdb5b752fd2f00a38b819d55429f3414c0d81709521f1210bc3df21a'
EXPECTED_STATUS='PACKED_ORIGINAL_PRODUCTS_NOT_YET_UPLOADED'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cmd(a,t=8):
 r=subprocess.run(a,capture_output=True,text=True,timeout=t)
 assert r.returncode==0,(a,r.returncode,r.stderr[:1000])
 return r.stdout
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(F/RESULT_NAME)==EXPECTED_RESULT_SHA
result=json.loads((F/RESULT_NAME).read_text())
assert result['status']==EXPECTED_STATUS and result['normalLocksReleased'] and result['nextPhaseAllocation']==0
ad=json.loads((E/'ADMISSION.json').read_text())
phase_ad=json.loads((F/ADMISSION_NAME).read_text())
identity=phase_ad.get('identity',phase_ad.get('runnerIdentity'))
assert identity['pid']==identity['pgid'] and identity['pid']>1
pids={identity['pid']};groups={identity['pgid']};actual_phases=[]
for phase in PHASES:
 path=F/('PROCESS-'+phase+'.json')
 if not path.exists():continue
 data=json.loads(path.read_text());assert data['runnerPID']==identity['pid']
 x=data['identity'];assert x['pid']==x['pgid'] and x['pid']>1
 pids.add(x['pid']);groups.add(x['pgid'])
 closed=json.loads((F/('OWNED-PHASE-EXIT-'+phase+'.json')).read_text())
 assert closed['identity']==x and closed['childReaped'] and closed['ownedGroupClosed']
 actual_phases.append(phase)
if EXPECTED_STATUS=='PACKED_ORIGINAL_PRODUCTS_NOT_YET_UPLOADED':assert actual_phases==PHASES
samples=[]
for i in range(2):
 rows=[x.split(None,3) for x in cmd(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines()]
 matches=[x for x in rows if len(x)>=3 and (int(x[0]) in pids or int(x[2]) in groups)]
 assert not matches,matches
 samples.append({'at':utc(),'matched':matches,'groupIDsPresent':[]})
 if i==0:time.sleep(1)
paths=[R/'.workspace.lock',R/'same-document-reload5-01/.run.lock',P.parent/'.lock']

# Exact original AppKit source/raw/retained-file contract, adapted from the closed AppKit verifier.
def verify_preserved(require_out=True):
 root=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
 derived=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33')
 source=root/'source'
 assert ad['sourceRoot']==str(source) and ad['sourceSHA']=='2a3ad789e022124a1b7ff75d588f42dbda95638d'
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 manifest=json.loads(pathlib.Path(ad['sourceManifestPath']).read_text())
 assert manifest['sourceSHA']==ad['sourceSHA'] and len(manifest['files'])==420
 for row in manifest['files']:
  p=source/row['path'];assert p.is_file() and sha(p)==row['sha256'] and (p.stat().st_mode&0o777)==(int(row['mode'],8)&0o777),row['path']
 baseline=json.loads(pathlib.Path(ad['preservedDerivedManifestPath']).read_text())
 assert baseline['root']==str(derived) and len(baseline['files'])==7340
 rows=baseline['files'] if require_out else [x for x in baseline['files'] if not x['path'].startswith('out/')]
 if not require_out:assert len(rows)==1217 and not (derived/'out').exists()
 for row in rows:
  p=derived/row['path'];st=p.lstat();assert stat.S_IMODE(st.st_mode)==row['mode'],row['path']
  if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target'],row['path']
  else:assert stat.S_ISREG(st.st_mode) and st.st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
 actual=set()
 for folder,dirs,files in os.walk(derived,followlinks=False):
  parent=pathlib.Path(folder)
  for name in list(dirs):
   p=parent/name
   if p.is_symlink():actual.add(str(p.relative_to(derived)));dirs.remove(name)
  for name in files:actual.add(str((parent/name).relative_to(derived)))
 assert actual=={x['path'] for x in rows},'Retained derived membership changed'
 raw=json.loads(pathlib.Path(ad['preservedRawManifestPath']).read_text())
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256'],row['path']
 prior=ad['leaseEvidence'];p=pathlib.Path(prior['path'])
 assert str(p)=='/Users/m1/.local/state/mac-storage/leases/fadb149066d08aeb65eafe33.json'
 if prior['exists']:
  assert p.is_file() and not p.is_symlink() and sha(p)==prior['sha256'] and json.loads(p.read_text())['state']=='finished'
 else:assert not p.exists() and not p.is_symlink()
 return {'sourceFiles':420,'retainedDerivedEntries':len(rows),'rawFiles':len(raw['files']),'leaseEvidenceUnchanged':True}

locks=[]
try:
 for path in paths:
  st=path.lstat();assert stat.S_ISREG(st.st_mode) and st.st_uid==501 and not path.is_symlink()
  original=[x for x in ad['normalLocks'] if x['path']==str(path)];assert len(original)==1 and original[0]['inode']==st.st_ino
  f=path.open('r+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 retired=False
 preserved=verify_preserved(require_out=not retired)
 if EXPECTED_STATUS=='PACKED_ORIGINAL_PRODUCTS_NOT_YET_UPLOADED':assert sha(result['archive'])==result['archiveSHA256']
 full={'outcome':'FULL_RETURN_PACK_ONLY','at':utc(),'phasePID':identity['pid'],'knownPIDs':sorted(pids),'recordedPrivatePGs':sorted(groups),'samples':samples,'allNormalLocksAvailable':True,'normalLocksReleased':True,'originalInputsUnchanged':True,'preservedAppKitContract':preserved,'resultSHA256':EXPECTED_RESULT_SHA,'actualResultStatus':EXPECTED_STATUS,'returnedRAMGiB':.5,'returnedFutureNEWGiB':1.125,'nextPhaseAllocation':0,'sourceAndProductsDeleted':retired,'filesystemRestoreVerified':False,'nativeCompilerGUIOrDevice':False,'freeBytes':os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize}
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
target=F/'PACK-PHYSICAL-CLOSURE.json'
assert not target.exists()
with target.open('x') as f:json.dump(full,f,indent=2);f.write('\n')
(F/'PACK-PHYSICAL-CLOSURE.py').write_bytes(pathlib.Path(__file__).read_bytes())
print(json.dumps({'path':str(target),'sha256':sha(target),'full':full}),flush=True)
