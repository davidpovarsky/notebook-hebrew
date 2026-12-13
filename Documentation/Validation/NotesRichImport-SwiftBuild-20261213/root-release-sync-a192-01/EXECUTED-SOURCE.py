import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat,subprocess,signal,resource,shutil,traceback
from pathlib import Path
START=time.time();END=START+120;CAP=134217728
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
WT=Path('/mnt/development/projects/notebook-sync-release-3ffe18bd')
EP=Path('/mnt/development/projects/evidence/notebook-root-sync-a192-3ffe18bd-01')
COMMON=Path('/mnt/development/projects/notebook-stale-trigger-20261207/.git')
OLD='09441331ffd8646eeb5bfd529df4ff3856a00210'
NEW='a192f3b21a0c0d16de1782ae94bfed2171264b3c'
TESTED='e289b8a83c7f02bd208ae63bbf2ab3eab20eb883'
TREE='6dca1824c0e5a1f586fe37e0f0208171ceade4b1'
BRANCH='release/notebook-sync-recovery-20261211-3ffe18bd'
EXPECTED=['Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTests.swift']
commands=[];fetches=0;fast_forward_started=False;fast_forward_returned=False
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
assert os.getuid()==999 and 1003 in os.getgroups()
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
entry=dict(identity=ident(os.getpid()),at=time.time(),expectedOld=OLD,expectedNew=NEW,tree=TREE,worktree=str(WT),gitdir=str(GITDIR),initialLocks=initial_locks,memoryAvailable=mem,diskFree=disk,bounds=dict(seconds=120,RAMBytes=268435456,NEWBytes=CAP),compiler=False,tests=False,processCensus=False)
save('ENTRY.json',entry);emit(dict(event='ROOT_RELEASE_FF_ENTRY',**entry))
before=footprint(WT)
try:
 a,_,_=run('head-before',['rev-parse','HEAD']);assert a.decode().strip()==OLD
 a,_,_=run('branch',['branch','--show-current']);assert a.decode().strip()==BRANCH
 a,_,_=run('clean-before',['status','--porcelain=v1','--untracked-files=all']);assert not a
 a,_,_=run('remote-before',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 a,_,_=run('tested-tree',['rev-parse',TESTED+'^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('hooks-path',['config','--path','--get','core.hooksPath'],(0,1));assert not a.strip()
 for hook in ['post-merge','reference-transaction','pre-auto-gc']:
  p=COMMON/'hooks'/hook;assert not p.exists() or not os.access(p,os.X_OK)
 a,b,code=run('merge-object-before',['cat-file','-t',NEW],(0,128))
 if code:
  assert code==128
  fetches=1
  run('single-release-fetch',['fetch','--no-tags','--no-write-fetch-head','--refmap=','--no-recurse-submodules','--no-auto-gc','--negotiation-tip='+TESTED,'origin','refs/heads/'+BRANCH],seconds=30)
  a,_,_=run('merge-object-after',['cat-file','-t',NEW])
 assert a.decode().strip()=='commit'
 a,_,_=run('merge-parents',['show','-s','--format=%P',NEW]);assert a.decode().strip().split()==[OLD,TESTED]
 a,_,_=run('merge-tree',['rev-parse',NEW+'^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('exact-three-paths',['diff-tree','--no-commit-id','--name-only','-r',OLD,NEW]);assert sorted(a.decode().splitlines())==sorted(EXPECTED)
 a,_,_=run('head-immediately-before',['rev-parse','HEAD']);assert a.decode().strip()==OLD
 a,_,_=run('clean-immediately-before',['status','--porcelain=v1','--untracked-files=all']);assert not a
 a,_,_=run('remote-immediately-before',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 save('PRE-FAST-FORWARD.json',dict(expectedOld=OLD,expectedNew=NEW,tree=TREE,locks=locks(),fetches=fetches))
 assert max(0,footprint(WT)-before)+footprint(EP)<CAP
 fast_forward_started=True
 run('fast-forward-only',['merge','--ff-only','--no-edit','--no-autostash',NEW],seconds=20)
 fast_forward_returned=True
 a,_,_=run('head-after',['rev-parse','HEAD']);assert a.decode().strip()==NEW
 a,_,_=run('tree-after',['rev-parse','HEAD^{tree}']);assert a.decode().strip()==TREE
 a,_,_=run('clean-after',['status','--porcelain=v1','--untracked-files=all']);assert not a
 a,_,_=run('remote-after',['ls-remote','--heads','origin','refs/heads/'+BRANCH],seconds=15);assert a.decode().split()==[NEW,'refs/heads/'+BRANCH]
 used=max(0,footprint(WT)-before)+footprint(EP);assert used<CAP and time.time()<END
 result=dict(outcome='ROOT_RELEASE_FAST_FORWARDED',sourceBefore=OLD,sourceAfter=NEW,tree=TREE,testedTreeExact=True,branch=BRANCH,worktree=str(WT),evidenceRoot=str(EP),sourceClean=True,fetches=fetches,fastForwardStarted=fast_forward_started,fastForwardReturned=fast_forward_returned,finalLocks=locks(),commands=commands,duration=time.time()-START,controller=entry['identity'],ownMaxRSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,directChildMaxRSS=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024,measuredOwnedWorktreeAndEvidenceIncrementalBytes=used,measurementExcludesSharedGitObjectStorage=True,fetchRequestedSingleReleaseBranchNoTrackingRefUpdates=True,bothExpectedMergeParentsAlreadyHeld=True,fullProcessFamilyClosureQualified=False,independentGroupAbsenceSamples=None,allDirectChildrenNatural=all(x['natural'] for x in commands),compiler=False,tests=False,frozen1102Unchanged=True)
 save('RESULT.json',result);emit(result)
except BaseException as e:
 result=dict(outcome='FAILED_ROOT_RELEASE_SYNC',error=type(e).__name__+': '+str(e),traceback=traceback.format_exc(limit=8),fetches=fetches,fastForwardStarted=fast_forward_started,fastForwardReturned=fast_forward_returned,commands=commands,duration=time.time()-START,compiler=False,tests=False)
 save('FAILURE.json',result);emit(result);raise
