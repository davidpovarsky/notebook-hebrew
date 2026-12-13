from pathlib import Path,PurePosixPath
import os,sys,json,hashlib,tarfile,subprocess,shutil,time,fcntl,importlib.util,traceback
sys.dont_write_bytecode=True
ROOT=Path('/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c')
OUT=Path('/Users/m1/sentinelx/uploads/NOTEBOOK-MOUNTED14-13DC-A84-3EBED39C/stage02')
R=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');SDK=R/'Vendor/HanlinSDK'
ARCHIVE=OUT.parent/'source466-originalhelpers6.tar.gz'
helper=R/'original-control-f871/run_union10_native_host.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(helper)=='f8714617ac9e4a61a58756ec0be7191b254c72afbe2f6f1cac3a7ccce793eb68'
sp=importlib.util.spec_from_file_location('original_custody',helper);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
start=time.monotonic();E=ROOT/'source-stage02';lock=sdklock=None
result={'schema':1,'phase':'mounted14-original-source-stage-prepare','state':'NOT_ENTERED','sourceSHA':'a84def779c90a5d6f1009c2e44ef8959e2757a15','sdkSHA':'13dcbbf42c4d30126716c17632b8866a6dc2ccee','startedAt':m.utc(),'identity':m.process_identity(os.getpid()),'AppleBuild':'NOT_RUN','native14':'NOT_RUN','native59':'NOT_RUN','ownRAMGiB':.25,'ownNewGiB':.05,'wholeWorkSeconds':90,'sourceGeneratorCommandSeconds':25}
def save(p,v):p.write_text(json.dumps(v,indent=2)+chr(10))
try:
 assert os.getuid()==501 and subprocess.check_output(['hostname'],text=True).strip()=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
 assert not ROOT.exists() and ARCHIVE.stat().st_size==2908645 and sha(ARCHIVE)=='2651a3d1c8e3b114898cb0a424dbd1fa82d40b3ed37f1726a725f1ae1f37c470'
 raw=subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,rss=,comm='],text=True,timeout=10);rows={}
 for line in raw.splitlines():
  a=line.strip().split(None,4)
  if len(a)==5:
   pid,ppid,pgid,rss=map(int,a[:4]);rows[pid]={'pid':pid,'ppid':ppid,'pgid':pgid,'rssKiB':rss,'command':a[4]}
 heavy={p:r for p,r in rows.items() if Path(r['command']).name in {'xcodebuild','swift-test','swift-frontend','clang','xctest'}}
 top=[]
 for pid,r in heavy.items():
  seen=set();ancestor=r['ppid'];covered=False
  while ancestor in rows and ancestor not in seen:
   if ancestor in heavy:covered=True;break
   seen.add(ancestor);ancestor=rows[ancestor]['ppid']
  if not covered:top.append(r)
 joined=[];unknown=[]
 for r in top:
  cp=subprocess.run(['/usr/sbin/lsof','-a','-p',str(r['pid']),'-d','cwd','-Fn'],capture_output=True,text=True,timeout=5)
  cwd=[s[1:] for s in cp.stdout.splitlines() if s.startswith('n')]
  ident=m.process_identity(r['pid'])
  if ident is None:continue
  if len(cwd)==1 and cwd[0].startswith('/Users/m1/builds/sqc'):joined.append({'identity':ident,'workspace':cwd[0],'observedRSSKiB':r['rssKiB'],'forecastRAMGiB':2.5})
  else:unknown.append({'identity':ident,'cwd':cwd})
 assert not unknown,{'unboundHeavyRoots':unknown}
 memory=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
 peer_ram=1+2.5*max(1,len(joined));need_ram=int((.25+2.5+peer_ram)*1024**3);need_disk=int((.05+4+4)*1024**3)
 result['admission']={'at':m.utc(),'memory':memory,'freeDiskBytes':free,'requiredRAMBytes':need_ram,'requiredDiskBytes':need_disk,'peerRAMGiB':peer_ram,'peerNewGiB':4,'osRAMGiB':2.5,'osDiskGiB':4,'joinedPeerRoots':joined,'basis':'Source only .25RAM/.05NEW. SQC2.5RAM per actual family with minimumone, SQC3NEW, ordinary.5/.5 and Lilach.5/.5 retained. Root f56 preboot Otz correction affects only historical future6NEW. No native59 build is active.'}
 assert memory['pressureLevel']<4 and memory['availableEstimateBytes']>=need_ram and free>=need_disk,result['admission']
 assert not Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6/original59-build-01').exists()
 sdklock=(R/'operation.lock').open('rb');fcntl.flock(sdklock,fcntl.LOCK_SH|fcntl.LOCK_NB)
 assert sha(R/'union-profile-13dc-v3-01/source-inputs/HanlinSDK13DC.lock.json')=='a8d121e6433b11f220aa82d55b3702c72eea4f836cb0041590ce4ad14e74e4be'
 assert sha(SDK/'.hanlin-sdk/installation.json')=='ec423f7e3fac45a505b261b6bea5fa0b9909c638881f10341de31df9fb6fcdc4'
 os.umask(0o022);ROOT.mkdir(mode=0o755);E.mkdir(mode=0o755)
 lock=(ROOT/'source-stage-operation.lock').open('x');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 save(E/'ENTRY.json',result);shutil.copy2(__file__,E/'CONTROLLER.py')
 with tarfile.open(ARCHIVE,'r:gz') as z:
  members=z.getmembers();assert len(members)==475 and len({x.name for x in members})==475
  assert len({x.name.casefold() for x in members})==475
  for x in members:assert x.isfile() and not PurePosixPath(x.name).is_absolute() and '..' not in PurePosixPath(x.name).parts
  pb=z.extractfile('PACKET.json').read();assert hashlib.sha256(pb).hexdigest()=='911b9246224b40275ef1b50edb8e8a3e7e8a27b87af64dac4ab8e710591310d6'
  packet=json.loads(pb);assert packet['sourceSHA']==result['sourceSHA'] and packet['sourceInputs']==466 and len(packet['files'])==474
  for row in packet['files']:
   x=z.getmember(row['path']);b=z.extractfile(x).read()
   assert x.mode==row['mode'] and len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
   p=ROOT/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(b)
   p.chmod(row['mode']);assert sha(p)==row['sha256'] and p.stat().st_mode&0o777==row['mode']
  (ROOT/'PACKET.json').write_bytes(pb)
 assert sha(ROOT/'SOURCE-MANIFEST.json')=='9eabcbc11b6d9d0c0728dfcc3684fab198b295bbba6f089ba4795cf61124420d'
 selected=R/'union-profile-13dc-v3-01/SELECTED-SOURCE-736.json'
 assert sha(selected)=='c2701b9f0f54aad51554be159bc7e1583d80f9e37963f7b8c2569af9fee472c6'
 shutil.copy2(selected,ROOT/'SELECTED-SOURCE-736.json');(ROOT/'SELECTED-SOURCE-736.json').chmod(0o644)
 sdk_rows=json.loads(selected.read_text());assert sdk_rows['revision']==result['sdkSHA'] and len(sdk_rows['records'])==736
 def verify_sources():
  for row in packet['files']:
   p=ROOT/row['path'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'] and p.stat().st_mode&0o777==row['mode'],row['path']
  for row in sdk_rows['records']:
   p=SDK/row['path'];assert p.is_file() and not p.is_symlink() and sha(p)==row['sha256'] and p.stat().st_mode&0o777==row['mode'],row['path']
 verify_sources()
 prepare=ROOT/'source/Verification/NotebookMountedMiniAppsNativeHost/prepare.py'
 assert sha(prepare)=='37d559478ebe6d2bca4b43b959e20cf1723e4af26d9579c697bc31243bdc72f5'
 output=ROOT/'source/Verification/NotebookCurrentMountedMiniApps13DCV3'
 command=['/opt/homebrew/bin/python3.12','-B',str(prepare),'--sdk-root',str(SDK),'--sdk-lock',str(R/'union-profile-13dc-v3-01/source-inputs/HanlinSDK13DC.lock.json'),'--hanlin-source',str(ROOT/'original-helpers13dc'),'--resolved-lock',str(ROOT/'APP20-Package.resolved'),'--output',str(output)]
 m.EV=E;m.PHASE='mounted14-source-prepare';m.WHOLE_DEADLINE=start+90
 rc,closed=m.run_owned(command,ROOT/'source',dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=25,phase='original-source-generator')
 result.update(command=command,exitCode=rc,generatorOwnedClosure=closed);assert rc==0 and closed
 verify_sources()
 generated=[{'path':str(p.relative_to(output)),'bytes':p.stat().st_size,'sha256':sha(p),'mode':oct(p.stat().st_mode&0o777)} for p in sorted(output.rglob('*')) if p.is_file()]
 assert len(generated)==5
 assert sha(output/'EXPECTED.json')=='c05a256253b91885467869fd64e838303f244b25ad3b5d73d3eeb7a4136141af'
 assert sha(output/'NotebookMountedMiniAppsNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved')=='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
 new_bytes=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())+ARCHIVE.stat().st_size
 assert new_bytes<int(.05*1024**3) and time.monotonic()-start<90
 result.update(state='SOURCE_STAGE_AND_ORIGINAL_PREPARE_PASS',sourceInputs=466,helpers=6,selectedSDKInputs=736,sourceAndSDKUnchanged=True,generatedFiles=generated,measuredRetainedBytesIncludingUpload=new_bytes,native59Prerequisite='NOT_YET_ACCEPTED',futureAppleBuild='Separate original resolver/BFT review and fresh admission required')
except BaseException as error:result.update(state='FAILED_PRESERVED',error=repr(error),traceback=traceback.format_exc())
finally:
 if lock is not None:lock.close()
 if sdklock is not None:sdklock.close()
 result.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start)
 save(OUT/'WORKER-RESULT.json',result)
 if E.is_dir():save(E/'RESULT.json',result)
 print(json.dumps(result),flush=True)
sys.exit(0 if result['state']=='SOURCE_STAGE_AND_ORIGINAL_PREPARE_PASS' else 1)
