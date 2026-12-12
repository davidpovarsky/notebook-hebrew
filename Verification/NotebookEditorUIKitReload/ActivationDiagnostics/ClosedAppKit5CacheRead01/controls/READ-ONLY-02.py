import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,stat,re
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
A=R/'same-document-reload5-01'
E=R/'closed-appkit5-compiler-cache-qualification-02'
D=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33')
assert os.getuid()==501 and not E.exists()
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb')as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Bounded original AppKit5 cache qualification45s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'workSeconds':45,'wholeSeconds':60,'deletionInvoked':False,'pathsChanged':[],'compilerInvoked':False,'GUIUsed':False}
handles=[];commands=[]
def run(args,limit=10):
 left=45-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));commands.append({'command':args,'exitCode':p.returncode,'endedAt':utc()});return p
def digest(p):return sha(p)
try:
 assert sha(pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/retire-archived-producer20-out-01/PHYSICAL-CLOSURE.json'))=='4d0c085b03c0ea9d9ce0454c6bee025767b75593e338073327cf91e6ac9704a4'
 assert sha(R/'closed-appkit5-compiler-cache-qualification-01/PHYSICAL-CLOSURE.json')=='338c398e29024774468bde9b4f0f9a70206122173e8daf08011a42072daf8da4'
 assert sha(A/'RESULT.json')=='9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e'
 assert sha(A/'PHYSICAL-CLOSURE.json')=='c6f65447b6fe8ddc740c50f4cfd80a8e73ddde8f64824220852c892c185abf68'
 assert sha(A/'SOURCE.json')=='c533b1c523cf8e2ec1e927dd20012e2936bc7bdb6042016a3f05c3847822d297'
 assert sha(A/'storage-plan.json')=='3e43c2a7a0f30ee204c458e658528213fb420bee5aca48651922e23b852c181b'
 assert sha(A/'runner.py')=='99e7bab4efe31bdc2f1ee928a2778b1f16551a0ed68214d193b4d5d04d5a982f'
 plan=json.loads((A/'storage-plan.json').read_text());assert pathlib.Path(plan['derived'])==D and plan['job_key']=='fadb149066d08aeb65eafe33'
 assert D.is_dir() and not D.is_symlink() and D.resolve()==D
 for p in [R/'.workspace.lock',A/'.run.lock',D/'.lock']:
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_SH|fcntl.LOCK_NB);handles.append(h)
 result['normalLocks']=[h.name for h in handles]
 mem=run(['/usr/sbin/sysctl','-n','hw.memsize']);assert mem.returncode==0
 pressure=run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']);assert pressure.returncode==0
 avail=run(['/usr/bin/memory_pressure','-Q']);assert avail.returncode==0
 percent=re.search(r'System-wide memory free percentage:\s*(\d+)%',avail.stdout);assert percent,avail.stdout
 available=int(mem.stdout.strip())*int(percent.group(1))//100
 st=os.statvfs('/System/Volumes/Data');free=st.f_bavail*st.f_frsize
 peer_ram=.25;peer_new=.0625
 assert int(pressure.stdout.strip())<4 and available>=(.25+peer_ram+.5+2.5)*1024**3,('RAM/pressure admission',available,pressure.stdout)
 assert free>=32*1024**2+(peer_new+.5+4)*1024**3,('Disk admission',free,32*1024**2+(peer_new+.5+4)*1024**3)
 result['admission']={'freeDiskBytes':free,'availableRAMBytes':available,'pressure':int(pressure.stdout.strip()),'rootJoinedArchiveUpperBoundRAMGiB':peer_ram,'rootJoinedArchiveUpperBoundNEWGiB':peer_new,'archiveUpperBoundIsNotClaimedActualEntry':True,'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'OSDiskGiB':4,'OSRAMGiB':2.5,'ordinaryGiB':.5,'peerEvidence':'Producer20 original archive, full filesystem restore and exact retirement FULL4d0c085b at00:28:18 returns all prior archive allowances; only P2 prospective finite source snapshot .25RAM/64MiB is conservatively joined without claiming entry. Original donor locks are distinct. P2 earlier metadata FULL7bd34 and editor read01 FULL338c are closed.'}
 save('ENTRY.json',dict(result,at=utc()))
 print(json.dumps({'event':'ENTRY','at':utc(),'PID':os.getpid(),'PG':os.getpgrp(),'path':str(E)}),flush=True)
 manifest=json.loads((A/'SOURCE.json').read_text());source=R/'source'
 assert manifest['sourceSHA']=='2a3ad789e022124a1b7ff75d588f42dbda95638d' and len(manifest['files'])==420
 bad=[f['path']for f in manifest['files']if not(source/f['path']).is_file()or digest(source/f['path'])!=f['sha256']or((source/f['path']).stat().st_mode&0o777)!=int(f['mode'],8)]
 assert not bad,bad
 assert sha(A/'native.log')=='04eb7429be44f15dffa8a89850f9b835f098504ad0d97f7aa004017c2f9f2e7a'
 debug_alias=D/'debug';debug=debug_alias.resolve();assert debug_alias.exists() and debug.is_dir() and debug.is_relative_to(D)
 candidates=[]
 for rel in ['ModuleCache','ModuleCache.noindex','Index.noindex','SDKStatCaches.noindex','SDKExplicitPrecompiledModules','CompilationCache.noindex']:
  p=D/rel
  if p.exists():candidates.append((p,'root-compiler-cache'))
 for rel in ['ModuleCache','ModuleCache.noindex','index','Index.noindex']:
  p=debug/rel
  if p.exists():candidates.append((p,'original-swiftpm-compiler-index-cache'))
 for p in sorted(debug.iterdir()):
  if p.name.endswith('.build') and p.is_dir():candidates.append((p,'original-swiftpm-target-object-directory'))
 assert len(candidates)==len({str(p)for p,k in candidates})
 candidate_paths={p for p,k in candidates};rows=[]
 for p,kind in candidates:
  assert not p.is_symlink() and p.resolve()==p and p.is_relative_to(D)
  st=p.stat();assert st.st_uid==501 and st.st_gid==20
  assert not any(part.endswith(('.xctest','.app','.bundle','.framework','.dSYM'))for part in p.relative_to(D).parts)
  v=run(['/usr/bin/du','-sk',str(p)],5);assert v.returncode==0,v.stderr
  rows.append({'path':str(p),'kind':kind,'inode':st.st_ino,'UID':st.st_uid,'GID':st.st_gid,'mode':oct(stat.S_IMODE(st.st_mode)),'duKiB':int(v.stdout.split()[0]),'reconstructible':True})
 protected=[]
 for folder,dirs,files in os.walk(D,followlinks=False):
  parent=pathlib.Path(folder)
  for name in list(dirs):
   p=parent/name
   if p in candidate_paths:dirs.remove(name);continue
   if p.is_symlink():
    st=p.lstat();protected.append({'path':str(p.relative_to(D)),'kind':'symlink','target':os.readlink(p),'mode':stat.S_IMODE(st.st_mode)});dirs.remove(name)
  for name in files:
   p=parent/name;st=p.lstat()
   if p.is_symlink():protected.append({'path':str(p.relative_to(D)),'kind':'symlink','target':os.readlink(p),'mode':stat.S_IMODE(st.st_mode)})
   elif p.is_file():protected.append({'path':str(p.relative_to(D)),'kind':'file','bytes':st.st_size,'mode':stat.S_IMODE(st.st_mode),'sha256':sha(p)})
   else:raise AssertionError(('Unsupported protected node',str(p)))
 assert any('.xctest/'in f['path']or f['path'].endswith('.xctest')for f in protected),'Original native test payload absent from protected manifest'
 protected.sort(key=lambda x:x['path']);save('PROTECTED-DERIVED-MANIFEST.json',{'root':str(D),'excludedExactCandidates':[str(p)for p,k in candidates],'files':protected})
 raw=[]
 for p in sorted(A.iterdir()):
  if p.is_file() and not p.is_symlink():raw.append({'path':str(p),'bytes':p.stat().st_size,'mode':stat.S_IMODE(p.stat().st_mode),'sha256':sha(p)})
 save('ACCEPTED-RAW-MANIFEST.json',{'files':raw})
 holders=[]
 for p,kind in candidates:
  v=run(['/usr/sbin/lsof','-n','-P','+D',str(p)],8)
  record={'path':str(p),'exitCode':v.returncode,'stdout':v.stdout,'stderr':v.stderr,'noOpenHandles':v.returncode==1 and not v.stdout.strip() and not v.stderr.strip()};holders.append(record)
  assert record['noOpenHandles'],record
 assert sha(A/'RESULT.json')=='9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e'
 assert sha(A/'PHYSICAL-CLOSURE.json')=='c6f65447b6fe8ddc740c50f4cfd80a8e73ddde8f64824220852c892c185abf68'
 result.update(status='READ_ONLY_APPKIT5_COMPILER_CACHE_QUALIFIED',sourceFiles=420,sourceSHA=manifest['sourceSHA'],fourPinsSHA256=sha(source/'Packages/NotebookKit/Package.resolved'),derivedRoot=str(D),debugRoot=str(debug),candidateRows=rows,candidateCount=len(rows),candidateDuBytes=sum(x['duKiB']*1024 for x in rows),protectedManifestSHA256=sha(E/'PROTECTED-DERIVED-MANIFEST.json'),protectedEntryCount=len(protected),protectedRegularBytes=sum(x.get('bytes',0)for x in protected),rawManifestSHA256=sha(E/'ACCEPTED-RAW-MANIFEST.json'),rawFiles=len(raw),holders=holders,noExclusiveReclaimClaim=True,originalPlanSHA256=sha(A/'storage-plan.json'),originalResultSHA256=sha(A/'RESULT.json'),originalPhysicalSHA256=sha(A/'PHYSICAL-CLOSURE.json'),allOriginalSourceAndNativePayloadsPreserved=True)
except BaseException as error:
 result['error']=repr(error)
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=commands;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
