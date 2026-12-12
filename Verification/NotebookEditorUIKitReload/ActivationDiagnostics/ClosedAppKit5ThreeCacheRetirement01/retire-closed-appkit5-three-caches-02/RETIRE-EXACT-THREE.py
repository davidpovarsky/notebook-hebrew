import pathlib,json,hashlib,os,time,signal,datetime,fcntl,subprocess,stat,re,shutil,collections
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6')
A=R/'same-document-reload5-01'
Q=R/'closed-appkit5-compiler-cache-qualification-02'
E=R/'retire-closed-appkit5-three-caches-02'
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
def timeout(sig,frame):raise TimeoutError('Bounded original AppKit5 three-cache retirement45s')
signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
result={'at':utc(),'status':'FAILED','controllerPID':os.getpid(),'privatePG':os.getpgrp(),'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'workSeconds':45,'wholeSeconds':60,'deletionInvoked':False,'pathsChanged':[],'retiredPaths':[],'compilerInvoked':False,'GUIUsed':False}
handles=[];commands=[]
def run(args,limit=10):
 left=45-(time.monotonic()-start);assert left>0
 p=subprocess.run(args,capture_output=True,text=True,timeout=min(limit,left));commands.append({'command':args,'exitCode':p.returncode,'endedAt':utc()});return p
def digest(p):return sha(p)
try:
 assert sha(pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/retire-archived-producer20-out-01/PHYSICAL-CLOSURE.json'))=='4d0c085b03c0ea9d9ce0454c6bee025767b75593e338073327cf91e6ac9704a4'
 assert sha(R/'retire-closed-appkit5-three-caches-01/PHYSICAL-CLOSURE.json')=='4e597af1782f8ff0adc37c0c268c2915c30884aadb901ae585564e6f9edbd3c1'
 assert sha(Q/'PHYSICAL-CLOSURE.json')=='c635614dc3add240979fa81dc8ebe4ff1b9e388366878331c530597a201e9cd8'
 assert sha(Q/'RESULT.json')=='d5fd7f3e048e2f328d9af5066db4f8054040c27422b5db9adba4f624b2523abd'
 assert sha(Q/'PROTECTED-DERIVED-MANIFEST.json')=='bef4eb871a4b9e0154b4cd2a357c8200c2d63bd5819b56f53e6e5434234ae7c5'
 assert sha(Q/'ACCEPTED-RAW-MANIFEST.json')=='fc72af131952ac3ce0a36718c9f5890e041519c65857cc3eb18ded1a1d6bc159'
 assert sha(A/'RESULT.json')=='9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e'
 assert sha(A/'PHYSICAL-CLOSURE.json')=='c6f65447b6fe8ddc740c50f4cfd80a8e73ddde8f64824220852c892c185abf68'
 assert sha(A/'SOURCE.json')=='c533b1c523cf8e2ec1e927dd20012e2936bc7bdb6042016a3f05c3847822d297'
 assert sha(A/'storage-plan.json')=='3e43c2a7a0f30ee204c458e658528213fb420bee5aca48651922e23b852c181b'
 assert sha(A/'runner.py')=='99e7bab4efe31bdc2f1ee928a2778b1f16551a0ed68214d193b4d5d04d5a982f'
 plan=json.loads((A/'storage-plan.json').read_text());assert pathlib.Path(plan['derived'])==D and plan['job_key']=='fadb149066d08aeb65eafe33'
 assert D.is_dir() and not D.is_symlink() and D.resolve()==D
 for p in [R/'.workspace.lock',A/'.run.lock',D/'.lock']:
  h=p.open('r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 result['normalLocks']=[h.name for h in handles]
 mem=run(['/usr/sbin/sysctl','-n','hw.memsize']);assert mem.returncode==0
 pressure=run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']);assert pressure.returncode==0
 avail=run(['/usr/bin/memory_pressure','-Q']);assert avail.returncode==0
 percent=re.search(r'System-wide memory free percentage:\s*(\d+)%',avail.stdout);assert percent,avail.stdout
 available=int(mem.stdout.strip())*int(percent.group(1))//100
 st=os.statvfs('/System/Volumes/Data');free=st.f_bavail*st.f_frsize
 peer_ram=1.5;peer_new=2
 assert int(pressure.stdout.strip())<4 and available>=(.25+peer_ram+.5+2.5)*1024**3,('RAM/pressure admission',available,pressure.stdout)
 assert free>=32*1024**2+(peer_new+.5+4)*1024**3,('Disk admission',free,32*1024**2+(peer_new+.5+4)*1024**3)
 result['admission']={'freeDiskBytes':free,'availableRAMBytes':available,'pressure':int(pressure.stdout.strip()),'joinedP2ColdUpperBoundRAMGiB':peer_ram,'joinedP2ColdUpperBoundNEWGiB':peer_new,'peerUpperBoundIsNotClaimedActualEntry':True,'ownRAMGiB':.25,'ownNEWBytes':32*1024**2,'OSDiskGiB':4,'OSRAMGiB':2.5,'ordinaryGiB':.5,'peerEvidence':'Producer20 archive/restore/retirement FULL4d0c returned; own original read02 FULLc635 returned. P2 direct db100 and root4389 choose cold separate two-test route1.5RAM/2NEW and release any fadb compiled-cache claim; that entire prospective upper bound is joined without claiming entry. P2 metadata FULLbfb8 at00:30:47. Original normal EX locks refuse any actual shared-reader conflict; P2 tests retain release priority.'}
 save('ENTRY.json',dict(result,at=utc()))
 print(json.dumps({'event':'ENTRY','at':utc(),'PID':os.getpid(),'PG':os.getpgrp(),'path':str(E)}),flush=True)
 manifest=json.loads((A/'SOURCE.json').read_text());source=R/'source'
 assert manifest['sourceSHA']=='2a3ad789e022124a1b7ff75d588f42dbda95638d' and len(manifest['files'])==420
 bad=[f['path']for f in manifest['files']if not(source/f['path']).is_file()or digest(source/f['path'])!=f['sha256']or((source/f['path']).stat().st_mode&0o777)!=int(f['mode'],8)]
 assert not bad,bad
 assert sha(A/'native.log')=='04eb7429be44f15dffa8a89850f9b835f098504ad0d97f7aa004017c2f9f2e7a'
 debug_alias=D/'debug';debug=debug_alias.resolve();assert debug_alias.exists() and debug.is_dir() and debug.is_relative_to(D)
 candidate_rels=['out/ModuleCache.noindex','out/SDKExplicitPrecompiledModules','out/v5']
 baseline=json.loads((Q/'PROTECTED-DERIVED-MANIFEST.json').read_text())
 assert baseline['root']==str(D) and baseline['excludedExactCandidates']==[] and len(baseline['files'])==14565
 baseline_rows=baseline['files']
 def selected(rel):return any(rel.startswith(x+'/')for x in candidate_rels)
 def verify_rows(rows):
  for row in rows:
   p=D/row['path'];st=p.lstat()
   assert stat.S_IMODE(st.st_mode)==row['mode'],('mode',row['path'])
   if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target'],row['path']
   else:assert stat.S_ISREG(st.st_mode) and st.st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
 def current_paths():
  paths=set()
  for folder,dirs,files in os.walk(D,followlinks=False):
   parent=pathlib.Path(folder)
   for name in list(dirs):
    p=parent/name
    if p.is_symlink():paths.add(str(p.relative_to(D)));dirs.remove(name)
   for name in files:paths.add(str((parent/name).relative_to(D)))
  return paths
 verify_rows(baseline_rows)
 assert current_paths()=={x['path']for x in baseline_rows},'Complete original derived membership changed'
 candidates=[];formats=collections.Counter();object_containers=[]
 for rel in candidate_rels:
  p=D/rel;assert p.is_dir() and not p.is_symlink() and p.resolve()==p
  st=p.stat();assert st.st_uid==501 and st.st_gid==20
  rows=[x for x in baseline_rows if x['path'].startswith(rel+'/')]
  assert rows and all(x['kind']=='file'for x in rows)
  for row in rows:
   f=D/row['path'];parts=pathlib.Path(row['path']).parts
   with f.open('rb')as h:magic=h.read(4)
   if rel=='out/v5':
    assert parts[2]in('records','units'),('Unexpected index branch',row['path'])
    expected=b'IDXR'if parts[2]=='records'else b'IDXU'
    assert magic==expected,('Not original index record/unit',row['path'],magic.hex())
    formats[expected.decode()]+=1
   elif f.suffix=='.pcm':
    if magic==b'CPCH':formats['CPCH']+=1
    else:
     assert magic==bytes.fromhex('cffaedfe'),('Unsupported compiled module container',row['path'],magic.hex())
     object_containers.append(str(f))
   else:
    assert f.suffix in('.modulevalidation','.timestamp'),('Unexpected cache file',row['path'])
    formats['module-cache-marker']+=1
  v=run(['/usr/bin/du','-sk',str(p)],5);assert v.returncode==0,v.stderr
  candidates.append({'path':str(p),'relative':rel,'inode':st.st_ino,'UID':st.st_uid,'GID':st.st_gid,'mode':stat.S_IMODE(st.st_mode),'files':len(rows),'logicalBytes':sum(x['bytes']for x in rows),'duBytes':int(v.stdout.split()[0])*1024,'classification':'Public compiler-generated PCH modules or index records/units; actual per-file magic checked'})
 if object_containers:
  v=run(['/usr/bin/otool','-l']+object_containers,8);assert v.returncode==0,v.stderr
  (E/'MACHO-PCH-SECTIONS.log').write_text(v.stdout)
  for index,path in enumerate(object_containers):
   marker=path+':';assert v.stdout.count(marker)==1,('Missing exact otool object record',path)
   section=v.stdout.split(marker,1)[1]
   if index+1<len(object_containers):section=section.split(object_containers[index+1]+':',1)[0]
   assert re.search(r'^\s*sectname\s+__clangast\s*$',section,re.MULTILINE),('No compiler AST section',path)
  formats['MachO_with___clangast']=len(object_containers)
 protected=[x for x in baseline_rows if not selected(x['path'])]
 assert len(protected)+sum(x['files']for x in candidates)==14565
 assert any(x['path'].startswith('out/Products/')and'.xctest/'in x['path']for x in protected)
 assert all(not selected(x['path'])for x in protected if x['path'].startswith(('out/Intermediates.noindex/','out/Products/','repositories/','checkouts/')))
 save('RETAINED-DERIVED-MANIFEST.json',{'root':str(D),'originalManifestSHA256':sha(Q/'PROTECTED-DERIVED-MANIFEST.json'),'retiredExactRoots':candidate_rels,'files':protected})
 raw=json.loads((Q/'ACCEPTED-RAW-MANIFEST.json').read_text())
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256'],row['path']
 holders=[]
 for row in candidates:
  v=run(['/usr/sbin/lsof','-n','-P','+D',row['path']],8)
  record={'path':row['path'],'exitCode':v.returncode,'stdout':v.stdout,'stderr':v.stderr,'noOpenHandles':v.returncode==1 and not v.stdout.strip() and not v.stderr.strip()}
  holders.append(record);assert record['noOpenHandles'],record
 result.update(candidateRows=candidates,formatsVerified=dict(formats),retainedManifestSHA256=sha(E/'RETAINED-DERIVED-MANIFEST.json'),retainedEntryCount=len(protected),acceptedRawManifestSHA256=sha(Q/'ACCEPTED-RAW-MANIFEST.json'),holders=holders,allOriginalSourceAndNativePayloadsPreserved=False)
 st=os.statvfs('/System/Volumes/Data');before=st.f_bavail*st.f_frsize
 save('DELETE-INTENT.json',dict(result,at=utc(),freeBeforeBytes=before))
 assert 45-(time.monotonic()-start)>8,'Insufficient bounded deletion/postcheck interval'
 for row in candidates:
  p=pathlib.Path(row['path']);st=p.stat()
  assert p.resolve()==p and not p.is_symlink() and(st.st_ino,st.st_uid,st.st_gid,stat.S_IMODE(st.st_mode))==(row['inode'],row['UID'],row['GID'],row['mode'])
  result['deletionInvoked']=True
  shutil.rmtree(p);assert not p.exists() and not p.is_symlink()
  result['retiredPaths'].append(str(p));result['pathsChanged'].append(str(p))
 verify_rows(protected)
 assert current_paths()=={x['path']for x in protected},'Protected membership changed after exact retirement'
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256'],row['path']
 for row in manifest['files']:
  p=source/row['path'];assert p.is_file() and sha(p)==row['sha256'] and p.stat().st_mode&0o777==int(row['mode'],8),row['path']
 st=os.statvfs('/System/Volumes/Data');after=st.f_bavail*st.f_frsize
 result.update(status='EXACT_THREE_APPKIT5_REPRODUCIBLE_CACHES_RETIRED',sourceFiles=420,sourceSHA=manifest['sourceSHA'],fourPinsSHA256=sha(source/'Packages/NotebookKit/Package.resolved'),derivedRoot=str(D),protectedIntermediatesProductsRepositoriesCheckoutsExact=True,sourceRawExact=True,freeBeforeBytes=before,freeAfterBytes=after,observedGlobalFreeDelta=after-before,noExclusiveReclaimClaim=True,originalPlanSHA256=sha(A/'storage-plan.json'),originalResultSHA256=sha(A/'RESULT.json'),originalPhysicalSHA256=sha(A/'PHYSICAL-CLOSURE.json'),allOriginalSourceAndNativePayloadsPreserved=True)
except BaseException as error:
 result['error']=repr(error)
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
 signal.alarm(0);result['commands']=commands;result['endedAt']=utc();result['seconds']=time.monotonic()-start;st=os.statvfs('/System/Volumes/Data');result['freeDiskBytes']=st.f_bavail*st.f_frsize;save('RESULT.json',result)
print(json.dumps({'result':result,'resultSHA256':sha(E/'RESULT.json'),'path':str(E)}),flush=True)
