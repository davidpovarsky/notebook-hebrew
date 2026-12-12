import pathlib,json,hashlib,subprocess,shlex,base64,os,datetime
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-dc2c86-run01');assert not P.exists()
remote=r"""import pathlib,json,hashlib,os,subprocess,time,datetime,fcntl,plistlib,re,base64,ast
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-s07-outbound-dc2c86-run01';P=B/'notes-evidence/qa-s07-outbound-dc2c86-preparation'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'RUN-RESULT.json')=='47dcb3e5dbc69d12923d84915f1d2cba231ec450036f66b2e3288ae3e3e55f4a'
result=json.loads((E/'RUN-RESULT.json').read_text());rp=json.loads((E/'RUN-PROCESS.json').read_text());entry=json.loads((E/'ENTRY.json').read_text());watch=json.loads((E/'WATCHER-ENTRY.json').read_text())
assert result['dispatchCount']==1 and result['exitCode']==-15 and result['reason']=='TIMEOUT_UNCERTAIN'
pids={entry['PID'],rp['cliPID'],rp['appPID'],watch['PID']};groups={entry['PGID'],rp['cliPGID'],watch['PGID']};sources=[]
for row in result['observedOwnedProcessIdentities']:
 pids.add(row['pid']);groups.add(row['pgid'])
for p in sorted(E.glob('CONSENT-DRIVER-RESULT-*.json')):
 v=json.loads(p.read_text());pids.add(v['observerPID']);groups.add(v['observerPGID'])
 for pid in v['finishedHelperPIDs']:pids.add(pid);groups.add(pid)
 sources.append({'name':p.name,'sha256':sha(p),'helperPGIDBasis':'Original driver subprocess.Popen(start_new_session=True)'})
for n in ['APP-LAUNCH-RESULT.json','APP-NORMAL-TERMINATE.json']:
 v=json.loads((E/n).read_text())
 if v.get('pid'):pids.add(v['pid']);groups.add(v['pid'])
after=json.loads((E/'SOURCE-SCOPE-AFTER.json').read_text())
if after['call'].get('pid'):pids.add(after['call']['pid']);groups.add(after['call']['pid'])
assert 79088 not in pids and 49292 not in pids and os.getpid()not in pids
failedReviewScript='/Users/m1/sentinelx/uploads/.sentinelx_uploads/script_job_4b243813e3214155a9a910ca4303bc9f/script.py'
baseline=json.loads((P/'POST-QUEUE-BASELINE.json').read_text())['samples'][0]['value']
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
managed=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes/Apple Notes')
def inventory(root):
 xs=sorted(root.rglob('*'));assert len(xs)<=1024 and all(not p.is_symlink()for p in xs)
 rows=[];total=0
 for p in xs:
  if p.is_file():
   b=p.read_bytes();total+=len(b);assert total<=8388608
   rows.append({'name':str(p.relative_to(root)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 return rows
samples=[];locked=[]
for k in range(2):
 out=subprocess.run(['/bin/ps','-axo','pid=,pgid=,args='],capture_output=True,text=True,timeout=4,check=True).stdout
 remaining=[x for line in out.splitlines()if len(x:=line.split(None,2))==3 and(int(x[0])in pids or int(x[1])in groups or re.search(r'(?:^|\\s)'+re.escape(failedReviewScript)+r'(?:\\s|$)',x[2]))]
 assert not remaining,remaining
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedRows':remaining,'failedReviewExactScriptAbsent':True})
 fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  session_raw=(L/'session-v2.json').read_bytes();state_raw=(L/'state.json').read_bytes()
  assert hashlib.sha256(session_raw).hexdigest()==baseline['sessionSHA256']=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
  assert hashlib.sha256(state_raw).hexdigest()=='1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b'
  state=json.loads(state_raw);generation='268CA23D-A931-48DB-A74F-E21109D13706'
  expected={**baseline['state'],'unclaimedOutboxIDs':[],'outboxLeaseIDs':['DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5'],'outboxClaimGeneration':generation}
  assert state==expected and state['acknowledged']==[]
  assert sorted(p.name for p in L.iterdir())==['session-v2.json','state.json','sync.lock']
  mf=inventory(managed);lf=inventory(B/'library');assert mf==baseline['managedFiles']and lf==baseline['localFiles']
  pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
  out=subprocess.run(pre+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],capture_output=True,text=True,timeout=4,check=True).stdout
  pref=plistlib.loads(out.encode());config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
  assert config==baseline['configuration']
  locked.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sessionSHA256':hashlib.sha256(session_raw).hexdigest(),'stateSHA256':hashlib.sha256(state_raw).hexdigest(),'configuration':config,'managedFiles':mf,'privateFiles':lf,'state':state,'soleClaimedOperation':baseline['queueOperation'],'claimGeneration':generation,'noAcknowledgement':True,'existingLockFree':True})
 finally:os.close(fd)
 if k==0:time.sleep(5)
assert sha(E/'RUNNER.py')=='43d7bf1b702d74ba0a7e304cec9805a8747cb83dbac6f5f2763a7c66a4dacc0c'
scope_code=None
for node in ast.parse((E/'RUNNER.py').read_text()).body:
 if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)and node.targets[0].id=='SCOPE_JXA':scope_code=ast.literal_eval(node.value)
assert scope_code
query=subprocess.run(pre+['/usr/bin/osascript','-l','JavaScript','-e',scope_code],capture_output=True,text=True,timeout=8,check=True)
scope=json.loads(query.stdout);assert scope['candidateCount']==0 and scope['candidates']==[] and scope['wholeFolderCount']==3
def put(n,v):
 p=E/n
 with p.open('x')as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
physical=put('PHYSICAL-CLOSURE.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED','runResultSHA256':sha(E/'RUN-RESULT.json'),'recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'custodySources':sources,'signals':[],'sharedShortcutsAppAndViewServiceNotSignalled':True,'noNativeOrGUIHoldAfterReturn':True,'originalWholeDeadlineUTC':rp['wholeDeadlineUTC'],'workflowLifecycleReadbackStillSeparate':True})
pres=put('LOCKED-OUTBOX-RECONCILIATION.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical':physical,'stableAcrossTwoReads':True,'samples':locked,'baselineSHA256':sha(P/'POST-QUEUE-BASELINE.json'),'sameSessionConfigEightManagedAnd97B':True,'actualOutgoingState':'CLAIMED_NO_ACK','candidateQueryAfterPhysical':scope,'actualNativeBodyReadsAfterPhysical':0,'bodyReadbackNotApplicableBecauseZeroCandidates':True,'claimRetainedNoResetOrReplay':True,'noAutomaticSuccessor':True})
for n,b in [('POST-CONSUMER-state.json',state_raw),('POST-CONSUMER-session-v2.json',session_raw)]:
 q=E/n
 with q.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(q,501,20)
files=[];total=0
for p in sorted(E.iterdir()):
 assert p.is_file()and not p.is_symlink()
 b=p.read_bytes();total+=len(b);assert len(b)<=2097152 and total<=8388608
 files.append({'name':p.name,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'base64':base64.b64encode(b).decode()})
assert len(files)<=240
print(json.dumps({'physical':physical,'reconciliation':pres,'files':files,'fileCount':len(files),'rawBytes':total,'controllerCount':len(pids),'groupCount':len(groups),'noGUIOrNativeHold':True}))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,text=True,timeout=35);assert r.returncode==0,r.stderr[:2500]
v=json.loads(r.stdout);P.mkdir();os.chown(P,999,999);files=[]
for x in v.pop('files'):
 b=base64.b64decode(x.pop('base64'),validate=True);assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
 q=P/x['name']
 with q.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(q,999,999);files.append(x)
manifest=dict(v,atUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,source='Owned native runtime namespace, byte-exact strict SSH copy after external physical closure',transportReturncode=r.returncode)
q=P/'MIRROR-MANIFEST.json';b=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
with q.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(q,999,999)
print(json.dumps({'directory':str(P),'physical':v['physical'],'reconciliation':v['reconciliation'],'fileCount':v['fileCount'],'rawBytes':v['rawBytes'],'recordedPIDs':v['controllerCount'],'recordedGroups':v['groupCount'],'mirrorSHA256':hashlib.sha256(b).hexdigest(),'noGUIOrNativeHold':True},ensure_ascii=False))
