import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,importlib.util,stat,plistlib,shutil
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');E=R/'closed-build03-compiler-cache-retirement-01';D=pathlib.Path('/Users/m1/caches/managed/derived/40468b72adab42877bc28607')
assert os.getuid()==501 and not E.exists()
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Bounded root-authorized original-owned cache retirement45s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'wholeSeconds':60,'pathsChanged':[],'deletionInvoked':False,'retiredPaths':[],'rootAuthorization':'Exact six qualified original40468 compiler paths only; source436/current301/historical903 preserved','compilerInvoked':False,'GUIUsed':False}
locks=[];cmds=[]
def run(args,limit=10):
 left=45-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));cmds.append({'command':args,'returncode':p.returncode,'completedAt':utc()});return p
try:
 Q=R/'closed-build03-compiler-cache-qualification-01'
 assert sha(Q/'RESULT.json')=='3a29b9ea5401af8719ee45c010e7571a742d6fdcfbcfe2346661ac77f994c175'
 assert sha(Q/'PHYSICAL-CLOSURE.json')=='6807b1ab0475784875bdf0d8953da15c2ad7d5a84edd88ae55e5233af4fecbcf'
 qualification=json.loads((Q/'RESULT.json').read_text())
 assert qualification['status']=='READ_ONLY_QUALIFICATION_COMPLETE' and qualification['allInputBytesVerified']
 qualified={x['path']:x for x in qualification['knownCandidateRows']}
 assert len(qualified)==6 and all(x['noOpenHandlesReported'] for x in qualification['lsof'])
 assert sha(R/'native-uikit4-diagnostic-build-03/PHYSICAL-CLOSURE.json')=='849eab8662457e3c0957f654b9479130db5aef7e7f854866508b27d6b2550df1'
 assert sha(R/'native-uikit4-diagnostic-build-03/RESULT.json')=='65bdec2ee237305ccb999a3338cd48c0b09382b9bfd8742fd635f734c96a1469'
 assert sha(R/'native-uikit4-automation01/run_uikit4.py')=='98332beb9c7230a11bcc5131ba555f378f4a0526434acadefe7ce013eac96b3e'
 for p in [R/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock')]:
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(h)
 result['normalLocks']=[x.name for x in locks]
 save('ENTRY.json',dict(result,normalLocks=result['normalLocks'],at=utc(),phase='exact-six-cache-retirement'))
 print(json.dumps({'event':'ENTRY','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'at':utc(),'path':str(E)}),flush=True)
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
   st=p.stat();q=qualified[str(p)]
   assert p.is_dir() and st.st_uid==q['UID']==501 and st.st_gid==q['GID']==20 and st.st_ino==q['inode'] and oct(stat.S_IMODE(st.st_mode))==q['mode']
   assert D.resolve()==D and p.resolve()==p and p.is_relative_to(D)
   v=run(['/usr/bin/du','-sk',str(p)],5);assert v.returncode==0,v.stderr
   row.update(UID=st.st_uid,GID=st.st_gid,inode=st.st_ino,mode=oct(stat.S_IMODE(st.st_mode)),duKiB=int(v.stdout.split()[0]),reconstructibleCompileCache=True);present.append(p)
  else:row['candidate']=False
  rows.append(row)
 lsof_results=[]
 for p in present:
  v=run(['/usr/sbin/lsof','-n','-P','+D',str(p)],8)
  lsof_results.append({'path':str(p),'exitCode':v.returncode,'stdout':v.stdout,'stderr':v.stderr,'noOpenHandlesReported':v.returncode==1 and not v.stdout.strip()})
  assert v.returncode==1 and not v.stdout.strip() and not v.stderr.strip(),(v.returncode,v.stdout,v.stderr)
 descriptor_text=repr(plistlib.loads(descriptor.read_bytes()));refs=[str(p)for p in present if str(p)in descriptor_text]
 assert not refs,refs
 assert lease.read_bytes()==lease_before
 assert len(present)==6 and set(map(str,present))==set(qualified)
 before=os.statvfs('/System/Volumes/Data');before_free=before.f_bavail*before.f_frsize
 save('DELETE-INTENT.json',{'at':utc(),'qualifiedResultSHA256':sha(Q/'RESULT.json'),'qualifiedPhysicalSHA256':sha(Q/'PHYSICAL-CLOSURE.json'),'exactCandidates':rows,'lsof':lsof_results,'normalExclusiveLocks':result['normalLocks'],'protectedSourceFiles':436,'protectedCurrentProducts':301,'protectedHistoricalProducts':903,'freeBytesBefore':before_free,'noExclusiveReclaimClaim':True})
 result['deletionInvoked']=True
 for p in present:
  q=qualified[str(p)];st=p.stat()
  assert p.is_dir() and not p.is_symlink() and p.resolve()==p and st.st_uid==q['UID'] and st.st_gid==q['GID'] and st.st_ino==q['inode'] and oct(stat.S_IMODE(st.st_mode))==q['mode']
  shutil.rmtree(p)
  assert not p.exists() and not p.is_symlink()
  result['retiredPaths'].append(str(p));result['pathsChanged'].append(str(p))
  save('RETIREMENT-PROGRESS.json',{'at':utc(),'retiredPaths':result['retiredPaths']})
 after=os.statvfs('/System/Volumes/Data');after_free=after.f_bavail*after.f_frsize
 source_after=m.verify_source();assert source_after['entryCount']==436 and not source_after['mismatches']
 assert sha(m.BASELINE)==qualification['fourPinsSHA256']
 assert m.bundle_manifest(D/'Build/Products')==products['files']
 for h in histories:
  hp=pathlib.Path(h['path']);assert sha(hp/'PRODUCTS-MANIFEST.json')==h['manifestSHA256']
  hm=json.loads((hp/'PRODUCTS-MANIFEST.json').read_text())
  for row in hm['files']:
   p=hp/'Products'/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==int(row['mode'],8) and sha(p)==row['sha256']
 assert sha(descriptor)==qualification['descriptorSHA256'] and lease.read_bytes()==lease_before
 result.update(freeBytesBefore=before_free,freeBytesImmediatelyAfter=after_free,observedGlobalFreeDelta=after_free-before_free,allSixAbsent=True,allProtectedBytesUnchanged=True,noPhysicalGainInferenceFromDu=True)
 result.update(status='EXACT_SIX_OWNED_COMPILER_CACHES_RETIRED',sourceSHA=m.SOURCE_SHA,sourceFiles=436,fourPinsSHA256=sha(m.BASELINE),currentProductFiles=301,historicalProducts=histories,descriptorSHA256=sha(descriptor),appMembers=len(app_manifest['files']),knownCandidateRows=rows,lsof=lsof_results,totalObservedCandidateDuBytes=sum(x.get('duKiB',0)*1024 for x in rows),descriptorCandidatePathReferences=refs,finishedLeaseSHA256=hashlib.sha256(lease_before).hexdigest(),allInputBytesVerified=True,noExclusiveReclaimClaim=True,allCandidatesOnlyOriginal40468Paths=True)
except BaseException as e:
 result['error']=repr(e)
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=cmds;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
