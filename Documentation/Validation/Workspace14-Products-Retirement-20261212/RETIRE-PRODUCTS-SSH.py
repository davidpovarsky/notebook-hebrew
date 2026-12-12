# Exact original owned-retirement adaptation: 8a6f6268 custody + archived-product proof d952/0857/2d0a.
# Source-only template until actual peer binding. No test/build/runtime change.
import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,importlib.util,stat,plistlib,shutil,sys,re
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-torah-final-010da439');E=R/'retire-archived-workspace14-products-01';D=pathlib.Path('/Users/m1/caches/managed/derived/fddd7ec0c358609bbf733708')
assert os.getuid()==501 and not E.exists()
if os.getpgrp()!=os.getpid():os.setsid()
assert os.getpgrp()==os.getpid()
E.mkdir();start=time.monotonic()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,value):(E/name).write_text(json.dumps(value,indent=2)+'\n')
def timeout(sig,frame):raise TimeoutError('Bounded root-authorized original-owned cache Products retirement90s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(90)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'wholeSeconds':120,'pathsChanged':[],'deletionInvoked':False,'retiredPaths':[],'rootAuthorization':'Exact already-archived original Workspace14 Build/Products only; source591/raw/seven pins/finished lease and all other paths preserved','compilerInvoked':False,'GUIUsed':False}
locks=[];cmds=[]
def run(args,limit=10):
 left=90-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));cmds.append({'command':args,'returncode':p.returncode,'completedAt':utc()});return p
try:
 inputs={
  R/'native-workspace14-b0f404c-build-01/RESULT.json':'9643d8b6d8b11cc18c49318a3839e27e315d4aa1fc908bb04643811190ad949f',
  R/'native-workspace14-b0f404c-build-01/PHYSICAL-CLOSURE.json':'d0ca5f4be87677396c674544651552829e92c12ab5e3b116171b76c7b0745091',
  R/'native-workspace14-b0f404c-test-01/RESULT.json':'ec09d31644976d9729947d9311f228d713750b2dba4a1419efe001c6b2088ddb',
  R/'native-workspace14-b0f404c-test-01/PHYSICAL-CLOSURE.json':'4bf9b380f55e51ba6e400b615b50bf23165fbb79916256790cf7e8d40363d91b',
  R/'archive-workspace14-b0f404c-01/ARCHIVE-FINAL-VERIFIED.json':'d9527e603800ed12d2d3c70bfe5a6217617ea17e2f62852386206c656ec56f49',
  R/'archive-workspace14-b0f404c-01/ARCHIVE-PHYSICAL-CLOSURE.json':'2d0a5ff60448efd6768335de816ce97c65999aa858977b31ee67c135c1e3336f',
  R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json':'c43c7e4fbe5235c7e02d94e74cb7d9d397cd18627be00b998cff90c6d1ab4946',
  R/'archive-workspace14-b0f404c-01/PRODUCTS-RESTORED-FINAL-METADATA.json':'0857063cf7d8235e889547b584c3cefcdd5bba4aa24a0c4bd90bbb12424fc127',
  R/'archive-workspace14-b0f404c-01/PRODUCTS-ROOT-RESTORE-METADATA.json':'e511d9a774f00ad430cec9ca76c0347527022a03f0544be1ef1c9b3540e425b4',
  R/'native-workspace14-b0f404c/run_workspace14.py':'cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'}
 for p,h in inputs.items():assert sha(p)==h,p
 before_guard=os.statvfs('/System/Volumes/Data');assert before_guard.f_bavail*before_guard.f_frsize>=5*1024**3
 pressure=run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],3);assert pressure.returncode==0 and pressure.stdout.strip()=='1'
 vm=run(['/usr/bin/vm_stat'],3);assert vm.returncode==0
 page=int(re.search(r'page size of (\d+) bytes',vm.stdout).group(1));values={x.group(1):int(x.group(2)) for x in re.finditer(r'^([^:]+):\s+(\d+)\.',vm.stdout,re.M)}
 ram=sum(values.get(k,0) for k in ['Pages free','Pages inactive','Pages speculative'])*page;assert ram>=int(3.5*1024**3)
 result['freshReadAdmission']={'diskBytes':before_guard.f_bavail*before_guard.f_frsize,'availableRAMBytes':ram,'pressure':1,'diskFloorBytes':5*1024**3,'RAMFloorBytes':int(3.5*1024**3),'scope':'Only .25RAM/32MiB metadata and owner Products retirement; exact current peer binding is required below; original5GiB disk/3.5GiB RAM floors, ordinary margin and pressure retained'}
 for p in [R/'native-operation.lock',pathlib.Path('/Users/m1/.local/state/mac-storage/locks/d23e592e545e6b56021efaf3.workspace.lock'),pathlib.Path('/Users/m1/.local/state/mac-storage/locks/531d350288f23d256d9f2e49.packages.lock')]:
  assert p.is_file() and not p.is_symlink()
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(h)
 result['normalLocks']=[x.name for x in locks]
 result['peerJoin']=json.loads("{\"at\":\"2026-12-12T04:41:36Z\",\"ownerMessage\":\"msg-ba10c7c9f31a40689ebda3e4d3d031d3\",\"rootOwnerMessage\":\"msg-74e34707b1834b53b1e6596ecae4b38a\",\"p2Full\":\"7b93024acab0d681506be762a76979dae8751dcce37b2ae536b040514ff2726a\",\"p2FullAt\":\"2026-12-12T04:36:14Z\",\"p2HeavyAllocation\":0,\"p2TinyCeiling\":{\"RAMGiB\":0.25,\"NEWBytes\":16777216,\"phase\":\"exact ef97 read\",\"actualEntryNotYetReported\":true},\"own\":{\"RAMGiB\":0.25,\"NEWBytes\":33554432,\"workSeconds\":90,\"wholeSecondsIncludingClosure\":120},\"os\":{\"RAMGiB\":2.5,\"NEWGiB\":4},\"ordinary\":{\"RAMGiB\":0.5,\"NEWGiB\":0.5},\"originalDiskFloorGiB\":5,\"originalRAMFloorGiB\":3.5,\"noCompilerOrGUI\":true}")
 assert result['peerJoin']['p2Full']=='7b93024acab0d681506be762a76979dae8751dcce37b2ae536b040514ff2726a'
 assert (2.5+.5+.25+.25)==3.5 and (4+.5+32/1024+16/1024)<5
 save('ENTRY.json',dict(result,normalLocks=result['normalLocks'],at=utc(),phase='exact-archived-Products-retirement'))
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
 # Original archived filesystem equivalence is reused; its completed local
 # transport/restore scratch was explicitly retired by full2d0a. No new archive,
 # resolver, product build or test is performed here.
 restored=json.loads((R/'archive-workspace14-b0f404c-01/PRODUCTS-RESTORED-FINAL-METADATA.json').read_text())
 final=json.loads((R/'archive-workspace14-b0f404c-01/ARCHIVE-FINAL-VERIFIED.json').read_text())
 archive_full=json.loads((R/'archive-workspace14-b0f404c-01/ARCHIVE-PHYSICAL-CLOSURE.json').read_text())
 assert restored['entries']==products['entries'] and final['allComparedMetadataEqual'] and final['productsEntriesCompared']==517
 assert final['sourceSHA']==m.SOURCE_SHA=='b0f404cc318483f82bdd37d5e1dde0b2c30464f8'
 assert final['native14']=={'pass':14,'fail':0,'skip':0} and len(final['restoredFourSignatures'])==4
 assert all(x['exitCode']==0 for x in final['restoredFourSignatures'])
 assert archive_full['closed'] and archive_full['normalLocksReleased'] and archive_full['futureAllocation'] is None
 assert archive_full['originalProductsManifestUnchanged'] and not archive_full['sourceCacheAndSignedOriginalProductsDeleted']
 obj=next(x for x in final['archiveObjects'] if x['kind']=='products')
 side=next(x for x in final['archiveObjects'] if x['kind']=='rootmetadata')
 assert obj['sha256']=='139d2b5e91a27e1c7baf0e26d10e3d38d353a1547e4d2f5a83c14fb6fa0a8067' and obj['bytes']==92167463
 assert obj['remote']=='dev_archive_crypt:evidence/Notebook/b0f404c-Workspace14-5d1c1ec6/WORKSPACE14-B0F404C-PRODUCTS.zip'
 assert side['sha256']=='e511d9a774f00ad430cec9ca76c0347527022a03f0544be1ef1c9b3540e425b4'
 for x in [obj,side]:
  assert x['freshRestoreByteIdentical'] and x['put']['status']=='VERIFIED_OFFLOAD_OK' and x['get']['status']=='VERIFIED_RESTORE_OK'
  assert x['put']['sha256']==x['get']['sha256']==x['sha256'] and x['put']['bytes']==x['get']['bytes']==x['bytes']
 P=D/'Build/Products'
 assert P==pathlib.Path(products['root']) and P.is_dir() and not P.is_symlink() and P.resolve()==P
 assert D.resolve()==D and P.parent.resolve()==P.parent
 st=P.stat();identity=(st.st_dev,st.st_ino,st.st_uid,st.st_gid,stat.S_IMODE(st.st_mode),st.st_flags)
 assert st.st_uid==501 and st.st_gid==20 and stat.S_IMODE(st.st_mode)==products['entries']['.']['mode']
 allocated=run(['/usr/bin/du','-sk',str(P)],8);assert allocated.returncode==0,allocated.stderr
 ps=run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=,args='],8);assert ps.returncode==0
 holders=[line for line in ps.stdout.splitlines() if any(x in line for x in [str(D),str(R/'source')]) and int(line.split()[0])!=os.getpid()]
 assert not holders,holders
 live=run(['/usr/sbin/lsof','-n','-P','+D',str(P)],15)
 assert live.returncode==1 and not live.stdout.strip() and not live.stderr.strip(),(live.returncode,live.stdout,live.stderr)
 assert lease.read_bytes()==lease_before
 assert sha(m.BASELINE)==sha(m.PROJECT_LOCK)=='b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189'
 # Retain the actual generated descriptor outside the only deleted subtree.
 # This is evidence preservation, not creation of a substitute test descriptor.
 descriptor_bytes=descriptor.read_bytes()
 assert hashlib.sha256(descriptor_bytes).hexdigest()=='3796b778a7a63cc0cf1f173d1f45eb880778c105b65ce1654662d50539d448cb'
 (E/descriptor.name).write_bytes(descriptor_bytes)
 before=os.statvfs('/System/Volumes/Data');before_free=before.f_bavail*before.f_frsize
 intent={'at':utc(),'path':str(P),'identity':identity,'currentEntryCount':517,'logicalBytes':sum(v.get('bytes',0)for v in products['entries'].values()),'allocatedBytesByDu':int(allocated.stdout.split()[0])*1024,'lsofNoHolders':True,'processReferences':holders,'normalExclusiveLocks':result['normalLocks'],'archiveFinalSHA256':sha(R/'archive-workspace14-b0f404c-01/ARCHIVE-FINAL-VERIFIED.json'),'archivePhysicalSHA256':sha(R/'archive-workspace14-b0f404c-01/ARCHIVE-PHYSICAL-CLOSURE.json'),'currentAndArchivedFullFilesystemMetadataEqual':True,'originalFreshRestoreProofReused':True,'remoteObjects':[{'remote':x['remote'],'sha256':x['sha256'],'bytes':x['bytes']} for x in [obj,side]],'freeBytesBefore':before_free,'current24AndDisplayedLifetimeUseOtherSourceAndBuildRoots':True,'original14AlreadyAcceptedAndNoLocalRerunDependency':True,'noExclusiveReclaimClaim':True}
 save('DELETE-INTENT.json',intent)
 assert time.monotonic()-start<70,'Reserve original cleanup/closure time'
 fresh=P.stat();assert identity==(fresh.st_dev,fresh.st_ino,fresh.st_uid,fresh.st_gid,stat.S_IMODE(fresh.st_mode),fresh.st_flags) and P.resolve()==P and not P.is_symlink()
 result['deletionInvoked']=True
 shutil.rmtree(P)
 result['pathsChanged'].append(str(P));result['retiredPaths'].append(str(P))
 assert not P.exists() and not P.is_symlink()
 after=os.statvfs('/System/Volumes/Data');after_free=after.f_bavail*after.f_frsize
 source_after=m.verify_source();assert source_after['entryCount']==591 and not source_after['mismatches']
 assert sha(m.BASELINE)==sha(m.PROJECT_LOCK)=='b3540ae0d98c09b0cc0c2f7834e39271401e8c15879f9e83c021fe74947bd189'
 assert lease.read_bytes()==lease_before and sha(E/descriptor.name)==hashlib.sha256(descriptor_bytes).hexdigest()
 for p,h in inputs.items():assert sha(p)==h,p
 result.update(status='ARCHIVED_VERIFIED_WORKSPACE14_PRODUCTS_RETIRED',sourceSHA=m.SOURCE_SHA,sourceFiles=591,sevenPinsSHA256=sha(m.BASELINE),archivedProductsEntries=517,archivedProductMetadataSHA256=sha(R/'archive-workspace14-b0f404c-01/PRODUCTS-SOURCE-METADATA-v2.json'),descriptorSHA256=sha(E/descriptor.name),descriptorPreservedAt=str(E/descriptor.name),appMembers=len(app_manifest['files']),finishedLeaseSHA256=hashlib.sha256(lease_before).hexdigest(),allInputBytesVerified=True,protectedInputReceipts={str(p):h for p,h in inputs.items()},originalMetadataAndFourRestoredSignaturesQualified=True,currentProductsFullMetadataMatchedBeforeDeletion=True,sourceRawPinsAndLeaseUnchanged=True,otherDerivedPathsDeleted=False,freeBytesBefore=before_free,freeBytesImmediatelyAfter=after_free,observedGlobalFreeDelta=after_free-before_free,noPhysicalGainInferenceFromDu=True,noExclusiveReclaimClaim=True,deleteIntent=intent)

except BaseException as e:
 result['error']=repr(e)
finally:
 for h in reversed(locks):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=cmds;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
