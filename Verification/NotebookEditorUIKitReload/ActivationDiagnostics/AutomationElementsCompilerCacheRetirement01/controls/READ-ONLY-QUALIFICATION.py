import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,importlib.util,stat,plistlib
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'closed-build03-compiler-cache-qualification-01';D=pathlib.Path('/Users/m1/caches/managed/derived/40468b72adab42877bc28607')
assert os.getuid()==501 and not E.exists()
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Bounded original-owned cache metadata qualification45s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'wholeSeconds':60,'pathsChanged':[],'deletionInvoked':False,'compilerInvoked':False,'GUIUsed':False}
locks=[];cmds=[]
def run(args,limit=10):
 left=45-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));cmds.append({'command':args,'returncode':p.returncode,'completedAt':utc()});return p
try:
 assert sha(R/'native-uikit4-diagnostic-build-03/PHYSICAL-CLOSURE.json')=='849eab8662457e3c0957f654b9479130db5aef7e7f854866508b27d6b2550df1'
 assert sha(R/'native-uikit4-diagnostic-build-03/RESULT.json')=='65bdec2ee237305ccb999a3338cd48c0b09382b9bfd8742fd635f734c96a1469'
 assert sha(R/'native-uikit4-automation01/run_uikit4.py')=='98332beb9c7230a11bcc5131ba555f378f4a0526434acadefe7ce013eac96b3e'
 for p in [R/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')]:
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_SH|fcntl.LOCK_NB);locks.append(h)
 result['normalLocks']=[x.name for x in locks]
 lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/40468b72adab42877bc28607.json');lease_before=lease.read_bytes();lj=json.loads(lease_before);assert lj['state']=='finished' and lj['exit_code']==0
 spec=importlib.util.spec_from_file_location('original_uikit4',R/'native-uikit4-automation01/run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='test';m.EV=E;m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json').read_text());env=m.original_environment()
 source=m.verify_source();assert source['entryCount']==436 and not source['mismatches']
 bft=json.loads((R/'native-uikit4-diagnostic-build-03/RESULT.json').read_text());plan=bft['plan'];assert pathlib.Path(plan['derived'])==D
 app,descriptor,app_manifest=m.test_host_admission(plan,bft,R/'native-uikit4-diagnostic-build-03',env)
 products=json.loads((R/'native-uikit4-diagnostic-build-03/CURRENT-PRODUCTS-MANIFEST.json').read_text());assert len(products['files'])==301 and m.bundle_manifest(D/'Build/Products')==products['files']
 histories=[]
 for name in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01','historical-uikit4-5e-diagnostic-native01']:
  hp=R/name;hm=json.loads((hp/'PRODUCTS-MANIFEST.json').read_text());assert len(hm['files'])==301
  for row in hm['files']:
   p=hp/'Products'/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==int(row['mode'],8) and sha(p)==row['sha256']
  histories.append({'path':str(hp),'files':301,'manifestSHA256':sha(hp/'PRODUCTS-MANIFEST.json')})
 names=['Build/Intermediates.noindex','SDKExplicitPrecompiledModules','Index.noindex','ModuleCache.noindex','SDKStatCaches.noindex','CompilationCache.noindex']
 rows=[];present=[]
 for name in names:
  p=D/name;row={'path':str(p),'exists':p.exists(),'symlink':p.is_symlink(),'deleted':False}
  if p.exists() and not p.is_symlink():
   st=p.stat();assert p.is_dir()and st.st_uid==501 and p.resolve().is_relative_to(D);v=run(['/usr/bin/du','-sk',str(p)],5);assert v.returncode==0,v.stderr
   row.update(UID=st.st_uid,GID=st.st_gid,inode=st.st_ino,mode=oct(stat.S_IMODE(st.st_mode)),duKiB=int(v.stdout.split()[0]),reconstructibleCompileCache=True);present.append(p)
  else:row['candidate']=False
  rows.append(row)
 lsof_results=[]
 for p in present:
  v=run(['/usr/sbin/lsof','-n','-P','+D',str(p)],8)
  lsof_results.append({'path':str(p),'exitCode':v.returncode,'stdout':v.stdout,'stderr':v.stderr,'noOpenHandlesReported':v.returncode==1 and not v.stdout.strip()})
  assert v.returncode in (0,1),v.stderr
 descriptor_text=repr(plistlib.loads(descriptor.read_bytes()));refs=[str(p)for p in present if str(p)in descriptor_text]
 assert not refs,refs
 assert lease.read_bytes()==lease_before
 result.update(status='READ_ONLY_QUALIFICATION_COMPLETE',sourceSHA=m.SOURCE_SHA,sourceFiles=436,fourPinsSHA256=sha(m.BASELINE),currentProductFiles=301,historicalProducts=histories,descriptorSHA256=sha(descriptor),appMembers=len(app_manifest['files']),knownCandidateRows=rows,lsof=lsof_results,totalObservedCandidateDuBytes=sum(x.get('duKiB',0)*1024 for x in rows),descriptorCandidatePathReferences=refs,finishedLeaseSHA256=hashlib.sha256(lease_before).hexdigest(),allInputBytesVerified=True,noExclusiveReclaimClaim=True,allCandidatesOnlyOriginal40468Paths=True)
except BaseException as e:
 result['error']=repr(e)
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=cmds;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
