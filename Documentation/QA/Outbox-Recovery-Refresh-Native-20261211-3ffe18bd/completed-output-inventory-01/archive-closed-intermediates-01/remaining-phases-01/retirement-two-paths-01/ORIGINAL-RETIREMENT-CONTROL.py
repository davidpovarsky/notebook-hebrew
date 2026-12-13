import os,sys,time,pathlib,json,hashlib,subprocess,fcntl,importlib.util,stat,traceback
sys.dont_write_bytecode=True
PEER_NEW_GIB=0
PEER_RAM_GIB=0
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6');E=R/'archive-closed-appkit5-out-01';P=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/out')
CN=E/'continuation-02'
RN=E/'restore-only-03'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
D=R/'retire-archived-appkit5-out-01'
assert not D.exists(),'Reconcile existing retirement before action'
D.mkdir()
def write(n,x):
 with (D/n).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
assert os.getuid()==501
assert sha(RN/'RESTORE-PHYSICAL-CLOSURE.json')=='8d6ac37a2103ac9a50acddd65112fbc59e04f77b0a93e9b55d5d4c25e8cecf0e'
assert sha(RN/'FILESYSTEM-FRESH-RESTORE.json')=='cd4032b315a8b2d56f536b09dc24bb0fac5c5ed0b0034e8c6d975200211e6681'
ad=json.loads((E/'ADMISSION.json').read_text())
# Original archive has actually completed and physically returned; this is separate authorized owner retirement, not an archive retry or extension.
archiveFull=json.loads((RN/'RESTORE-PHYSICAL-CLOSURE.json').read_text());assert archiveFull['filesystemRestoreVerified'] and archiveFull['nextPhaseAllocation']==0
deadline=time.time()+120
# Historical producer20 refusal remains in its original evidence; no such AppKit refusal is invented.
module=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py');assert sha(module)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_archive_retire_custody',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=D;m.PHASE='post-archive-retirement'
if os.getpgrp()!=os.getpid():os.setsid()
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
locks=[];res={'status':'NOT_ENTERED','sourceFilesDeleted':False,'rawEvidenceDeleted':False};start=time.time()
paths=[R/'.workspace.lock',R/'same-document-reload5-01/.run.lock',P.parent/'.lock']
def md(a,t=8):
 r=subprocess.run(a,capture_output=True,text=True,timeout=t,env=env);assert r.returncode==0,(a,r.stderr);return r.stdout
def owned(a,p,limit):
 remaining=deadline-time.time()-12;assert remaining>0
 rc,_=m.run_owned(a,R,env,timeout=min(limit,remaining),phase=p);assert rc==0,(p,rc)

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

try:
 for p in paths:
  assert p.is_file() and not p.is_symlink();f=p.open('r+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 assert P.resolve()==P and P.stat().st_ino==ad['outInode'] and P.stat().st_dev==ad['outDevice'] and P.stat().st_uid==501
 verify_preserved()
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='])
 assert not [x for x in rows.splitlines() if str(P) in x and int(x.split()[0])!=os.getpid()]
 check=subprocess.run(['/usr/sbin/lsof','-t','+D',str(P)],capture_output=True,text=True,timeout=15);assert check.returncode in (0,1) and not check.stdout.strip() and not check.stderr.strip(),check
 # Reverify authenticated source entry set/bytes and durable/verified fresh counterpart immediately before retirement.
 meta=json.loads((E/'OUT-SOURCE-METADATA.json').read_text());restored=RN/'FreshProducts/out';assert restored.is_dir()
 originalentries={str(p.relative_to(P)) for p in [P]+list(P.rglob('*'))};assert originalentries==set(meta['entries'])
 for k,v in meta['entries'].items():
  q=P/k;s=q.lstat();assert s.st_uid==v['uid'] and s.st_gid==v['gid'] and s.st_flags==v['flags'] and stat.S_IMODE(s.st_mode)==v['mode'],k
  if v['kind']=='file':assert q.is_file() and s.st_size==v['bytes'] and sha(q)==v['sha256'],k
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
 entry={'at':m.utc(),'identity':m.process_identity(os.getpid()),'ownRAMGiB':.25,'ownNEWGiB':.0625,'beforeFreeBytes':before,'originalOutInode':P.stat().st_ino,'originalOutDevice':P.stat().st_dev,'archiveAndFullRestoreVerified':True,'leaseEvidenceUnchanged':True,'requiredDiskBytes':int((4+.5+.0625+PEER_NEW_GIB)*1024**3),'requiredRAMBytes':int((2.5+.5+.25+PEER_RAM_GIB)*1024**3),'availableRAMBytes':available,'pressure':pressure,'noHolders':True,'wholeDeadlineEpoch':deadline,'originalArchiveAlreadyFullyReturned':True,'actualPeerJoin':'Distinct root-authorized restore-only03 after actual metadata transfer FULLef6a8 at01:44:03. Old continuation01:45:29 and initial01:29:09 clocks remain unchanged; interruption left less than140s so no earlier restore entered. P2 PDF02 FULLb969, inventoryFULLb6d2 with root supplement98f9 and readFULL8e656 are returned. Root0/Inspector0/UI0. Only possible tiny P2 .25RAM4MiB read fits ordinary .5 metadata; no actual heavy/GUI claim. Same original full restore/signatures and140s reserve with explicit600 from this fresh admission.'}
 write('RETIREMENT-ADMISSION.json',entry);(D/'RETIREMENT-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes());print(json.dumps({'retirementEntered':entry}),flush=True)
 owned(['/bin/rm','-rf',str(P)],'retire-archived-appkit5-out',45);assert not P.exists()
 # Only own reconstructible transfer/restore scratch, after the genuine fresh restore above.
 scratch=[RN/'FreshProducts',E/'FreshArchiveRestore',E/'APPKIT5-2A3-OUT.zip']
 for q in scratch:assert q.parent in (E,RN) and q.exists() and not q.is_symlink()
 owned(['/bin/rm','-rf']+[str(q) for q in scratch],'retire-verified-archive-scratch',30)
 assert all(not q.exists() for q in scratch)
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 preserved=verify_preserved(require_out=False)
 after=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 res.update(status='ARCHIVED_VERIFIED_RESTORED_OWN_OUT_RETIRED',retiredOut=str(P),retiredScratch=[str(q) for q in scratch],beforeFreeBytes=before,afterFreeBytes=after,observedFreeDeltaBytes=after-before,deltaNotExclusiveAttribution=True,archivedEntryCount=len(meta['entries']),archivedZipBytes=json.loads((E/'PACKAGING.json').read_text())['archiveBytes'],preservedAppKitContract=preserved,durableRemoteObjects=[{'remote':x['remote'],'sha256':x['sha256'],'bytes':x['bytes']} for x in transfer['archiveObjects']],originalSourcePinsRawAndLeaseUnchanged=True,restoreResultSHA256=sha(RN/'FILESYSTEM-FRESH-RESTORE.json'),restorePhysicalSHA256=sha(RN/'RESTORE-PHYSICAL-CLOSURE.json'))
except BaseException as e:
 res.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc());raise
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 res.update(finishedAt=m.utc(),elapsedSeconds=time.time()-start,normalLocksReleased=True,nextPhaseAllocation=0)
 write('RETIREMENT-RESULT.json',res);print(json.dumps(res),flush=True)
