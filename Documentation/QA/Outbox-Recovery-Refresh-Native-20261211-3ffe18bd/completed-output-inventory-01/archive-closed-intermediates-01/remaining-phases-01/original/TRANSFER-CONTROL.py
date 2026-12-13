import sys,os,time,json,hashlib,pathlib,importlib.util,fcntl,subprocess,re,stat,traceback
sys.dont_write_bytecode=True
PEER_NEW_GIB=.015625
PEER_RAM_GIB=.25
ROOT=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6');EV=ROOT/'archive-closed-appkit5-out-01'
PRODUCTS=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/out')
MODULE=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
HELPER=pathlib.Path('/Users/m1/.local/bin/archive-object.py');REMOTE='evidence/Notebook/AppKit5-2a3-5d1c1ec6-20261212'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(n,v):
 with (EV/n).open('x') as f:json.dump(v,f,indent=2);f.write('\n')
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
def md(cmd,timeout=10):
 r=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=timeout);assert r.returncode==0,(cmd,r.stderr[:1000]);return r.stdout
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(MODULE)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
assert sha(HELPER)=='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
pack=json.loads((EV/'PACKAGING.json').read_text());ad=json.loads((EV/'ADMISSION.json').read_text())
assert pack['status']=='PACKED_ORIGINAL_PRODUCTS_NOT_YET_UPLOADED'
assert sha(EV/'PACK-PHYSICAL-CLOSURE.json')=='5e5ff04fa7ff98501c20ebf98cce6d77693613e8e975267d1e0458bc207a77b3'
assert sha(EV/'PACKAGING.json')=='08797486bdb5b752fd2f00a38b819d55429f3414c0d81709521f1210bc3df21a'
assert sha(pack['archive'])==pack['archiveSHA256']
deadline=ad['wholeArchiveDeadlineEpoch'];assert time.time()+250<deadline
spec=importlib.util.spec_from_file_location('original_workspace_archive_custody',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=EV;m.PHASE='archive-transfer'
if os.getpgrp()!=os.getpid():os.setsid()
identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']==os.getpid()
locks=[];result={'status':'NOT_ENTERED','archiveObjects':[],'nativeCases':0,'sourceOrProductsDeleted':False,'wholeArchiveDeadlineEpoch':deadline}
def owned(cmd,phase,limit):
 remaining=deadline-time.time()-25
 assert remaining>0,'Original whole archive deadline leaves no cleanup reserve'
 rc,c=m.run_owned(cmd,ROOT,env,timeout=min(limit,remaining),phase=phase);assert rc==0,(phase,rc)
 return c
def parsed_log(phase):
 text=(EV/(phase+'.log')).read_text();i=text.find('{');assert i>=0
 value,end=json.JSONDecoder().raw_decode(text[i:]);assert not text[i+end:].strip()
 return value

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
 for p,mode,name in [(ROOT/'.workspace.lock',fcntl.LOCK_EX,'EX'),(ROOT/'same-document-reload5-01/.run.lock',fcntl.LOCK_EX,'EX'),(PRODUCTS.parent/'.lock',fcntl.LOCK_EX,'EX')]:
  assert p.is_file() and not p.is_symlink();f=p.open('r+');fcntl.flock(f.fileno(),mode|fcntl.LOCK_NB);locks.append((f,str(p),name))
 for p,h in ad['inputReceipts'].items():assert sha(p)==h,p
 v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 mem=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 report=md(['/usr/bin/memory_pressure','-Q']);match=re.search(r'System-wide memory free percentage:\s*(\d+)%',report);assert match
 available=mem*int(match.group(1))//100
 required_disk=int((4+.5+.3125+PEER_NEW_GIB)*1024**3);required_ram=int((2.5+.5+.5+PEER_RAM_GIB)*1024**3)
 future_bytes=pack['archiveBytes']+(EV/'OUT-ROOT-RESTORE-METADATA.json').stat().st_size+64*1024**2
 assert future_bytes<=int(.3125*1024**3),('Measured transfer exceeds .3125GiB',future_bytes)
 assert pressure<4 and free>=required_disk and available>=required_ram,('fresh capacity',free,required_disk,available,required_ram,pressure)
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],5)
 heavy=[x.strip() for x in rows.splitlines() if any(t in x for t in ['/xcodebuild','/swift-frontend','/XCTRunner','/xctest'])]
 assert not heavy,('Actual compiler/native requires rejoin',heavy)
 write('TRANSFER-ADMISSION.json',{'at':m.utc(),'identity':identity,'originalAdmissionSHA256':sha(EV/'ADMISSION.json'),'freeDiskBytes':free,'availableRAMBytes':available,'pressure':pressure,'sameOwnScopeRAMGiB':.5,'sameOwnScopeNEWGiB':.3125,'requiredDiskBytes':required_disk,'requiredRAMBytes':required_ram,'measuredFutureUpperBytes':future_bytes,'priorFirstPackScopeReturned':True,'peerEvidence':'Own PACK full5e5ff04f returned at01:20:22; original three locks and all420 source7340 retained members remain exact. Inspector source24/raw and P2 PDF01 FULL7b18 returned. P2 metadata918d .25RAM16MiB conservatively retained pending genuine physical handback; root currentMac0.','wholeArchiveDeadlineEpoch':deadline,'heavy':heavy,'normalLocks':[{'path':p,'mode':n} for _,p,n in locks]})
 (EV/'TRANSFER-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes())
 collector=EV/'original-metadata-contract-reader.py'
 assert sha(collector)=='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
 meta=json.loads((EV/'OUT-SOURCE-METADATA.json').read_text())
 sidecar=json.loads((EV/'OUT-ROOT-RESTORE-METADATA.json').read_text())
 assert sha(EV/'OUT-SOURCE-METADATA.json')=='a7d1e8486afe6b16cdd5bdb3f32510f279f5f3391f42d9e4b55973f3403e8020'
 assert sidecar['sourceMetadata']==meta and sidecar['archiveSHA256']==pack['archiveSHA256']
 assert sidecar['sourceRoot']==str(PRODUCTS) and sidecar['collectorSHA256']==sha(collector)
 verify_preserved()
 print(json.dumps({'entered':True,'phase':'original-put-and-fresh-get','at':m.utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'deadlineEpoch':deadline,'ownRAMGiB':.5,'ownNEWGiB':.3125}),flush=True)
 fresh=EV/'FreshArchiveRestore';fresh.mkdir()
 for kind,source in [('products',pathlib.Path(pack['archive'])),('rootmetadata',EV/'OUT-ROOT-RESTORE-METADATA.json')]:
  h=sha(source);remote=REMOTE+'/'+source.name;dest=fresh/source.name
  owned(['/usr/bin/python3',str(HELPER),'put','--category','evidence','--subpath',REMOTE[len('evidence/'):],'--source',str(source)],'put-'+kind,55)
  put=parsed_log('put-'+kind)
  assert put['status']=='VERIFIED_OFFLOAD_OK' and put['sha256']==h and put['remote']=='dev_archive_crypt:'+remote and put['local_deleted'] is False
  owned(['/usr/bin/python3',str(HELPER),'get','--remote',remote,'--sha256',h,'--dest',str(dest)],'get-'+kind,55)
  get=parsed_log('get-'+kind)
  assert get['status']=='VERIFIED_RESTORE_OK' and get['sha256']==h and sha(dest)==h
  result['archiveObjects'].append({'kind':kind,'source':str(source),'remote':'dev_archive_crypt:'+remote,'restored':str(dest),'bytes':source.stat().st_size,'sha256':h,'put':put,'get':get,'freshRestoreByteIdentical':True})
  write('TRANSFER-'+kind.upper()+'-VERIFIED.json',result['archiveObjects'][-1])
 result['preservedAppKitContract']=verify_preserved()
 result['status']='VERIFIED_ENCRYPTED_OBJECTS_AND_FRESH_BYTE_RESTORE'
 result['collectorSHA256']=sha(collector);result['sourceMetadataSHA256']=sha(EV/'OUT-SOURCE-METADATA.json')
except BaseException as e:
 result.update(status='FAILED_NO_AUTOMATIC_RETRY',error=repr(e),traceback=traceback.format_exc())
 raise
finally:
 for f,p,n in reversed(locks):fcntl.flock(f.fileno(),fcntl.LOCK_UN);f.close()
 result['normalLocksReleased']=True;result['finishedAt']=m.utc();result['nextPhaseAllocation']=0;result['ownRAMGiB']=.5;result['ownFutureNEWGiB']=.3125;result['freeBytesAfter']=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 write('OFFLOAD-AND-FRESH-RESTORE.json',result);print(json.dumps(result),flush=True)
