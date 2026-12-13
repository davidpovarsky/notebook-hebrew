import os,sys,time,json,datetime,resource,socket
sys.dont_write_bytecode=True
CFG=json.loads("{\"schema\":\"NotebookRichImportCurrentScopeRead.v1\",\"namespace\":\"/mnt/development/projects/evidence/notebook-rich-import-linux-compile43-3ffe18bd\",\"sourceWorktree\":\"/mnt/development/projects/notebook-rich-import-layout-fidelity-20261213-3ffe18bd\",\"sourceCommit\":\"43d15a35ad0ccd773c73b8f75cd3dba18da3c852\",\"evidenceCommit\":\"ea907d5c173e8cbc2b516533c52b706b75513c98\",\"normalUID\":999,\"knownPIDs\":[516964,516965,516967,516975,516989,516999,517002,517013,517021,517274,517275,517276,518367,518368,518369,518380],\"knownPGIDs\":[516964,516965,516967,516975,516989,516999,517002,517013,517021,517274,517275,517276,518367,518368,518369,518380],\"knownBirthTicks\":{\"516964\":3279588,\"516967\":3279623,\"516975\":3279642,\"516989\":3279688,\"516999\":3279733,\"517002\":3279739,\"517013\":3279744,\"517021\":3279769,\"517274\":3280225,\"517275\":3280238,\"517276\":3280250,\"518367\":3288487,\"518368\":3288516,\"518369\":3288545},\"originalCgroup\":null,\"originalControllerPID\":516964,\"originalIndependentObserverPID\":518380,\"originalNaturalProvider\":\"job_0b5fb0dfa921\",\"originalCompletedAt\":\"2026-12-13T06:32:21.701750+00:00\",\"limits\":{\"wholeSeconds\":45,\"internalSeconds\":40,\"RAMBytes\":268435456,\"outputBytes\":1048576,\"cmdlineBytes\":2097152,\"maxPIDs\":65536,\"sampleSpacingSeconds\":5},\"historicalPeakRAMEstablished\":false,\"historicalFullDescendantInventoryEstablished\":false}")
started=time.monotonic();deadline=started+CFG["limits"]["internalSeconds"]
output_bytes=0
resource.setrlimit(resource.RLIMIT_AS,(CFG["limits"]["RAMBytes"],CFG["limits"]["RAMBytes"]))
SELF=os.getpid()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def check():
 if time.monotonic()>=deadline:raise TimeoutError("bounded observation deadline")
def emit(obj):
 global output_bytes
 raw=(json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n").encode()
 if output_bytes+len(raw)>CFG["limits"]["outputBytes"]-8192:raise ValueError("bounded output limit")
 sys.stdout.buffer.write(raw);sys.stdout.buffer.flush();output_bytes+=len(raw)
def read(path,cap):
 check();fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 try:
  chunks=[];n=0
  while True:
   check();b=os.read(fd,min(65536,cap+1-n))
   if not b:break
   chunks.append(b);n+=len(b)
   if n>cap:raise ValueError("bounded proc field limit")
  return b"".join(chunks)
 finally:os.close(fd)
def identity(pid):
 s=read("/proc/"+str(pid)+"/stat",8192).decode("utf-8","replace")
 tail=s.rsplit(")",1)[1].split()
 return {"pid":pid,"ppid":int(tail[1]),"pgid":int(tail[2]),"sid":int(tail[3]),"state":tail[0],"birthTicks":int(tail[19])}
def uids(pid):
 s=read("/proc/"+str(pid)+"/status",32768).decode("ascii","replace")
 rows=[x for x in s.splitlines() if x.startswith("Uid:")]
 if len(rows)!=1:raise ValueError("invalid UID field")
 a=[int(x)for x in rows[0].split()[1:]]
 if len(a)!=4:raise ValueError("invalid UID field length")
 return a
def pids():
 check()
 with os.scandir("/proc")as it:r={int(x.name)for x in it if x.name.isdigit()}
 if len(r)>CFG["limits"]["maxPIDs"]:raise ValueError("bounded PID count")
 return r
PREFIXES=[CFG["namespace"],CFG["sourceWorktree"]]
def below(path,prefix):return path==prefix or path.startswith(prefix+"/")
def mentions(arg,prefix):
 start=0
 while True:
  p=arg.find(prefix,start)
  if p<0:return False
  q=p+len(prefix)
  if q==len(arg)or arg[q]in "/=:\n\t \"'(),":return True
  start=q
def snapshot(index):
 begun=now();rows={};uid999={};errors=[];vanished=0;seen=set();stable=False;rounds=0
 for unused in range(4):
  batch=pids()-seen
  if not batch:stable=True;break
  rounds+=1
  for pid in sorted(batch):
   check();seen.add(pid)
   if pid==SELF:continue
   field="stat"
   try:
    a=identity(pid);field="status";uid=uids(pid);a["uids"]=uid
    if CFG["normalUID"]not in uid:
     if pid in CFG["knownPIDs"]:rows[pid]=a
     continue
    field="cmdline";raw=read("/proc/"+str(pid)+"/cmdline",CFG["limits"]["cmdlineBytes"])
    args=[x.decode("utf-8","backslashreplace")for x in raw.split(b"\0")if x]
    field="cwd"
    try:cwd=os.readlink("/proc/"+str(pid)+"/cwd")
    except FileNotFoundError:
     b=identity(pid)
     if b["state"]!="Z":raise
     cwd=None
    field="identity-recheck";b=identity(pid);uid2=uids(pid)
    if a["birthTicks"]!=b["birthTicks"]or uid!=uid2:raise ValueError("identity changed during read")
    a.update(b);a["uids"]=uid;a["argc"]=len(args)
    a["prefixArgIndexes"]=[i for i,arg in enumerate(args)if any(mentions(arg,x)for x in PREFIXES)]
    normalized=None if cwd is None else cwd.removesuffix(" (deleted)")
    a["ownedCwd"]=cwd if normalized is not None and any(below(normalized,x)for x in PREFIXES)else None
    a["prefixesMatched"]=[x for x in PREFIXES if any(mentions(arg,x)for arg in args)or(normalized is not None and below(normalized,x))]
    a["emptyCmdline"]=not raw
    rows[pid]=a;uid999[pid]=a
   except (FileNotFoundError,ProcessLookupError):vanished+=1
   except Exception as ex:
    errors.append({"pid":pid,"field":field,"type":type(ex).__name__,"errno":getattr(ex,"errno",None)})
  if not(pids()-seen):stable=True;break
 known_birth=CFG["knownBirthTicks"];owned=set();reasons={}
 for pid,a in uid999.items():
  why=[]
  if a["prefixesMatched"]:why.append("exclusive_path_in_argv_or_cwd")
  birth=known_birth.get(str(pid))
  if pid in CFG["knownPIDs"]and birth is not None and a["birthTicks"]==birth:why.append("recorded_pid_and_birth")
  if why:owned.add(pid);reasons[pid]=why
 for unused in range(len(uid999)+1):
  add=[pid for pid,a in uid999.items()if pid not in owned and a["ppid"]in owned]
  if not add:break
  for pid in add:owned.add(pid);reasons[pid]=["currently_connected_descendant"]
 matched=[]
 for pid in sorted(owned):
  a=dict(uid999[pid]);a["attribution"]=reasons[pid];matched.append(a)
 known_status=[]
 for pid in CFG["knownPIDs"]:
  a=rows.get(pid)
  if a is None:known_status.append({"pid":pid,"observed":"absent_or_exited_during_complete_walk" if stable else "not_seen_in_incomplete_walk"});continue
  birth=known_birth.get(str(pid))
  known_status.append({"pid":pid,"observed":"present","ppid":a["ppid"],"pgid":a["pgid"],"uids":a["uids"],"state":a["state"],"birthTicks":a["birthTicks"],"recordedBirthMatches":None if birth is None else a["birthTicks"]==birth})
 group_hits=[{k:a[k]for k in("pid","ppid","pgid","state","birthTicks","uids")}for a in uid999.values()if a["pgid"]in CFG["knownPGIDs"]]
 complete=stable and not errors and time.monotonic()<deadline
 return {"event":"OBSERVATION","index":index,"startedAt":begun,"endedAt":now(),"completeForEnumeratedUID999Scope":complete,"enumerationStable":stable,"enumerationRounds":rounds,"enumeratedPIDCount":len(seen),"uid999ReadCount":len(uid999),"vanishedDuringReadCount":vanished,"errors":errors[:128],"errorCount":len(errors),"errorsTruncated":len(errors)>128,"ownedMatches":matched,"recordedGroupNumberHits":group_hits,"knownPIDStatus":known_status,"unattributedUID999ZombieCount":sum(a["state"]=="Z"and pid not in owned for pid,a in uid999.items()),"unrelatedCommandLinesEmitted":False}
samples=[]
try:
 ident=identity(SELF)
 emit({"event":"ENTRY","at":now(),"observer":ident,"uid":os.getuid(),"euid":os.geteuid(),"host":socket.gethostname(),"normalUIDScope":CFG["normalUID"],"namespace":CFG["namespace"],"sourceWorktree":CFG["sourceWorktree"],"limits":CFG["limits"],"originalEvidenceCommit":CFG["evidenceCommit"],"originalCgroupRecorded":False})
 assert socket.gethostname()=="development-server"
 assert os.geteuid()==0
 for i in range(2):
  check();s=snapshot(i);samples.append(s);emit(s)
  if i==0:
   assert time.monotonic()+CFG["limits"]["sampleSpacingSeconds"]+1<deadline
   time.sleep(CFG["limits"]["sampleSpacingSeconds"])
 complete=len(samples)==2 and all(x["completeForEnumeratedUID999Scope"]for x in samples)
 absent=complete and all(not x["ownedMatches"]and not x["recordedGroupNumberHits"]and all(a["observed"].startswith("absent_")for a in x["knownPIDStatus"])for x in samples)
 emit({"event":"TERMINAL","at":now(),"outcome":"CURRENT_PROJECT_BOUND_SCOPE_ABSENT" if absent else "HANDOFF_REQUIRED","twoCompleteSamples":complete,"currentProjectBoundScopeAbsent":absent,"observer":identity(SELF),"elapsedSeconds":time.monotonic()-started,"observerMaxRSSBytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,"observerChildrenSpawned":0,"signalsSent":0,"filesWritten":0,"compilerInvoked":False,"testAssertionsExecuted":False,"historicalFullDescendantInventoryEstablished":False,"historicalPeakRAMBoundEstablished":False,"originalCgroup":None,"uniqueOriginalCgroupEstablished":False,"limitations":["Non-atomic current UID999 observations only","Detached work with no recorded ancestry/group and no owned argv/cwd reference cannot be attributed","A UID change or rewritten argv/cwd cannot be excluded by this scope","No original cgroup was recorded; no shared cgroup is claimed","No historical peak-memory or descendant-graph proof"],"providerNaturalTerminalRequired":True})
 sys.exit(0 if absent else 1)
except Exception as ex:
 emit({"event":"TERMINAL","at":now(),"outcome":"HANDOFF_REQUIRED","errorType":type(ex).__name__,"errno":getattr(ex,"errno",None),"completedSamples":len(samples),"currentProjectBoundScopeAbsent":False,"historicalFullDescendantInventoryEstablished":False,"historicalPeakRAMBoundEstablished":False,"observerChildrenSpawned":0,"signalsSent":0,"filesWritten":0})
 sys.exit(1)
