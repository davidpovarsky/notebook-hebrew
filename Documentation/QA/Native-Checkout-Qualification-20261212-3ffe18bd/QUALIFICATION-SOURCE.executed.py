import os,sys,stat,time,datetime,hashlib,json,subprocess,signal,socket,urllib.parse
R="/mnt/development/projects/notebook-stable1102-source-3ffe18bd"
start=time.monotonic();deadline=start+45
out={"schema":"ExactWorktreeReadOnlyQualification.v1","path":R,"startedAtUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"readOnly":True,"filesystemWrites":False,"deletionAuthorized":False,"commands":[]}
def left():
    n=deadline-time.monotonic()
    if n<=0:raise TimeoutError("One bounded qualification deadline")
    return n
def md(s):
    return {"device":s.st_dev,"inode":s.st_ino,"mode":oct(stat.S_IMODE(s.st_mode)),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":str(s.st_mtime_ns)}
def run(args,allowed=(0,),cap=4194304):
    left()
    env=dict(os.environ,GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
    p=subprocess.Popen(args,cwd="/",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    try:a,b=p.communicate(timeout=min(8,left()))
    except BaseException:
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=min(2,max(.1,deadline-time.monotonic())))
        raise
    out["commands"].append({"tool":os.path.basename(args[0]),"operation":next((x for x in args if x in ("rev-parse","symbolic-ref","status","ls-files","worktree","config"))),"pid":p.pid,"pgid":p.pid,"exit":p.returncode,"stdoutBytes":len(a),"stderrBytes":len(b)})
    assert p.returncode in allowed and len(a)<=cap and len(b)<=65536,("bounded-command",p.returncode,len(a),len(b),b[:512].decode("utf8","replace"))
    return a
g=["/usr/bin/git","--no-optional-locks","-c","safe.directory="+R,"-c","core.fsmonitor=false","-c","gc.auto=0","-C",R]
def git(*args,allowed=(0,),cap=4194304):return run(g+list(args),allowed,cap)
def under(p):return p==R or p.startswith(R+"/")
try:
    assert socket.gethostname()=="development-server"
    assert os.geteuid()==0
    out["hostname"]=socket.gethostname();out["qualificationPID"]=os.getpid()
    root=os.lstat(R);assert stat.S_ISDIR(root.st_mode) and not stat.S_ISLNK(root.st_mode)
    for p in (R,"/mnt/development/projects","/mnt/development","/mnt"):
        assert not stat.S_ISLNK(os.lstat(p).st_mode)
    out["rootBefore"]=md(root)
    v=os.statvfs(R);out["filesystemBefore"]={"freeAvailableBytes":v.f_bavail*v.f_frsize,"totalBytes":v.f_blocks*v.f_frsize,"fragmentBytes":v.f_frsize,"device":root.st_dev}
    rev=git("rev-parse","--path-format=absolute","--show-toplevel","--git-dir","--git-common-dir","HEAD","HEAD^{tree}").decode().splitlines()
    assert len(rev)==5 and rev[0]==R
    out["git"]={"topLevel":rev[0],"gitDir":rev[1],"commonDir":rev[2],"HEAD":rev[3],"tree":rev[4],"commonDirOutsideCheckout":not under(rev[2]),"gitDirOutsideCheckout":not under(rev[1])}
    branch=git("symbolic-ref","-q","HEAD",allowed=(0,1)).decode().strip()
    out["git"]["branch"]=branch or None
    regs=git("worktree","list","--porcelain").decode().strip().split("\n\n")
    own=[x for x in regs if x.splitlines() and x.splitlines()[0]=="worktree "+R]
    out["git"]["worktreeRegistrationCount"]=len(regs);out["git"]["exactRegistration"]=own
    raw=git("status","--porcelain=v1","-z","--untracked-files=all","--ignored=matching")
    status=raw.decode("utf8","surrogateescape").split("\0");status=[x for x in status if x]
    counts={}
    for x in status:counts[x[:2]]=counts.get(x[:2],0)+1
    out["git"]["status"]={"rawBytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"cleanIncludingUntrackedIgnored":not raw,"counts":counts,"entries":status[:100],"entriesOmitted":max(0,len(status)-100)}
    rows=git("ls-files","--stage","-z").split(b"\0");tracked={}
    for row in rows:
        if not row:continue
        hdr,path=row.split(b"\t",1);mode,blob,stage=hdr.decode().split();assert stage=="0"
        tracked[path.decode("utf8","surrogateescape")]=(mode,blob)
    flags={}
    for row in git("ls-files","-v","-z").split(b"\0"):
        if row:flags[row[2:].decode("utf8","surrogateescape")]=chr(row[0])
    out["git"]["indexEntries"]=len(tracked);out["git"]["skipWorktreeEntries"]=sum(x.upper()=="S" for x in flags.values())
    remote=git("config","--get","remote.origin.url",allowed=(0,1)).decode().strip()
    if "://" in remote:
        u=urllib.parse.urlsplit(remote);display=u.scheme+"://"+(u.hostname or "")+u.path
        credentials=bool(u.password or (u.username and u.username!="git"))
    else:
        display=remote;credentials=False
        if "@" in remote:display=remote.split("@",1)[1]
    out["git"]["originSanitized"]=display;out["git"]["originContainsCredentials"]=credentials
    gp=R+"/.git";sg=os.lstat(gp)
    out["git"]["dotGitMetadata"]=md(sg)
    if stat.S_ISREG(sg.st_mode):
        with open(gp,"rb")as f:ptr=f.read(4097)
        assert len(ptr)<=4096 and ptr.startswith(b"gitdir: ")
        out["git"]["dotGitPointer"]=ptr.decode().strip()
    else:out["git"]["dotGitIsDirectory"]=stat.S_ISDIR(sg.st_mode)
    left()
    stack=[(R,"")];seen=set();known={(root.st_dev,root.st_ino)};present=set()
    footprint={"entries":1,"directories":1,"regularFiles":0,"symlinks":0,"otherTypes":0,"logicalFileBytes":0,"allocatedUniqueBytes":root.st_blocks*512,"hardlinkedRegularFiles":0,"hardlinkedAllocatedBytes":0,"owners":{},"externalSymlinkPaths":[],"mountBoundaries":[]}
    seen.add((root.st_dev,root.st_ino));mismatch=[];untracked=[];syms=[];hashed=0;hashbytes=0
    while stack:
        left();parent,rel=stack.pop()
        with os.scandir(parent)as it:
            for ent in it:
                left();rp=(rel+"/" if rel else "")+ent.name;p=parent+"/"+ent.name;s=ent.stat(follow_symlinks=False)
                footprint["entries"]+=1;assert footprint["entries"]<=50000,"Exact checkout entry bound"
                own=str(s.st_uid)+":"+str(s.st_gid);footprint["owners"][own]=footprint["owners"].get(own,0)+1
                key=(s.st_dev,s.st_ino);known.add(key)
                if key not in seen:footprint["allocatedUniqueBytes"]+=s.st_blocks*512;seen.add(key)
                if stat.S_ISDIR(s.st_mode):
                    footprint["directories"]+=1
                    if s.st_dev!=root.st_dev:footprint["mountBoundaries"].append(rp)
                    else:stack.append((p,rp))
                    continue
                if rp==".git":continue
                present.add(rp)
                expected=tracked.get(rp)
                if expected is None:untracked.append(rp)
                if stat.S_ISLNK(s.st_mode):
                    footprint["symlinks"]+=1;target=os.readlink(p);lex=os.path.normpath(os.path.join(parent,target))
                    if not under(lex):footprint["externalSymlinkPaths"].append({"path":rp,"target":target})
                    if expected:
                        b=os.fsencode(target);blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
                        if expected!=("120000",blob):mismatch.append({"path":rp,"reason":"symlink blob or mode"})
                        hashed+=1;hashbytes+=len(b)
                elif stat.S_ISREG(s.st_mode):
                    footprint["regularFiles"]+=1;footprint["logicalFileBytes"]+=s.st_size
                    if s.st_nlink>1:footprint["hardlinkedRegularFiles"]+=1;footprint["hardlinkedAllocatedBytes"]+=s.st_blocks*512
                    if expected:
                        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
                        try:
                            a=os.fstat(fd);assert stat.S_ISREG(a.st_mode) and (a.st_dev,a.st_ino)==key
                            h=hashlib.sha1(b"blob "+str(a.st_size).encode()+b"\0");n=0
                            while True:
                                left();b=os.read(fd,1048576)
                                if not b:break
                                h.update(b);n+=len(b);hashbytes+=len(b);assert hashbytes<=1073741824,"Bounded tracked-byte read"
                            z=os.fstat(fd);assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns) and n==a.st_size
                        finally:os.close(fd)
                        mode="100755" if a.st_mode&0o111 else "100644"
                        if expected!=(mode,h.hexdigest()):mismatch.append({"path":rp,"reason":"materialized tracked blob or executable mode"})
                        hashed+=1
                else:footprint["otherTypes"]+=1
    missing=[p for p in tracked if p not in present and flags.get(p,"").upper()!="S"]
    out["footprint"]=footprint
    out["materializedCustody"]={"trackedFilesHashed":hashed,"hashedBytes":hashbytes,"mismatchCount":len(mismatch),"mismatches":mismatch[:50],"untrackedLeafCount":len(untracked),"untrackedLeaves":untracked[:100],"untrackedLeavesOmitted":max(0,len(untracked)-100),"absentNonSparseTrackedCount":len(missing),"absentNonSparseTracked":missing[:50],"externalSymlinksFollowed":0}
    ancestors={os.getpid()};p=os.getppid()
    while p>1 and p not in ancestors:
        ancestors.add(p)
        try:
            data=open("/proc/"+str(p)+"/stat").read();p=int(data[data.rfind(")")+2:].split()[1])
        except FileNotFoundError:break
    def census():
        left();hits={};unknown=[];count=0;fds=0;namespaces={};selfrefs=[]
        def issue(pid,operation,e):
            if isinstance(e,(FileNotFoundError,ProcessLookupError)):return
            unknown.append({"pid":pid,"operation":operation,"error":type(e).__name__,"errno":getattr(e,"errno",None)})
        def hit(pid,kind):
            if pid in ancestors:selfrefs.append({"pid":pid,"kind":kind});return
            hits.setdefault(pid,set()).add(kind)
        pids=sorted(int(x)for x in os.listdir("/proc")if x.isdecimal());assert len(pids)<=20000
        for pid in pids:
            left();base="/proc/"+str(pid);count+=1
            for name in ("cwd","root","exe"):
                try:
                    q=base+"/"+name;t=os.readlink(q);s=os.stat(q)
                    if under(t.removesuffix(" (deleted)")) or (s.st_dev,s.st_ino)in known:hit(pid,name)
                except OSError as e:issue(pid,name,e)
            try:
                with open(base+"/cmdline","rb")as f:b=f.read(1048577)
                if len(b)>1048576:unknown.append({"pid":pid,"operation":"cmdline","error":"CapExceeded"})
                elif R.encode()in b:hit(pid,"exactPathCommandReference")
            except OSError as e:issue(pid,"cmdline",e)
            try:
                with open(base+"/maps","rb")as f:b=f.read(4194305)
                if len(b)>4194304:unknown.append({"pid":pid,"operation":"maps","error":"CapExceeded"})
                else:
                    for line in b.decode("utf8","replace").splitlines():
                        q=line.split(None,5)
                        if len(q)<5:continue
                        major,minor=q[3].split(":");key=(os.makedev(int(major,16),int(minor,16)),int(q[4]))
                        if key in known or(len(q)==6 and under(q[5].removesuffix(" (deleted)"))):hit(pid,"mappedFile")
            except OSError as e:issue(pid,"maps",e)
            try:
                for name in os.listdir(base+"/fd"):
                    left();fds+=1
                    if fds>100000:raise RuntimeError("Bounded process FD census exhausted")
                    try:
                        q=base+"/fd/"+name;t=os.readlink(q);s=os.stat(q)
                        if under(t.removesuffix(" (deleted)")) or(s.st_dev,s.st_ino)in known:hit(pid,"openFD")
                    except OSError as e:issue(pid,"fd",e)
            except OSError as e:issue(pid,"fd-list",e)
            try:
                ns=os.readlink(base+"/ns/mnt");namespaces.setdefault(ns,pid)
            except OSError as e:issue(pid,"mount-namespace",e)
        bind=[]
        selfmount=open("/proc/self/mountinfo").read().splitlines();mounts=[]
        for line in selfmount:
            q=line.split();mp=q[4].replace("\\040"," ")
            if R==mp or R.startswith(mp.rstrip("/")+"/"):mounts.append((len(mp),q[2],q[3].replace("\\040"," "),mp))
        _,dev,fr,mp=max(mounts)
        relative=os.path.normpath(os.path.join(fr,os.path.relpath(R,mp)))
        for ns,pid in namespaces.items():
            left()
            try:
                with open("/proc/"+str(pid)+"/mountinfo","rb")as f:b=f.read(4194305)
                if len(b)>4194304:unknown.append({"pid":pid,"operation":"mountinfo","error":"CapExceeded"});continue
                for line in b.decode("utf8","replace").splitlines():
                    q=line.split()
                    if len(q)<6:continue
                    rt=q[3].replace("\\040"," ");dest=q[4].replace("\\040"," ")
                    if under(dest) or(q[2]==dev and(rt==relative or rt.startswith(relative+"/"))):
                        bind.append({"namespace":ns,"representativePID":pid,"filesystemRoot":rt,"mountPoint":dest});hit(pid,"exactSubtreeMount")
            except OSError as e:issue(pid,"mountinfo",e)
        return {"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"processesExamined":count,"fdEntriesExamined":fds,"mountNamespacesExamined":len(namespaces),"matchingProcesses":[{"pid":p,"kinds":sorted(k)}for p,k in sorted(hits.items())],"unknownCount":len(unknown),"unknown":unknown[:100],"exactSubtreeMounts":bind,"ownQualificationCommandReferences":selfrefs}
    out["holderSamples"]=[census(),census()]
    out["rootAfter"]=md(os.lstat(R))
    v=os.statvfs(R);out["filesystemAfter"]={"freeAvailableBytes":v.f_bavail*v.f_frsize,"totalBytes":v.f_blocks*v.f_frsize}
    blockers=[]
    if raw:blockers.append("Git status includes tracked/untracked/ignored changes")
    if mismatch or missing or untracked:blockers.append("Materialized bytes or extra names not entirely proven from current tracked tree")
    if footprint["otherTypes"]or footprint["mountBoundaries"]:blockers.append("Special file or mount boundary")
    if not out["git"]["commonDirOutsideCheckout"]or not out["git"]["gitDirOutsideCheckout"]or not stat.S_ISREG(sg.st_mode):blockers.append("Not a separate linked checkout with external Git metadata")
    if len(own)!=1 or "locked" in own[0].splitlines():blockers.append("Worktree registration missing/locked")
    if any(x["matchingProcesses"]or x["unknownCount"]or x["exactSubtreeMounts"]for x in out["holderSamples"]):blockers.append("Holder/reference/mount census not clear")
    if out["rootBefore"]!=out["rootAfter"]:blockers.append("Root identity or directory metadata changed during read")
    out["localQualificationBlockers"]=blockers
    out["outcome"]="LOCAL_READ_COMPLETE_REMOTE_AND_RETENTION_REVIEW_REQUIRED"
except BaseException as e:
    out["outcome"]="READ_INCOMPLETE_NOT_QUALIFIED";out["error"]=type(e).__name__+": "+str(e)[:1500]
finally:
    out["endedAtUTC"]=datetime.datetime.now(datetime.timezone.utc).isoformat();out["elapsedSeconds"]=time.monotonic()-start
    text=json.dumps(out,sort_keys=True,ensure_ascii=True)
    if len(text)>65536:text=json.dumps({"outcome":"READ_OUTPUT_OVERCAP_NOT_QUALIFIED","bytes":len(text),"path":R,"elapsedSeconds":out["elapsedSeconds"]})
    print(text,flush=True)
