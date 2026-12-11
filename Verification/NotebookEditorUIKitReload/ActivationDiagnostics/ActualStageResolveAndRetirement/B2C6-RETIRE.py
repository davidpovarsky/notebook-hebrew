import pathlib,subprocess,os,sys,json,time,hashlib,stat,fcntl,datetime,signal,importlib.util,re,traceback
assert sys.platform=='darwin' and os.getuid()==501
if os.getsid(0)!=os.getpid():os.setsid()
assert os.getpid()==os.getpgrp()==os.getsid(0)
started=time.monotonic()
def alarm(n,f):raise TimeoutError('Owned device retirement105s work bound')
signal.signal(signal.SIGALRM,alarm);signal.alarm(105)
R=pathlib.Path('/Users/m1/builds/hanlin-reviewed-mediab318-5d1c1ec6');S=pathlib.Path('/Users/m1/builds/notebook-hanlin-appb318-5d1c1ec6');OLD=R/'original59-native-mac1-06';E=R/'retire-closed-native06-b2c6-01'
U='B2C6B650-63D7-42D3-AA7C-BE48F569AD58';UP='2982A12E-3932-4539-AD74-80827F789A42'
assert not E.exists();E.mkdir()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,j):(E/n).write_text(json.dumps(j,indent=2)+'\n')
def meta(a,t=15):
 p=subprocess.run(a,capture_output=True,text=True,timeout=t)
 if p.returncode:raise RuntimeError({'command':a,'exit':p.returncode,'stderr':p.stderr[:1000]})
 return p.stdout.strip()
def free():s=os.statvfs('/System/Volumes/Data');return s.f_bavail*s.f_frsize
result={'at':utc(),'controllerPID':os.getpid(),'privatePG':os.getpgrp(),'status':'FAILED','ownRAMGiB':.25,'ownNEWBytes':64*1024**2,'wholeSeconds':120,'targetUUID':U,'deviceDeleted':False,'noProductBuildOrNative':True,'source':'b3184a0beeb9af105ab4f574cb175165d9bf9e92'}
handles=[]
try:
 mem=int(meta(['/usr/sbin/sysctl','-n','hw.memsize']));pressure=int(meta(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
 pct=int(re.search(r'System-wide memory free percentage:\s*(\d+)%',meta(['/usr/bin/memory_pressure','-Q'])).group(1))
 heavy=[]
 for line in meta(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
  x=line.strip().split(None,3)
  if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-test','swift-frontend','swiftc','clang','xctest']:heavy.append(x)
 admission={'at':utc(),'freeBytes':free(),'requiredDiskBytes':int((2+.5+.0625+.0625)*1024**3),'availableRAMBytes':mem*pct//100,'requiredRAMBytes':int((2.5+.5+.25+.25)*1024**3),'pressure':pressure,'unjoinedHeavy':heavy,'own':{'RAMGiB':.25,'NEWGiB':.0625},'joinedPeer':{'owner':'Inspector finite closed producer cache assessment/retirement','RAMGiB':.25,'NEWGiB':.0625},'OS':{'RAMGiB':2.5,'diskGiB':2},'ordinary':{'RAMGiB':.5,'NEWGiB':.5},'noGUI':True}
 save('ADMISSION.json',admission);assert not heavy and pressure<4 and admission['freeBytes']>=admission['requiredDiskBytes'] and admission['availableRAMBytes']>=admission['requiredRAMBytes'],admission
 result['enteredAt']=utc();save('ENTRY.json',result)
 locks=[R/'operation.lock',S/'operation.lock',*[pathlib.Path('/Users/m1/.local/state/mac-storage/locks')/n for n in ['d31d589ce47bdf6e89138469.workspace.lock','35bc46f414164281a2585ee3.lock','384e31e70e439aa2cde56b91.packages.lock']]]
 for p in locks:
  assert p.is_file() and not p.is_symlink();h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 result['normalLocks']=[str(p)for p in locks]
 assert sha(OLD/'PHYSICAL-INDEPENDENT-01.json')=='c321c0fe570dbdd77d64ae69371dcf6a8eb5476fbad45f1d4dcc0601f0b0b961'
 closed=json.loads((OLD/'PHYSICAL-INDEPENDENT-01.json').read_text());assert closed['closed'] and closed['nativeCasesExecuted']==0 and closed['ownedSimulator']['uuid']==U
 assert sha(OLD/'OWNED-SIMULATOR.json')=='79cf2c297f200064e47de7a24779c10bbb87667f04b0a25c6d3098644f659350'
 own=json.loads((OLD/'OWNED-SIMULATOR.json').read_text());assert own['uuid']==U and own['ownerAgent']=='agent-be124d18093f4c47ba0bcb1781de807a' and own['createdByThisRun'] and own['sourceSHA']==result['source']
 assert sha(OLD/'RESULT-create-simulator.json')==own['creationReceiptSHA256']=='5f424b2e4cddb419b7adc9acec2a62c2ceb38533d548c30cf273d952f74b7464'
 assert sha(OLD/'RESULT.json')=='e43ea4ae36abd843825fa5d85e4c6db864691a999059549028e4907b24ce3a71'
 manifestp=R/'inputs/B318-NATIVE59-SOURCE.json';assert sha(manifestp)=='8ef220bc4ce8d0659a8eb2f3c44f44fb95728175b4a5df3e4ff42c096ab94865';manifest=json.loads(manifestp.read_text())
 products=json.loads((OLD/'PRODUCTS-FULL-BEFORE.json').read_text())
 choices=[products]if isinstance(products,list)else[v for v in products.values()if isinstance(v,list)and v and all(isinstance(x,dict)and'path'in x and'kind'in x for x in v)]
 assert len(choices)==1;records=choices[0];assert len(records)==267
 descriptor=pathlib.Path('/Users/m1/caches/managed/derived/35bc46f414164281a2585ee3/Build/Products/HanlinReviewedMediaPolicyNativeHost_iphonesimulator27.0-arm64.xctestrun')
 lock=R/'native-original59/HanlinReviewedMediaPolicyNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
 def unchanged():
  bad=[]
  for row in manifest['files']:
   p=R/'source'/row['path']
   if not p.is_file()or sha(p)!=row['sha256']or stat.S_IMODE(p.stat().st_mode)!=row['permissionMode']:bad.append(row['path'])
  for row in records:
   p=pathlib.Path(row['path'])
   ok=(p.is_file()and sha(p)==row['sha256']and stat.S_IMODE(p.stat().st_mode)==row['mode'])if row['kind']=='file'else(p.is_symlink()and os.readlink(p)==row['target'])
   if not ok:bad.append(row['path'])
  assert not bad,bad
  assert sha(descriptor)=='294eec253be1b2b15d1e1e03067a88b94e024f2e25e4300821e7361d51d162fb'
  assert sha(lock)=='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
 unchanged()
 rawbefore={str(p.relative_to(OLD)):sha(p)for p in sorted(OLD.rglob('*'))if p.is_file()and not p.is_symlink()}
 env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer')
 def devices():
  j=json.loads(subprocess.check_output(['/usr/bin/xcrun','simctl','list','devices','-j'],env=env,text=True,timeout=15))
  return [dict(row,runtime=rt)for rt,rows in j['devices'].items()for row in rows]
 inventory=devices();matching=[d for d in inventory if d['udid']==U];assert len(matching)==1;device=matching[0]
 assert device['state']=='Shutdown' and device['name']==own['name'] and device['runtime']==own['runtime'] and device['deviceTypeIdentifier']==own['deviceType']
 path=pathlib.Path('/Users/m1/Library/Developer/CoreSimulator/Devices')/U
 assert path.is_dir()and not path.is_symlink()and path.stat().st_uid==501 and path.resolve()==path
 current=[d for d in inventory if d['udid']==UP];assert len(current)==1 and current[0]['state']=='Shutdown'
 holders=subprocess.run(['/usr/sbin/lsof','-nP','-F','pfn','+D',str(path)],capture_output=True,text=True,timeout=15)
 assert holders.returncode==1 and not holders.stdout.strip()and not holders.stderr.strip(),{'rc':holders.returncode,'out':holders.stdout[:3000],'err':holders.stderr[:2000]}
 size=int(meta(['/usr/bin/du','-sk',str(path)]).split()[0])
 spec=importlib.util.spec_from_file_location('original_uikit_custody',pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/native-uikit4-diagnostic/run_uikit4.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.EV=E;m.PHASE='retire-owned-simulator'
 assert sha(m.__file__)=='6fd1f74ed5a78111368e8f1d8d15ebb58bf5f98a951faf5f4e1142b55c8a85ff'
 before=free();save('BEFORE.json',{'at':utc(),'device':device,'deviceDirectory':str(path),'deviceInode':path.stat().st_ino,'deviceUID':path.stat().st_uid,'logicalDuKiB':size,'freeDiskBytes':before,'currentUIKit4':current[0],'noOpenHandles':True,'ownerSHA256':sha(OLD/'OWNED-SIMULATOR.json'),'fullSHA256':sha(OLD/'PHYSICAL-INDEPENDENT-01.json'),'rawFiles':rawbefore,'sourceFiles':len(manifest['files']),'appMembers':len(records),'archive':{'gitCommit':'91413d591fda3010408d85aa0fa6197f42c49cd2','rawSHA256':'b175a69df0775a20aa2dbf02daa47e5214b02a80f8b72aefd876f1ae2d9a49d9','freshRestoreSHA256':'adcf807417e648ecc6602ded78e9aa5dc55634b6387bfb35f5eb93c1358b8a7a','recheckedOnGCP':True},'onlyAuthorizedUUID':U})
 save('DELETE-INTENT.json',{'at':utc(),'command':['/usr/bin/xcrun','simctl','delete',U],'shutdownVerified':True,'noOpenHandles':True,'ownerReleased':True,'noFutureMac1Native06Claim':True,'rootExplicitAuthorization':'Root authorized exact B2C6 retirement after c321/raw91413/Shutdown/noholders; native09 is solely UI on Mac2; UIKit2982/mounted14/Products excluded.'})
 assert time.monotonic()-started<40
 code,phase=m.run_owned(['/usr/bin/xcrun','simctl','delete',U],R,env,60,phase='simctl-delete-owned-b2c6')
 result['deleteExitCode']=code;result['originalOwnedPhaseClosure']=phase;assert code==0
 result['deviceDeleted']=True;after=free()
 inventory_after=devices();assert not any(d['udid']==U for d in inventory_after)and not os.path.lexists(path)
 current_after=[d for d in inventory_after if d['udid']==UP];assert len(current_after)==1 and current_after[0]['state']=='Shutdown'and current_after[0]['name']==current[0]['name']
 unchanged();assert {str(p.relative_to(OLD)):sha(p)for p in sorted(OLD.rglob('*'))if p.is_file()and not p.is_symlink()}==rawbefore
 result.update(status='OWNED_SHUTDOWN_DEVICE_RETIRED',freeDiskBefore=before,freeDiskAfter=after,observedGlobalDeltaBytes=after-before,deltaIsExclusiveDeviceAttribution=False,logicalDuKiBBefore=size,exactUUIDAbsent=True,currentUIKit4Retained=UP,sourceFilesUnchanged=len(manifest['files']),appMembersUnchanged=len(records),originalRawFilesUnchanged=len(rawbefore),noForeignDeviceOrProductDeletion=True,sourceAndDescriptorAndLockUnchanged=True)
except BaseException as ex:
 result['error']=repr(ex);(E/'EXCEPTION.txt').write_text(traceback.format_exc())
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 result['endedAt']=utc();result['seconds']=time.monotonic()-started;save('RESULT.json',result);signal.alarm(0);print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json')}),flush=True)
sys.exit(0 if result['status']=='OWNED_SHUTDOWN_DEVICE_RETIRED'else 1)
