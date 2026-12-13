from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import json,hashlib,zipfile,stat,re,subprocess,collections,time,os,shutil
root=Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/CI-RUN49152274784')
repo=Path('/mnt/development/projects/notebook-miniapps-component-sets2-ci-yoav-3ebed39c')
out=root/'QUALIFY02';out.mkdir(exist_ok=False)
shutil.copyfile(__file__,out/'qualify.py')
source='9a2a7bf01c66c597f3f6b7e3293199571227973b';ci='639398da739d802deab13797e81cbf9f88ec76e6';producer='621ab8ce82f122063c0c879219cfa1b1d93fd229'
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def git(path,ref=ci):return subprocess.check_output(['git','show',ref+':'+path],cwd=repo,timeout=10)
start=time.time();artifact=root/'DOWNLOAD01/artifact16692564102.zip'
assert artifact.stat().st_size==109490487 and filehash(artifact)=='e8ee13732214587a502ec09e1af27c9ad56c8c4da608b9634bb1c51524e4dc49'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==ci
raw=out/'raw';raw.mkdir()
with zipfile.ZipFile(artifact) as z:
 names=z.namelist();assert len(names)==len(set(names)) and z.testzip() is None
 assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in names)
 index=json.loads(z.read('RECEIPTS-INDEX.json'));assert index['sourceSHA']==source and len(index['files'])==52
 for row in index['files']:
  data=z.read('receipts/'+row['path'])
  assert len(data)==row['bytes'] and sha(data)==row['sha256'],row['path']
  p=raw/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 (out/'RECEIPTS-INDEX.original.json').write_bytes(z.read('RECEIPTS-INDEX.json'))
 # Independently join every printed original group to the artifact's indexed raw file.
 job_log=root/'DOWNLOAD01/job151201656919.log'
 assert filehash(job_log)=='f9fca226f5536d08b3d3c4f58812bc631d76df5c2a72620b77c1790aca5fb04f'
 groups={};active=None;body=[]
 for line in job_log.read_text().splitlines(keepends=True):
  line=re.sub(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z ?', '',line)
  if line.startswith('##[group]component-sets2/'):
   assert active is None
   active=line[len('##[group]component-sets2/'):].rstrip('\n');assert active not in groups
   body=[]
  elif active is not None and line.startswith('##[endgroup]'):
   groups[active]=''.join(body);active=None;body=[]
  elif active is not None:body.append(line)
 assert active is None and set(groups)==({x['path'] for x in index['files']}-{'SOURCE-MANIFEST.json'})
 assert len(groups)==51 and 'SOURCE-MANIFEST.json' in {x['path'] for x in index['files']}
 for row in index['files']:
  if row['path']=='SOURCE-MANIFEST.json':continue  # Original delivery adds this from the Git-bound control; emitter never prints it.
  emitted=z.read('receipts/'+row['path']).decode().replace('\r\n','\n').replace('\r','\n')+'\n'
  assert groups[row['path']]==emitted,('printed raw group mismatch',row['path'])
 raw_group_proof={'jobLogSHA256':filehash(job_log),'jobLogBytes':job_log.stat().st_size,'groupsVerified':len(groups),'artifactOnlyFileBoundLaterToOriginalGitManifest':'SOURCE-MANIFEST.json','originalDeliveryFunctionSHA256':'f6d91939b597d8e496a392e6d1cfe128d8ea9a37120aa97fbda97aec7977300d','normalization':'GitHub timestamp prefixes removed; same Python read_text universal newlines and print newline applied'}
 (out/'RAW-GROUP-READBACK.json').write_text(json.dumps(raw_group_proof,indent=2)+'\n')
 def obj(n):return json.loads(z.read('receipts/'+n))
 result=obj('RESULT.json');build=obj('BUILD-RESULT.json');ctx=obj('CI-CONTEXT.json');closure=obj('PHYSICAL-CLOSURE.json');co=obj('COORDINATOR-RESULT.json');ret=obj('PRODUCTS-RETENTION.json');products=obj('CURRENT-PRODUCTS-MANIFEST.json');manifest=obj('SOURCE-MANIFEST.json')
 assert (ctx['sourceSHA'],ctx['ciCommit'],ctx['producerSHA'])==(source,ci,producer)
 assert ctx['runnerEnvironment']=='github-hosted' and ctx['uid']==501 and not ctx['canonicalMacCacheOrLeaseUsed']
 assert z.read('receipts/SOURCE-MANIFEST.json')==git('Tools/Validation/component-sets2/manifest.json')
 assert manifest['sourceFileCount']==len(manifest['files'])==2145 and manifest['expectedTests']==2
 for path,h in ctx['controlFiles'].items():assert sha(git(path))==h,path
 expected=manifest['testNames'];assert len(expected)==len(set(expected))==2
 selected=obj('SELECTED-TESTS.json');assert sorted(selected)==sorted(expected)==sorted(result['selectedTests'])
 assert result['outcome']=='PASSED' and result['nativeExitCode']==0 and result['testCountPassed']==2
 assert result['sourceMismatches']==[] and result['missingOrFailed']==[] and result['unexpectedCases']==[]
 assert build['outcome']=='BUILD_PASSED_TESTS_NOT_RUN' and build['sourceMismatches']==[]
 text=z.read('receipts/native.log').decode()
 assert sha(text.encode())==result['nativeLogSHA256']
 rows=re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (started|passed|failed|skipped)",text)
 actual=collections.defaultdict(list)
 for cls,name,status in rows:actual[cls+'/'+name].append(status)
 assert set(actual)==set(expected) and all(actual[n]==['started','passed'] for n in expected),dict(actual)
 assert result['caseResults']=={n:['passed'] for n in expected}
 discovery=z.read('receipts/test-list.log').decode()
 discovered=[s.strip() for s in discovery.splitlines() if re.match(r'^NotebookInlineMiniAppsTests\.NotebookComponentRequirementSetTests/test\S+$',s.strip())]
 assert sorted(discovered)==sorted(expected)
 for document in [result,build,ret,co]:
  for command in document['commands']:
   assert command['exitCode']==0 and command.get('error') is None
   assert sha(z.read('receipts/'+command['log']))==command['sha256']
 assert len(build['commands'])==3 and build['combinedResolveSeconds']<=240
 assert build['commands'][0]['command'][-1]=='resolve'
 assert build['commands'][1]['command'][-5:]==['--skip-update','resolve','swiftmath','--version','1.7.3']
 assert '--build-tests' in build['commands'][2]['command'] and build['commands'][2]['seconds']<=900
 assert all('--skip-build' in c['command'] for c in result['commands'])
 original_lock=json.loads(git('Packages/NotebookKit/Package.resolved',source))
 original_pins={p['identity']:p['state']['revision'] for p in original_lock['pins']}
 assert len(original_pins)==4
 resolved=obj('RESOLVE-RESULT.json');deps=obj('DEPENDENCIES.json')
 assert len(deps)==23 and len({x['identity'] for x in deps})==23
 actual_pins={p['identity']:p['state']['revision'] for p in resolved['pins']}
 assert {k:actual_pins[k] for k in original_pins}==original_pins
 assert all(x['status']=='' and x['revision']==actual_pins[x['identity']] for x in deps)
 assert deps==obj('BUILD-DEPENDENCIES.json')
 assert closure['status']=='OWNED_SCOPE_PHYSICALLY_CLOSED' and closure['nativeStatus']=='PASSED'
 assert closure['originalLocalLockAvailable'] and closure['processesAndGUIPhysicallyClosed'] and closure['coordinatorAndPrivateGroupsAbsent'] and closure['sourceUnchanged'] and closure['nextPhaseAllocation']==0
 assert len(closure['samples'])==2 and all(x['matched']==[] for x in closure['samples'])
 assert len(closure['guiClosure'])==2 and all(x['absent'] for x in closure['guiClosure'])
 assert closure['coordinatorResultSHA256']==sha(z.read('receipts/COORDINATOR-RESULT.json'))
 assert co['build']['sha256']==sha(z.read('receipts/BUILD-RESULT.json')) and co['test']['sha256']==sha(z.read('receipts/RESULT.json'))
 closed=obj('CLOSED-SCOPES.json')
 assert len(closed)==3 and all(len(x['samples'])==2 and all(y['matched']==[] for y in x['samples']) for x in closed)
 assert ret['phase']=='retention' and ret['status']=='EXACT_PRODUCTS_ARCHIVED' and ret['sourceSHA']==source
 assert ret['manifestSHA256']==sha(z.read('receipts/CURRENT-PRODUCTS-MANIFEST.json')) and ret['buildReceiptSHA256']==sha(z.read('receipts/BUILD-RESULT.json'))
 nested=z.getinfo('Products.zip');assert nested.file_size==ret['archiveBytes']==108200329
 h=hashlib.sha256()
 with z.open(nested) as stream:
  for b in iter(lambda:stream.read(1024**2),b''):h.update(b)
 assert h.hexdigest()==ret['archiveSHA256']=='dd4c05fbc0b73d67efadfc19cedfd3c6d398fc60b91f0fdf61f0e3c6bda3050e'
 p_rows=products['files'];assert len(p_rows)==ret['members']==817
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
  extras=sorted(set(nn)-known)
  assert all(n=='Products/' or n.startswith('__MACOSX/') for n in extras),extras
 for e in build['builtTestExecutables']:
  rel=str(PurePosixPath(e['path']).relative_to(PurePosixPath(products['originalProductsPath'])))
  row=product_by_path[rel];assert row['sha256']==e['sha256'] and row['bytes']==e['bytes'] and int(row['mode'],8)&0o111
 assert build['actualCapacity']['physicalMemoryBytes']<8*1024**3
 final_jobs=json.loads((root/'DOWNLOAD01/FINAL-JOBS.json').read_text());jobs=final_jobs['jobs']
 assert len(jobs)==1 and jobs[0]['id']==151201656919 and jobs[0]['conclusion']=='success'
 proof={'schema':1,'status':'CURRENT_MACOS_COMPONENT_REQUIREMENT_SETS2_PASSED_WITH_PHYSICAL_CLOSURE_AND_PRODUCTS_RETENTION','qualifiedAt':datetime.now(timezone.utc).isoformat(),'sourceSHA':source,'ciCommit':ci,'producerSHA':producer,'run':49152274784,'job':151201656919,'artifactID':16692564102,'artifactBytes':artifact.stat().st_size,'artifactSHA256':filehash(artifact),'receiptIndexCount':52,'printedRawGroups':raw_group_proof,'sourceInputs':2145,'controlFilesVerified':ctx['controlFiles'],'tests':{'expected':2,'startedExactlyOnce':2,'passedExactlyOnce':2,'failed':0,'skipped':0,'unexpected':0,'selected':sorted(expected),'nativeLogSHA256':result['nativeLogSHA256'],'nativeReceiptSHA256':sha(z.read('receipts/RESULT.json'))},'resolution':{'actualDependencyCount':23,'allClean':True,'originalFourPins':original_pins,'combinedOriginalResolveSeconds':build['combinedResolveSeconds']},'closure':{'sha256':sha(z.read('receipts/PHYSICAL-CLOSURE.json')),'allOriginalScopesAbsentTwice':True,'guiJobsAbsent':True,'originalLockFree':True,'allocationReturned':0},'products':{'members':817,'kinds':dict(kinds),'regularFileBytes':products['regularFileBytes'],'archiveBytes':ret['archiveBytes'],'archiveSHA256':ret['archiveSHA256'],'manifestSHA256':ret['manifestSHA256'],'everyMemberBytesAndModeVerified':True,'builtExecutablesVerified':build['builtTestExecutables'],'allowedArchiveExtraMembers':len(extras)},'host':{'physicalMemoryBytes':build['actualCapacity']['physicalMemoryBytes'],'availableRAMBeforeBuild':build['actualCapacity']['availableRAMBytes'],'profile':ctx['resourceProfile'],'doesNotSatisfyOriginalNative59EightGiBEntry':True},'limits':['This is the two new component requirement Set cases on source9a2 only; accepted Native15 and adapter14 were not selected.','This grants no original UIKit Native59 or original UIKit mounted14 acceptance.','Products are retained exactly, but future reuse requires full original source/platform/toolchain/dependency/routing qualification.','This was the single original run49152274784 and first bounded download; no native rerun occurred.'],'elapsedSeconds':time.time()-start}
 (out/'INDEPENDENT-READBACK.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'status':proof['status'],'proofSHA256':filehash(out/'INDEPENDENT-READBACK.json'),'native':proof['tests'],'closure':proof['closure'],'products':{k:v for k,v in proof['products'].items() if k!='builtExecutablesVerified'},'physicalRAM':proof['host'],'elapsed':proof['elapsedSeconds']}))
