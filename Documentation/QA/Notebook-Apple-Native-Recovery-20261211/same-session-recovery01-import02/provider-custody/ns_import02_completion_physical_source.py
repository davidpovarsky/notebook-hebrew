import pathlib,json,hashlib,os,datetime,subprocess,time,fcntl
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pids=set();groups=set()
for n in ['ENTRY.json','IMPORT-OBSERVATION.json','ADD-FAILURE.json']:
 x=json.loads((E/n).read_text());pids.add(x['controllerPID']);groups.add(x['controllerPGID'])
for p in E.glob('*-CHILD-*.json'):
 x=json.loads(p.read_text());pids.add(x['pid']);groups.add(x['pgid'])
obs=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,pgid='],capture_output=True,text=True,timeout=3,check=True).stdout
 rows=[tuple(map(int,x.split())) for x in raw.splitlines() if len(x.split())==2]
 obs.append({'atUTC':now(),'pids':{str(p):any(x[0]==p for x in rows) for p in sorted(pids)},'pgids':{str(g):any(x[1]==g for x in rows) for g in sorted(groups)}})
 if not i:time.sleep(.25)
closed=all(not any(x['pids'].values()) and not any(x['pgids'].values()) for x in obs)
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);session=sha(L/'session-v2.json');assert session=='8c0bc78d56b3a621e9d054f6d8f410c7b38fec7025cecb332ee300c811a26611'
finally:os.close(fd)
identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())
v={'atUTC':now(),'closed':closed,'observations':obs,'noSignalsSent':True,'nativeIdentity':identity,'addResult':json.loads((E/'ADD-RESULT.json').read_text()),'copyIntentExists':(E/'COPY-INTENT.json').exists(),'unchangedSessionSHA256':session,'existingLockReadOnlyNoCreate':True,'actualAddFailureSHA256':sha(E/'ADD-FAILURE.json'),'qualification':'One native Add succeeded, later editor observation stopped before Copy. Graph not yet qualified. No workflow/AppIntent/recovery.','retainedNativeEditor':5417}
p=E/'PHYSICAL-CLOSURE.json'
with p.open('x') as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'physicalSHA256':sha(p),'closed':closed,'nativeIdentity':identity,'copyIntent':v['copyIntentExists'],'sessionSHA256':session,'addFailureSHA256':v['actualAddFailureSHA256']}))
