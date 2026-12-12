import sys
sys.dont_write_bytecode = True
import os, pathlib, json, stat, time, datetime, hashlib, subprocess, selectors, signal, resource
START=time.monotonic(); END=START+40.0
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
resource.setrlimit(resource.RLIMIT_FSIZE,(16777216,16777216))
ROOT=pathlib.Path('/mnt/development/projects')
WT=ROOT/'notebook-ios1102-release-3ffe18bd'
CG=ROOT/'notebook-stale-trigger-20261207/.git'
EP=ROOT/'evidence/notebook-pro02-recovery-3ffe18bd'
R={'schema':'Notebook74bReadOnlyPacketInspection.v1','startedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'scope':{'readOnly':True,'wholeSeconds':45,'internalDeadlineSeconds':40,'RAMBytes':268435456,'metadataCapBytes':16777216,'MacCalls':0,'packetWrites':0},'commands':[],'paths':[],'directoryMetadata':[]}
procs=[]
def left():
    return END-time.monotonic()
def ident(p):
    s=p.lstat()
    return {'path':str(p),'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'allocatedBytes':s.st_blocks*512,'mode':oct(stat.S_IMODE(s.st_mode)),'uid':s.st_uid,'gid':s.st_gid,'nlink':s.st_nlink,'mtimeNS':str(s.st_mtime_ns),'type':'symlink' if stat.S_ISLNK(s.st_mode) else 'file' if stat.S_ISREG(s.st_mode) else 'directory' if stat.S_ISDIR(s.st_mode) else 'other'}
def mem():
    d={}
    for line in pathlib.Path('/proc/meminfo').read_text().splitlines():
        if line.startswith(('MemAvailable:','MemTotal:')):
            k,v,*_=line.split();d[k.rstrip(':')]=int(v)*1024
    return d
def run(args, timeout=5, cap=131072, input_bytes=None):
    if left()<1: raise TimeoutError('inspection deadline')
    env=os.environ.copy();env.update({'GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0','GIT_NO_LAZY_FETCH':'1','PYTHONDONTWRITEBYTECODE':'1','LC_ALL':'C'})
    p=subprocess.Popen(args,cwd=str(ROOT),env=env,stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    procs.append(p); began=time.monotonic(); until=min(END-1,began+timeout);out=bytearray();err=bytearray();problem=None
    try:
        if input_bytes is not None:
            p.stdin.write(input_bytes);p.stdin.close()
        sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,out);sel.register(p.stderr,selectors.EVENT_READ,err)
        while sel.get_map():
            if time.monotonic()>=until: raise TimeoutError('bounded command timeout')
            for key,_ in sel.select(min(.1,max(.001,until-time.monotonic()))):
                b=os.read(key.fileobj.fileno(),65536)
                if not b:sel.unregister(key.fileobj);continue
                key.data.extend(b)
                if len(out)+len(err)>cap:raise ValueError('complete output exceeds bounded cap')
        p.wait(timeout=max(.01,until-time.monotonic()))
    except BaseException as e:
        problem=type(e).__name__+': '+str(e)
        if p.poll() is None:
            try:os.killpg(p.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:p.wait(timeout=.25)
            except subprocess.TimeoutExpired:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                p.wait(timeout=.5)
    finally:
        p.stdout.close();p.stderr.close()
    row={'argv':args,'pid':p.pid,'pgid':p.pid,'returncode':p.returncode,'childReaped':p.poll() is not None,'elapsedSeconds':time.monotonic()-began,'stdoutBytes':len(out),'stderrBytes':len(err),'complete':problem is None,'error':problem}
    R['commands'].append(row)
    return {'record':row,'stdout':bytes(out).decode('utf-8','strict'),'stderr':bytes(err).decode('utf-8','replace')}
def git(args,**kw):
    return run(['sudo','-H','-n','-u','sentinelx','git','--no-optional-locks','-c','gc.auto=0','--git-dir='+str(CG)]+args,**kw)
try:
    R['capacityBefore']={'freeBytes':os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize,**mem()}
    assert R['capacityBefore']['freeBytes']>=112*1024*1024,'original GCP disk reserve unavailable'
    assert R['capacityBefore']['MemAvailable']>=1280*1024*1024,'GCP operating RAM plus inspection unavailable'
    for p in [WT,WT/'.git',WT/'AGENTS.md',CG,CG/'index.lock',EP]:
        try:
            row=ident(p)
            if p==WT/'.git' and row['type']=='file' and row['bytes']<=4096:row['text']=p.read_text()
            if p==WT/'AGENTS.md' and row['type']=='file' and row['bytes']<=16384:row['text']=p.read_text()
            R['paths'].append(row)
        except FileNotFoundError:R['paths'].append({'path':str(p),'absent':True})
    R['ownedWorktree']=run(['sudo','-H','-n','-u','sentinelx','git','--no-optional-locks','-c','gc.auto=0','-C',str(WT),'status','--porcelain=v1','--branch','--untracked-files=normal'],timeout=6,cap=65536)
    R['ownedHead']=run(['sudo','-H','-n','-u','sentinelx','git','--no-optional-locks','-c','gc.auto=0','-C',str(WT),'rev-parse','HEAD','--git-common-dir'],timeout=3,cap=8192)
    objects=['74b455109a29949f260d3c1af485daa194cd7637','fc6fadfb7ec156cda50e00e70d5be288d059cf86','09441331ffd8646eeb5bfd529df4ff3856a00210','57f8ff693807700e6dc9f177a845c5f1ebc38a91','6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9','abddfe0dd2c734a9b769dda48efe0137ec776f78','58eabe5ed321c7fcbcc812f4b88b80a05f7a5df6','3e70f62b3f795a3f0efa086653bf654ec666d2cc','fae81f7f7a22e3ffdeb2509c756f5f39cb9fbb5f']
    R['knownObjects']=git(['cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)'],input_bytes=('\n'.join(objects)+'\n').encode(),timeout=5,cap=16384)
    R['objectStorage']=git(['count-objects','-v'],timeout=4,cap=8192)
    dirs=[EP/'stable-release-1102-preparation',EP/'stable-release-1102-bundle-repair-01',EP/'stable-release-1102-full-object-fetch-02',EP/'stable-release-1102-full-object-repair-01',WT/'Documentation/QA/Current-MacQA-74b45510-20261212-3ffe18bd']
    for d in dirs:
        if left()<2:raise TimeoutError('deadline before known directory metadata')
        rec={'path':str(d),'recursive':False,'entries':[]}
        try:
            with os.scandir(d) as it:
                for n,e in enumerate(it):
                    if n>=128:raise ValueError('known directory entry cap')
                    rec['entries'].append(ident(pathlib.Path(e.path)))
            rec['complete']=True
        except FileNotFoundError:rec['absent']=True
        R['directoryMetadata'].append(rec)
    bundle=EP/'stable-release-1102-bundle-repair-01/objects-57f8ff69-after-6f7646b1-self-contained.bundle'
    try:
        b0=ident(bundle);assert b0['type']=='file' and b0['bytes']<=16777216
        fd=os.open(bundle,os.O_RDONLY|os.O_NOFOLLOW)
        h=hashlib.sha256();n=0;head=bytearray()
        try:
            s0=os.fstat(fd)
            while True:
                if left()<1:raise TimeoutError('deadline during exact bundle hash')
                b=os.read(fd,1024*1024)
                if not b:break
                h.update(b);n+=len(b)
                if len(head)<4096:head.extend(b[:4096-len(head)])
            s1=os.fstat(fd)
            assert (s0.st_dev,s0.st_ino,s0.st_size,s0.st_mtime_ns,s0.st_ctime_ns)==(s1.st_dev,s1.st_ino,s1.st_size,s1.st_mtime_ns,s1.st_ctime_ns)
        finally:os.close(fd)
        b1=ident(bundle);assert b0==b1
        b0.update({'sha256':h.hexdigest(),'readBytes':n,'identityStable':True,'header':bytes(head).split(b'\n\n',1)[0].decode('utf-8','replace'),'matchesHistorical':n==9148070 and h.hexdigest()=='a2ea38b474f96e03cdd9026fd47b73fe3f48a094c577a634cc4b5cc291eddd2c'})
        R['existingBundle']=b0
    except FileNotFoundError:R['existingBundle']={'path':str(bundle),'absent':True}
    if R['knownObjects']['record']['complete'] and '74b455109a29949f260d3c1af485daa194cd7637 commit ' in R['knownObjects']['stdout'] and left()>10:
        rv=git(['rev-list','--objects','--no-object-names','74b455109a29949f260d3c1af485daa194cd7637','^57f8ff693807700e6dc9f177a845c5f1ebc38a91'],timeout=min(8,left()-2),cap=1048576)
        R['candidateDeltaObjectList']={k:v for k,v in rv.items() if k!='stdout'}
        if rv['record']['complete'] and rv['record']['returncode']==0:
            ids=rv['stdout'].splitlines();R['candidateDeltaObjectList']['objectCount']=len(ids)
            cs=git(['cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)'],input_bytes=rv['stdout'].encode(),timeout=min(8,left()-1),cap=2097152)
            rows=cs['stdout'].splitlines()
            if cs['record']['complete'] and cs['record']['returncode']==0 and all(len(x.split())==3 and x.split()[2].isdigit() for x in rows):
                R['candidateDeltaSizes']={'count':len(rows),'uncompressedBytes':sum(int(x.split()[2]) for x in rows),'largestObjectBytes':max([int(x.split()[2]) for x in rows] or [0]),'complete':True}
            else:R['candidateDeltaSizes']={'complete':False,'error':cs}
    R['status']='READ_ONLY_INSPECTION_COMPLETE'
except BaseException as e:
    R['status']='READ_ONLY_INSPECTION_INCOMPLETE';R['error']=type(e).__name__+': '+str(e)
finally:
    R['allDirectChildrenReaped']=all(p.poll() is not None for p in procs)
    R['capacityAfter']={'freeBytes':os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize,**mem()}
    R['elapsedSeconds']=time.monotonic()-START
    R['maxRSSBytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
    R['endedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    raw=json.dumps(R,ensure_ascii=False,separators=(',',':'))
    assert len(raw.encode())<=65536,'final complete receipt too large'
    print(raw,flush=True)
    sys.exit(0 if R['status']=='READ_ONLY_INSPECTION_COMPLETE' and R['allDirectChildrenReaped'] else 2)
