import os,sys,time,json,stat,hashlib,subprocess,signal,pathlib,urllib.parse,resource,datetime
WT="/mnt/development/projects/notebook-apple-evidence-delivery-3ffe18bd"
REL="Documentation/QA/Notebook-Apple-Native-Recovery-20261211"
TARGET=WT+"/"+REL
STOP=time.monotonic()+38
RAM=268435456
commands=[]
owned_groups=set()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def bounded():
 if time.monotonic()>=STOP:raise TimeoutError("Exact-folder read deadline")
 if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024>RAM:raise MemoryError("Read metadata RAM cap")
def raw_ident(s):
 return {"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def safe_dir(path):
 fd=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  for part in pathlib.PurePosixPath(path).parts[1:]:
   bounded();nf=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=nf
  return fd
 except BaseException:os.close(fd);raise
def file_meta(path,maximum=16777216,content=False):
 bounded()
 try:s=os.lstat(path)
 except FileNotFoundError:return {"exists":False,"path":str(path)}
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  first=os.fstat(fd);assert raw_ident(first)==raw_ident(s)
  h=hashlib.sha256();parts=[];total=0
  while True:
   bounded();b=os.read(fd,65536)
   if not b:break
   total+=len(b);assert total<=maximum;h.update(b)
   if content:parts.append(b)
  assert raw_ident(os.fstat(fd))==raw_ident(first)==raw_ident(os.lstat(path))
 finally:os.close(fd)
 r={"exists":True,"path":str(path),"metadata":raw_ident(s),"sha256":h.hexdigest()}
 if content:r["text"]=b"".join(parts).decode("utf-8")
 return r
env=os.environ.copy()
env.update(GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0",GIT_PAGER="cat",LC_ALL="C")
def git(args,allowed=(0,),maximum=2097152):
 bounded();argv=["git","-c","safe.directory="+WT,"-c","core.fsmonitor=false","-C",WT]+args
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=env)
 owned_groups.add(p.pid)
 try:
  out,err=p.communicate(timeout=min(6,max(.1,STOP-time.monotonic()-2)))
 except BaseException:
  if p.poll() is None:
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
   try:p.wait(timeout=.5)
   except subprocess.TimeoutExpired:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait(timeout=.5)
  raise
 assert len(out)<=maximum and len(err)<=16384
 commands.append({"operation":args[:2],"pid":p.pid,"pgid":p.pid,"returnCode":p.returncode,"stdoutBytes":len(out),"stdoutSHA256":digest(out),"stderrBytes":len(err),"stderrSHA256":digest(err),"naturalTerminal":True})
 assert p.returncode in allowed,("Git read refused",args[:2],p.returncode,err[:200].decode("utf-8","replace"))
 bounded();return out
def txt(args,allowed=(0,)):return git(args,allowed).decode("utf-8").strip()
def cfg(name):return txt(["config","--show-origin","--get",name],(0,1))
def scoped_walk(expected,hash_content):
 fd=safe_dir(TARGET);items=[];matches=[];dirs=[];unknown=[]
 try:
  rootstat=os.fstat(fd)
  def visit(dfd,relative):
   bounded();entries=os.listdir(dfd);assert len(entries)<=10000
   for name in sorted(entries):
    bounded();assert "/" not in name and name not in (".","..")
    s=os.stat(name,dir_fd=dfd,follow_symlinks=False);r=relative+"/"+name if relative else name
    assert s.st_dev==rootstat.st_dev,"Nested mount refused"
    row={"relative":r,**raw_ident(s)}
    if stat.S_ISDIR(s.st_mode):
     row["kind"]="directory";dirs.append(row)
     nfd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=dfd)
     try:assert raw_ident(os.fstat(nfd))==raw_ident(s);visit(nfd,r)
     finally:os.close(nfd)
    elif stat.S_ISREG(s.st_mode):
     row["kind"]="file"
     if hash_content:
      full=REL+"/"+r;rec=expected.get(full)
      if rec is None:unknown.append({"relative":r,"reason":"not_in_HEAD"})
      else:
       f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=dfd)
       try:
        assert raw_ident(os.fstat(f))==raw_ident(s)
        h=hashlib.sha1(("blob "+str(s.st_size)+"\0").encode());n=0
        while True:
         bounded();b=os.read(f,65536)
         if not b:break
         n+=len(b);h.update(b)
        assert n==s.st_size and raw_ident(os.fstat(f))==raw_ident(s)==raw_ident(os.stat(name,dir_fd=dfd,follow_symlinks=False))
       finally:os.close(f)
       row["gitBlob"]=h.hexdigest()
       mode="100755" if s.st_mode&0o111 else "100644"
       if h.hexdigest()!=rec["sha"] or mode!=rec["mode"]:matches.append({"relative":r,"reason":"HEAD_bytes_or_mode"})
     items.append(row)
    elif stat.S_ISLNK(s.st_mode):
     target=os.readlink(name,dir_fd=dfd);row.update(kind="symlink",linkTargetSHA256=digest(os.fsencode(target)))
     if hash_content:
      raw=os.fsencode(target);row["gitBlob"]=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
      rec=expected.get(REL+"/"+r)
      if rec is None or rec["mode"]!="120000" or rec["sha"]!=row["gitBlob"]:matches.append({"relative":r,"reason":"HEAD_symlink"})
     items.append(row)
    else:unknown.append({"relative":r,"reason":"special_file"})
    assert len(items)+len(dirs)+len(unknown)<=15000
  visit(fd,"")
 finally:os.close(fd)
 return rootstat,items,dirs,matches,unknown
def census(rows):
 bounded();keys={(r["device"],r["inode"]) for r in rows};matches=[];errors=[];counts={"pids":0,"fds":0,"mappings":0,"cwdExeRoot":0};gone=0;start=time.monotonic();target=TARGET.encode();remaining_owned=[]
 for ent in os.scandir("/proc"):
  if not ent.name.isdigit():continue
  bounded();assert time.monotonic()-start<6
  counts["pids"]+=1;assert counts["pids"]<=20000;pid=int(ent.name)
  try:
   with open(ent.path+"/stat") as f:ps=f.read()
   tail=ps.rsplit(")",1)[1].split()
   if pid in owned_groups or int(tail[2]) in owned_groups:remaining_owned.append({"pid":pid,"pgid":int(tail[2])})
   for f in os.scandir(ent.path+"/fd"):
    counts["fds"]+=1;assert counts["fds"]<=250000
    try:
     s=os.stat(f.path)
     if (s.st_dev,s.st_ino) in keys:matches.append({"pid":pid,"kind":"fd"})
    except (FileNotFoundError,ProcessLookupError):gone+=1
    except Exception as e:errors.append({"pid":pid,"kind":"fd","error":type(e).__name__})
   for part in ("cwd","exe","root"):
    try:
     s=os.stat(ent.path+"/"+part);counts["cwdExeRoot"]+=1
     if (s.st_dev,s.st_ino) in keys:matches.append({"pid":pid,"kind":part})
    except (FileNotFoundError,ProcessLookupError):gone+=1
    except Exception as e:errors.append({"pid":pid,"kind":part,"error":type(e).__name__})
   with open(ent.path+"/maps","rb") as f:b=f.read(2097153)
   assert len(b)<=2097152
   for line in b.splitlines():
    v=line.split(None,5)
    if len(v)<5:continue
    d=v[3].split(b":");key=(os.makedev(int(d[0],16),int(d[1],16)),int(v[4]));counts["mappings"]+=1
    assert counts["mappings"]<=500000
    if key in keys:matches.append({"pid":pid,"kind":"mapping"})
   with open(ent.path+"/cmdline","rb") as f:b=f.read(65537)
   assert len(b)<=65536
   if target in b:matches.append({"pid":pid,"kind":"exactSubtreeCommandReference","commandSHA256":digest(b)})
  except (FileNotFoundError,ProcessLookupError):gone+=1
  except Exception as e:errors.append({"pid":pid,"kind":"process","error":type(e).__name__})
 return {"at":now(),"counts":counts,"goneDuringScan":gone,"matches":matches[:20],"matchCount":len(matches),"matchesSHA256":digest(canon(matches)),"errors":errors[:20],"errorCount":len(errors),"errorsSHA256":digest(canon(errors)),"complete":not errors,"remainingOwnReadGroups":remaining_owned,"seconds":time.monotonic()-start}
R={"schema":"NotebookAppleRecoverySparseQualification.v1","startedAt":now(),"scope":TARGET,"readOnly":True,"persistentFilesCreated":0,"mutationAuthorized":False,"status":"INCOMPLETE","host":os.uname().nodename,"uid":os.geteuid(),"gid":os.getegid(),"commands":commands}
try:
 assert R["host"]=="development-server" and os.geteuid()==0
 f=os.statvfs(WT);R["freeBeforeBytes"]=f.f_bavail*f.f_frsize;R["filesystemTotalBytes"]=f.f_blocks*f.f_frsize
 mem=dict(x.split(":",1) for x in pathlib.Path("/proc/meminfo").read_text().splitlines())
 R["memAvailableBeforeBytes"]=int(mem["MemAvailable"].split()[0])*1024
 assert R["memAvailableBeforeBytes"]>=1879048192,"Read-only RAM reserve unavailable"
 checkfd=safe_dir(TARGET);os.close(checkfd)
 R["head"]=txt(["rev-parse","HEAD"]);R["branch"]=txt(["symbolic-ref","-q","HEAD"],(0,1));R["targetGitTree"]=txt(["rev-parse","HEAD:"+REL])
 R["gitDir"]=txt(["rev-parse","--absolute-git-dir"]);R["commonGitDir"]=txt(["rev-parse","--path-format=absolute","--git-common-dir"])
 R["topLevel"]=txt(["rev-parse","--show-toplevel"]);assert R["topLevel"]==WT
 origin=txt(["remote","get-url","origin"]);u=urllib.parse.urlsplit(origin)
 R["remote"]={"urlSHA256":digest(origin.encode()),"scheme":u.scheme,"hostname":u.hostname,"path":u.path,"credentialsInURL":u.username is not None or u.password is not None}
 refs=git(["worktree","list","--porcelain","-z"]);R["worktreeRegistrationSHA256"]=digest(refs)
 sections=refs.decode("utf-8").split("\0\0");selected=[x.split("\0") for x in sections if x.startswith("worktree "+WT+"\0")]
 R["thisWorktreeRegistration"]=selected;R["registeredWorktreeCount"]=sum(x.startswith("worktree ") for x in sections);assert len(selected)==1
 R["config"]={k:cfg(k) for k in ("extensions.worktreeConfig","core.sparseCheckout","core.sparseCheckoutCone","index.sparse")}
 gd=pathlib.Path(R["gitDir"]);cd=pathlib.Path(R["commonGitDir"])
 paths={"worktreeConfig":gd/"config.worktree","commonConfig":cd/"config","index":gd/"index","sparsePatterns":gd/"info"/"sparse-checkout"}
 R["gitStateBefore"]={k:file_meta(p,content=k=="sparsePatterns") for k,p in paths.items()}
 raw=git(["ls-tree","-rz","HEAD","--",REL]);R["treeManifestSHA256"]=digest(raw);expected={}
 for item in raw.split(b"\0"):
  if not item:continue
  meta,name=item.split(b"\t",1);mode,kind,sha=meta.decode().split();path=name.decode("utf-8");assert path.startswith(REL+"/") and kind=="blob" and mode in ("100644","100755","120000");expected[path]={"mode":mode,"sha":sha}
 R["trackedHEADFileCount"]=len(expected);assert 0<len(expected)<=12000
 indexrows=git(["ls-files","--stage","-z","--",REL]);indexed={}
 for item in indexrows.split(b"\0"):
  if not item:continue
  meta,name=item.split(b"\t",1);mode,sha,stage=meta.decode().split();assert stage=="0";indexed[name.decode("utf-8")]={"mode":mode,"sha":sha}
 R["indexMatchesHEAD"]=indexed==expected;assert R["indexMatchesHEAD"]
 status=git(["status","--porcelain=v1","-z","--untracked-files=all","--ignored=matching","--",REL])
 R["scopedStatus"]={"bytes":len(status),"sha256":digest(status),"clean":not status}
 allflags=git(["ls-files","-v","-z"],maximum=4194304);flagrows=allflags.split(b"\0");R["allIndexFlagSHA256"]=digest(allflags);R["allTrackedIndexCount"]=len([x for x in flagrows if x]);R["skipWorktreeCount"]=sum(x.startswith(b"S ") for x in flagrows)
 root,items,dirs,mismatches,unknown=scoped_walk(expected,True);R["targetRoot"]=raw_ident(root)
 R["observedLeafCount"]=len(items);R["directoryCount"]=len(dirs)+1;R["regularFileCount"]=sum(x["kind"]=="file" for x in items);R["symlinkCount"]=sum(x["kind"]=="symlink" for x in items)
 R["unlistedOrSpecial"]={"count":len(unknown),"first":unknown[:10],"sha256":digest(canon(unknown))};R["byteOrModeMismatches"]={"count":len(mismatches),"first":mismatches[:10],"sha256":digest(canon(mismatches))}
 R["allHEADLeavesPresent"]={REL+"/"+x["relative"] for x in items}==set(expected)
 R["allRegularNlinkOne"]=all(x["nlink"]==1 for x in items if x["kind"]=="file")
 allrows=[R["targetRoot"]]+items+dirs;unique={(x["device"],x["inode"]):x for x in allrows}
 R["allocation"]={"uniqueInodes":len(unique),"allocatedBytes":sum(x["allocatedBytes"] for x in unique.values()),"regularLogicalBytes":sum(x["bytes"] for x in items if x["kind"]=="file"),"regularSingleLinkAllocatedBytes":sum(x["allocatedBytes"] for x in unique.values() if x.get("kind")=="file" and x["nlink"]==1),"claim":"Observed allocation only; no reclaim or exclusion performed"}
 R["inventorySHA256"]=digest(canon({"root":R["targetRoot"],"leaves":items,"directories":dirs}))
 R["metadataBeforeSHA256"]=digest(canon([ {k:v for k,v in x.items() if k!="gitBlob"} for x in allrows]))
 R["holderSamples"]=[census(allrows)];time.sleep(.35);R["holderSamples"].append(census(allrows))
 root2,items2,dirs2,mm2,u2=scoped_walk(expected,False)
 R["metadataAfterSHA256"]=digest(canon([raw_ident(root2)]+items2+dirs2));R["metadataStable"]=R["metadataBeforeSHA256"]==R["metadataAfterSHA256"]
 R["headAfter"]=txt(["rev-parse","HEAD"])
 R["gitStateAfter"]={k:file_meta(p,content=k=="sparsePatterns") for k,p in paths.items()}
 R["gitStateUnchanged"]=R["gitStateBefore"]==R["gitStateAfter"] and R["headAfter"]==R["head"]
 R["cleanPublishedCandidateLocally"]=bool(not status and not unknown and not mismatches and R["allHEADLeavesPresent"] and R["allRegularNlinkOne"] and R["metadataStable"] and R["gitStateUnchanged"] and all(x["complete"] and x["matchCount"]==0 and not x["remainingOwnReadGroups"] for x in R["holderSamples"]))
 R["remoteEquality"]="PENDING_API_READBACK"
 R["status"]="READ_COMPLETE_REMOTE_QUALIFICATION_PENDING" if R["cleanPublishedCandidateLocally"] else "READ_COMPLETE_BLOCKED"
except BaseException as e:R["error"]={"type":type(e).__name__,"message":str(e)[:1000]}
R["endedAt"]=now();R["deadlineExpired"]=time.monotonic()>=STOP
try:
 f=os.statvfs(WT);R["freeAfterBytes"]=f.f_bavail*f.f_frsize
except BaseException:pass
R["maximumObservedSelfRSSBytes"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
raw=json.dumps(R,sort_keys=True,ensure_ascii=True)
assert len(raw.encode())<=32768,"Bounded qualification output"
print(raw,flush=True)
sys.exit(0 if R["status"].startswith("READ_COMPLETE") and not R["deadlineExpired"] else 1)
