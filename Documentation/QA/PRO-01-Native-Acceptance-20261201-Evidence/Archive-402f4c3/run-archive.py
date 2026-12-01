import pathlib,json,subprocess,datetime,hashlib,os,stat,shutil,traceback
import ctypes
_lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib',use_errno=True)
_lib.listxattr.argtypes=[ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int];_lib.listxattr.restype=ctypes.c_ssize_t
_lib.getxattr.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint32,ctypes.c_int];_lib.getxattr.restype=ctypes.c_ssize_t
def native_xattrs(p):
 raw=os.fsencode(p);options=0x0001|0x0020
 namesSize=_lib.listxattr(raw,None,0,options)
 if namesSize<0:raise OSError(ctypes.get_errno(),'listxattr',str(p))
 names=ctypes.create_string_buffer(namesSize);count=_lib.listxattr(raw,names,namesSize,options)
 if count<0:raise OSError(ctypes.get_errno(),'listxattr data',str(p))
 xattrs={}
 for name in names.raw[:count].split(b'\0'):
  if not name:continue
  size=_lib.getxattr(raw,name,None,0,0,options)
  if size<0:raise OSError(ctypes.get_errno(),'getxattr size '+repr(name),str(p))
  value=ctypes.create_string_buffer(size);got=_lib.getxattr(raw,name,value,size,0,options)
  if got<0:raise OSError(ctypes.get_errno(),'getxattr value '+repr(name),str(p))
  xattrs[name.hex()]=hashlib.sha256(value.raw[:got]).hexdigest()
 return {'xattrSHA256ByNameHex':xattrs}
def acl_snapshots(paths):
 result={}
 for index in range(0,len(paths),128):
  batch=[str(x) for x in paths[index:index+128]]
  assert all('\n' not in x and '\t' not in x for x in batch),'Unsupported filename must not be silently parsed'
  q=subprocess.run(['/bin/ls','-ledn']+batch,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=30)
  assert q.returncode==0,q.stderr
  rules={};current=None
  for line in q.stdout.splitlines():
   if not line.strip():continue
   if line[:1] in ['d','-','l','s','p','c','b']:
    fields=line.split(None,8);assert len(fields)==9,line
    tail=fields[8];matches=[p for p in batch if tail==p or tail.startswith(p+' -> ')]
    assert len(matches)==1,(tail,matches)
    current=matches[0];assert current not in rules,current;rules[current]=[]
   else:
    assert current is not None and ':' in line and line.strip().split(':',1)[0].isdigit(),line
    rules[current].append(line.strip())
  assert set(rules)==set(batch),(set(batch)-set(rules))
  for p,lines in rules.items():
   raw='\n'.join(lines).encode();result[p]={'aclEntryCount':len(lines),'aclEntriesSHA256':hashlib.sha256(raw).hexdigest()}
 return result

base=pathlib.Path('/Users/m1/builds/notebook-pro01-native-718d21f-20261201')
out=pathlib.Path('/Users/m1/builds/notebook-pro01-ios-402f4c3-20261201')
out.mkdir()
(out/'run-archive.py').write_text(pathlib.Path(__file__).read_text())
aclMetadata={}
receipt=out/'archive-run.json'
r={'owner':'PRO-01-native-acceptance','conversationID':'conv-3b3f1c5888e048daa80dd707b6a202fc','state':'PREPARING','startedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'productSourceSHA':'402f4c3fc5c2e48c2e639e91b720e4159edae7e4','testSourceSHA':'402f4c3fc5c2e48c2e639e91b720e4159edae7e4','closedPriorObjectReuploaded':False}
def save():receipt.write_text(json.dumps(r,indent=2)+'\n')
def hashfile(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def entry(p,name):
 s=p.lstat();v={'path':name,'mode':stat.S_IMODE(s.st_mode),'flags':getattr(s,'st_flags',0)}
 if p.is_symlink():v.update(type='symlink',target=os.readlink(p))
 elif p.is_dir():v['type']='directory'
 elif p.is_file():v.update(type='file',bytes=s.st_size,sha256=hashfile(p))
 else:raise ValueError('Unsupported artifact type: '+str(p))
 v.update(native_xattrs(p));v.update(aclMetadata[str(p)])
 return v
def paths_in(p):
 values=[p]
 if p.is_dir() and not p.is_symlink():
  for child in sorted(p.iterdir()):values+=paths_in(child)
 return values
def collect(p,name):
 values=[entry(p,name)]
 if p.is_dir() and not p.is_symlink():
  for child in sorted(p.iterdir()):values+=collect(child,name+'/'+child.name)
 return values
save()
try:
 final=base/'revisions/402f4c3'
 build=json.loads((final/'build-run.json').read_text());notes=json.loads((final/'notes-retry-run.json').read_text());binding=json.loads((final/'artifact-bindings.json').read_text())
 assert build['state']=='BUILD_PASSED' and build['exitCode']==0 and notes['state']=='TARGETED_TEST_PASSED' and notes['exactOnePassed']
 assert build['sourceSHA']==r['productSourceSHA']==notes['sourceSHA']==binding['sourceSHA']
 for item in binding['files']:assert hashfile(pathlib.Path(item['path']))==item['sha256'],item['path']
 completion=json.loads((final/'completion-process-observation.json').read_text());assert all(v=='absent' for v in completion['ownedPIDs'].values())
 derived=pathlib.Path(build['storagePlan']['derived']);products=derived/'Build/Products'
 names=['revisions/402f4c3/'+p.name for p in sorted(final.iterdir()) if not p.name.startswith(('archive-','run-archive')) and (p.is_file() or p.name.endswith('.xcresult'))]
 capacity=pathlib.Path('/Users/m1/builds/notebook-pro01-sdk-followup-20261201/capacity-preflight-20261201T183205Z.json')
 sources=[(base/n,n) for n in names]+[(products,'Build/Products'),(capacity,capacity.name)]
 sourcePaths=[p for source,name in sources for p in paths_in(source)]
 aclMetadata=acl_snapshots(sourcePaths)
 manifest=[]
 for p,n in sources:manifest+=collect(p,n)
 r['payloadFiles']=sum(x['type']=='file' for x in manifest);r['payloadEntries']=len(manifest);r['payloadBytes']=sum(x.get('bytes',0) for x in manifest)
 r['freeDiskBytesBefore']=shutil.disk_usage(out).free
 r['metadataObservation']='Darwin listxattr/getxattr with XATTR_NOFOLLOW | XATTR_SHOWCOMPRESSION; native ls -ledn ACL entries; lstat modes and file flags'
 r['estimatedPackAndRestoreBytes']=r['payloadBytes']*3+512*1024**2
 assert r['freeDiskBytesBefore']>r['estimatedPackAndRestoreBytes']
 (out/'payload-manifest.json').write_text(json.dumps({'schema':1,'sourceMap':[{'source':str(p),'archivePath':n} for p,n in sources],'entries':manifest},indent=2)+'\n')
 restoreText="# Closed Notebook 402 simulator build restore\n\nExact product/test source: 402f4c3fc5c2e48c2e639e91b720e4159edae7e4. This object contains the closed Notes retry regression and incremental iOS build receipts, complete build XCResult, matching Notebook app, NotebookKit framework, UI test bundle and xctestrun under Build/Products, plus exact source and product binding manifests. It excludes live source/dependency/intermediate caches, credentials and previous closed objects.\n\nRestore to a new empty local directory on macOS:\n\n    /usr/bin/tar --acls --xattrs --fflags -xzf pro-01-ios-402f4c3-20261201.tar.gz -C /new/empty/restore\n\nVerify every regular-file SHA-256, symlink target, mode, file flags, ACL entry hash and extended-attribute hash against payload-manifest.json. The scoped archive runner executes this full local restore comparison and rechecks that all source artifacts stayed unchanged. Preserve the Build/Products relative layout. Verify the xctestrun, app, framework and UI-test binary against revisions/402f4c3/artifact-bindings.json. If relocating execution, inspect and update only explicit test-root/product path bindings in a separately recorded copy, retain the original xctestrun, and record exact Xcode/runtime/owned simulator selection.\n\nThe bb927 live DerivedData now holds source402 and may be reused later; this immutable closure preserves the actual matching artifacts. Historical e137 English/Hebrew UI passes and 9c cancellation bootstrap failure retain their original source attribution. No UI test ran on402. Cancellation and physical-device gates remain open. This is an ad-hoc simulator build, not a distribution archive or TestFlight upload.\n\nEncrypted offload has not been retried because the earlier shared Drive query-quota failure remains unresolved. Local originals and this verified restore proof remain retained. Reuse the immutable object when the archive owner clears that gate; do not rebuild or rerun tests merely for transfer.\n"
 (out/'RESTORE.md').write_text(restoreText)
 artifact=out/'pro-01-ios-402f4c3-20261201.tar.gz'
 cmd=['/usr/bin/nice','-n','15','/usr/bin/tar','--acls','--xattrs','--fflags','-czf',str(artifact),'-C',str(base)]+names+['-C',str(derived),'Build/Products','-C',str(capacity.parent),capacity.name,'-C',str(out),'payload-manifest.json','RESTORE.md','run-archive.py']
 r['packCommand']=cmd;r['state']='PACKING';save()
 q=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=600);(out/'pack.stdout').write_text(q.stdout);(out/'pack.stderr').write_text(q.stderr);r['packExitCode']=q.returncode;assert q.returncode==0,q.stderr
 r['artifactBytes']=artifact.stat().st_size;r['artifactSHA256']=hashfile(artifact);r['state']='VERIFYING_RESTORE';save()
 restore=out/'restore-proof';restore.mkdir()
 cmd=['/usr/bin/nice','-n','15','/usr/bin/tar','--acls','--xattrs','--fflags','-xzf',str(artifact),'-C',str(restore)]
 r['restoreCommand']=cmd
 q=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=300);(out/'restore.stdout').write_text(q.stdout);(out/'restore.stderr').write_text(q.stderr);r['restoreExitCode']=q.returncode;assert q.returncode==0,q.stderr
 aclMetadata.update(acl_snapshots([restore/x['path'] for x in manifest]))
 mismatches=[]
 for expected in manifest:
  actual=entry(restore/expected['path'],expected['path'])
  if actual!=expected:mismatches.append({'path':expected['path'],'expected':expected,'actual':actual})
 r['restoreMismatches']=mismatches
 assert not mismatches,'Restored metadata/content mismatch'
 aclMetadata.update(acl_snapshots(sourcePaths))
 current=[]
 for p,n in sources:current+=collect(p,n)
 assert current==manifest,'Source artifact changed during packaging'
 r['localRestoreVerified']=True;r['sourceArtifactsUnchanged']=True
 r['remoteOffloadAttempted']=False;r['remoteStatus']='PENDING_SHARED_QUERY_QUOTA'
 r['remoteLogicalPath']='dev_archive_crypt:evidence/Notebook/pro-01-ios-402f4c3-20261201/pro-01-ios-402f4c3-20261201.tar.gz'
 r['remotePendingReason']='Earlier shared Drive query quota HTTP403 RATE_LIMIT_EXCEEDED remains unresolved; no encrypted upload retry in this scope'
 r['priorQuotaReceipt']='/Users/m1/builds/notebook-pro01-ios-e137-9c7-20261201/archive-run.json'
 r['state']='LOCAL_RESTORE_VERIFIED_REMOTE_PENDING';r['freeDiskBytesAfter']=shutil.disk_usage(out).free;r['localDeleted']=False;r['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
except BaseException as e:
 r['state']='ARCHIVE_FAILED';r['error']=str(e);r['traceback']=traceback.format_exc();r['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();raise
print(json.dumps(r,indent=2),flush=True)
