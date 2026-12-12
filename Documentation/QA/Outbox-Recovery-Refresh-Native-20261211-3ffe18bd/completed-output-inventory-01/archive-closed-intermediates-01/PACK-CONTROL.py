COLLECTOR = "import sys,os,ctypes,hashlib,json,pathlib,stat,subprocess,re,base64\nsys.dont_write_bytecode=True\n# Reconstructed bounded reader of the original archive metadata contract.\n# It is NOT claimed byte-identical to the historical collector.\nXATTR_NOFOLLOW=1\nlib=ctypes.CDLL('/usr/lib/libSystem.B.dylib',use_errno=True)\nlib.listxattr.argtypes=[ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int]\nlib.listxattr.restype=ctypes.c_ssize_t\nlib.getxattr.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint32,ctypes.c_int]\nlib.getxattr.restype=ctypes.c_ssize_t\ndef sha(p):\n h=hashlib.sha256()\n with pathlib.Path(p).open('rb') as f:\n  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)\n return h.hexdigest()\ndef xattrs(p):\n name=os.fsencode(str(p));ctypes.set_errno(0)\n n=lib.listxattr(name,None,0,XATTR_NOFOLLOW)\n if n<0:raise OSError(ctypes.get_errno(),'listxattr',str(p))\n if not n:return {}\n b=ctypes.create_string_buffer(n);ctypes.set_errno(0)\n got=lib.listxattr(name,b,n,XATTR_NOFOLLOW)\n if got<0:raise OSError(ctypes.get_errno(),'listxattr values',str(p))\n if got!=n:raise RuntimeError('xattr name set changed during snapshot: '+str(p))\n names=b.raw[:got].split(b'\\0');assert names[-1]==b'';names=names[:-1]\n assert len(names)==len(set(names)) and all(names)\n out={}\n for key in names:\n  ctypes.set_errno(0);size=lib.getxattr(name,key,None,0,0,XATTR_NOFOLLOW)\n  if size<0:raise OSError(ctypes.get_errno(),'getxattr size',str(p))\n  value=ctypes.create_string_buffer(max(size,1));ctypes.set_errno(0)\n  actual=lib.getxattr(name,key,value,size,0,XATTR_NOFOLLOW)\n  if actual<0:raise OSError(ctypes.get_errno(),'getxattr value',str(p))\n  if actual!=size:raise RuntimeError('xattr value changed during snapshot: '+str(p))\n  out[key.decode('utf-8')]=value.raw[:actual]\n return out\ndef stable(s):\n return (s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_flags,s.st_size,s.st_mtime_ns,s.st_ctime_ns)\ndef collect(root):\n root=pathlib.Path(root);assert root.is_dir() and not root.is_symlink()\n paths=[root]+sorted(root.rglob('*'));entries={};byabs={}\n for p in paths:\n  a=str(p);assert '\\n' not in a and '\\r' not in a and '\\t' not in a\n  s=p.lstat();row={'kind':None,'mode':s.st_mode&0o7777,'uid':s.st_uid,'gid':s.st_gid,'flags':s.st_flags,'mtimeNS':s.st_mtime_ns}\n  if stat.S_ISDIR(s.st_mode):row['kind']='directory'\n  elif stat.S_ISREG(s.st_mode):row.update(kind='file',bytes=s.st_size,sha256=sha(p))\n  elif stat.S_ISLNK(s.st_mode):row.update(kind='symlink',symlink=os.readlink(p))\n  else:raise RuntimeError('Unexpected entry type: '+a)\n  attrs=xattrs(p);row['xattrs']={k:hashlib.sha256(v).hexdigest() for k,v in sorted(attrs.items())};row['acl']=[]\n  assert stable(p.lstat())==stable(s),'Source metadata changed: '+a\n  entries[str(p.relative_to(root))]=row;byabs[a]=row\n env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'\n for offset in range(0,len(paths),200):\n  batch=paths[offset:offset+200];expected={str(p) for p in batch};seen=set();current=None\n  result=subprocess.run(['/bin/ls','-lde']+[str(p) for p in batch],capture_output=True,text=True,env=env,timeout=10)\n  assert result.returncode==0,('ACL listing failed',result.stderr)\n  for line in result.stdout.splitlines():\n   if re.match(r'^\\s+\\d+: ',line):\n    assert current is not None\n    byabs[current]['acl'].append(line.strip())\n   else:\n    pos=line.find(' '+str(root));assert pos>=0,('Ambiguous ACL header',line)\n    name=line[pos+1:]\n    if name not in expected:\n     candidates=[p for p in expected if byabs[p]['kind']=='symlink' and name==p+' -> '+byabs[p]['symlink']]\n     assert len(candidates)==1,('Unknown ACL path',name)\n     name=candidates[0]\n    assert name not in seen;seen.add(name);current=name\n  assert seen==expected,('Incomplete ACL entry set',expected-seen)\n root_attrs=xattrs(root)\n assert {k:hashlib.sha256(v).hexdigest() for k,v in root_attrs.items()}==entries['.']['xattrs']\n return {'root':str(root),'entries':entries,'xattrNamesSplitAtNUL':True,'rootXattrs':[{'name':k,'valueBase64':base64.b64encode(v).decode(),'sha256':hashlib.sha256(v).hexdigest()} for k,v in sorted(root_attrs.items())],'collectorProvenance':'Reconstructed read-only original full metadata contract; not historical byte equality'}\nif __name__=='__main__':\n assert len(sys.argv)==3 and sys.platform=='darwin'\n out=pathlib.Path(sys.argv[2]);assert not out.exists()\n value=collect(pathlib.Path(sys.argv[1]))\n with out.open('x') as f:json.dump(value,f,indent=2);f.write('\\n')\n print(json.dumps({'path':str(out),'sha256':sha(out),'entries':len(value['entries']),'regularFiles':sum(v['kind']=='file' for v in value['entries'].values()),'regularBytes':sum(v.get('bytes',0) for v in value['entries'].values())}))\n"

import sys,os,time,json,hashlib,pathlib,importlib.util,fcntl,subprocess,re,stat,traceback,signal,socket,types
sys.dont_write_bytecode=True
CONTROL=pathlib.Path(__file__).parent
P=json.loads((CONTROL/'PLAN.json').read_text());GRANT=json.loads((CONTROL/'ADMISSION.request.json').read_text())
ROOT=pathlib.Path(P['root']);EV=ROOT/'archive-closed-intermediates-01'
TARGET=pathlib.Path(P['target']);D=pathlib.Path(P['scratch']);SOURCE=ROOT/'source'
A=ROOT/'evidence/notebookkit-c846-native-01'
MODULE=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
HELPER=pathlib.Path('/Users/m1/.local/bin/archive-object.py')
EXPECTED_SOURCE=P['sourceSHA']
started=time.monotonic();started_epoch=time.time();locks=[];result={'status':'NOT_ENTERED','nativeCases':0,'sourceOrProductsDeleted':False,'automaticUpload':False,'automaticRetirement':False}
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(name,value):
 with (EV/name).open('x') as f:json.dump(value,f,indent=2);f.write('\n')
def budget(cap):
 remaining=180-(time.monotonic()-started)-20
 if remaining<=0:raise TimeoutError('Original first PACK phase has no positive operation budget')
 return min(cap,remaining)
def md(cmd,timeout=10):
 p=subprocess.run(cmd,capture_output=True,text=True,timeout=budget(timeout),env=env)
 assert p.returncode==0,(cmd[0],p.returncode,p.stderr[:500])
 assert len(p.stdout.encode())+len(p.stderr.encode())<=4*1024**2
 return p.stdout
env=os.environ.copy();env['LC_ALL']='C';env['TZ']='UTC'
env['GIT_OPTIONAL_LOCKS']='0';env['GIT_NO_LAZY_FETCH']='1'
assert os.getuid()==501 and sys.platform=='darwin' and socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04'
assert sha(MODULE)=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
assert sha(HELPER)=='349ddeef7939daec47d3685c2537b807cbff24de835ea2d31182d5f70b58defe'
assert not EV.exists() and not EV.is_symlink(),'Existing archive attempt must be reconciled, never overwritten'
assert GRANT['rootAllocationConfirmed'] and GRANT['phase']=='PACK_ONLY' and GRANT['planSHA256']==sha(CONTROL/'PLAN.json')
assert GRANT['controllerSHA256']==sha(__file__) and time.time()<=GRANT['startByEpoch']
spec=importlib.util.spec_from_file_location('original_workspace_archive_custody',MODULE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
identity=m.process_identity(os.getpid());assert identity['pid']==identity['pgid']==os.getpid()
result['runnerIdentity']=identity
print(json.dumps({'state':'ORIGINAL_ARCHIVE_PREFLIGHT_ONLY','at':m.utc(),'runnerIdentity':identity,'archiveEntered':False,'nativeCases':0}),flush=True)
def interrupted(number,frame):raise InterruptedError('Finite PACK interrupted: '+str(number))
signal.signal(signal.SIGALRM,interrupted);signal.alarm(180)
inputs={
 str(A/'RESULT.json'):'f1f7b77bee63d19eee72b8c96310a1ab5f7394ec4aa62de4a752806eef92b591',
 str(A/'PHYSICAL-CLOSURE.json'):'ca1ac9fd98141c8d51094aeb5d2b2fd47e43c769210118a0c4a971551632303b',
 str(A/'EXTERNAL-METADATA-SUPPLEMENT.json'):'e91b9d7a40e926cad9b7a8f34294cacdaea90667a7a1c96429a89618e0f3394f',
 str(A/'native.log'):'6fb81d9564313fa4d1d256ecb918731c6a98df68635dfa581b4e2b5070a2d5e0',
 str(A/'WORKSPACE-STATE.json'):'a87d4394576825ee8ec4796941f42b67f48e16b0d5b30dadaaf2f7bef0b7c304',
 str(ROOT/'control-source-01/SOURCE-c8468208.json'):'224f176b46cbd9194f48ee75a55dd69411f38bede27fb6967b5c42933f43a507',
 str(ROOT/'control-source-plan-02/MANAGED-PLAN.json'):'d419dd65dd8f456097c00395e027d09d83af66d34c762058361c877e187b5d54',
 str(ROOT/'control-output-inventory-01/PHYSICAL-CLOSURE.json'):'b6d2d0b659439e23c237e58a08251694662bf802d929ebdd014b140a2544d697'}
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
lockspec=[ROOT/'notebookkit.operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/42c74909af83b91c360bedc2.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.package.lock')]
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
def pack_phase(argv,cap,phase):
 timeout=budget(cap)
 return m.run_owned(argv,ROOT,env,timeout=timeout,phase=phase)
try:
 for p in [TARGET,*TARGET.parents]:assert not p.is_symlink(),str(p)
 s=TARGET.lstat();assert stat.S_ISDIR(s.st_mode) and s.st_uid==501 and s.st_dev==P['device'] and s.st_ino==P['rootInode']
 for p,h in inputs.items():assert sha(p)==h,p
 assert sha(CONTROL/'PRIOR-SIZE-READ.json')=='b4f461e1c2c63fe05a04e941a7db6207200ed38cbcb906a4ea2af5903fbb00bb'
 prior=json.loads((CONTROL/'PRIOR-SIZE-READ.json').read_text())
 assert prior['result']['outcome']=='READ_ONLY_SIZE_COMPLETE' and prior['physical']['full'] and prior['result']['counts']['logicalRegularBytes']==P['logicalBytes']
 for p in lockspec:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and not p.is_symlink()
  f=p.open('r');fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append((f,str(p),'EX',s.st_ino))
 assert md(['/bin/launchctl','managername'],3).strip()=='Aqua'
 lease_before=lease_snapshot();source_before=verify_source();pins_before=verify_pins();protected_before=protected_snapshot()
 mem=int(md(['/usr/sbin/sysctl','-n','hw.memsize']).strip());pressure=int(md(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip())
 memory=md(['/usr/bin/memory_pressure','-Q']);match=re.search(r'System-wide memory free percentage:\s*(\d+)%',memory);assert match
 available=mem*int(match.group(1))//100;v=os.statvfs('/System/Volumes/Data');free=v.f_bavail*v.f_frsize
 ram_need=P['ownRAMBytes']+P['operatingRAMBytes']+GRANT['peerRAMBytes'];disk_need=P['ownNEWBytes']+P['operatingDiskBytes']+GRANT['peerNEWBytes']
 assert pressure<4 and free>=disk_need and available>=ram_need,('capacity',free,disk_need,available,ram_need,pressure)
 rows=md(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='],5)
 table=[x.split(None,4) for x in rows.splitlines()];table=[x for x in table if len(x)==5]
 ancestors={os.getpid(),os.getppid()}
 while True:
  old=set(ancestors)
  ancestors.update(int(x[1]) for x in table if int(x[0]) in ancestors)
  if old==ancestors:break
 heavy=[{'pid':int(x[0]),'pgid':int(x[2]),'name':pathlib.Path(x[3]).name} for x in table if pathlib.Path(x[3]).name in ('xcodebuild','swift-frontend','swift-build','swift-package','xctest','clang','XCBBuildService')]
 assert all(x['pid'] in GRANT['joinedProducerPIDs'] for x in heavy),('Unjoined native/compiler',heavy)
 holders=[{'pid':int(x[0]),'pgid':int(x[2]),'name':pathlib.Path(x[3]).name} for x in table if any(p in x[4] for p in (str(TARGET),str(D),str(SOURCE))) and int(x[0]) not in ancestors and pathlib.Path(x[3]).name not in ('ps','sshd')]
 assert not holders,('Actual target holder',holders)
 r=subprocess.run(['/usr/sbin/lsof','-t','+D',str(TARGET)],capture_output=True,text=True,timeout=budget(15))
 assert r.returncode in (0,1) and not r.stderr.strip() and not r.stdout.strip(),('Open target files',r.stdout,r.stderr,r.returncode)
 paths=[TARGET]+sorted(TARGET.rglob('*'));stats=[p.lstat() for p in paths]
 assert len(paths)==P['regularFiles']+P['directories']
 assert sum(stat.S_ISREG(s.st_mode) for s in stats)==P['regularFiles'] and sum(stat.S_ISDIR(s.st_mode) for s in stats)==P['directories']
 assert all(s.st_uid==501 and s.st_dev==P['device'] and (stat.S_ISDIR(s.st_mode) or (stat.S_ISREG(s.st_mode) and s.st_nlink==1)) for s in stats)
 logical=sum(s.st_size for s in stats if stat.S_ISREG(s.st_mode));allocated=sum(s.st_blocks*512 for s in {(s.st_dev,s.st_ino):s for s in stats}.values())
 assert logical==P['logicalBytes'] and allocated==P['allocatedBytes']
 upper=logical+len(paths)*1024+32*1024**2;assert upper<=P['ownNEWBytes']
 EV.mkdir(mode=0o755)
 (EV/'PACK-CONTROL.py').write_bytes(pathlib.Path(__file__).read_bytes())
 (EV/'PLAN.json').write_bytes((CONTROL/'PLAN.json').read_bytes())
 m.EV=EV;m.PHASE='archive'
 admission={'at':m.utc(),'runnerIdentity':identity,'sourceSHA':EXPECTED_SOURCE,'ownRAMGiB':.5,'ownNEWGiB':.5,'peers':GRANT['knownForeignScopes'],'freeDiskBytes':free,'availableRAMBytes':available,'requiredDiskBytes':disk_need,'requiredRAMBytes':ram_need,'pressure':pressure,'heavyProcesses':heavy,'normalLocks':[{'path':p,'mode':mode,'inode':ino} for _,p,mode,ino in locks],'inputReceipts':inputs,'wholeArchiveDeadlineEpoch':started_epoch+600,'firstPhaseDeadlineSeconds':180,'continuousMemoryLimitClaim':False,'nativeCompilerGUIOrDevice':False,'sourceFilesVerified':710,'leaseEvidence':lease_before,'targetDevice':TARGET.stat().st_dev,'targetInode':TARGET.stat().st_ino,'measuredLogicalBytes':logical,'allocatedPathBytes':allocated,'uncompressedFirstPackUpper':upper,'currentTargetArgvHolders':holders,'currentTargetLsofHolders':[],'sourceManifestPath':str(ROOT/'control-source-01/SOURCE-c8468208.json'),'sourceRoot':str(SOURCE),'preservedDerivedRoot':str(D),'archiveTarget':str(TARGET),'protectedOutsideTargetEntries':len(protected_before),'controlPath':str(CONTROL),'planSHA256':sha(CONTROL/'PLAN.json'),'controllerSHA256':sha(__file__)}
 write('PRESERVED-DERIVED-OUTSIDE-INTERMEDIATES.json',{'root':str(D),'files':protected_before})
 write('SOURCE-AND-PINS-BEFORE.json',{'source':source_before,'pins':pins_before})
 write('ADMISSION.json',admission)
 print(json.dumps({'entered':True,'at':m.utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'evidence':str(EV),'deadlineEpoch':started_epoch+600,'packDeadlineEpoch':started_epoch+180,'ownRAMGiB':.5,'ownNEWGiB':.5}),flush=True)
 rc,_=pack_phase(['/usr/bin/python3',str(HELPER),'status'],45,'archive-status');assert rc==0,'Canonical archive service refused; no retry'
 collector=EV/'metadata-contract-reader.py';collector.write_text(COLLECTOR)
 assert sha(collector)==P['collectorSHA256']
 rc,_=pack_phase(['/usr/bin/python3',str(collector),str(TARGET),str(EV/'SOURCE-METADATA.json')],60,'source-target-metadata');assert rc==0
 meta=json.loads((EV/'SOURCE-METADATA.json').read_text());assert len(meta['entries'])==len(paths) and sum(v.get('bytes',0) for v in meta['entries'].values())==logical
 assert all('mtimeNS' in row for row in meta['entries'].values())
 out=EV/'C846-INTERMEDIATES.zip'
 rc,_=pack_phase(['/usr/bin/ditto','-c','-k','--sequesterRsrc','--keepParent',str(TARGET),str(out)],60,'pack-intermediates');assert rc==0
 package_bytes=out.stat().st_size
 assert package_bytes+32*1024**2<=P['ownNEWBytes'],'Actual packet exceeds512MiB PACK allowance'
 rc,_=pack_phase(['/usr/bin/python3',str(collector),str(TARGET),str(EV/'SOURCE-METADATA-AFTER.json')],60,'source-target-metadata-after');assert rc==0
 after=json.loads((EV/'SOURCE-METADATA-AFTER.json').read_text());assert after==meta,'Target full metadata/content changed during PACK'
 sidecar={'schema':1,'sourceSHA':EXPECTED_SOURCE,'archiveSHA256':sha(out),'sourceRoot':str(TARGET),'sourceMetadata':meta,'sourceMetadataSHA256':sha(EV/'SOURCE-METADATA.json'),'collectorSHA256':sha(collector),'collectorProvenance':'Executed UIKit collector with sole mtimeNS row addition','rootXattrs':meta['rootXattrs'],'rootMetadata':meta['entries']['.'],'restoreScope':'Only a fresh restored Intermediates.noindex tree; never original/source/Products','restoreMtimePolicy':'Require exact source mtimeNS; verified sidecar application on fresh restore permitted before strict comparison','originalMetadataCollectorSHA256':'aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995','priorNativeResultSHA256':inputs[str(A/'RESULT.json')],'priorNativeFullSHA256':inputs[str(A/'PHYSICAL-CLOSURE.json')]}
 write('RESTORE-METADATA.json',sidecar)
 for p,h in inputs.items():assert sha(p)==h,p
 assert lease_snapshot()==lease_before and verify_source()==source_before and verify_pins()==pins_before
 assert protected_snapshot()==protected_before,'Protected local Products/source/cache membership or content changed'
 assert time.monotonic()-started<180,'Original finite PACK phase exceeded'
 used=sum(p.lstat().st_blocks*512 for p in EV.rglob('*') if p.is_file());assert used<=P['ownNEWBytes']
 result.update(status='PACKED_CLOSED_INTERMEDIATES_NOT_UPLOADED',at=m.utc(),archive=str(out),archiveSHA256=sha(out),archiveBytes=package_bytes,sourceEntries=len(meta['entries']),sourceFileBytes=logical,targetAllocatedBytes=allocated,actualPackNamespaceAllocatedBytes=used,projectedFreshGetAndRestoreBytes=2*package_bytes+logical+32*1024**2,ownRAMGiB=.5,ownNEWGiB=.5,wholeArchiveDeadlineEpoch=started_epoch+600,sourcePreserved=True,protectedLocalProductsPreserved=True,fullMetadataBeforeAfterEqual=True,sourceMetadataSHA256=sha(EV/'SOURCE-METADATA.json'),restoreMetadataSHA256=sha(EV/'RESTORE-METADATA.json'))
except BaseException as e:
 result.update(status='FAILED',error=repr(e),traceback=traceback.format_exc())
 raise
finally:
 signal.alarm(0)
 for f,p,mode,ino in reversed(locks):fcntl.flock(f.fileno(),fcntl.LOCK_UN);f.close()
 result['normalLocksReleased']=True;result['finishedEpoch']=time.time();result['elapsedSeconds']=time.monotonic()-started;result['nextPhaseAllocation']=0;result['freeBytesAfter']=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 if EV.exists():write('PACKAGING.json',result)
 print(json.dumps(result),flush=True)
