COLLECTOR = "import sys,os,ctypes,hashlib,json,pathlib,stat,subprocess,re,base64\nsys.dont_write_bytecode=True\n# Reconstructed bounded reader of the original archive metadata contract.\n# It is NOT claimed byte-identical to the historical collector.\nXATTR_NOFOLLOW=1\nlib=ctypes.CDLL('/usr/lib/libSystem.B.dylib',use_errno=True)\nlib.listxattr.argtypes=[ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int]\nlib.listxattr.restype=ctypes.c_ssize_t\nlib.getxattr.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint32,ctypes.c_int]\nlib.getxattr.restype=ctypes.c_ssize_t\ndef sha(p):\n h=hashlib.sha256()\n with pathlib.Path(p).open('rb') as f:\n  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)\n return h.hexdigest()\ndef xattrs(p):\n name=os.fsencode(str(p));ctypes.set_errno(0)\n n=lib.listxattr(name,None,0,XATTR_NOFOLLOW)\n if n<0:raise OSError(ctypes.get_errno(),'listxattr',str(p))\n if not n:return {}\n b=ctypes.create_string_buffer(n);ctypes.set_errno(0)\n got=lib.listxattr(name,b,n,XATTR_NOFOLLOW)\n if got<0:raise OSError(ctypes.get_errno(),'listxattr values',str(p))\n if got!=n:raise RuntimeError('xattr name set changed during snapshot: '+str(p))\n names=b.raw[:got].split(b'\\0');assert names[-1]==b'';names=names[:-1]\n assert len(names)==len(set(names)) and all(names)\n out={}\n for key in names:\n  ctypes.set_errno(0);size=lib.getxattr(name,key,None,0,0,XATTR_NOFOLLOW)\n  if size<0:raise OSError(ctypes.get_errno(),'getxattr size',str(p))\n  value=ctypes.create_string_buffer(max(size,1));ctypes.set_errno(0)\n  actual=lib.getxattr(name,key,value,size,0,XATTR_NOFOLLOW)\n  if actual<0:raise OSError(ctypes.get_errno(),'getxattr value',str(p))\n  if actual!=size:raise RuntimeError('xattr value changed during snapshot: '+str(p))\n  out[key.decode('utf-8')]=value.raw[:actual]\n return out\ndef stable(s):\n return (s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_flags,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\ndef collect(root):\n root=pathlib.Path(root);assert root.is_dir() and not root.is_symlink()\n paths=[root]+sorted(root.rglob('*'));entries={};byabs={}\n for p in paths:\n  a=str(p);assert '\\n' not in a and '\\r' not in a and '\\t' not in a\n  s=p.lstat();row={'kind':None,'mode':s.st_mode&0o7777,'uid':s.st_uid,'gid':s.st_gid,'flags':s.st_flags}\n  if stat.S_ISDIR(s.st_mode):row['kind']='directory'\n  elif stat.S_ISREG(s.st_mode):row.update(kind='file',bytes=s.st_size,sha256=sha(p))\n  elif stat.S_ISLNK(s.st_mode):row.update(kind='symlink',symlink=os.readlink(p))\n  else:raise RuntimeError('Unexpected entry type: '+a)\n  attrs=xattrs(p);row['xattrs']={k:hashlib.sha256(v).hexdigest() for k,v in sorted(attrs.items())};row['acl']=[]\n  assert stable(p.lstat())==stable(s),'Source metadata changed: '+a\n  entries[str(p.relative_to(root))]=row;byabs[a]=row\n env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'\n for offset in range(0,len(paths),200):\n  batch=paths[offset:offset+200];expected={str(p) for p in batch};seen=set();current=None\n  result=subprocess.run(['/bin/ls','-lde']+[str(p) for p in batch],capture_output=True,text=True,env=env,timeout=10)\n  assert result.returncode==0,('ACL listing failed',result.stderr)\n  for line in result.stdout.splitlines():\n   if re.match(r'^\\s+\\d+: ',line):\n    assert current is not None\n    byabs[current]['acl'].append(line.strip())\n   else:\n    pos=line.find(' '+str(root));assert pos>=0,('Ambiguous ACL header',line)\n    name=line[pos+1:]\n    if name not in expected:\n     candidates=[p for p in expected if byabs[p]['kind']=='symlink' and name==p+' -> '+byabs[p]['symlink']]\n     assert len(candidates)==1,('Unknown ACL path',name)\n     name=candidates[0]\n    assert name not in seen;seen.add(name);current=name\n  assert seen==expected,('Incomplete ACL entry set',expected-seen)\n root_attrs=xattrs(root)\n assert {k:hashlib.sha256(v).hexdigest() for k,v in root_attrs.items()}==entries['.']['xattrs']\n return {'root':str(root),'entries':entries,'xattrNamesSplitAtNUL':True,'rootXattrs':[{'name':k,'valueBase64':base64.b64encode(v).decode(),'sha256':hashlib.sha256(v).hexdigest()} for k,v in sorted(root_attrs.items())],'collectorProvenance':'Reconstructed read-only original full metadata contract; not historical byte equality'}\nif __name__=='__main__':\n assert len(sys.argv)==3 and sys.platform=='darwin'\n out=pathlib.Path(sys.argv[2]);assert not out.exists()\n value=collect(pathlib.Path(sys.argv[1]))\n with out.open('x') as f:json.dump(value,f,indent=2);f.write('\\n')\n print(json.dumps({'path':str(out),'sha256':sha(out),'entries':len(value['entries']),'regularFiles':sum(v['kind']=='file' for v in value['entries'].values()),'regularBytes':sum(v.get('bytes',0) for v in value['entries'].values())}))\n"
import sys,os,time,json,hashlib,pathlib,importlib.util,fcntl,subprocess,re,stat,traceback
sys.dont_write_bytecode=True
ROOT=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
EV=ROOT/'archive-closed-appkit5-out-01'
PRODUCTS=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/out')
D=PRODUCTS.parent
A=ROOT/'same-document-reload5-01'
Q=ROOT/'closed-appkit5-compiler-cache-qualification-02'
T=ROOT/'retire-closed-appkit5-three-caches-02'
MODULE=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
HELPER=pathlib.Path('/Users/m1/.local/bin/archive-object.py')
EXPECTED_SOURCE='2a3ad789e022124a1b7ff75d588f42dbda95638d'
SOURCE=ROOT/'source'
started=time.monotonic(); started_epoch=time.time(); locks=[]; result={'status':'NOT_ENTERED','nativeCases':0,'sourceOrProductsDeleted':False}
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(name,value):
 with (EV/name).open('x') as f:json.dump(value,f,indent=2);f.write('\n')
def md(cmd,timeout=10):
 p=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout,env=env)
 assert p.returncode==0,(cmd,p.returncode,p.stderr[:500])
 return p.stdout
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
assert os.getuid()==501 and sys.platform=='darwin'
assert sha(MODULE)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
assert sha(HELPER)=='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
assert not EV.exists(),'Existing archive attempt must be reconciled, never overwritten'
spec=importlib.util.spec_from_file_location('original_workspace_archive_custody',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']==os.getpid()
print(json.dumps({'state':'ORIGINAL_ARCHIVE_PREFLIGHT_ONLY','at':m.utc(),'runnerIdentity':identity,'archiveEntered':False,'nativeCases':0}),flush=True)
inputs={
 str(A/'RESULT.json'):'9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e',
 str(A/'PHYSICAL-CLOSURE.json'):'c6f65447b6fe8ddc740c50f4cfd80a8e73ddde8f64824220852c892c185abf68',
 str(A/'native.log'):'04eb7429be44f15dffa8a89850f9b835f098504ad0d97f7aa004017c2f9f2e7a',
 str(A/'SOURCE.json'):'c533b1c523cf8e2ec1e927dd20012e2936bc7bdb6042016a3f05c3847822d297',
 str(A/'storage-plan.json'):'3e43c2a7a0f30ee204c458e658528213fb420bee5aca48651922e23b852c181b',
 str(SOURCE/'Packages/NotebookKit/Package.resolved'):'35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660',
 str(D/'workspace-state.json'):'ea2a682eae6df50ebce59db39340e099b4af06f6c9155ce068dbfba604d832f1',
 str(T/'PHYSICAL-CLOSURE.json'):'3878e8303a27cef010ca6337d37ebfa517baa15a955416e957442a33660559f1',
 str(T/'RETAINED-DERIVED-MANIFEST.json'):'b6f6ee67a2e4b464be10f457bec10c1f7711001337e3e2814d068b94869079d5',
 str(Q/'ACCEPTED-RAW-MANIFEST.json'):'fc72af131952ac3ce0a36718c9f5890e041519c65857cc3eb18ded1a1d6bc159',
 '/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/source-stage-24-01/PHYSICAL-CLOSURE.json':'da12ae5b00cd297ccba0a604e9f961f9fe831b88ec2c18ee212d462736a37321'}

for p,h in inputs.items():assert sha(p)==h,p
lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/fadb149066d08aeb65eafe33.json')
def lease_snapshot():
 exists=lease.exists()
 if not exists:
  assert not lease.is_symlink()
  return {'path':str(lease),'exists':False,'originalAppKitRunnerCreatesLease':False}
 assert lease.is_file() and not lease.is_symlink()
 value=json.loads(lease.read_text());assert value['state']=='finished','Existing lease is not physically returned'
 return {'path':str(lease),'exists':True,'sha256':sha(lease),'state':value['state'],'originalAppKitRunnerCreatesLease':False}
lease_before=lease_snapshot()
lockspec=[
 (ROOT/'.workspace.lock',fcntl.LOCK_EX,'EX'),
 (A/'.run.lock',fcntl.LOCK_EX,'EX'),
 (D/'.lock',fcntl.LOCK_EX,'EX')]
def verify_rows(rows):
 for row in rows:
  p=D/row['path'];st=p.lstat()
  assert stat.S_IMODE(st.st_mode)==row['mode'],('mode',row['path'])
  if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target'],row['path']
  else:assert stat.S_ISREG(st.st_mode) and st.st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
def current_paths():
 paths=set()
 for folder,dirs,files in os.walk(D,followlinks=False):
  parent=pathlib.Path(folder)
  for name in list(dirs):
   p=parent/name
   if p.is_symlink():paths.add(str(p.relative_to(D)));dirs.remove(name)
  for name in files:paths.add(str((parent/name).relative_to(D)))
 return paths
def verify_raw():
 raw=json.loads((Q/'ACCEPTED-RAW-MANIFEST.json').read_text())
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256'],row['path']

try:
 for p,mode,label in lockspec:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and not p.is_symlink()
  f=p.open('r+');fcntl.flock(f.fileno(),mode|fcntl.LOCK_NB);locks.append((f,str(p),label,s.st_ino))
 mem=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 memory=md(['/usr/bin/memory_pressure','-Q']);match=re.search(r'System-wide memory free percentage:\s*(\d+)%',memory);assert match
 available=mem*int(match.group(1))//100;v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 peers={'ordinary':{'ramGiB':.5,'newGiB':.5},'OS':{'ramGiB':2.5,'newGiB':4},'P2 metadata918d pending physical return':{'ramGiB':.25,'newGiB':.015625}}
 ram_need=(.5+sum(x['ramGiB'] for x in peers.values()))*1024**3
 disk_need=(1.125+sum(x['newGiB'] for x in peers.values()))*1024**3
 assert pressure<4 and free>=disk_need and available>=ram_need,('capacity',free,disk_need,available,ram_need,pressure)
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],timeout=5)
 heavy=[line.strip() for line in rows.splitlines() if any(w in line for w in ['/xcodebuild','/swift-frontend','/XCTRunner','/xctest','/clang '])]
 assert not heavy,('Actual foreign native/compiler requires a fresh join',heavy)
 assert PRODUCTS.resolve()==PRODUCTS and PRODUCTS.is_dir() and not PRODUCTS.is_symlink() and PRODUCTS.stat().st_uid==501
 original=json.loads((A/'PHYSICAL-CLOSURE.json').read_text())
 assert original['outcome']=='CLOSED' and original['actualNativePassed']==5 and original['actualNativeFailed']==original['actualNativeSkipped']==0
 manifest=json.loads((A/'SOURCE.json').read_text())
 assert manifest['sourceSHA']==EXPECTED_SOURCE and len(manifest['files'])==420
 for row in manifest['files']:
  p=SOURCE/row['path'];assert p.is_file() and sha(p)==row['sha256'] and (p.stat().st_mode&0o777)==(int(row['mode'],8)&0o777),row['path']
 plan=json.loads((A/'storage-plan.json').read_text());assert pathlib.Path(plan['derived'])==D and plan['job_key']=='fadb149066d08aeb65eafe33'
 baseline=json.loads((T/'RETAINED-DERIVED-MANIFEST.json').read_text());assert baseline['root']==str(D) and len(baseline['files'])==7340
 verify_rows(baseline['files']);assert current_paths()=={r['path'] for r in baseline['files']}
 archived_rows=[r for r in baseline['files'] if r['path'].startswith('out/')]
 retained_rows=[r for r in baseline['files'] if not r['path'].startswith('out/')]
 assert len(archived_rows)==6123 and sum(r.get('bytes',0) for r in archived_rows)==674568023
 assert any(r['path'].startswith('out/Products/') and '.xctest/' in r['path'] for r in archived_rows)
 verify_raw();assert lease_snapshot()==lease_before
 holder_rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='],5)
 holders=[x.strip() for x in holder_rows.splitlines() if str(PRODUCTS) in x and int(x.split()[0])!=os.getpid()]
 assert not holders,('Actual out holder',holders)
 r=subprocess.run(['/usr/sbin/lsof','-t','+D',str(PRODUCTS)],capture_output=True,text=True,timeout=15)
 assert r.returncode in [0,1] and not r.stderr.strip() and not r.stdout.strip(),('Open out files',r.stdout,r.stderr,r.returncode)
 paths=[PRODUCTS]+sorted(PRODUCTS.rglob('*'))
 stat_rows=[p.lstat() for p in paths]
 assert all(stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode) or stat.S_ISLNK(s.st_mode) for s in stat_rows)
 logical=sum(s.st_size for s in stat_rows if stat.S_ISREG(s.st_mode))
 allocated=sum(s.st_blocks*512 for s in { (s.st_dev,s.st_ino):s for s in stat_rows }.values())
 # This is a fresh measured first-pack bound, not hypothetical compression.
 upper=logical+len(paths)*1024+32*1024**2
 assert upper<=int(1.125*1024**3),('Full uncompressed ZIP and metadata do not fit declared pack envelope',logical,allocated,upper)
 EV.mkdir(mode=0o755)
 (EV/'PACK-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes())
 m.EV=EV;m.PHASE='archive'
 admission={'at':m.utc(),'runnerIdentity':identity,'sourceSHA':EXPECTED_SOURCE,'ownRAMGiB':.5,'ownNEWGiB':1.125,'peers':peers,'freeDiskBytes':free,'availableRAMBytes':available,'requiredDiskBytes':int(disk_need),'requiredRAMBytes':int(ram_need),'pressure':pressure,'heavyProcesses':heavy,'normalLocks':[{'path':p,'mode':mode,'inode':ino} for _,p,mode,ino in locks],'inputReceipts':inputs,'wholeArchiveDeadlineEpoch':started_epoch+600,'firstPhaseDeadlineSeconds':180,'continuousMemoryLimitClaim':False,'nativeCompilerGUIOrDevice':False}
 admission.update(knownPeerEvidence='Inspector source24 FULLda12ae and raw reader FULL01:10:47 returned all scope; root current Mac0. P2 PDF01 FULL7b18 at01:03:51 returned1RAM/.125NEW. New actual metadata job918d .25RAM/16MiB remains conservatively joined pending physical return, with separate locks; no GUI/input from this archive. Original source and three AppKit normal locks preserved.',sourceFilesVerified=420,leaseEvidence=lease_before,outDevice=PRODUCTS.stat().st_dev,outInode=PRODUCTS.stat().st_ino,measuredLogicalBytes=logical,allocatedPathBytes=allocated,uncompressedFirstPackUpper=upper,currentOutArgvHolders=holders,currentOutLsofHolders=[])
 admission['preservedDerivedManifestSHA256']=sha(T/'RETAINED-DERIVED-MANIFEST.json')
 admission['preservedRawManifestSHA256']=sha(Q/'ACCEPTED-RAW-MANIFEST.json')
 admission['sourceManifestPath']=str(A/'SOURCE.json')
 admission['sourceRoot']=str(SOURCE)
 admission['preservedDerivedRoot']=str(D)
 admission['preservedDerivedManifestPath']=str(T/'RETAINED-DERIVED-MANIFEST.json')
 admission['preservedRawManifestPath']=str(Q/'ACCEPTED-RAW-MANIFEST.json')
 admission['archivedOriginalEntries']=6123
 admission['retainedDerivedEntries']=len(retained_rows)
 admission['originalAppKitUsesSourceManifestNotGitCheckout']=True
 write('PRESERVED-DERIVED-OUTSIDE-OUT.json',{'root':str(D),'files':retained_rows,'originalManifestSHA256':sha(T/'RETAINED-DERIVED-MANIFEST.json')})
 write('ADMISSION.json',admission)
 print(json.dumps({'entered':True,'at':m.utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'evidence':str(EV),'deadlineEpoch':started_epoch+600,'ownRAMGiB':.5,'ownNEWGiB':1.125}),flush=True)
 rc,_=m.run_owned(['/usr/bin/python3',str(HELPER),'status'],ROOT,env,timeout=45,phase='archive-status');assert rc==0,'Original archive service refused; preserve all source and do not retry'
 collector=EV/'original-metadata-contract-reader.py'
 collector.write_text(COLLECTOR)
 assert sha(collector)=='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
 assert time.monotonic()-started<55,'Original first phase lacks full collector/pack/closure room'
 rc,_=m.run_owned(['/usr/bin/python3',str(collector),str(PRODUCTS),str(EV/'OUT-SOURCE-METADATA.json')],ROOT,env,timeout=60,phase='source-out-metadata');assert rc==0
 meta=json.loads((EV/'OUT-SOURCE-METADATA.json').read_text());assert len(meta['entries'])==len(paths) and sum(v.get('bytes',0) for v in meta['entries'].values())==logical
 assert time.monotonic()-started<115,'Original first phase lacks full pack/closure room'
 out=EV/'APPKIT5-2A3-OUT.zip'
 rc,_=m.run_owned(['/usr/bin/ditto','-c','-k','--sequesterRsrc','--keepParent',str(PRODUCTS),str(out)],ROOT,env,timeout=60,phase='pack-products');assert rc==0
 assert time.monotonic()-started<180,'Original finite first phase exceeded'
 package_bytes=out.stat().st_size
 projected=2*package_bytes+logical+32*1024**2
 assert package_bytes+32*1024**2<=int(1.125*1024**3),'Actual pack exceeds its declared first-phase bound'
 sidecar={'schema':1,'sourceSHA':EXPECTED_SOURCE,'archiveSHA256':sha(out),'sourceRoot':str(PRODUCTS),'sourceMetadata':meta,'sourceMetadataSHA256':sha(EV/'OUT-SOURCE-METADATA.json'),'collectorSHA256':sha(collector),'collectorProvenance':'Existing reviewed reconstructed original metadata contract, not historical byte identity','acceptedAppKit5ResultSHA256':inputs[str(A/'RESULT.json')],'acceptedAppKit5PhysicalSHA256':inputs[str(A/'PHYSICAL-CLOSURE.json')],'rootXattrs':meta['rootXattrs'],'rootMetadata':meta['entries']['.'],'restoreScope':'Only fresh restored out wrapper metadata; never mutate original out/source or signed Products'}
 write('OUT-ROOT-RESTORE-METADATA.json',sidecar)
 for p,h in inputs.items():assert sha(p)==h,p
 assert lease_snapshot()==lease_before
 verify_rows(baseline['files']);assert current_paths()=={r['path'] for r in baseline['files']};verify_raw()
 result.update(status='PACKED_ORIGINAL_PRODUCTS_NOT_YET_UPLOADED',at=m.utc(),archive=str(out),archiveSHA256=sha(out),archiveBytes=package_bytes,sourceEntries=len(meta['entries']),sourceFileBytes=logical,projectedArchiveScratchBytes=projected,ownRAMGiB=.5,ownNEWGiB=1.125,wholeArchiveDeadlineEpoch=started_epoch+600)
except BaseException as e:
 result.update(status='FAILED',error=repr(e),traceback=traceback.format_exc())
 raise
finally:
 for f,p,mode,ino in reversed(locks):
  fcntl.flock(f.fileno(),fcntl.LOCK_UN);f.close()
 result['normalLocksReleased']=True;result['finishedEpoch']=time.time();result['elapsedSeconds']=time.monotonic()-started;result['nextPhaseAllocation']=0;result['freeBytesAfter']=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 if EV.exists():write('PACKAGING.json',result)
 print(json.dumps(result),flush=True)
