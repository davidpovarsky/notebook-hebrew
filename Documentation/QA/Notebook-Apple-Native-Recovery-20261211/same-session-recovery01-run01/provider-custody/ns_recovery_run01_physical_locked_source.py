import pathlib,json,hashlib,os,datetime,subprocess,time,fcntl,plistlib
BEFORE=json.loads("{\"batchNumber\":1,\"captureFormat\":\"webarchive-v1\",\"claim\":{\"batchID\":\"56B3DCB6-3CFF-4013-867F-AAB653987E9D\",\"captureFormat\":\"webarchive-v1\",\"createdAt\":818662040.245514,\"items\":[{\"createdAt\":\"2026-12-10T16:32:05Z\",\"folder\":\"Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7\",\"modifiedAt\":\"2026-12-10T16:37:35Z\",\"title\":\"NBQ edd324e7 03 PDF\"}],\"leaseEpoch\":1,\"selection\":[{\"exportBasename\":\"nsync-dbb4e1bc4f78c829797ae0f77a3ab7a49fde00657d48f17fc363544e2f3f69d7\",\"index\":1}]},\"committed\":[],\"consumedTriggers\":{},\"deferred\":{},\"leaseEpoch\":1,\"manifest\":[{\"createdAt\":\"2026-12-10T16:32:05Z\",\"folder\":\"Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7\",\"modifiedAt\":\"2026-12-10T16:37:35Z\",\"title\":\"NBQ edd324e7 03 PDF\"},{\"createdAt\":\"2026-12-10T16:29:09Z\",\"folder\":\"Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7\",\"modifiedAt\":\"2026-12-10T16:29:09Z\",\"title\":\"NBQ edd324e7 01 English table\"},{\"createdAt\":\"2026-12-10T16:32:04Z\",\"folder\":\"Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7\",\"modifiedAt\":\"2026-12-10T16:32:35Z\",\"title\":\"NBQ edd324e7 02 עברית ותמונה\"}],\"manifestRevision\":\"6ed9f85a4d08d2f493430f4c70fbb46072a897b66b5d9443313fd790f17a4c38\",\"pauseRequested\":false,\"receipts\":{},\"schemaVersion\":2,\"sessionID\":\"6D04AF39-6A25-4729-A2F5-E22210403E3D\",\"status\":\"exporting\",\"suggestedBatchSize\":100,\"updatedAt\":818662040.245514}")
BEFORE_CONFIG=json.loads("{\"configuration\":{\"automatically\":false,\"destinationIdentifiers\":{\"/users/m1/library/application support/com.davidpovarsky.notebookhebrew.qa.d2f85ca0/imported notes/apple notes\":\"edd324e7-2d29-453a-8f02-740d0aff92e7\"},\"identifier\":\"edd324e7-2d29-453a-8f02-740d0aff92e7\",\"sourceName\":\"\",\"managedDestinationName\":\"Apple Notes\",\"destinationName\":\"Apple Notes\",\"enabled\":true},\"direction\":\"importOnly\",\"batchSize\":1}")
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-session6d04-recovery-control-run-01'
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
M=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes')
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p)}
run=json.loads((E/'RUN-PROCESS.json').read_text());result=json.loads((E/'RUN-RESULT.json').read_text());driver=json.loads((E/'CONSENT-DRIVER-RESULT-01.json').read_text())
pids={run['controllerPID'],run['cliPID'],run['appPID'],driver['observerPID']}
groups={run['controllerPGID'],run['cliPGID'],run['appPID'],driver['observerPGID']}
for row in result['observedOwnedProcessIdentities']:pids.add(row['pid']);groups.add(row['pgid'])
for pid in driver['finishedHelperPIDs']:pids.add(pid);groups.add(pid)
observations=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,pgid='],capture_output=True,text=True,timeout=3,check=True).stdout
 rows=[tuple(map(int,x.split())) for x in raw.splitlines() if len(x.split())==2]
 observations.append({'atUTC':now(),'pids':{str(p):any(x[0]==p for x in rows) for p in sorted(pids)},'pgids':{str(g):any(x[1]==g for x in rows) for g in sorted(groups)}})
 if not i:time.sleep(.25)
closed=all(not any(x['pids'].values()) and not any(x['pgids'].values()) for x in observations)
physical=save('PHYSICAL-CLOSURE.json',{'atUTC':now(),'closed':closed,'observations':observations,'noSignalsSent':True,'runResultSHA256':sha(E/'RUN-RESULT.json'),'consentResultSHA256':sha(E/'CONSENT-DRIVER-RESULT-01.json'),'returnedNativeGUI':closed,'noAutomaticSuccessor':True})
assert closed
assert sha(B/'notes-evidence/qa-manual175-firstbatch-04/LOCKED-DURABLE-READBACK.json')=='33d36ffbc0d0a8983aa73912ec645f0df5893284ccd8b005e6486d777234bc05'
for root in [L,M,M/'Apple Notes']:
 assert root.is_dir() and not root.is_symlink()
 assert all(not x.is_symlink() for x in root.parents)
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
reads=[]
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 for i in range(2):
  with os.scandir(L) as entries:ledger=sorted(x.name for x in entries)
  with os.scandir(M) as entries:managed=sorted(x.name for x in entries)
  with os.scandir(M/'Apple Notes') as entries:dest=sorted(x.name for x in entries)
  raw=(L/'session-v2.json').read_bytes();session=json.loads(raw)
  reads.append({'atUTC':now(),'sessionSHA256':hashlib.sha256(raw).hexdigest(),'session':session,'ledgerNames':ledger,'managedNames':managed,'destinationNames':dest})
  if not i:time.sleep(.25)
 inode=os.fstat(fd);lock={'path':str(L/'sync.lock'),'dev':inode.st_dev,'inode':inode.st_ino,'openedReadOnlyNoCreate':True}
finally:os.close(fd)
assert reads[0]['sessionSHA256']==reads[1]['sessionSHA256']
after=reads[-1]['session'];changed=sorted(k for k in set(BEFORE)|set(after) if BEFORE.get(k)!=after.get(k))
assert changed==['claim','leaseEpoch','status','updatedAt'],changed
assert after['sessionID']==BEFORE['sessionID'] and after['leaseEpoch']==2 and after['status']=='waitingNext' and after['batchNumber']==1
assert 'claim' not in after and after['committed']==[] and after['receipts']=={}
assert after['manifest']==BEFORE['manifest'] and after['manifestRevision']==BEFORE['manifestRevision']
assert reads[-1]['ledgerNames']==['session-v2.json','sync.lock'] and reads[-1]['managedNames']==['Apple Notes'] and reads[-1]['destinationNames']==[]
p=subprocess.run(PRE+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],capture_output=True,text=True,timeout=4,check=True)
pref=plistlib.loads(p.stdout.encode());config={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
assert config==BEFORE_CONFIG
output=(E/'CLI-OUTPUT-RETAINED.txt').read_bytes()
receipt=save('LOCKED-RECOVERY-RECONCILIATION.json',{'atUTC':now(),'physicalClosure':physical,'originalBeforeReceiptSHA256':'33d36ffbc0d0a8983aa73912ec645f0df5893284ccd8b005e6486d777234bc05','beforeSessionSHA256':'8c0bc78d56b3a621e9d054f6d8f410c7b38fec7025cecb332ee300c811a26611','afterSessionSHA256':reads[-1]['sessionSHA256'],'lock':lock,'reads':reads,'onlyChangedFields':changed,'sameConfiguration':config,'originalSDKRecoveryPersisted':True,'sameSessionEpoch2WaitingNextNoClaim':True,'batchNumber':1,'noImportNoACK':True,'sourceIDsTitlesFolderUnchanged':result['sourceIDsTitlesFolderUnchanged'],'outputBytes':len(output),'outputSHA256':hashlib.sha256(output).hexdigest(),'progressOutputAcceptance':'NOT_PROVEN_EMPTY_NATIVE_CLI_OUTPUT','noRetryOrSuccessor':True})
p=E/'RECOVERED-EPOCH2-session-v2.json'
with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'physical':physical,'recordedPIDs':len(pids),'recordedPGIDs':len(groups),'reconciliation':receipt,'afterSessionSHA256':reads[-1]['sessionSHA256'],'onlyChangedFields':changed,'status':after['status'],'leaseEpoch':after['leaseEpoch'],'batchNumber':after['batchNumber'],'claimAbsent':'claim' not in after,'committed':after['committed'],'receipts':after['receipts'],'outputBytes':len(output),'noImportNoACK':True}))
