import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,importlib.util,stat,plistlib,shutil,sys,re
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439');E=R/'closed-workspace14-five-caches-retirement-01';D=pathlib.Path('/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708')
assert os.getuid()==501 and not E.exists()
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Bounded root-authorized original-owned cache retirement45s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'wholeSeconds':60,'pathsChanged':[],'deletionInvoked':False,'retiredPaths':[],'rootAuthorization':'Exact five qualified original fddd compiler/index paths outside Build only; source591/all517 Products/raw/seven pins preserved','compilerInvoked':False,'GUIUsed':False}
locks=[];cmds=[]
def run(args,limit=10):
 left=45-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));cmds.append({'command':args,'returncode':p.returncode,'completedAt':utc()});return p
try:
 qualified=json.loads("{\"/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/CompilationCache.noindex\":{\"UID\":501,\"GID\":20,\"inode\":149284675,\"device\":16777232,\"mode\":\"0o750\",\"flags\":0},\"/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/Index.noindex\":{\"UID\":501,\"GID\":20,\"inode\":149285757,\"device\":16777232,\"mode\":\"0o750\",\"flags\":0},\"/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/ModuleCache.noindex\":{\"UID\":501,\"GID\":20,\"inode\":149284673,\"device\":16777232,\"mode\":\"0o755\",\"flags\":0},\"/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/SDKExplicitPrecompiledModules\":{\"UID\":501,\"GID\":20,\"inode\":149284689,\"device\":16777232,\"mode\":\"0o755\",\"flags\":0},\"/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708/SDKStatCaches.noindex\":{\"UID\":501,\"GID\":20,\"inode\":149284690,\"device\":16777232,\"mode\":\"0o755\",\"flags\":0}}")
 assert len(qualified)==5
 inputs={
  R/'native-workspace14-b0f404c-build-01/RESULT.json':'9643d8b6d8b11cc18c49318a3839e27e315d4aa1fc908bb04643811190ad949f',
  R/'native-workspace14-b0f404c-build-01/PHYSICAL-CLOSURE.json':'d0ca5f4be87677396c674544651552829e92c12ab5e3b116171b76c7b0745091',
  R/'native-workspace14-b0f404c-test-01/RESULT.json':'ec09d31644976d9729947d9311f228d713750b2dba4a1419efe001c6b2088ddb',
  R/'native-workspace14-b0f404c-test-01/PHYSICAL-CLOSURE.json':'4bf9b380f55e51ba6e400b615b50bf23165fbb79916256790cf7e8d40363d91b',
  R/'archive-workspace14-b0f404c-01/ARCHIVE-FINAL-VERIFIED.json':'d9527e603800ed12d2d3c70bfe5a6217617ea17e2f62852386206c656ec56f49',
  R/'archive-workspace14-b0f404c-01/ARCHIVE-PHYSICAL-CLOSURE.json':'2d0a5ff60448efd6768335de816ce97c65999aa858977b31ee67c135c1e3336f',
  R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json':'c43c7e4fbe5235c7e02d94e74cb7d9d397cd18627be00b998cff90c6d1ab4946',
  R/'native-workspace14-b0f404c/run_workspace14.py':'cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'}
 for p,h in inputs.items():assert sha(p)==h,p
 before_guard=os.statvfs('/System/Volumes/Data');assert before_guard.f_bavail*before_guard.f_frsize>=5*1024**3
 pressure=run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],3);assert pressure.returncode==0 and pressure.stdout.strip()=='1'
 vm=run(['/usr/bin/vm_stat'],3);assert vm.returncode==0
 page=int(re.search(r'page size of (\d+) bytes',vm.stdout).group(1));values={x.group(1):int(x.group(2)) for x in re.finditer(r'^([^:]+):\s+(\d+)\.',vm.stdout,re.M)}
 ram=sum(values.get(k,0) for k in ['Pages free','Pages inactive','Pages speculative'])*page;assert ram>=int(3.5*1024**3)
 result['freshReadAdmission']={'diskBytes':before_guard.f_bavail*before_guard.f_frsize,'availableRAMBytes':ram,'pressure':1,'diskFloorBytes':5*1024**3,'RAMFloorBytes':int(3.5*1024**3),'scope':'Only .25RAM/32MiB metadata and owner cache retirement; editor full9489/cb10 returned; P2 PRIVATE02 fullc2c84/provider82268 returned; d14 Host preentry RAM refusal and root current0; no compiler/GUI; ordinary margin preserved'}
 for p in [R/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/d23e592e545e6b56021efaf3.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/531d350288f23d256d9f2e49.packages.lock')]:
  assert p.is_file() and not p.is_symlink()
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(h)
 result['normalLocks']=[x.name for x in locks]
 save('ENTRY.json',dict(result,normalLocks=result['normalLocks'],at=utc(),phase='exact-five-cache-retirement'))
 print(json.dumps({'event':'ENTRY','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'at':utc(),'path':str(E)}),flush=True)
 lease=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/fddd7ec0c358609bbf733708.json');lease_before=lease.read_bytes();lj=json.loads(lease_before)
 prior_full=json.loads((R/'native-workspace14-b0f404c-test-01/PHYSICAL-CLOSURE.json').read_text())
 assert lj==prior_full['managedLease'] and lj['state']=='finished' and lj['exit_code']==0 and pathlib.Path(lj['derived'])==D
 spec=importlib.util.spec_from_file_location('original_workspace14',R/'native-workspace14-b0f404c/run_workspace14.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE='test';m.EV=E;m.MANIFEST=json.loads((m.CONTROL/'SOURCE-MANIFEST-b0f404c.json').read_text());env=m.original_environment()
 source=m.verify_source();assert source['entryCount']==591 and not source['mismatches']
 bft=json.loads((R/'native-workspace14-b0f404c-build-01/RESULT.json').read_text());plan=bft['plan'];assert pathlib.Path(plan['derived'])==D
 app,descriptor,app_manifest=m.test_host_admission(plan,bft,R/'native-workspace14-b0f404c-build-01',env)
 deep=run(['/usr/bin/codesign','--verify','--deep','--strict',str(app)],10);assert deep.returncode==0,deep.stderr
 collector=pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/archive-producer20-out-01/original-metadata-contract-reader.py')
 assert sha(collector)=='aa8fdf782bff43f51951d39bf5d23b57435e36639f21739e6c2e84109dcf0995'
 cspec=importlib.util.spec_from_file_location('original_metadata_contract',collector);cm=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(cm)
 products=json.loads((R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json').read_text());assert len(products['entries'])==517 and products['root']==str(D/'Build/Products')
 current_products=cm.collect(D/'Build/Products');assert current_products['entries']==products['entries'];save('PROTECTED-PRODUCTS-BEFORE.json',current_products)
 names=['SDKExplicitPrecompiledModules','Index.noindex','ModuleCache.noindex','SDKStatCaches.noindex','CompilationCache.noindex']
 rows=[];present=[]
 for name in names:
  p=D/name;row={'path':str(p),'exists':p.exists(),'symlink':p.is_symlink(),'deleted':False}
  if p.exists() and not p.is_symlink():
   st=p.stat();q=qualified[str(p)]
   assert p.is_dir() and st.st_uid==q['UID']==501 and st.st_gid==q['GID']==20 and st.st_ino==q['inode'] and oct(stat.S_IMODE(st.st_mode))==q['mode'] and st.st_dev==q['device'] and st.st_flags==q['flags']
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
 assert len(present)==5 and set(map(str,present))==set(qualified)
 before=os.statvfs('/System/Volumes/Data');before_free=before.f_bavail*before.f_frsize
 save('DELETE-INTENT.json',{'at':utc(),'qualifiedResultSHA256':'20d7a69b926531c772995ca690effc7e2e95afa5097e03c37ed58a243a49cd51','qualifiedPhysicalSHA256':'e5498cf6abe93b3f1ff79a3df954d6be911443aa0e4aff3c3b0ec60886fed11a','exactCandidates':rows,'lsof':lsof_results,'normalExclusiveLocks':result['normalLocks'],'protectedSourceFiles':591,'protectedCurrentProductsEntries':517,'productMetadataSHA256':'c43c7e4fbe5235c7e02d94e74cb7d9d397cd18627be00b998cff90c6d1ab4946','freeBytesBefore':before_free,'noExclusiveReclaimClaim':True})
 result['deletionInvoked']=True
 for p in present:
  q=qualified[str(p)];st=p.stat()
  assert p.is_dir() and not p.is_symlink() and p.resolve()==p and st.st_uid==q['UID'] and st.st_gid==q['GID'] and st.st_ino==q['inode'] and oct(stat.S_IMODE(st.st_mode))==q['mode'] and st.st_dev==q['device'] and st.st_flags==q['flags']
  shutil.rmtree(p)
  assert not p.exists() and not p.is_symlink()
  result['retiredPaths'].append(str(p));result['pathsChanged'].append(str(p))
  save('RETIREMENT-PROGRESS.json',{'at':utc(),'retiredPaths':result['retiredPaths']})
 after=os.statvfs('/System/Volumes/Data');after_free=after.f_bavail*after.f_frsize
 source_after=m.verify_source();assert source_after['entryCount']==591 and not source_after['mismatches']
 assert sha(m.BASELINE)==sha(m.PROJECT_LOCK)=='b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189'
 current_after=cm.collect(D/'Build/Products');assert current_after['entries']==products['entries'];save('PROTECTED-PRODUCTS-AFTER.json',current_after)
 assert sha(descriptor)=='3796b778a7a63cc0cf1f173d1f45eb880778c105b65ce1654662d50539d448cb' and lease.read_bytes()==lease_before
 for p,h in inputs.items():assert sha(p)==h,p
 result.update(freeBytesBefore=before_free,freeBytesImmediatelyAfter=after_free,observedGlobalFreeDelta=after_free-before_free,allFiveAbsent=True,allProtectedBytesUnchanged=True,noPhysicalGainInferenceFromDu=True)
 result.update(status='EXACT_FIVE_OWNED_COMPILER_CACHES_RETIRED',sourceSHA=m.SOURCE_SHA,sourceFiles=591,sevenPinsSHA256=sha(m.BASELINE),protectedProductsEntries=517,protectedProductsMetadataSHA256=sha(R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json'),descriptorSHA256=sha(descriptor),appMembers=len(app_manifest['files']),knownCandidateRows=rows,lsof=lsof_results,totalObservedCandidateDuBytes=sum(x.get('duKiB',0)*1024 for x in rows),descriptorCandidatePathReferences=refs,finishedLeaseSHA256=hashlib.sha256(lease_before).hexdigest(),allInputBytesVerified=True,noExclusiveReclaimClaim=True,allCandidatesOnlyOriginalFdddPaths=True,protectedInputReceipts={str(p):h for p,h in inputs.items()})

except BaseException as e:
 result['error']=repr(e)
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=cmds;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
