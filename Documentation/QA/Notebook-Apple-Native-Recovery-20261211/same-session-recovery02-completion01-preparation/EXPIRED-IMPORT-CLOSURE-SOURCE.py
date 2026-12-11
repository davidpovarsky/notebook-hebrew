import pathlib,json,hashlib,os,datetime,subprocess,time,fcntl
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v2-import01')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
 p=E/name
 with p.open('x') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
entry=json.loads((E/'ENTRY.json').read_text())
o=json.loads((E/'IMPORT-OBSERVATION.json').read_text())
pids={o['controllerPID'],*o['ownChildrenFinished']};groups={o['controllerPGID']}
observations=[]
for i in range(2):
 r=subprocess.run(['/bin/ps','-axo','pid=,pgid='],capture_output=True,text=True,check=True,timeout=3)
 rows=[tuple(map(int,x.split())) for x in r.stdout.splitlines() if len(x.split())==2]
 observations.append({'atUTC':now(),'pids':{str(p):any(a==p for a,b in rows) for p in sorted(pids)},'pgids':{str(g):any(b==g for a,b in rows) for g in sorted(groups)}})
 if i==0:time.sleep(.3)
closed=all(not any(x['pids'].values()) and not any(x['pgids'].values()) for x in observations)
names=sorted(x.name for x in E.iterdir())
assert not any(n in names for n in ['ADD-INTENT.json','COPY-INTENT.json','IMPORT-QUALIFIED.json'])
assert not any('ADD' in n and 'INTENT' in n or 'COPY' in n and 'INTENT' in n for n in names)
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 raw=(L/'session-v2.json').read_bytes()
 sh=hashlib.sha256(raw).hexdigest();s=json.loads(raw)
 assert sh=='e05119b4468021f166fad3c5493b2f77cc4aeb1a875eaceba5dfd32b32160a84'
 state={'sessionSHA256':sh,'sessionID':s['sessionID'],'leaseEpoch':s['leaseEpoch'],'status':s['status'],'batchNumber':s['batchNumber'],'claimBatchID':s['claim']['batchID'],'committed':s['committed'],'receipts':s['receipts'],'ledgerNames':sorted(x.name for x in L.iterdir())}
finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
r=save('IMPORT-EXPIRED-WITHOUT-ADD.json',{'atUTC':now(),'status':'EXPIRED_AFTER_OBSERVE_NO_ADD_NO_COPY','cause':'Observation tool result was recovered after context compaction and original 60s deadline; no late input authorized or sent.','entry':entry,'observationSHA256':sha(E/'IMPORT-OBSERVATION.json'),'signedArtifactSHA256':o['signedSHA256'],'nativePreviewWindow':o['window'],'beforeAddSHA256':o['screenshot']['sha256'],'addIntentAbsent':True,'copyIntentAbsent':True,'evidenceNamesBeforeDisposition':names,'noWorkflowRun':True,'noQAAppLaunch':True,'durableState':state,'previewLeftOpen':True,'noForeignUIInput':True})
p=save('PHYSICAL-CLOSURE.json',{'atUTC':now(),'closed':closed,'observations':observations,'controllerResultSHA256':r['sha256'],'noSignalsSent':True,'returnedNativeGUI':closed,'previewLeftOpen':True,'nativeActionsOpen':1,'nativeActionsAdd':0,'nativeActionsCopy':0,'noAutomaticSuccessor':True})
print(json.dumps({'entry':entry,'result':r,'physical':p,'closed':closed,'state':state,'evidenceNames':names},ensure_ascii=False))
