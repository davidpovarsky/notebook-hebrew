import pathlib,subprocess,os,sys,json,time,hashlib,stat,fcntl,datetime,signal,importlib.util,re,traceback
assert sys.platform=='darwin' and os.getuid()==501
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpid()==os.getpgrp()==os.getsid(0)
started=time.monotonic()
def alarm(n,f):raise TimeoutError('Owned device retirement105s work bound')
signal.signal(signal.SIGALRM,alarm);signal.alarm(105)
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6');OLD=R/'native-uikit4-diagnostic-test-01';ATT=R/'native-uikit4-diagnostic-attachments-01';E=R/'retire-closed-uikit4-2982-01';CONTROL=R/'native-uikit4-diagnostic-format02';BFT=R/'native-uikit4-diagnostic-build-02'
U='2982A12E-3932-4539-AD74-80827F789A42'
assert not E.exists();E.mkdir()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,j):(E/n).write_text(json.dumps(j,indent=2)+'\n')
def meta(a,t=15):
 p=subprocess.run(a,capture_output=True,text=True,timeout=t)
 if p.returncode:raise RuntimeError({'command':a,'exit':p.returncode,'stderr':p.stderr[:1000]})
 return p.stdout.strip()
def free():s=os.statvfs('/System/Volumes/Data');return s.f_bavail*s.f_frsize
result={'at':utc(),'controllerPID':os.getpid(),'privatePG':os.getpgrp(),'status':'FAILED','ownRAMGiB':.25,'ownNEWBytes':64*1024**2,'wholeSeconds':120,'targetUUID':U,'deviceDeleted':False,'noProductBuildOrNative':True,'source':'5e87016656bd9c9bd7e0825cd4ed1e0d576c3d1b','protocolDonorSHA256':'15ce1002d2391c168a56f0cce13c7c385b8461f93b7face1b013ea3c75e1e099','currentAdapterNotByteIdentical':True}
handles=[]
try:
 mem=int(meta(['/usr/sbin/sysctl','-n','hw.memsize']));pressure=int(meta(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
 pct=int(re.search(r'System-wide memory free percentage:\s*(\d+)%',meta(['/usr/bin/memory_pressure','-Q'])).group(1))
 heavy=[]
 for line in meta(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
  x=line.strip().split(None,3)
  if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-test','swift-frontend','swiftc','clang','xctest']:heavy.append(x)
 admission={'at':utc(),'freeBytes':free(),'requiredDiskBytes':int((2+.5+.0625)*1024**3),'availableRAMBytes':mem*pct//100,'requiredRAMBytes':int((2.5+.5+.25)*1024**3),'pressure':pressure,'unjoinedHeavy':heavy,'own':{'RAMGiB':.25,'NEWGiB':.0625},'joinedPeer':{'currentP2':'zero/unentered msg811a; warmFULLaccc','currentInspector':'zero/unentered msg5fb; FULL67ff'},'OS':{'RAMGiB':2.5,'diskGiB':2},'ordinary':{'RAMGiB':.5,'NEWGiB':.5},'noGUI':True}
 save('ADMISSION.json',admission);assert not heavy and pressure<4 and admission['freeBytes']>=admission['requiredDiskBytes'] and admission['availableRAMBytes']>=admission['requiredRAMBytes'],admission
 result['enteredAt']=utc();save('ENTRY.json',result)
 locks=[R/'native-operation.lock',*[pathlib.Path('/Users/m1/.local/state/mac-storage/locks')/n for n in ['f7bdb7b3b59d19a81d4d1cfe.workspace.lock','40468b72adab42877bc28607.lock','e4c21eb7ee12213e52f381db.packages.lock']]]
 for p in locks:
  assert p.is_file() and not p.is_symlink();h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 result['normalLocks']=[str(p)for p in locks]
 assert sha(OLD/'PHYSICAL-CLOSURE.json')=='b3ace790a913ca480e6750dac0f57b555c8f1e9072508239eaa8c110cbc4ec56'
 closed=json.loads((OLD/'PHYSICAL-CLOSURE.json').read_text());assert closed['closed'] and closed['nativeCasesExecuted']==4 and closed['ownedDevicePreservedShutdown']==U
 assert sha(ATT/'PHYSICAL-CLOSURE.json')=='a64e8d442f9516b42c5222d9110beae30e26613fa0cd74dae6e90acb3fdf7a3c'
 assert sha(OLD/'SIMULATOR-OWNERSHIP.json')=='f6be05d34ef8c080c80c26b6b6a2aa107cc258602f26f67d0fd54e8f2ea735c0'
 own=json.loads((OLD/'SIMULATOR-OWNERSHIP.json').read_text());assert own['udid']==U and own['rootAgentID']=='agent-be124d18093f4c47ba0bcb1781de807a' and own['workspaceRoot']==str(R) and own['sourceSHA']==result['source']
 prior=R/'native-uikit4-test-01';assert sha(prior/'SIMULATOR-OWNERSHIP.json')==own['previousOwnershipSHA256']=='bfab217b162aad02dfd06d84482810da56be0bf5e6de97d1b2c271ae237ae635'
 original_own=json.loads((prior/'SIMULATOR-OWNERSHIP.json').read_text())
 for field in ['udid','rootAgentID','workspaceRoot','name','runtime','deviceTypeIdentifier','creationProcessSHA256','creationClosureSHA256']:assert own[field]==original_own[field]
 assert sha(prior/'PHYSICAL-CLOSURE.json')==own['previousNativeFullSHA256']=='347f7ae6abcf400779a07c0769d6f36fc4883aac6d650c2a5c32ba26360f4bee'
 assert sha(OLD/'RESULT.json')=='9b2ba94957656380812dd697d91620dcae93d5468d4b7c8d630089976560ba02'
 assert sha(CONTROL/'run_uikit4.py')=='e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a'
 spec=importlib.util.spec_from_file_location('original_uikit_custody',CONTROL/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=E;m.PHASE='retire-owned-simulator';m.MANIFEST=json.loads((R/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json').read_text());env=m.original_environment()
 assert sha(BFT/'RESULT.json')=='6bd3fe8034871a2bdd7274ba899a9a676e8f1a7c8c7fa88dd887f0b713264f12'
 build=json.loads((BFT/'RESULT.json').read_text());app=pathlib.Path(build['app']);app_manifest=json.loads((BFT/'APP-BUNDLE-MANIFEST.json').read_text())
 assert sha(BFT/'APP-BUNDLE-MANIFEST.json')==build['appBundleManifestSHA256']=='7accc99601f439980a90d47c113e9858fcaab32a7b80026bc418d08307b1ecf1'
 products=pathlib.Path(build['plan']['derived'])/'Build/Products';records=m.bundle_manifest(products);save('CURRENT-PRODUCTS-BEFORE.json',records)
 assert len(records)==301
 def unchanged():
  source=m.verify_source();assert source['entryCount']==436 and not source['mismatches']
  assert m.bundle_manifest(products)==records and m.bundle_manifest(app)==app_manifest['files'] and len(app_manifest['files'])==131
  assert sha(build['descriptor']['path'])==build['descriptor']['sha256']=='511d9646acc26a29f5435ef3eb4fba0db622a6eac839e1b8a7be0de1adac01d5'
  assert sha(m.BASELINE)=='35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660'
  for name in ['historical-uikit3-accepted-49242','historical-uikit4-8a06-native01']:
   oldroot=R/name;preserved=json.loads((oldroot/'PRODUCTS-MANIFEST.json').read_text());assert len(preserved['files'])==301
   for row in preserved['files']:
    p=oldroot/'Products'/row['path'];assert p.is_file()and p.stat().st_size==row['bytes']and oct(stat.S_IMODE(p.stat().st_mode))==row['mode']and sha(p)==row['sha256']
 unchanged()
 def raw_snapshot():return {str(p.relative_to(R)):sha(p)for folder in [OLD,ATT]for p in sorted(folder.rglob('*'))if p.is_file()and not p.is_symlink()}
 rawbefore=raw_snapshot();assert len(rawbefore)==1853
 def devices():
  j=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=env,text=True,timeout=15))
  return [dict(row,runtime=rt)for rt,rows in j['devices'].items()for row in rows]
 inventory=devices();matching=[d for d in inventory if d['udid']==U];assert len(matching)==1;device=matching[0]
 assert device['state']=='Shutdown' and device['name']==own['name'] and device['runtime']==own['runtime'] and device['deviceTypeIdentifier']==own['deviceTypeIdentifier']
 path=pathlib.Path('/Users/m1/Library/Developer/CoreSimulator/Devices')/U
 assert path.is_dir()and not path.is_symlink()and path.stat().st_uid==501 and path.resolve()==path
 holders=subprocess.run(['/usr/sbin/lsof','-nP','-F','pfn','+D',str(path)],capture_output=True,text=True,timeout=15)
 assert holders.returncode==1 and not holders.stdout.strip()and not holders.stderr.strip(),{'rc':holders.returncode,'out':holders.stdout[:3000],'err':holders.stderr[:2000]}
 size=int(meta(['/usr/bin/du','-sk',str(path)]).split()[0])
 before=free();save('BEFORE.json',{'at':utc(),'device':device,'deviceDirectory':str(path),'deviceInode':path.stat().st_ino,'deviceUID':path.stat().st_uid,'logicalDuKiB':size,'freeDiskBytes':before,'noOpenHandles':True,'ownerSHA256':sha(OLD/'SIMULATOR-OWNERSHIP.json'),'fullSHA256':sha(OLD/'PHYSICAL-CLOSURE.json'),'rawFiles':rawbefore,'sourceFiles':436,'appMembers':131,'currentProductMembers':301,'historicalProductMembers':602,'archive':{'rawSHA256':'6f17bca67795d3b6e89004cdef06c63e0d1ec59ad90e4db8eb9d07d5d6b7208b','freshRestore':'GCP native-diagnostic-warm-forecast-01/ACTUAL-RAW-FRESH-RESTORE.json','files':1853,'bytes':58554654,'allBytesHashesModesExact':True,'recheckedOnGCP':True},'onlyAuthorizedUUID':U,'syntheticFixtureState':'Exact committed5e original in-memory SDKUIKitStore and four test methods; all raw/attachments retained, no external user-data store or unique saved fixture state in simulator.'})
 save('DELETE-INTENT.json',{'at':utc(),'command':['/usr/bin/xcrun','simctl','delete',U],'shutdownVerified':True,'noOpenHandles':True,'ownerReleased':True,'noFutureDeviceClaim':True,'rootExplicitAuthorization':'Root authorizes only closed2982 after b3ace/a64e plus exact raw archive/fresh restore; no new native/device retry; source/signedapp/descriptor/allProducts remain.'})
 assert time.monotonic()-started<40
 code,phase=m.run_owned(['/usr/bin/xcrun','simctl','delete',U],R,env,60,phase='simctl-delete-owned-2982')
 result['deleteExitCode']=code;result['originalOwnedPhaseClosure']=phase;assert code==0
 result['deviceDeleted']=True;after=free()
 inventory_after=devices();assert not any(d['udid']==U for d in inventory_after)and not os.path.lexists(path)
 unchanged();assert raw_snapshot()==rawbefore
 result.update(status='OWNED_SHUTDOWN_DEVICE_RETIRED',freeDiskBefore=before,freeDiskAfter=after,observedGlobalDeltaBytes=after-before,deltaIsExclusiveDeviceAttribution=False,logicalDuKiBBefore=size,exactUUIDAbsent=True,sourceFilesUnchanged=436,appMembersUnchanged=131,currentProductsUnchanged=301,historicalProductsUnchanged=602,originalRawFilesUnchanged=len(rawbefore),noForeignDeviceOrProductDeletion=True,sourceAndDescriptorAndLockUnchanged=True)
except BaseException as ex:
 result['error']=repr(ex);(E/'EXCEPTION.txt').write_text(traceback.format_exc())
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 result['endedAt']=utc();result['seconds']=time.monotonic()-started;save('RESULT.json',result);signal.alarm(0);print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json')}),flush=True)
sys.exit(0 if result['status']=='OWNED_SHUTDOWN_DEVICE_RETIRED'else 1)
