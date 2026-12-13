import pathlib,json,hashlib,zipfile,subprocess,shutil,datetime,re,traceback
B=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49169934023')
A=B/'READBACK01';R=A/'receipts';D=B/'DOWNLOAD01'
W=pathlib.Path('/mnt/development/projects/notebook-miniapps-v3-yoav-3ebed39c')
C='8ba8ac40a50c58b8c0f721bc2814c1733eb5fa69';S='bd550698e0cb80ffe3c5aeb39471cce46cb95c3d'
SDK='621ab8ce82f122063c0c879219cfa1b1d93fd229'
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(n):return json.loads((R/n).read_bytes())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
try:
 index=json.loads((A/'RECEIPTS-INDEX.json').read_bytes());assert index['sourceSHA']==S
 rows=index['files'];assert len(rows)==39 and len({x['path'] for x in rows})==39
 assert {p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file()}=={r['path'] for r in rows}
 for row in rows:
  p=R/row['path'];assert p.is_file() and not p.is_symlink()
  assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
 archive=D/'artifact-16699489065.zip'
 assert archive.stat().st_size==1147049 and sha(archive)=='2f4827a56f741cdca7796ecc52aec469cf40ec2431d8922a9244ed1854f3f657'
 members=[]
 with zipfile.ZipFile(archive) as z:
  files=[i for i in z.infolist() if not i.is_dir()]
  assert len(files)==40 and len({i.filename for i in files})==40
  for info in files:
   path=pathlib.PurePosixPath(info.filename)
   assert not path.is_absolute() and '..' not in path.parts
   data=z.read(info);assert data==(A/info.filename).read_bytes()
   members.append({'path':info.filename,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 run=json.loads((D/'run.json').read_bytes());assert run['id']==49169934023 and run['head_sha']==C and run['status']=='completed' and run['conclusion']=='failure' and run['run_attempt']==1
 arts=json.loads((D/'artifacts.json').read_bytes());assert arts['total_count']==1
 art=arts['artifacts'][0];assert art['id']==16699489065 and art['digest']=='sha256:'+sha(archive) and art['size_in_bytes']==archive.stat().st_size
 assert sha(D/'job151258128289.log')=='74348170aa5377cd5e2ef9f7e1aff7b6f896b8d6b6febd0f9d2ea147744d9632'
 ctx=read('CI-CONTEXT.json');assert ctx['sourceSHA']==ctx['ciParentSHA']==S and ctx['ciCommit']==C and ctx['producerSHA']==SDK and ctx['githubRunID']=='49169934023' and ctx['githubRunAttempt']=='1'
 for path,h in ctx['controlFiles'].items():
  data=subprocess.check_output(['git','-C',str(W),'show',C+':'+path]);assert hashlib.sha256(data).hexdigest()==h
 manifest=read('SOURCE-MANIFEST.json');assert manifest['sourceSHA']==S and manifest['producerSHA']==SDK and manifest['sourceFileCount']==len(manifest['files'])==2151 and manifest['expectedTests']==5
 assert sha(R/'SOURCE-MANIFEST.json')==ctx['controlFiles']['Tools/Validation/action5/manifest.json']=='9a4b2793802af353c78640b89244c2c02d2946c3bca081d04d732f396d291338'
 seedsha='af310a76bacc76462ec56ce03593c27b9deab00aab35553740f352df337a2bdd'
 assert all(sha(R/n)==seedsha for n in ['PROJECT-LOCK-BEFORE.json','PROJECT-LOCK-AFTER-RESOLVE.json','PROJECT-LOCK-FINAL.json'])
 pins=read('PROJECT-LOCK-FINAL.json')['pins'];assert len(pins)==23
 br=read('BUILD-RESULT.json');assert br['outcome']=='FAILED' and br['testOutcome']=='NOT_RUN' and br['executedTests']==0 and br['sourceFileCountAfter']==2151
 assert br['phase']=='build-settings' and br['resolveExitCode']==0 and br['combinedResolveSeconds']<240
 assert len(br['commands'])==2
 cmd=br['commands'][0];assert cmd['exitCode']==0 and cmd['pid']==cmd['processGroup']==1749 and cmd['seconds']<240
 assert cmd['command'][-1]=='-resolvePackageDependencies'
 for flag in ['-disableAutomaticPackageResolution','-onlyUsePackageVersionsFromResolvedFile','-skipPackageUpdates']:assert flag in cmd['command']
 recipe=read('RESOLVE-COMMAND.json');assert recipe['command']==cmd['command'] and recipe['seedSHA256']==seedsha and recipe['manualLockMutation'] is False
 assert sha(R/cmd['log'])==cmd['sha256']=='043589bec05ddda10bbd3fa68b02bc2574b72766b34d9cc83c7b2095f8a8c459'
 assert 'xcode_support.py", line 281' in br['traceback'] and 'HOST in by_target and TARGET in by_target' in br['traceback']
 raw=(R/'resolve.log').read_text();part=raw.split('Resolved source packages:\n')[-1]
 listing=re.findall(r'^\s+(.+?): (https://\S+) @ (\S+)\s*$',part,re.M)
 key=lambda v:v.rstrip('/').removesuffix('.git').lower()
 assert len(listing)==23 and {key(x[1]) for x in listing}=={key(p['location']) for p in pins}
 assert not any((R/n).exists() for n in ['BUILT-HOST.json','RESULT.json','native.log','EXACT5.json'])
 journal=[json.loads(l) for l in (R/'OWNED-CHILDREN.jsonl').read_text().splitlines()]
 started={r['scopeID']:r for r in journal if r['kind']=='started'};ended={r['scopeID']:r for r in journal if r['kind']=='exited'}
 assert len(journal)==6 and len(started)==len(ended)==3 and set(started)==set(ended)
 for k,s in started.items():
  t=ended[k];assert s['pid']==t['pid'] and s['pgid']==t['pgid']==s['pid'] and t['identityQualified'] and t['reaped'] and t['returnCode']==0
  assert not t['remainingGroupIdentities'] and not t['unqualifiedRemainingGroup']
 closed=read('CLOSED-SCOPES.json');seen=set()
 for scope in closed:
  assert scope['sourceSHA']==S and scope['ciCommit']==C and len(scope['samples'])==2
  assert all(not r['matched'] for r in scope['samples']);seen.update(scope['scopeIDs'])
 assert seen==set(started)|{'worker:BUILD:1665:Sun Dec 13 22:05:08 2026','coordinator:1630:Sun Dec 13 22:05:04 2026'}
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

 # Independently join all original raw dependency metadata to the immutable23 pins.
 validation=read('DEPENDENCY-VALIDATION-1665-1797199680751692000.json')
 capture_name=validation['capture']; capture=read(capture_name)
 assert validation['status']=='VERIFIED' and validation['dependencyCount']==23
 assert validation['captureSHA256']==sha(R/capture_name) and not capture['errors']
 wsname=capture['workspace']['rawReceipt'];workspace=read(wsname)
 assert sha(R/wsname)==capture['workspace']['sha256']==validation['workspaceSHA256']
 expected={x['identity']:x for x in pins}
 remote=[x for x in workspace['object']['dependencies'] if x['packageRef']['kind']=='remoteSourceControl']
 assert len(remote)==23
 work={x['packageRef']['identity']:x for x in remote}
 local=[x for x in workspace['object']['dependencies'] if x['packageRef']['kind']=='fileSystem']
 expected_local={n.lower():ctx['producerSource']+'/Packages/'+n for n in ['HanlinAgentSDK','HanlinMiniAppsBridge','HanlinPlatform','HanlinPresentationSDK','HanlinTextStudioMiniApp']}
 expected_local.update({n.lower():ctx['source']+'/Packages/'+n for n in ['NotebookHanlinMiniApps','NotebookKit','NotesSyncKit']})
 assert len(local)==8 and len(workspace['object']['dependencies'])==31
 assert {x['packageRef']['identity']:x['packageRef']['location'] for x in local}==expected_local
 checkouts={x['identity']:x for x in capture['checkouts']}
 packages={x['candidateIdentity']:x for x in capture['packageRepositories']}
 sources={x['candidateIdentity']:x for x in capture['sourceRepositories']}
 observed={x['identity']:x for x in validation['dependencies']}
 assert len(work)==len(checkouts)==len(packages)==len(sources)==len(observed)==23
 assert set(expected)==set(work)==set(checkouts)==set(packages)==set(sources)==set(observed)
 def value(record,key):
  q=record['git'][key];assert q['exitCode']==0 and not q.get('error')
  assert q['command'][:4]==['/usr/bin/env','GIT_NO_LAZY_FETCH=1','GIT_OPTIONAL_LOCKS=0','/usr/bin/git']
  assert '--no-optional-locks' in q['command']
  return q['stdout'].strip()
 location=lambda x:x.rstrip('/').removesuffix('.git').lower()
 for identity,pin in expected.items():
  ck,pk,sr,ws,proof=checkouts[identity],packages[identity],sources[identity],work[identity],observed[identity]
  rev=pin['state']['revision']
  assert value(ck,'head')==value(ck,'headAfter')==rev and ck['git']['status']['stdout']==''
  assert ck['git']['status']['exitCode']==0 and not ck['git']['status'].get('error')
  assert ws['state']['checkoutState']==pin['state'] and ws['state']['name']=='sourceControlCheckout'
  assert location(ws['packageRef']['location'])==location(pin['location'])
  assert pathlib.PurePosixPath(ck['path']).name==ws['subpath']
  assert value(pk,'bare')==value(sr,'bare')=='true'
  for repo in [pk,sr]:
   assert value(repo,'commit')=='' and repo['git']['commit']['command'][-1]==rev+'^{commit}'
  assert location(value(pk,'origin'))==location(pin['location'])
  assert location(value(sr,'origin'))==location(pin['location']) or value(sr,'origin')==pk['path']
  assert value(ck,'origin')==sr['path'] or location(value(ck,'origin'))==location(pin['location'])
  assert proof['path']==ck['path'] and proof['revision']==rev and proof['status']==''
  assert proof['checkoutOrigin']==value(ck,'origin') and proof['expectedPin']==pin
  assert proof['sourceRepository']==sr['path'] and proof['packageRepository']==pk['path']
 resolution=read('RESOLVE-RESULT.json')
 assert resolution['dependencies']==validation['dependencies'] and resolution['pins']==pins
 assert resolution['lockSHA256']==seedsha and resolution['originalXcodeResolver'] is True
 settings_cmd=br['commands'][1]
 assert settings_cmd['exitCode']==0 and settings_cmd['seconds']<60 and settings_cmd['pid']==settings_cmd['processGroup']==7071
 assert settings_cmd['command']==cmd['command'][:-1]+['-showBuildSettings','-json']
 assert settings_cmd['sha256']==sha(R/'build-settings.log')=='eaf8167a606dede0f3f5e36267e85b05e4360b2603017112aacb0084f290022b'
 settings=read('build-settings.log')
 assert len(settings)==1 and settings[0]['action']=='build' and settings[0]['target']=='NotebookMiniAppsActionNativeHost'
 assert 'TEST_HOST' not in settings[0]['buildSettings']

 assert read('PRODUCTS-RETENTION.json')['status']=='NO_PRODUCTS_CREATED' and not any('Products.zip' in r['path'] for r in members)

 verdict={'schema':1,'at':now(),'status':'FAILED_RUN_INDEPENDENTLY_QUALIFIED','run':49169934023,'job':151258128289,'controlCommit':C,'sourceSHA':S,'producerSHA':SDK,'indexedOriginalReceipts':39,'artifactMembersVerified':40,'sourceManifestCount':2151,'controlFileHashesVerified':len(ctx['controlFiles']),'resolve':{'processExitCode':0,'seconds':cmd['seconds'],'combinedSeconds':br['combinedResolveSeconds'],'pid':1749,'privateGroup':1749,'originalStrictCommand':True,'originalSeedBeforeAfterFinalByteExact':True,'seedSHA256':seedsha,'pinCount':23,'rawWorkspaceAndProvenanceVerified':True,'dependencyValidationSHA256':sha(R/'DEPENDENCY-VALIDATION-1665-1797199680751692000.json'),'rawCaptureSHA256':sha(R/capture_name),'all23CleanPinnedHEADAndOriginalBareProvenance':True},'failure':{'stage':'build-settings metadata after verified resolve, before BFT/Native','guard':'host and test target settings required','settingsExitCode':0,'settingsSeconds':settings_cmd['seconds'],'settingsPID':7071,'settingsSHA256':sha(R/'build-settings.log'),'actualTargetCount':1,'actualAction':'build','actualTarget':'NotebookMiniAppsActionNativeHost','testTargetAbsent':True,'guardPreserved':True},'buildForTesting':'NOT_ENTERED','nativeTests':{'status':'NOT_RUN','started':0,'executed':0},'retention':'NO_PRODUCTS_CREATED','closure':{'sha256':sha(R/'PHYSICAL-CLOSURE.json'),'ownJournalScopesReaped':3,'allClosedScopes':5,'twoEmptySamples':True,'GUIAbsent':True,'appKnownIdentities':0,'appSignals':0,'localLockAvailable':True,'futureAllocation':0},'artifact':{'id':16699489065,'bytes':archive.stat().st_size,'sha256':sha(archive),'retainedPath':str(archive),'originalExpiry':art['expires_at']},'rawJobLog':{'bytes':(D/'job151258128289.log').stat().st_size,'sha256':sha(D/'job151258128289.log')},'sourceOrReceiptsModified':False}

 verdict['readerCorrection']={'originalFailure':'QUALIFY01/QUALIFICATION-FAILURE.json','preservedSHA256':sha(B/'QUALIFY01/QUALIFICATION-FAILURE.json'),'cause':'Reader initially counted all31 workspace entries as23 remote pins. Original verifier explicitly filters remoteSourceControl; raw has23 remote pins plus8 original local packages.','correctedReadback':'Only original23 remote entries joined to pinned repositories, plus explicit8 local source roots independently verified','NativeRerun':False}
 save(B/'QUALIFY02/QUALIFICATION.json',verdict)
 P=W/'Verification/NotebookMiniAppsV3/ActionOwnershipAppHostCI2';P.mkdir()
 shutil.copytree(A,P/'original')
 for n in ['run.json','jobs.json','artifacts.json','DOWNLOAD-RESULT.json','job151258128289.log']:shutil.copyfile(D/n,P/n)
 shutil.copytree(B/'WATCH01',P/'watch')
 for path,h in ctx['controlFiles'].items():
  dest=P/'controls'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(subprocess.check_output(['git','-C',str(W),'show',C+':'+path]))
 shutil.copyfile(B/'QUALIFY02/QUALIFICATION.json',P/'QUALIFICATION.json')
 shutil.copyfile(B/'QUALIFY02/qualify.py',P/'qualify.py')
 shutil.copytree(B/'QUALIFY01',P/'reader01')
 (P/'README.md').write_text("# Original AppKit ActionOwnership5: second hosted attempt retained\n\nRun49169934023/job151258128289 on control8ba8 and original sourcebd550/SDK621 failed before build-for-testing or Native. The original strict Xcode resolver completed exit0 in167.157s. All23 original dependency pins, clean HEADs before/after, raw workspace-state and private source/package bare repositories were independently verified from the preserved receipts.\n\nThe following showBuildSettings query completed exit0/19.789s but returned one host target, action build; the original validator correctly refused the missing test target. This is a settings-action selection defect, not an accepted test-host binding. No BFT or Native test started, no host app launched, and no Products were created.\n\nAll39 indexed original receipts,40 artifact members,11 controls and immutable2151-row source manifest were verified. The original23-pin lock is byte-exact before/after/final. Original physical closure d0f7f960 verifies all5 scopes,3 child reaps,two empty independent observations,GUI absence,lock available and next allocation0. Original failure/traceback remain unchanged.\n\nFull artifact16699489065 and raw job log are preserved at the protected GCP paths in QUALIFICATION.json. This is neither Native5 acceptance nor Native59/UIKit mounted14 acceptance. Original first hosted run49166594344 remains preserved independently with unknown historical checkout-origin data. Current raw provenance must not be attributed retrospectively to it.\n")
 inventory=[{'path':p.relative_to(P).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(P.rglob('*')) if p.is_file()]
 save(P/'INDEX.json',{'schema':1,'sourceSHA':S,'controlCommit':C,'run':49169934023,'files':inventory})
 print(json.dumps({'status':verdict['status'],'qualificationSHA256':sha(P/'QUALIFICATION.json'),'indexedFiles':len(inventory),'indexSHA256':sha(P/'INDEX.json'),'path':str(P),'originalPhysicalClosureSHA256':sha(R/'PHYSICAL-CLOSURE.json')},ensure_ascii=False))
except BaseException as error:
 save(B/'QUALIFY02/QUALIFICATION-FAILURE.json',{'at':now(),'error':repr(error),'traceback':traceback.format_exc()})
 raise
