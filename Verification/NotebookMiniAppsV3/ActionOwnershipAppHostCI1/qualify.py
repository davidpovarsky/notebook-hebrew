import pathlib,json,hashlib,zipfile,subprocess,shutil,datetime,re,traceback
B=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49166594344')
A=B/'QUALIFY01/artifact';R=A/'receipts';D=B/'DOWNLOAD01'
W=pathlib.Path('/mnt/development/projects/notebook-miniapps-v3-yoav-3ebed39c')
C='012e3221d51a2f8bd20e1760d1e71083e0e095a3';S='bd550698e0cb80ffe3c5aeb39471cce46cb95c3d'
SDK='621ab8ce82f122063c0c879219cfa1b1d93fd229'
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(n):return json.loads((R/n).read_bytes())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
try:
 index=json.loads((A/'RECEIPTS-INDEX.json').read_bytes());assert index['sourceSHA']==S
 rows=index['files'];assert len(rows)==33 and len({x['path'] for x in rows})==33
 assert {p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file()}=={r['path'] for r in rows}
 for row in rows:
  p=R/row['path'];assert p.is_file() and not p.is_symlink()
  assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
 archive=D/'artifact16697623692.zip'
 assert archive.stat().st_size==879893 and sha(archive)=='bb6df8819c6a657fa53f0dce472dc4ffab3c3857cd6835dcc98208ebe323c1a9'
 members=[]
 with zipfile.ZipFile(archive) as z:
  files=[i for i in z.infolist() if not i.is_dir()]
  assert len(files)==34 and len({i.filename for i in files})==34
  for info in files:
   path=pathlib.PurePosixPath(info.filename)
   assert not path.is_absolute() and '..' not in path.parts
   data=z.read(info);assert data==(A/info.filename).read_bytes()
   members.append({'path':info.filename,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 run=json.loads((D/'run.json').read_bytes());assert run['id']==49166594344 and run['head_sha']==C and run['status']=='completed' and run['conclusion']=='failure' and run['run_attempt']==1
 arts=json.loads((D/'artifacts.json').read_bytes());assert arts['total_count']==1
 art=arts['artifacts'][0];assert art['id']==16697623692 and art['digest']=='sha256:'+sha(archive) and art['size_in_bytes']==archive.stat().st_size
 assert sha(D/'job151247445967.log')=='f43bb4f58d20af5bec8f0f92dbca1d78a947ab6b547959200e68a25f134464dc'
 ctx=read('CI-CONTEXT.json');assert ctx['sourceSHA']==ctx['ciParentSHA']==S and ctx['ciCommit']==C and ctx['producerSHA']==SDK and ctx['githubRunID']=='49166594344' and ctx['githubRunAttempt']=='1'
 for path,h in ctx['controlFiles'].items():
  data=subprocess.check_output(['git','-C',str(W),'show',C+':'+path]);assert hashlib.sha256(data).hexdigest()==h
 manifest=read('SOURCE-MANIFEST.json');assert manifest['sourceSHA']==S and manifest['producerSHA']==SDK and manifest['sourceFileCount']==len(manifest['files'])==2151 and manifest['expectedTests']==5
 assert sha(R/'SOURCE-MANIFEST.json')==ctx['controlFiles']['Tools/Validation/action5/manifest.json']=='9a4b2793802af353c78640b89244c2c02d2946c3bca081d04d732f396d291338'
 seedsha='af310a76bacc76462ec56ce03593c27b9deab00aab35553740f352df337a2bdd'
 assert all(sha(R/n)==seedsha for n in ['PROJECT-LOCK-BEFORE.json','PROJECT-LOCK-AFTER-RESOLVE.json','PROJECT-LOCK-FINAL.json'])
 pins=read('PROJECT-LOCK-FINAL.json')['pins'];assert len(pins)==23
 br=read('BUILD-RESULT.json');assert br['outcome']=='FAILED' and br['testOutcome']=='NOT_RUN' and br['executedTests']==0 and br['sourceFileCountAfter']==2151
 assert br['phase']=='resolve' and br['resolveExitCode']==0 and br['combinedResolveSeconds']<240
 assert len(br['commands'])==1
 cmd=br['commands'][0];assert cmd['exitCode']==0 and cmd['pid']==cmd['processGroup']==1807 and cmd['seconds']<240
 assert cmd['command'][-1]=='-resolvePackageDependencies'
 for flag in ['-disableAutomaticPackageResolution','-onlyUsePackageVersionsFromResolvedFile','-skipPackageUpdates']:assert flag in cmd['command']
 recipe=read('RESOLVE-COMMAND.json');assert recipe['command']==cmd['command'] and recipe['seedSHA256']==seedsha and recipe['manualLockMutation'] is False
 assert sha(R/cmd['log'])==cmd['sha256']=='11084d14caf760736fdbe436183a0dccc376e6f2cd69cc4200669672dc8812ac'
 assert 'xcode_support.py", line 87' in br['traceback'] and 'location.rstrip' in br['traceback']
 raw=(R/'resolve.log').read_text();part=raw.split('Resolved source packages:\n')[-1]
 listing=re.findall(r'^\s+(.+?): (https://\S+) @ (\S+)\s*$',part,re.M)
 key=lambda v:v.rstrip('/').removesuffix('.git').lower()
 assert len(listing)==23 and {key(x[1]) for x in listing}=={key(p['location']) for p in pins}
 assert not any((R/n).exists() for n in ['BUILT-HOST.json','RESULT.json','native.log','EXACT5.json','RESOLVE-RESULT.json'])
 journal=[json.loads(l) for l in (R/'OWNED-CHILDREN.jsonl').read_text().splitlines()]
 started={r['scopeID']:r for r in journal if r['kind']=='started'};ended={r['scopeID']:r for r in journal if r['kind']=='exited'}
 assert len(journal)==4 and len(started)==len(ended)==2 and set(started)==set(ended)
 for k,s in started.items():
  t=ended[k];assert s['pid']==t['pid'] and s['pgid']==t['pgid']==s['pid'] and t['identityQualified'] and t['reaped'] and t['returnCode']==0
  assert not t['remainingGroupIdentities'] and not t['unqualifiedRemainingGroup']
 closed=read('CLOSED-SCOPES.json');seen=set()
 for scope in closed:
  assert scope['sourceSHA']==S and scope['ciCommit']==C and len(scope['samples'])==2
  assert all(not r['matched'] for r in scope['samples']);seen.update(scope['scopeIDs'])
 assert seen==set(started)|{'worker:BUILD:1760:Sun Dec 13 21:32:11 2026','coordinator:1607:Sun Dec 13 21:32:03 2026'}
 closure=read('PHYSICAL-CLOSURE.json');co=read('COORDINATOR-RESULT.json')
 assert closure['status']=='OWNED_SCOPE_PHYSICALLY_CLOSED' and closure['nativeStatus']=='NOT_RUN'
 for k in ['originalLocalLockAvailable','processesAndGUIPhysicallyClosed','sourceUnchanged','productAndTestSourcesUnchanged','coordinatorAndPrivateGroupsAbsent']:assert closure[k] is True
 assert closure['nextPhaseAllocation']==0 and closure['coordinatorResultSHA256']==sha(R/'COORDINATOR-RESULT.json')
 assert co['status']=='FAILED' and co['nativeStatus']=='NOT_RUN' and co['build']['guiTerminal']['lastExitCode']==1
 assert len(closure['samples'])==2 and all(not x['matched'] for x in closure['samples'])
 assert closure['guiClosure'] and all(x['absent'] for x in closure['guiClosure'])
 assert closure['cleanupSignals']==[]
 ac=closure['appClosure'];assert ac['status']=='CLOSED' and ac['knownIdentities']==[] and ac['signals']==[] and len(ac['samples'])==2 and all(not x['matched'] for x in ac['samples'])
 assert read(ac['receipt'])==ac
 assert read('PRODUCTS-RETENTION.json')['status']=='NO_PRODUCTS_CREATED' and not any('Products.zip' in r['path'] for r in members)
 verdict={'schema':1,'at':now(),'status':'FAILED_RUN_INDEPENDENTLY_QUALIFIED','run':49166594344,'job':151247445967,'controlCommit':C,'sourceSHA':S,'producerSHA':SDK,'indexedOriginalReceipts':33,'artifactMembersVerified':34,'sourceManifestCount':2151,'controlFileHashesVerified':len(ctx['controlFiles']),'resolve':{'processExitCode':0,'seconds':cmd['seconds'],'combinedSeconds':br['combinedResolveSeconds'],'pid':1807,'privateGroup':1807,'originalStrictCommand':True,'originalSeedBeforeAfterFinalByteExact':True,'seedSHA256':seedsha,'pinCount':23,'resolvedLogRemoteURLsMatchSeed':23,'fullCheckoutProvenance':'UNQUALIFIED: original guard failed, checkout origins and workspace-state were not retained'},'failure':{'stage':'after successful original resolve, before settings/BFT/Native','guard':'checkout remote.origin.url compared directly to pinned remote URL','exactFailedOrigin':'UNKNOWN_NOT_RETAINED','workspaceState':'NOT_RETAINED','noRetrospectiveReconstruction':True},'buildForTesting':'NOT_ENTERED','nativeTests':{'status':'NOT_RUN','started':0,'executed':0},'retention':'NO_PRODUCTS_CREATED','closure':{'sha256':sha(R/'PHYSICAL-CLOSURE.json'),'ownJournalScopesReaped':2,'allClosedScopes':4,'twoEmptySamples':True,'GUIAbsent':True,'appKnownIdentities':0,'appSignals':0,'localLockAvailable':True,'futureAllocation':0},'artifact':{'id':16697623692,'bytes':archive.stat().st_size,'sha256':sha(archive),'retainedPath':str(archive),'originalExpiry':art['expires_at']},'rawJobLog':{'bytes':(D/'job151247445967.log').stat().st_size,'sha256':sha(D/'job151247445967.log')},'sourceOrReceiptsModified':False}
 save(B/'QUALIFY01/QUALIFICATION.json',verdict)
 P=W/'Verification/NotebookMiniAppsV3/ActionOwnershipAppHostCI1';P.mkdir()
 shutil.copytree(A,P/'original')
 for n in ['run.json','artifacts.json','RESULT.json','ARTIFACT-READBACK01.json','ARTIFACT-MEMBERS.json','job151247445967.log']:shutil.copyfile(D/n,P/n)
 shutil.copytree(B/'WATCH01',P/'watch')
 for path,h in ctx['controlFiles'].items():
  dest=P/'controls'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(subprocess.check_output(['git','-C',str(W),'show',C+':'+path]))
 shutil.copyfile(B/'QUALIFY01/QUALIFICATION.json',P/'QUALIFICATION.json')
 shutil.copyfile(B/'QUALIFY01/qualify.py',P/'qualify.py')
 (P/'README.md').write_text('# Original AppKit ActionOwnership5: first hosted attempt retained\n\nRun49166594344/job151247445967 failed after the original strict Xcode resolve exited0 in155.377s. The dependency-origin assertion failed before build-for-testing or Native; all5 cases remain NOT_RUN. The exact failed checkout origin and workspace-state were not retained. No value or cause beyond the recorded guard is invented.\n\nAll33 original receipts,34 artifact members,11 source control hashes, immutable2151-row source manifest, unchanged23-pin lock before/after/final, full raw job log and two empty independent process observations were verified. Resolve output lists the same23 remote URLs as the seed, but complete checkout provenance did not pass and is not credited.\n\nIndependent closure533989cd proves original GUI/process scopes absent, local lock available and future allocation0. No host application was built/launched and no Products archive exists. Full artifact16697623692 is preserved in the protected GCP input container at the locator in QUALIFICATION.json. Original failed statuses and traces remain byte-exact. This is neither BFT/Native PASS nor Native59/UIKit mounted14 acceptance. The separately reviewed AppHost03 control repairs provenance capture while preserving the original source, pins and assertions.\n')
 inventory=[{'path':p.relative_to(P).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(P.rglob('*')) if p.is_file()]
 save(P/'INDEX.json',{'schema':1,'sourceSHA':S,'controlCommit':C,'run':49166594344,'files':inventory})
 print(json.dumps({'status':verdict['status'],'qualificationSHA256':sha(P/'QUALIFICATION.json'),'indexedFiles':len(inventory),'indexSHA256':sha(P/'INDEX.json'),'path':str(P),'originalPhysicalClosureSHA256':sha(R/'PHYSICAL-CLOSURE.json')},ensure_ascii=False))
except BaseException as error:
 save(B/'QUALIFY01/QUALIFICATION-FAILURE.json',{'at':now(),'error':repr(error),'traceback':traceback.format_exc()})
 raise
