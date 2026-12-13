from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import json,hashlib,zipfile,stat,re,subprocess,collections,time,os,shutil
root=Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49157810592')
repo=Path('/mnt/development/projects/notebook-miniapps-remaining25-reuse02-ci-yoav-3ebed39c')
out=root/'QUALIFY03';out.mkdir(exist_ok=False)
shutil.copyfile(__file__,out/'qualify.py')
source='9a2a7bf01c66c597f3f6b7e3293199571227973b';ci='6a3c925f3d35fb85f86dbf6e970c877790964a82';producer='621ab8ce82f122063c0c879219cfa1b1d93fd229'
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def git(path,ref=ci):
 return subprocess.check_output(['git','show',ref+':'+path],cwd=repo,timeout=10,env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0'})
def save(name,obj):(out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
start=time.time();artifact=root/'DOWNLOAD01/artifact16694503444.zip'
assert artifact.stat().st_size==110661070 and filehash(artifact)=='7018ed367c2c2f9f0e5b5fb5a003ac94a4e3c7360f0366c949f9bdaed4be67d4'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==ci
run=json.loads((root/'DOWNLOAD01/FINAL-RUN.json').read_text())
jobs=json.loads((root/'DOWNLOAD01/FINAL-JOBS.json').read_text())['jobs']
assert run['id']==49157810592 and run['head_sha']==ci and run['run_attempt']==1 and run['status']=='completed' and run['conclusion']=='failure'
assert len(jobs)==1 and jobs[0]['id']==151219356078 and jobs[0]['status']=='completed' and jobs[0]['conclusion']=='failure'
steps={x['number']:x for x in jobs[0]['steps']}
assert steps[5]['conclusion']=='failure' and all(steps[n]['conclusion']=='success' for n in [1,2,3,4,6,7])
raw=out/'raw';raw.mkdir()
with zipfile.ZipFile(artifact) as z:
 names=z.namelist();assert len(names)==len(set(names))==120 and z.testzip() is None
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in names)
 index=json.loads(z.read('RECEIPTS-INDEX.json'));assert index['sourceSHA']==source and len(index['files'])==118
 assert set(names)=={'Products.zip','RECEIPTS-INDEX.json'}|{'receipts/'+x['path'] for x in index['files']}
 for row in index['files']:
  data=z.read('receipts/'+row['path'])
  assert len(data)==row['bytes'] and sha(data)==row['sha256'],row['path']
  p=raw/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 (out/'RECEIPTS-INDEX.original.json').write_bytes(z.read('RECEIPTS-INDEX.json'))
 job_log=root/'DOWNLOAD01/job151219356078.log'
 assert filehash(job_log)=='bbb57b71b8d447c3e4d13e6ea2808af307be24d8305bca5bc9d303b1c5d9573d'
 groups={};active=None;body=[]
 for line in job_log.read_text().splitlines(keepends=True):
  line=re.sub(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z ?', '',line)
  if line.startswith('##[group]remaining25/'):
   assert active is None
   active=line[len('##[group]remaining25/'):].rstrip('\n');assert active not in groups;body=[]
  elif active is not None and line.startswith('##[endgroup]'):
   groups[active]=''.join(body);active=None;body=[]
  elif active is not None:body.append(line)
 printed={x['path'] for x in index['files'] if not x['path'].startswith('donor/') and x['path'] not in {'SOURCE-MANIFEST.json','DONOR-CONTRACT.json'}}
 assert active is None and set(groups)==printed,(set(groups)-printed,printed-set(groups))
 for name in sorted(printed):
  emitted=z.read('receipts/'+name).decode().replace('\r\n','\n').replace('\r','\n')+'\n'
  assert groups[name]==emitted,('printed raw group mismatch',name)
 raw_group_proof={'jobLogSHA256':filehash(job_log),'jobLogBytes':job_log.stat().st_size,'groupsVerified':len(groups),'artifactOnlyPaths':sorted({x['path'] for x in index['files']}-printed),'normalization':'GitHub timestamp prefixes removed; original Python universal-newline/read_text plus print newline applied'}
 save('RAW-GROUP-READBACK.json',raw_group_proof)
 def obj(n):return json.loads(z.read('receipts/'+n))
 result=obj('RESULT.json');prepare=obj('PREPARE-RESULT.json');ctx=obj('CI-CONTEXT.json');closure=obj('PHYSICAL-CLOSURE.json');co=obj('COORDINATOR-RESULT.json');ret=obj('PRODUCTS-RETENTION.json');manifest=obj('SOURCE-MANIFEST.json')
 donor=json.loads(git('Tools/Validation/remaining25/DONOR.json'))
 oldindex=z.read('receipts/donor/RECEIPTS-INDEX.json')
 assert sha(oldindex)==donor['receiptIndexSHA256']
 prior=Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49152274784/DOWNLOAD01/artifact16692564102.zip')
 assert prior.stat().st_size==donor['artifactBytes'] and filehash(prior)==donor['artifactSHA256']
 with zipfile.ZipFile(prior) as old:
  assert oldindex==old.read('RECEIPTS-INDEX.json')
  oi=json.loads(oldindex);assert len(oi['files'])==52
  for row in oi['files']:
   path='receipts/'+row['path']
   assert z.read('receipts/donor/'+path)==old.read(path),path
  for path,h in donor['criticalFiles'].items():assert sha(z.read('receipts/donor/'+path))==h,path
 assert obj('DONOR-CONTRACT.json')==donor
 assert z.read('receipts/DONOR-CONTRACT.json')==git('Tools/Validation/remaining25/DONOR.json')
 assert obj('DONOR-CUSTODY.json')['all52OriginalReceiptBytesVerified']
 oldbuild=obj('donor/receipts/BUILD-RESULT.json');products=obj('donor/receipts/CURRENT-PRODUCTS-MANIFEST.json')
 assert (ctx['sourceSHA'],ctx['ciCommit'],ctx['producerSHA'])==(source,ci,producer)
 assert ctx['runnerEnvironment']=='github-hosted' and ctx['uid']==501 and not ctx['canonicalMacCacheOrLeaseUsed']
 assert z.read('receipts/SOURCE-MANIFEST.json')==git('Tools/Validation/remaining25/manifest.json')
 assert sha(z.read('receipts/SOURCE-MANIFEST.json'))=='480d390f1ffa24223eb6079a4f9b04a2f1131bb3fc82f0159f922fc66972c930'
 assert manifest['sourceFileCount']==len(manifest['files'])==2145 and manifest['expectedTests']==25
 assert manifest['files']==obj('donor/receipts/SOURCE-MANIFEST.json')['files']
 for path,h in ctx['controlFiles'].items():assert sha(git(path))==h,path
 expected=manifest['testNames'];assert len(expected)==len(set(expected))==25
 assert sorted(obj('SELECTED-TESTS.json'))==sorted(expected)
 assert result['outcome']=='FAILED' and result['nativeExitCode']==1 and result['testCountPassed']==20
 assert result['sourceMismatches']==[] and result['unexpectedCases']==[]
 assert prepare['outcome']=='SOURCE_AND_PRODUCTS_PREPARED_TESTS_NOT_RUN' and prepare['sourceMismatches']==[] and prepare['executedTests']==0
 mapping=obj('PRODUCTS-PATH-MAPPING.json')
 assert mapping['oldRoot']==donor['originalRoot'] and mapping['oldProductsPath']==donor['originalProductsPath']
 assert mapping['actualCurrentRoot']==ctx['evidenceDirectory'] and mapping['sourcePathUnchanged']==ctx['source']==donor['originalSourcePath']
 assert mapping['currentRunID']=='49157810592' and mapping['currentAttempt']=='1' and mapping['currentCICommit']==ci and mapping['donorCICommit']==donor['ciCommit']
 assert mapping['createdByThisRun'] and mapping['originalPathAbsentBeforeCreate'] and mapping['ownerUID']==ctx['uid']
 assert PurePosixPath(mapping['oldRoot']).parent==PurePosixPath(mapping['actualCurrentRoot']).parent==PurePosixPath(ctx['runnerTemp'])
 for key in ['restoredProductsBefore','restoredProductsAfterDiscovery','restoredProductsAfterTests']:
  v=result[key];assert v['members']==817 and v['regularFileBytes']==388728352 and v['allBytesModesAndPathsUnchanged'] and v['mappingSHA256']==sha(z.read('receipts/PRODUCTS-PATH-MAPPING.json'))
 load=obj('PRODUCTS-LOAD-QUALIFICATION.json')
 assert load['xcode']==prepare['xcode']=='Xcode 27.0\nBuild version 27A266a\n'
 assert load['toolchain']==prepare['toolchain']=='Apple Swift version 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1)\nTarget: arm64-apple-macosx27.0.0\n'
 for i,entry in enumerate(load['binaries']):
  for kind in ['architecture','signature','load-paths']:
   assert entry[kind]['exitCode']==0 and entry[kind]['logSHA256']==sha(z.read('receipts/donor-'+str(i)+'-'+kind+'.log'))
  assert z.read('receipts/donor-'+str(i)+'-architecture.log').strip()==b'arm64'
 assert [b['sha256'] for b in load['binaries'][:2]]==[b['sha256'] for b in donor['testExecutables']]
 native=z.read('receipts/native.log').decode();assert sha(native.encode())==result['nativeLogSHA256']=='a2202447b20f1e84c1859808cc2ded61a691dbb7e647f2a40c08aef18319c9f1'
 rows=re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (started|passed|failed|skipped)",native)
 actual=collections.defaultdict(list)
 for cls,name,status in rows:actual[cls+'/'+name].append(status)
 assert set(actual)==set(expected) and all(v in [['started','passed'],['started','failed']] for v in actual.values()),dict(actual)
 passed=sorted(n for n,v in actual.items() if v==['started','passed']);failed=sorted(n for n,v in actual.items() if v==['started','failed'])
 assert len(passed)==20 and len(failed)==5 and failed==sorted(result['missingOrFailed'])
 assert all(n.startswith('NotebookInlineMiniAppsTests.NotebookMiniAppActionOwnershipTests/') for n in failed)
 assert collections.Counter(n.split('/')[0] for n in passed)=={
  'NotebookHanlinMiniAppsTests.NotebookMiniAppTests':10,
  'NotebookInlineMiniAppsTests.NotebookInlineNativeStagingTests':5,
  'NotebookInlineMiniAppsTests.NotebookMiniAppWebLinkTests':5}
 discovery=z.read('receipts/test-list.log').decode()
 discovered=[s.strip() for s in discovery.splitlines() if re.match(r'^Notebook(?:Inline|Hanlin)MiniAppsTests\.\S+/test\S+$',s.strip())]
 assert set(expected)<=set(discovered) and len(discovered)==len(set(discovered))==56
 assert sorted(n for n in discovered if re.match(manifest['testFilter'],n))==sorted(expected)
 for doc in [prepare,result,co]:
  for cmd in doc.get('commands',[]):
   assert cmd.get('error') is None
   assert sha(z.read('receipts/'+cmd['log']))==cmd['sha256']
   assert cmd['exitCode']==(1 if cmd['log']=='native.log' else 0)
 assert len(prepare['commands'])==12
 assert prepare['commands'][0]['command'][:3]==['/usr/bin/ditto','-x','-k']
 assert prepare['commands'][1]['command'][-1]=='resolve'
 assert prepare['commands'][2]['command'][-5:]==['--skip-update','resolve','swiftmath','--version','1.7.3']
 assert all('build' not in c['command'] and '--build-tests' not in c['command'] for c in prepare['commands']+result['commands'])
 assert len(result['commands'])==2 and all('--skip-build' in c['command'] for c in result['commands'])
 assert result['commands'][0]['exitCode']==0 and result['commands'][0]['seconds']<=60
 assert result['commands'][1]['exitCode']==1 and result['commands'][1]['seconds']<=300
 original_lock=json.loads(git('Packages/NotebookKit/Package.resolved',source))
 original_pins={p['identity']:p['state']['revision'] for p in original_lock['pins']};assert len(original_pins)==4
 resolved=obj('RESOLVE-RESULT.json');deps=obj('DEPENDENCIES.json')
 assert sha(z.read('receipts/Package.resolved'))==donor['criticalFiles']['receipts/Package.resolved']==resolved['lockSHA256']
 assert z.read('receipts/Package.resolved')==z.read('receipts/donor/receipts/Package.resolved')
 actual_pins={p['identity']:p['state']['revision'] for p in resolved['pins']}
 assert len(deps)==len(actual_pins)==23 and len({x['identity'] for x in deps})==23
 assert {k:actual_pins[k] for k in original_pins}==original_pins
 assert all(x['status']=='' and x['revision']==actual_pins[x['identity']] for x in deps)
 assert deps==obj('donor/receipts/DEPENDENCIES.json')
 children=[json.loads(x) for x in z.read('receipts/OWNED-CHILDREN.jsonl').decode().splitlines()]
 by_scope=collections.defaultdict(list)
 for x in children:by_scope[x['scopeID']].append(x)
 for sid,events in by_scope.items():
  assert len(events)==2 and [x['kind'] for x in events]==['started','exited'],sid
  a,b=events;assert a['leaderIdentity']==b['leaderIdentity'] and a['identityQualified'] and b['reaped'] and b['remainingGroupIdentities']==[] and b['unqualifiedRemainingGroup']==[],sid
 begin=next(x for x in children if x['kind']=='started' and x['command']==prepare['commands'][1]['command'])
 end=next(x for x in children if x['kind']=='exited' and x['command']==prepare['commands'][2]['command'])
 resolve_window=(datetime.fromisoformat(end['at'])-datetime.fromisoformat(begin['startedAt'])).total_seconds()
 assert resolve_window<=240
 assert closure['status']=='OWNED_SCOPE_PHYSICALLY_CLOSED' and closure['nativeStatus']=='NOT_RUN' and co['nativeStatus']=='NOT_RUN'
 assert closure['originalLocalLockAvailable'] and closure['processesAndGUIPhysicallyClosed'] and closure['coordinatorAndPrivateGroupsAbsent'] and closure['sourceUnchanged'] and closure['nextPhaseAllocation']==0
 assert len(closure['samples'])==2 and all(x['matched']==[] for x in closure['samples'])
 assert len(closure['guiClosure'])==2 and all(x['absent'] for x in closure['guiClosure'])
 assert closure['coordinatorResultSHA256']==sha(z.read('receipts/COORDINATOR-RESULT.json'))
 assert co['prepare']['sha256']==sha(z.read('receipts/PREPARE-RESULT.json')) and co['test']['sha256']==sha(z.read('receipts/RESULT.json'))
 assert co['status']=='FAILED'
 closed=obj('CLOSED-SCOPES.json')
 assert len(closed)==3 and all(len(x['samples'])==2 and all(y['matched']==[] for y in x['samples']) for x in closed)
 assert ret['phase']=='retention' and ret['status']=='VERIFIED_DONOR_PRODUCTS_RETAINED_UNCHANGED' and ret['sourceSHA']==source
 assert ret['originalBuildReceiptUnmodified'] and not ret['newBuildExecuted']
 nested=z.getinfo('Products.zip');assert nested.file_size==ret['archiveBytes']==donor['productsArchiveBytes']==108200329
 h=hashlib.sha256()
 with z.open(nested) as stream:
  for b in iter(lambda:stream.read(1024**2),b''):h.update(b)
 assert h.hexdigest()==ret['archiveSHA256']==donor['productsArchiveSHA256']
 p_rows=products['files'];assert len(p_rows)==817
 product_by_path={x['path']:x for x in p_rows};kinds=collections.Counter()
 with z.open(nested) as stream,zipfile.ZipFile(stream) as nz:
  nn=nz.namelist();assert len(nn)==len(set(nn))
  for row in p_rows:
   n='Products/'+row['path']+('/' if row['kind']=='directory' else '')
   e=nz.getinfo(n);assert (e.external_attr>>16)&0o777==int(row['mode'],8),n
   kinds[row['kind']]+=1
   if row['kind']=='directory':assert e.is_dir()
   elif row['kind']=='symlink':assert nz.read(e).decode()==row['symlink']
   else:
    assert row['kind']=='file' and e.file_size==row['bytes']
    hh=hashlib.sha256();count=0
    with nz.open(e) as ps:
     for b in iter(lambda:ps.read(1024**2),b''):hh.update(b);count+=len(b)
    assert hh.hexdigest()==row['sha256'] and count==row['bytes'],n
  known={'Products/'+x['path']+('/' if x['kind']=='directory' else '') for x in p_rows}
  extras=sorted(set(nn)-known);assert extras==sorted(donor['extraArchiveMembers'])
 for e in oldbuild['builtTestExecutables']:
  rel=str(PurePosixPath(e['path']).relative_to(PurePosixPath(products['originalProductsPath'])))
  row=product_by_path[rel];assert row['sha256']==e['sha256'] and row['bytes']==e['bytes'] and int(row['mode'],8)&0o111
 classification={'schema':1,'originalCoordinatorNativeStatus':co['nativeStatus'],'originalClosureNativeStatus':closure['nativeStatus'],'originalNativeReceiptOutcome':result['outcome'],'originalNativeExitCode':result['nativeExitCode'],'derivedActualExecutionStatus':'25_EXECUTED_20_PASSED_5_FAILED','explanation':'The coordinator initializes nativeStatus=NOT_RUN and updates it only after the entire test phase passes. Its original NOT_RUN is retained unchanged; raw native.log and RESULT independently prove actual execution. This derived classification does not rewrite either original receipt.','startedExactlyOnce':25,'passedExactlyOnce':20,'failedExactlyOnce':5,'skipped':0,'unexpected':0,'passed':passed,'failed':failed}
 save('DERIVED-EXECUTION-CLASSIFICATION.json',classification)
 failure_lines=[s for s in native.splitlines() if 'NotebookMiniAppActionOwnershipTests.swift:' in s or 'caught error:' in s]
 save('ACTION-OWNERSHIP5-FAILURES.json',{'failedTestIdentities':failed,'rawRelevantLines':failure_lines,'sourceSHA':source,'nativeLogSHA256':result['nativeLogSHA256'],'classification':'Actual setup/event-loop/host-state failures, not skipped or timeout of the outer runner.'})
 proof={'schema':1,'status':'PARTIAL_NATIVE_20_PASSED_5_FAILED_WITH_PHYSICAL_CLOSURE','qualifiedAt':datetime.now(timezone.utc).isoformat(),'sourceSHA':source,'ciCommit':ci,'producerSHA':producer,'run':49157810592,'job':151219356078,'providerConclusion':'failure','readerTransportFailurePreserved':{'attempt':2,'providerJob':'job_e22cad2b0d34','reason':'Wrapper serialization failed at parse time, before file writes or readback child creation. Fixed JavaScript replacement callback preserves literal dollar-sign regex content.'},'priorReadbackFailurePreserved':{'attempt':1,'reason':'The reader incorrectly expected DONOR-CONTRACT.json as a printed raw group; original deliver_receipts copies it only to the artifact. All118 files are still hashed, both artifact-only control files are byte-bound to Git. No native rerun or original receipt change.'},'artifactID':16694503444,'artifactBytes':artifact.stat().st_size,'artifactSHA256':filehash(artifact),'receiptIndexCount':118,'printedRawGroups':raw_group_proof,'donorReceiptCount':52,'donorReceiptsByteExactToPriorQualifiedArtifact':True,'sourceInputCount':2145,'sourceInputsIdenticalToDonorManifest':True,'sourceManifestSHA256':sha(z.read('receipts/SOURCE-MANIFEST.json')),'controlFilesVerified':ctx['controlFiles'],'tests':classification,'nativeLogSHA256':result['nativeLogSHA256'],'nativeReceiptSHA256':sha(z.read('receipts/RESULT.json')),'newPreparation':{'sha256':sha(z.read('receipts/PREPARE-RESULT.json')),'outcome':prepare['outcome'],'newTargetBuild':False,'toolchain':prepare['toolchain'],'xcode':prepare['xcode'],'actualDependencyCount':23,'allClean':True,'lockSHA256':resolved['lockSHA256'],'originalFourPins':original_pins,'originalResolveWallWindowSeconds':resolve_window,'discoverySeconds':result['commands'][0]['seconds'],'nativeSeconds':result['commands'][1]['seconds'],'pathMappingSHA256':sha(z.read('receipts/PRODUCTS-PATH-MAPPING.json')),'staticLoadQualificationSHA256':sha(z.read('receipts/PRODUCTS-LOAD-QUALIFICATION.json'))},'closure':{'sha256':sha(z.read('receipts/PHYSICAL-CLOSURE.json')),'allOriginalScopesAbsentTwice':True,'guiJobsAbsent':True,'originalLockFree':True,'allocationReturned':0,'childScopesWithStartedExitedPairs':len(by_scope),'samples':closure['samples']},'products':{'members':817,'kinds':dict(kinds),'regularFileBytes':products['regularFileBytes'],'archiveBytes':ret['archiveBytes'],'archiveSHA256':ret['archiveSHA256'],'manifestSHA256':sha(z.read('receipts/donor/receipts/CURRENT-PRODUCTS-MANIFEST.json')),'everyMemberBytesAndModeVerified':True,'builtExecutablesVerified':oldbuild['builtTestExecutables'],'allowedArchiveExtraMembers':len(extras),'immutableAtRuntimeBeforeAfterDiscoveryAndAfterTests':True},'limits':['Whole Remaining25 run failed. Only Consumer10, NativeStaging5 and WebLink5 have actual case PASS here; ActionOwnership5 remains failed.','Original coordinator/closure NOT_RUN classification is preserved and qualified separately against actual execution evidence.','No new target compilation or fallback occurred. Only exact original Products and source9a2/SDK621 were used.','No prior accepted Native15/adapter14/Native2 test was selected or rerun.','This grants no original UIKit Native59, original UIKit mounted14 or device acceptance.','Static otool/signature observations alone were not native acceptance; actual original discovery and tests ran.'],'elapsedSeconds':time.time()-start}
 save('INDEPENDENT-READBACK.json',proof)
 print(json.dumps({'status':proof['status'],'proofSHA256':filehash(out/'INDEPENDENT-READBACK.json'),'receiptFiles':118,'printedGroups':len(groups),'actualStarted':25,'actualPassed':20,'actualFailed':5,'closure':proof['closure'],'products':{k:v for k,v in proof['products'].items() if k!='builtExecutablesVerified'},'elapsed':proof['elapsedSeconds']}))
