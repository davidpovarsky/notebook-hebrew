from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import json,hashlib,zipfile,stat,re,subprocess,collections,time,os,shutil
root=Path('/mnt/development/projects/notebook-native-adapter14-yoav-v3-3ebed39c/CI-RUN49138799658')
repo=Path('/mnt/development/projects/notebook-miniapps-adapter14-yoav-3ebed39c')
out=root/'QUALIFY01';out.mkdir(exist_ok=False)
shutil.copyfile(__file__,out/'qualify.py')
source='60cb8f5f1a24920123fe1bc163593ad2caaf13db';ci='e63df83c34965e858d34199f57b5d6e85977f404';producer='621ab8ce82f122063c0c879219cfa1b1d93fd229'
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def git(path,ref=ci):return subprocess.check_output(['git','show',ref+':'+path],cwd=repo,timeout=10)
start=time.time();artifact=root/'DOWNLOAD02/artifact16687660552.zip'
assert artifact.stat().st_size==109491159 and filehash(artifact)=='7444cb25353ecf9e44885139ccc13631e8e11742c17d5304bdeedbda8f89e696'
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
 def obj(n):return json.loads(z.read('receipts/'+n))
 result=obj('RESULT.json');build=obj('BUILD-RESULT.json');ctx=obj('CI-CONTEXT.json');closure=obj('PHYSICAL-CLOSURE.json');co=obj('COORDINATOR-RESULT.json');ret=obj('PRODUCTS-RETENTION.json');products=obj('CURRENT-PRODUCTS-MANIFEST.json');manifest=obj('SOURCE-MANIFEST.json')
 assert (ctx['sourceSHA'],ctx['ciCommit'],ctx['producerSHA'])==(source,ci,producer)
 assert ctx['runnerEnvironment']=='github-hosted' and ctx['uid']==501 and not ctx['canonicalMacCacheOrLeaseUsed']
 assert z.read('receipts/SOURCE-MANIFEST.json')==git('Tools/Validation/inline-adapter14/manifest.json')
 assert manifest['sourceFileCount']==len(manifest['files'])==2122 and manifest['expectedTests']==14
 for path,h in ctx['controlFiles'].items():assert sha(git(path))==h,path
 expected=manifest['testNames'];assert len(expected)==len(set(expected))==14
 selected=obj('SELECTED-TESTS.json');assert sorted(selected)==sorted(expected)==sorted(result['selectedTests'])
 assert result['outcome']=='PASSED' and result['nativeExitCode']==0 and result['testCountPassed']==14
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
 discovered=[s.strip() for s in discovery.splitlines() if re.match(r'^NotebookInlineMiniAppsTests\.NotebookInlineMiniAppsTests/test\S+$',s.strip())]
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
 nested=z.getinfo('Products.zip');assert nested.file_size==ret['archiveBytes']==108184739
 h=hashlib.sha256()
 with z.open(nested) as stream:
  for b in iter(lambda:stream.read(1024**2),b''):h.update(b)
 assert h.hexdigest()==ret['archiveSHA256']=='4fa2c64dd0ca52feba4641b32de05f9956e330ef824c9401c6740c35644de6b0'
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
 final_jobs=json.loads((root/'FINAL-JOBS.json').read_text());jobs=final_jobs['jobs']
 assert len(jobs)==1 and jobs[0]['id']==151158659335 and jobs[0]['conclusion']=='success'
 proof={'schema':1,'status':'CURRENT_MACOS_ADAPTER14_PASSED_WITH_PHYSICAL_CLOSURE_AND_PRODUCTS_RETENTION','qualifiedAt':datetime.now(timezone.utc).isoformat(),'sourceSHA':source,'ciCommit':ci,'producerSHA':producer,'run':49138799658,'job':151158659335,'artifactID':16687660552,'artifactBytes':artifact.stat().st_size,'artifactSHA256':filehash(artifact),'receiptIndexCount':52,'sourceInputs':2122,'controlFilesVerified':ctx['controlFiles'],'tests':{'expected':14,'startedExactlyOnce':14,'passedExactlyOnce':14,'failed':0,'skipped':0,'unexpected':0,'selected':sorted(expected),'nativeLogSHA256':result['nativeLogSHA256'],'nativeReceiptSHA256':sha(z.read('receipts/RESULT.json'))},'resolution':{'actualDependencyCount':23,'allClean':True,'originalFourPins':original_pins,'combinedOriginalResolveSeconds':build['combinedResolveSeconds']},'closure':{'sha256':sha(z.read('receipts/PHYSICAL-CLOSURE.json')),'allOriginalScopesAbsentTwice':True,'guiJobsAbsent':True,'originalLockFree':True,'allocationReturned':0},'products':{'members':817,'kinds':dict(kinds),'regularFileBytes':products['regularFileBytes'],'archiveBytes':ret['archiveBytes'],'archiveSHA256':ret['archiveSHA256'],'manifestSHA256':ret['manifestSHA256'],'everyMemberBytesAndModeVerified':True,'builtExecutablesVerified':build['builtTestExecutables'],'allowedArchiveExtraMembers':len(extras)},'host':{'physicalMemoryBytes':build['actualCapacity']['physicalMemoryBytes'],'availableRAMBeforeBuild':build['actualCapacity']['availableRAMBytes'],'profile':ctx['resourceProfile'],'doesNotSatisfyOriginalNative59EightGiBEntry':True},'limits':['This is the current macOS adapter14 cohort, separate from accepted Access8+Mounted7 Native15.','This grants no original UIKit Native59 or original UIKit mounted14 acceptance.','Products are retained exactly, but future reuse requires full original source/platform/toolchain/dependency/routing qualification.','Original DOWNLOAD01 gh transport failure is preserved separately; no native rerun occurred.'],'elapsedSeconds':time.time()-start}
 (out/'INDEPENDENT-READBACK.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'status':proof['status'],'proofSHA256':filehash(out/'INDEPENDENT-READBACK.json'),'native':proof['tests'],'closure':proof['closure'],'products':{k:v for k,v in proof['products'].items() if k!='builtExecutablesVerified'},'physicalRAM':proof['host'],'elapsed':proof['elapsedSeconds']}))
