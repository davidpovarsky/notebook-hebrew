import pathlib,subprocess,json,datetime,hashlib,shutil,os
root=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c')
runroot=root/'CI-RUN49171836256'
dest=runroot/'QUALIFY01';dest.mkdir(exist_ok=False)
w=pathlib.Path('/mnt/development/projects/notebook-miniapps-action5-apphost04-yoav-3ebed39c')
controls=w/'Tools/Validation/action5'
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):
 b=p.read_bytes();return b,json.loads(b)
def saved(p,v):
 b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode();p.write_bytes(b);return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
(dest/'qualify.py').write_bytes(pathlib.Path(__file__).read_bytes())
api=runroot/'TERMINAL01'
rb,run=read(api/'run.stdout');jb,jobs=read(api/'jobs.stdout');ab,arts=read(api/'artifacts.stdout');nb,annotations=read(api/'annotations-151264192459.stdout')
assert run['id']==49171836256 and run['run_attempt']==1 and run['head_sha']=='8f14cb43fa32be30a8ff8db5f88c3b431d7bd356'
assert run['status']=='completed' and run['conclusion']=='failure'
assert len(jobs['jobs'])==1
j=jobs['jobs'][0]
assert j['id']==151264192459 and j['status']=='completed' and j['conclusion']=='cancelled'
assert j['runner_id']==0 and not j['runner_name'] and j['steps']==[]
assert arts['total_count']==0 and arts['artifacts']==[]
assert len(annotations)==1 and annotations[0]['message']=='The job was not acquired by Runner of type hosted even after multiple attempts'
assert annotations[0]['annotation_level']=='failure'
wb,watch=read(runroot/'WATCH01/RESULT.json')
assert watch['runID']==run['id'] and watch['headSHA']==run['head_sha'] and watch['watchReaped'] is True
assert watch['watchExitCode']==1 and watch['watchGroupClosed'] is True and len(watch['watchGroupObservations'])==2
assert all(not x['groupIdentities'] for x in watch['watchGroupObservations'])
assert not watch['signals'] and not watch.get('observerError')
assert sha((runroot/'WATCH01/watch.log').read_bytes())==watch['watchLogSHA256']
assert watch['actualRun']['status']=='completed' and watch['actualRun']['conclusion']=='failure'
reviewbytes,review=read(controls/'CONTROL-REVIEW.json')
assert sha(reviewbytes)=='155e6639f5fdef18f9fbbec1b1086d39327d2c58a5646d9a8b11266b2c987d7b'
for r in review['runtimeFiles']:
 b=(w/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'],r['path']
assert len(review['runtimeFiles'])==11
assert sha((w/review['workflow']['path']).read_bytes())==review['workflow']['sha256']
head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True,timeout=10).strip()
assert head==run['head_sha']
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD^'],text=True,timeout=10).strip()=='bd550698e0cb80ffe3c5aeb39471cce46cb95c3d'
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain','--untracked-files=no'],text=True,timeout=10).strip()
dispatch=root/'ACTION5-APPHOST04-DISPATCH01/DISPATCH.json'
assert sha(dispatch.read_bytes())=='cb229336013e60b093d073588a06fb7200b6467a9b6ee7232738a8531d8ff97d'
sources=[]
for d in [api,runroot/'WATCH01',root/'ACTION5-APPHOST04-DISPATCH01']:
 for p in sorted(d.rglob('*')):
  if p.is_file() and not p.is_symlink():sources.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())})
result={'schema':1,'at':now(),'status':'QUALIFIED_PROVIDER_NOT_ACQUIRED_NO_NATIVE_EXECUTION','runID':run['id'],'runAttempt':1,'jobID':j['id'],'headSHA':head,'sourceSHA':review['sourceSHA'],'productBase':review['productBase'],'producerSHA':review['producerSHA'],'runtimeFilesVerified':11,'manifestSHA256':review['manifestSHA256'],'sourceCount':review['inputCount'],'nativeSourceWasExecuted':False,'providerOutcome':{'runConclusion':'failure','jobConclusion':'cancelled','runnerID':0,'steps':[],'createdAt':j['created_at'],'completedAt':j['completed_at'],'annotation':annotations[0]['message'],'annotationSHA256':sha(nb),'artifacts':[]},'phaseDisposition':{'resolve':'NOT_ENTERED','buildSettings':'NOT_ENTERED','buildForTesting':'NOT_ENTERED','nativeAction5':'NOT_ENTERED','retention':'NOT_ENTERED'},'observerClosure':{'pid':watch['pid'],'identity':watch['identity'],'reaped':True,'exitCode':watch['watchExitCode'],'signals':[],'observations':watch['watchGroupObservations'],'futureRAMGiB':0,'futureNEWGiB':0,'resultSHA256':sha(wb)},'scopeLimit':'Provider API proves no runner acquisition/steps/artifact. Observer closure is the separate GCP gh watcher, not an Apple app/test closure or a native acceptance. No code regression inferred. Original attempts and controls are unchanged.','sourceRecords':sources}
resultmeta=saved(dest/'PROVIDER-QUALIFICATION.json',result)
h=subprocess.run(['/usr/bin/gh','run','rerun','--help'],capture_output=True,timeout=10);assert h.returncode==0
(dest/'gh-run-rerun-help.txt').write_bytes(h.stdout)
v=subprocess.run(['/usr/bin/gh','run','view','49171836256','--repo','davidpovarsky/notebook-hebrew','--json','jobs,headSha,status,conclusion,databaseId'],capture_output=True,timeout=30)
assert v.returncode==0,v.stderr
(dest/'same-head-job-database-readback.json').write_bytes(v.stdout);vv=json.loads(v.stdout)
assert vv['databaseId']==run['id'] and vv['headSha']==head and vv['status']=='completed' and len(vv['jobs'])==1
job=vv['jobs'][0];assert job['status']=='completed'
coordinator=(controls/'coordinator.py').read_text();workflow=(w/'.github/workflows/notebook-action5.yml').read_text()
assert 'os.environ["GITHUB_RUN_ATTEMPT"]' in coordinator
assert 'run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]' in coordinator
assert 'return temp / ("notebook-action5-" + SOURCE_SHA[:12] + "-" + run_id + "-" + attempt)' in coordinator
assert 'root.mkdir(mode=0o700)' in coordinator
assert 'github.run_attempt' in workflow and 'cancel-in-progress: false' in workflow
route={'schema':1,'at':now(),'status':'PREPARED_NOT_TRIGGERED','sameHeadSHA':head,'sameRunID':run['id'],'priorAttempt':1,'jobDatabaseID':job['databaseId'],'command':['/usr/bin/gh','run','rerun',str(run['id']),'--repo','davidpovarsky/notebook-hebrew','--job',str(job['databaseId'])],'scope':'One same-head failed job retry, with dependencies as documented by installed original gh CLI. This workflow has exactly one job. No push/workflow_dispatch/source change.','supportedBy':{'ghHelpSHA256':sha(h.stdout),'coordinatorSHA256':sha((controls/'coordinator.py').read_bytes()),'workflowSHA256':sha(workflow.encode()),'jobDatabaseReadbackSHA256':sha(v.stdout)},'attemptIsolation':'Original GITHUB_RUN_ATTEMPT is part of private run root, runKey, GUI labels and artifact name; root.mkdir is exclusive. No existing attempt is reused or rewritten.','unchanged':['original 2151 source inputs','SDK621','23 pins','AppKit test host','settings query and validators','all5 assertions/selectors','deadlines/resources/physical closure'],'preconditionsBeforeSingleTrigger':['Genuine new observed hosted capacity availability after this provider-only failure','Prior run/job terminal and prior watcher physically returned','Same candidate8f14 source/remote/control hashes','No new attempt or competing retry already exists','Exactly one selected job database ID from current API readback'],'currentlyTriggered':False,'nativeAcceptance':'NOT_RUN'}
routemeta=saved(dest/'SAME-HEAD-RETRY-ROUTE.json',route)
memoryraw="{\"at\": \"2026-12-13T22:37:04.151489+00:00\", \"memory\": {\"physicalBytes\": 17179869184, \"pressureLevel\": 1, \"freePercent\": 48, \"availableEstimateBytes\": 8246337208}, \"diskFreeBytes\": 27420909568, \"shiraLease\": {\"path\": \"/Users/m1/.local/state/mac-storage/leases/f2fd275075ae854207fff4c7.json\", \"sha256\": \"4ae689a6de6ae2c99ece56c1d5755d8df22561959ccf52b5721013884fd7df50\", \"bytes\": 690, \"value\": {\"workspace\": \"/Users/m1/builds/pinkha-shira-v3-49d39a71/source\", \"workspace_lock_key\": \"9bc2b90860a516e7f68329b8.workspace.lock\", \"project\": \"Pinkha\", \"profile\": \"iphonesimulator-Debug-Pinkha-v3\", \"job_key\": \"f2fd275075ae854207fff4c7\", \"package_key\": \"ea29c3e873047495d845e393\", \"derived\": \"/Users/m1/caches/managed/derived/f2fd275075ae854207fff4c7\", \"sources\": \"/Users/m1/caches/managed/sources/f2fd275075ae854207fff4c7\", \"packages\": \"/Users/m1/caches/managed/packages/ea29c3e873047495d845e393\", \"state\": \"running\", \"pid\": 82062, \"started\": \"2026-12-13T22:33:37.542923+00:00\", \"estimate_incremental_bytes\": 4294967296, \"before_bytes\": 27448803328, \"ephemeral\": false, \"child_pid\": 82068}}, \"heldSQC_RAM_GiB\": 2.5, \"heldSQC_NEW_GiB\": 3, \"requiredRAMGiB\": 9, \"requiredNEWGiB\": 15.5, \"status\": \"READ_ONLY_NO_ENTRY\", \"heavy\": [\"82068 82062 82062   501 /Applications/Xcode_27.2.app/Contents/Developer/usr/bin/xcodebuild\"], \"memoryFits\": false, \"diskFits\": true}"
p=root/'ORIGINAL59-FRESH-RESOLVE03-PREPARE/CAPACITY-WITH-ACTIVE-SHIRA-223704.json'
assert not p.exists();p.write_text(memoryraw)
print(json.dumps({'qualification':resultmeta,'retryRoute':routemeta,'retryCommand':route['command'],'sourceRecords':len(sources),'watcherFuture':0,'memoryReadback':{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())},'gcpFreeBytes':shutil.disk_usage(root).free},ensure_ascii=False))
