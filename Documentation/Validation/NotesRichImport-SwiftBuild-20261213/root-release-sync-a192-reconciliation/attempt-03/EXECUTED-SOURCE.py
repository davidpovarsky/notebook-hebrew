import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat,subprocess,signal,resource,shutil,traceback
from pathlib import Path
START=time.time();END=START+120;CAP=134217728
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
WT=Path('/mnt/development/projects/notebook-sync-release-3ffe18bd')
EP=Path('/mnt/development/projects/evidence/notebook-root-sync-a192-3ffe18bd-03')
COMMON=Path('/mnt/development/projects/notebook-stale-trigger-20261207/.git')
OLD='09441331ffd8646eeb5bfd529df4ff3856a00210'
NEW='a192f3b21a0c0d16de1782ae94bfed2171264b3c'
TESTED='e289b8a83c7f02bd208ae63bbf2ab3eab20eb883'
TREE='6dca1824c0e5a1f586fe37e0f0208171ceade4b1'
BRANCH='release/notebook-sync-recovery-20261211-3ffe18bd'
EXPECTED=['Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTests.swift']
commands=[];fetches=0;fast_forward_started=False;fast_forward_returned=False;restored=[];held=[]
def ident(pid):
 t=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
 return dict(pid=pid,pgid=int(t[2]),birthTicks=int(t[19]))
def emit(v):print(json.dumps(v,sort_keys=True),flush=True)
def raw(p):
 st=os.lstat(p);assert stat.S_ISREG(st.st_mode) and st.st_uid==999 and st.st_size<16777216
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  b=os.read(fd,16777216);now=os.fstat(fd)
  assert len(b)==st.st_size and now.st_ino==st.st_ino and now.st_mtime_ns==st.st_mtime_ns
 finally:os.close(fd)
 return b
def write(p,b):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:
  v=memoryview(b)
  while v:n=os.write(fd,v);v=v[n:]
  os.fsync(fd)
 finally:os.close(fd)
 assert raw(p)==b
def save(n,v):write(EP/n,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def footprint(root):
 total=0
 for here,ds,fs in os.walk(root,followlinks=False,onerror=lambda e:(_ for _ in ()).throw(e)):
  total+=os.lstat(here).st_blocks*512
  for name in fs:total+=os.lstat(Path(here)/name).st_blocks*512
  for name in ds:
   p=Path(here)/name
   if p.is_symlink():total+=os.lstat(p).st_blocks*512
 return total
def run(name,args,accept=(0,),seconds=8):
 assert time.time()<END-2
 argv=['sudo','-H','-n','-u','sentinelx','git','--no-optional-locks','-c','gc.auto=0','-c','maintenance.auto=false','-c','core.preloadIndex=false','-c','pack.threads=1','-C',str(WT)]+args
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 try:i=ident(p.pid)
 except FileNotFoundError:i=dict(pid=p.pid,birthUnknown=True)
 emit(dict(event='CHILD_ENTRY',name=name,identity=i))
 natural=False;a=b=b''
 try:a,b=p.communicate(timeout=max(.1,min(seconds,END-time.time()-1)));natural=True
 finally:
  if p.poll() is None:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=.5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=.5)
 row=dict(name=name,argv=argv,identity=i,exit=p.returncode,natural=natural,stdoutSHA256=hashlib.sha256(a).hexdigest(),stdoutBytes=len(a),stderrSHA256=hashlib.sha256(b).hexdigest(),stderrBytes=len(b))
 commands.append(row);write(EP/(name+'.stdout'),a);write(EP/(name+'.stderr'),b);save(name+'.json',row)
 emit(dict(event='CHILD_RETURN',name=name,exit=p.returncode,natural=natural))
 assert p.returncode in accept,dict(row,stderr=b.decode(errors='replace'))
 return a,b,p.returncode
def locks():
 paths=[GITDIR/'index.lock',GITDIR/'HEAD.lock',GITDIR/'ORIG_HEAD.lock',GITDIR/'logs/HEAD.lock',COMMON/'index.lock',COMMON/'packed-refs.lock',COMMON/'config.lock',COMMON/'shallow.lock',COMMON/('refs/heads/'+BRANCH+'.lock')]
 state=[dict(path=str(p),exists=os.path.lexists(p))for p in paths]
 assert not any(x['exists']for x in state),state
 return state

MISSING=['Tools/Localization/ui-he.json','Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json']
SIDECARS=[p+'.zst'for p in MISSING]
OBSERVED_SIDECARS=json.loads("{\"Tools/Localization/ui-he.json.zst\":{\"uid\":999,\"gid\":1003,\"nlink\":41,\"bytes\":51892,\"allocatedBytes\":53248,\"mode\":436,\"device\":2049,\"inode\":3414356,\"atimeNS\":\"1797133270063516156\",\"mtimeNS\":\"1796767984061099529\",\"ctimeNS\":\"1797119645558659466\"},\"Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json.zst\":{\"uid\":999,\"gid\":1003,\"nlink\":1,\"bytes\":10807,\"allocatedBytes\":12288,\"mode\":436,\"device\":2049,\"inode\":3701470,\"atimeNS\":\"1796999303639191865\",\"mtimeNS\":\"1796999303539967536\",\"ctimeNS\":\"1797119927295420712\"}}")
EXPECTED_DIRTY=b' D Tools/Localization/ui-he.json\n D Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json\n?? Tools/Localization/ui-he.json.zst\n?? Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json.zst\n'
EXPECTED_UNTRACKED=b'?? Tools/Localization/ui-he.json.zst\n?? Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json.zst\n'
def directory_fd(p):
 assert p.is_absolute()
 fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  for part in p.parts[1:]:
   nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   os.close(fd);fd=nxt
  return fd
 except BaseException:os.close(fd);raise
def meta(st):
 return dict(device=st.st_dev,inode=st.st_ino,uid=st.st_uid,gid=st.st_gid,mode=stat.S_IMODE(st.st_mode),nlink=st.st_nlink,bytes=st.st_size,allocatedBytes=st.st_blocks*512,atimeNS=str(st.st_atime_ns),mtimeNS=str(st.st_mtime_ns),ctimeNS=str(st.st_ctime_ns))
def fd_hash(fd,maximum):
 st=os.fstat(fd);assert stat.S_ISREG(st.st_mode) and st.st_size<=maximum
 os.lseek(fd,0,os.SEEK_SET);digest=hashlib.sha256();count=0
 while True:
  block=os.read(fd,1048576)
  if not block:break
  count+=len(block);assert count<=maximum;digest.update(block)
 after=os.fstat(fd);assert meta(after)==meta(st) and count==st.st_size
 return digest.hexdigest()
def sidecar_snapshot(row):
 fd=row['fd'];parent=row['parentFD'];name=row['name']
 st=os.fstat(fd);pathst=os.stat(name,dir_fd=parent,follow_symlinks=False)
 assert stat.S_ISREG(pathst.st_mode) and meta(pathst)==meta(st)
 return dict(path=row['path'],**meta(st),sha256=fd_hash(fd,16777216))
def assert_missing(parent,name):
 try:os.stat(name,dir_fd=parent,follow_symlinks=False)
 except FileNotFoundError:return
 raise AssertionError('Authorized JSON leaf is no longer missing: '+name)
def gitrows(label,ref,paths):
 a,_,_=run(label,['ls-tree',ref,'--']+paths)
 rows={}
 for line in a.decode().splitlines():
  left,path=line.split('\t',1);mode,kind,blob=left.split()
  assert kind=='blob' and mode=='100644' and path in paths
  rows[path]=dict(path=path,mode=mode,blob=blob)
 return rows
assert os.getuid()==999 and 1003 in os.getgroups() and hasattr(os,'O_NOATIME')
assert WT.is_dir() and not WT.is_symlink()
gitlink=raw(WT/'.git').decode().strip();assert gitlink.startswith('gitdir: ')
GITDIR=Path(gitlink[8:]);assert GITDIR.is_absolute() and str(GITDIR).startswith(str(COMMON/'worktrees')+'/') and GITDIR.is_dir() and not GITDIR.is_symlink()
mem=int(dict(x.split(':',1)for x in Path('/proc/meminfo').read_text().splitlines())['MemAvailable'].split()[0])*1024
disk=shutil.disk_usage(WT).free
assert mem>=8321499136 and disk>=8019509248
initial_locks=locks()
assert not os.path.lexists(EP) and EP.parent.is_dir() and not EP.parent.is_symlink()
EP.mkdir(mode=0o755)
write(EP/'EXECUTED-SOURCE.py',Path(__file__).read_bytes())
entry=dict(identity=ident(os.getpid()),at=time.time(),expectedOld=OLD,expectedNew=NEW,tree=TREE,worktree=str(WT),gitdir=str(GITDIR),initialLocks=initial_locks,memoryAvailable=mem,diskFree=disk,bounds=dict(seconds=120,RAMBytes=268435456,NEWBytes=CAP),compiler=False,tests=False,processCensus=False,priorRefusalCommit='4b26da406ba69802f8d66e4967921b0e8283feb0')
save('ENTRY.json',entry);emit(dict(event='ROOT_RELEASE_RECONCILE_ENTRY',**entry))
before=footprint(WT);result=None;sidecars_before=[];metadata_error=None
try:
 a,_,_=run('head-before',['rev-parse','HEAD']);assert a.decode().strip()==OLD
 a,_,_=run('branch',['branch','--show-current']);assert a.decode().strip()==BRANCH
 a,_,_=run('exact-dirty-before',['status','--porcelain=v1','--untracked-files=all']);assert a==EXPECTED_DIRTY
 a,_,_=run('remote-before',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 a,_,_=run('tested-tree',['rev-parse',TESTED+'^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('hooks-path',['config','--path','--get','core.hooksPath'],(0,1));assert not a.strip()
 for hook in ['post-merge','reference-transaction','pre-auto-gc']:
  p=COMMON/'hooks'/hook;assert not p.exists() or not os.access(p,os.X_OK)
 a,b,code=run('merge-object-before',['cat-file','-t',NEW],(0,128))
 if code:
  assert code==128;fetches=1
  run('single-release-fetch',['fetch','--no-tags','--no-write-fetch-head','--refmap=','--no-recurse-submodules','--no-auto-gc','--negotiation-tip='+TESTED,'origin','refs/heads/'+BRANCH],seconds=30)
  a,_,_=run('merge-object-after',['cat-file','-t',NEW])
 assert a.decode().strip()=='commit'
 a,_,_=run('merge-parents',['show','-s','--format=%P',NEW]);assert a.decode().strip().split()==[OLD,TESTED]
 a,_,_=run('merge-tree',['rev-parse',NEW+'^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('exact-three-feature-paths',['diff-tree','--no-commit-id','--name-only','-r',OLD,NEW]);assert sorted(a.decode().splitlines())==sorted(EXPECTED)
 oldrows=gitrows('missing-json-old-blobs',OLD,MISSING);newrows=gitrows('missing-json-new-blobs',NEW,MISSING)
 assert oldrows==newrows and set(oldrows)==set(MISSING)
 a,_,_=run('sidecars-untracked-in-target',['ls-tree','-r',NEW,'--']+SIDECARS);assert not a
 payloads={}
 for i,path in enumerate(MISSING):
  blob=oldrows[path]['blob']
  a,_,_=run('blob-size-'+str(i),['cat-file','-s',blob]);size=int(a);assert 0<size<=4194304
  a,_,_=run('blob-content-'+str(i),['cat-file','blob',blob]);assert len(a)==size and hashlib.sha1(b'blob '+str(size).encode()+b'\0'+a).hexdigest()==blob
  payloads[path]=a;oldrows[path].update(bytes=size,sha256=hashlib.sha256(a).hexdigest())
 for i,path in enumerate(MISSING):
  parent_path=(WT/path).parent;parent=directory_fd(parent_path)
  ps=os.fstat(parent);assert ps.st_uid==999 and stat.S_ISDIR(ps.st_mode)
  name=Path(path).name;assert_missing(parent,name)
  side_name=name+'.zst'
  fd=os.open(side_name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME,dir_fd=parent)
  st=os.fstat(fd)
  save('SIDECAR-ADMISSION-'+str(i)+'.json',dict(path=path+'.zst',regular=stat.S_ISREG(st.st_mode),metadata=meta(st)))
  assert stat.S_ISREG(st.st_mode) and st.st_uid==999 and st.st_nlink>=1 and st.st_size<=16777216,dict(path=path+'.zst',metadata=meta(st))
  assert meta(st)==OBSERVED_SIDECARS[path+'.zst'],dict(path=path+'.zst',expected=OBSERVED_SIDECARS[path+'.zst'],actual=meta(st))
  row=dict(path=path+'.zst',jsonPath=path,parentPath=str(parent_path),parentFD=parent,parentIdentity=meta(ps),name=side_name,fd=fd)
  held.append(row);sidecars_before.append(sidecar_snapshot(row))
 assert sum(x['allocatedBytes']for x in sidecars_before)<=33554432
 save('SIDECARS-BEFORE.json',sidecars_before)
 a,_,_=run('head-before-restore',['rev-parse','HEAD']);assert a.decode().strip()==OLD
 a,_,_=run('exact-dirty-before-restore',['status','--porcelain=v1','--untracked-files=all']);assert a==EXPECTED_DIRTY
 assert [sidecar_snapshot(x)for x in held]==sidecars_before
 intent=dict(phase='EXCLUSIVE_MISSING_TRACKED_JSON_RESTORE',head=OLD,target=NEW,blobsEqualInBothTrees=True,files=[oldrows[x]for x in MISSING],sidecars=sidecars_before,noOverwrite=True,opaqueSidecarsRemainInPlace=True,opaquePayloadPublication=False,locks=locks())
 save('RESTORE-INTENT.json',intent)
 efd=directory_fd(EP);pfd=directory_fd(EP.parent)
 try:os.fsync(efd);os.fsync(pfd)
 finally:os.close(efd);os.close(pfd)
 for i,path in enumerate(MISSING):
  row=held[i];parent=row['parentFD'];name=Path(path).name
  assert sidecar_snapshot(row)==sidecars_before[i];assert_missing(parent,name)
  parent_now=os.fstat(parent);assert parent_now.st_ino==row['parentIdentity']['inode'] and parent_now.st_dev==row['parentIdentity']['device']
  fd=os.open(name,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_NOATIME,0o644,dir_fd=parent)
  restored.append(dict(path=path,created=True,complete=False,metadata=meta(os.fstat(fd))))
  try:
   os.fchown(fd,999,1003);os.fchmod(fd,0o644)
   v=memoryview(payloads[path])
   while v:n=os.write(fd,v);v=v[n:]
   os.fsync(fd);os.fsync(parent)
   st=os.fstat(fd);assert st.st_uid==999 and st.st_gid==1003 and stat.S_IMODE(st.st_mode)==0o644 and st.st_nlink==1
   assert fd_hash(fd,4194304)==oldrows[path]['sha256']
   pathst=os.stat(name,dir_fd=parent,follow_symlinks=False);assert meta(pathst)==meta(st)
   restored[-1].update(complete=True,metadata=meta(st),blob=oldrows[path]['blob'],sha256=oldrows[path]['sha256'])
  finally:os.close(fd)
  save('RESTORED-'+str(i)+'.json',restored[-1])
 assert [sidecar_snapshot(x)for x in held]==sidecars_before
 a,_,_=run('head-after-restore',['rev-parse','HEAD']);assert a.decode().strip()==OLD
 a,_,_=run('exact-permitted-untracked-before-ff',['status','--porcelain=v1','--untracked-files=all']);assert a==EXPECTED_UNTRACKED
 run('tracked-worktree-exact-old',['diff','--quiet','--exit-code',OLD,'--'])
 run('index-exact-old',['diff','--cached','--quiet','--exit-code',OLD,'--'])
 a,_,_=run('remote-immediately-before-ff',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 save('PRE-FAST-FORWARD.json',dict(head=OLD,target=NEW,trackedStateExact=True,onlyUntracked=SIDECARS,sidecarsPreserved=True,locks=locks()))
 assert max(0,footprint(WT)-before)+footprint(EP)<CAP
 fast_forward_started=True
 run('fast-forward-only',['merge','--ff-only','--no-edit','--no-autostash',NEW],seconds=20);fast_forward_returned=True
 a,_,_=run('head-after',['rev-parse','HEAD']);assert a.decode().strip()==NEW
 a,_,_=run('tree-after',['rev-parse','HEAD^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('exact-permitted-untracked-after',['status','--porcelain=v1','--untracked-files=all']);assert a==EXPECTED_UNTRACKED
 run('tracked-worktree-exact-new',['diff','--quiet','--exit-code',NEW,'--'])
 run('index-exact-new',['diff','--cached','--quiet','--exit-code',NEW,'--'])
 for i,path in enumerate(MISSING):
  parent=held[i]['parentFD'];name=Path(path).name
  fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NOATIME,dir_fd=parent)
  try:
   final_meta=meta(os.fstat(fd))
   assert {k:v for k,v in final_meta.items() if k!='atimeNS'}=={k:v for k,v in restored[i]['metadata'].items() if k!='atimeNS'} and fd_hash(fd,4194304)==oldrows[path]['sha256']
   restored[i]['finalMetadata']=final_meta
  finally:os.close(fd)
 a,_,_=run('remote-after',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 used=max(0,footprint(WT)-before)+footprint(EP);assert used<CAP and time.time()<END
 result=dict(outcome='ROOT_RELEASE_RECONCILED_AND_FAST_FORWARDED',sourceBefore=OLD,sourceAfter=NEW,tree=TREE,testedTreeExact=True,branch=BRANCH,worktree=str(WT),evidenceRoot=str(EP),trackedStateExact=True,globallyClean=False,onlyUntracked=SIDECARS,sidecarOrigin='UNKNOWN',opaquePayloadPublished=False,fetches=fetches,restoredFiles=restored,fastForwardStarted=fast_forward_started,fastForwardReturned=fast_forward_returned,finalLocks=locks(),commands=commands,duration=time.time()-START,controller=entry['identity'],ownMaxRSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,directChildMaxRSS=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024,measuredOwnedWorktreeAndEvidenceIncrementalBytes=used,measurementExcludesSharedGitObjectStorage=True,fetchRequestedSingleReleaseBranchNoTrackingRefUpdates=True,bothExpectedMergeParentsAlreadyHeld=True,fullProcessFamilyClosureQualified=False,independentGroupAbsenceSamples=None,allDirectChildrenNatural=all(x['natural']for x in commands),compiler=False,tests=False,frozen1102Unchanged=True)
except BaseException as e:
 result=dict(outcome='FAILED_ROOT_RELEASE_RECONCILIATION',error=type(e).__name__+': '+str(e),traceback=traceback.format_exc(limit=8),fetches=fetches,restoredFiles=restored,fastForwardStarted=fast_forward_started,fastForwardReturned=fast_forward_returned,commands=commands,duration=time.time()-START,compiler=False,tests=False)
finally:
 try:
  sidecars_after=[sidecar_snapshot(x)for x in held]
  save('SIDECARS-AFTER.json',sidecars_after)
  if sidecars_before:
   assert sidecars_after==sidecars_before,'Opaque sidecar identity or bytes changed'
   result['sidecarsPreserved']=True
 except BaseException as e:
  result.update(outcome='FAILED_ROOT_RELEASE_RECONCILIATION',sidecarsPreserved=False,sidecarPreservationError=type(e).__name__+': '+str(e))
 for row in held:
  os.close(row['fd']);os.close(row['parentFD'])
 result['restoredFiles']=restored
 save('RESULT.json',result);emit(result)
 if result['outcome']!='ROOT_RELEASE_RECONCILED_AND_FAST_FORWARDED':sys.exit(1)
