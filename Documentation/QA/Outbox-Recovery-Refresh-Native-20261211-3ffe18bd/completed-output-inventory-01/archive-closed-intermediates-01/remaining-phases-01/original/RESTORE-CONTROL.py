import os,sys,time,json,pathlib,hashlib,subprocess,fcntl,importlib.util,re,base64,ctypes,traceback,stat
sys.dont_write_bytecode=True
PEER_NEW_GIB=0
PEER_RAM_GIB=0
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
E=R/'archive-closed-appkit5-out-01'
P=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/out')
CN=E/'continuation-02'
RN=E/'restore-only-03'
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
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(CN/'OFFLOAD-AND-FRESH-RESTORE.json')=='0f9d961cedb0f9ceee3366310edd3bc12836d971aafed7b7bb5b47cc177f56f0'
assert sha(CN/'TRANSFER-PHYSICAL-CLOSURE.json')=='ef6a8fd9853fc00cf529d305284ab5ac42798b3527e709f25f8687d36ec1cd5c'
transfer=json.loads((CN/'OFFLOAD-AND-FRESH-RESTORE.json').read_text())
prior_full=json.loads((CN/'TRANSFER-PHYSICAL-CLOSURE.json').read_text())
assert transfer['status']=='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
assert prior_full['outcome']=='FULL_RETURN_TRANSFER_ONLY' and prior_full['normalLocksReleased'] and prior_full['nextPhaseAllocation']==0
assert len(transfer['archiveObjects'])==2 and transfer['productsRemoteCompletionReconciledByFreshGET'] and transfer['originalProductsPutSuccessClaim'] is False
for x in transfer['archiveObjects']:assert sha(x['source'])==sha(x['restored'])==x['sha256']
ad=json.loads((E/'ADMISSION.json').read_text())
previous_continuation_deadline=json.loads((CN/'TRANSFER-ADMISSION.json').read_text())['wholeArchiveDeadlineEpoch']
assert sha(E/'get-reconciliation-01/PHYSICAL-CLOSURE.json')=='5409d1547b271292f4117d633938d53ad590b21fe1f27a5a4e75f79fd371c1b0'
paths=[R/'.workspace.lock',R/'same-document-reload5-01/.run.lock',P.parent/'.lock']
assert not RN.exists();RN.mkdir()

module=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
assert sha(module)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
spec=importlib.util.spec_from_file_location('original_archive_restore_custody',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=RN;m.PHASE='archive-restore'
if os.getpgrp()!=os.getpid():os.setsid()
locks=[];res={'status':'NOT_ENTERED','sourceAndProductsDeleted':False,'nativeCases':0};start=time.time()
def owned(a,phase,limit):
 remaining=deadline-time.time()-20;assert remaining>0
 rc,c=m.run_owned(a,R,env,timeout=min(limit,remaining),phase=phase);assert rc==0,(phase,rc);return c
try:
 for path in paths:
  f=path.open('r+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 mem=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 available=mem*int(re.search(r'System-wide memory free percentage:\s*(\d+)%',cmd(['/usr/bin/memory_pressure','-Q'])).group(1))//100
 assert free>=int((4+.5+1.125+PEER_NEW_GIB)*1024**3) and available>=int((2.5+.5+.5+PEER_RAM_GIB)*1024**3) and pressure<4,('capacity',free,available,pressure)
 heavy=[x for x in cmd(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines() if any(k in x for k in ['/xcodebuild','/swift-frontend','/XCTRunner','/xctest'])]
 assert not heavy,heavy
 metadata=json.loads((E/'OUT-SOURCE-METADATA.json').read_text());assert sha(E/'OUT-SOURCE-METADATA.json')=='a7d1e8486afe6b16cdd5bdb3f32510f279f5f3391f42d9e4b55973f3403e8020'
 sidecar=json.loads((E/'FreshArchiveRestore/OUT-ROOT-RESTORE-METADATA.json').read_text());assert sidecar['sourceMetadata']==metadata
 future=sum(x.get('bytes',0) for x in metadata['entries'].values())+128*1024**2;assert future<=int(1.125*1024**3)
 verify_preserved()
 deadline=time.time()+600
 assert time.time()+140 < deadline,('Original deadline leaves no full restore and cleanup allowance',utc(),deadline)
 identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']
 entry={'at':utc(),'identity':identity,'freeDiskBytes':free,'availableRAMBytes':available,'pressure':pressure,'ownRAMGiB':.5,'ownNEWGiB':1.125,'requiredDiskBytes':int((4+.5+1.125+PEER_NEW_GIB)*1024**3),'requiredRAMBytes':int((2.5+.5+.5+PEER_RAM_GIB)*1024**3),'measuredFutureUpperBytes':future,'wholeDeadlineEpoch':deadline,'distinctRestoreOnlyContinuation':True,'priorContinuationDeadlineEpoch':previous_continuation_deadline,'initialArchiveDeadlineEpoch':ad['wholeArchiveDeadlineEpoch'],'priorTransferPhysicalSHA256':sha(CN/'TRANSFER-PHYSICAL-CLOSURE.json'),'peerEvidence':'Distinct root-authorized restore-only03 after actual metadata transfer FULLef6a8 at01:44:03. Old continuation01:45:29 and initial01:29:09 clocks remain unchanged; interruption left less than140s so no earlier restore entered. P2 PDF02 FULLb969, inventoryFULLb6d2 with root supplement98f9 and readFULL8e656 are returned. Root0/Inspector0/UI0. Only possible tiny P2 .25RAM4MiB read fits ordinary .5 metadata; no actual heavy/GUI claim. Same original full restore/signatures and140s reserve with explicit600 from this fresh admission.','heavy':heavy}
 write('RESTORE-ADMISSION.json',entry);(RN/'RESTORE-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes());print(json.dumps({'restoreEntered':entry}),flush=True)
 fresh=RN/'FreshProducts';assert not fresh.exists();fresh.mkdir()
 owned(['/usr/bin/ditto','-x','-k',str(E/'FreshArchiveRestore/APPKIT5-2A3-OUT.zip'),str(fresh)],'extract-products',45)
 restored=fresh/'out';assert restored.is_dir() and not restored.is_symlink()
 reader=E/'original-metadata-contract-reader.py';assert sha(reader)=='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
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
 owned(['/usr/bin/python3',str(reader),str(restored),str(RN/'OUT-RESTORED-FINAL-METADATA.json')],'restored-out-metadata',60)
 restoredmeta=json.loads((RN/'OUT-RESTORED-FINAL-METADATA.json').read_text());assert restoredmeta['entries']==metadata['entries'],'Restored complete metadata mismatch'
 owned(['/usr/bin/python3',str(reader),str(P),str(RN/'OUT-SOURCE-AFTER-RESTORE-METADATA.json')],'source-out-final-metadata',60)
 after=json.loads((RN/'OUT-SOURCE-AFTER-RESTORE-METADATA.json').read_text());assert after['entries']==metadata['entries'],'Original out changed'
 bundles=[k for k,v in metadata['entries'].items() if v['kind']=='directory' and k.startswith('Products/Debug/') and k.endswith('.xctest')]
 assert bundles==['Products/Debug/NotebookKitTests.xctest'],'Original accepted AppKit bundle set differs'
 signatures=[]
 for k in bundles:
  assert time.time()<deadline-10
  for label,root in [('original',P),('restored',restored)]:
   q=root/k;p=subprocess.run(['/usr/bin/codesign','--verify','--strict',str(q)],capture_output=True,text=True,timeout=min(10,max(1,deadline-time.time()-10)));assert p.returncode==0,(label,k,p.stderr)
  signatures.append(k)
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 preserved=verify_preserved()
 res.update(status='VERIFIED_COMPLETE_FILESYSTEM_FRESH_RESTORE',preservedAppKitContract=preserved,sourceRoot=str(P),restoredRoot=str(restored),sourceEntries=len(metadata['entries']),sourceMetadataSHA256=sha(E/'OUT-SOURCE-METADATA.json'),restoredMetadataSHA256=sha(RN/'OUT-RESTORED-FINAL-METADATA.json'),sourceAfterMetadataSHA256=sha(RN/'OUT-SOURCE-AFTER-RESTORE-METADATA.json'),strictlyVerifiedOriginalAndRestoredTestBundles=signatures,rootSidecarAppliedOnlyToFreshRoot=True,archiveSHA256='b283ffbe0c9dcb0fc29fd8288af5b22be83f5e12cf8bebe091cf77044da38977',transferResultSHA256=sha(CN/'OFFLOAD-AND-FRESH-RESTORE.json'))
except BaseException as e:
 res.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc());raise
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 res.update(finishedAt=utc(),elapsedSeconds=time.time()-start,normalLocksReleased=True,nextPhaseAllocation=0,freeBytesAfter=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize)
 write('FILESYSTEM-FRESH-RESTORE.json',res);print(json.dumps(res),flush=True)
