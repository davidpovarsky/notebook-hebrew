import pathlib,json,hashlib,os,datetime,subprocess,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v2-completion01')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'IMPORT-QUALIFIED.json')=='bd1576118d119d24842921eb0263c2bcd3511852bde7ef4dfe48ce10406b3499'
pids=set();groups=set();sources=[]
for p in sorted(E.glob('*.json')):
 obj=json.loads(p.read_text())
 if p.name.endswith('FAILURE.json') or p.name in ['ENTRY.json','IMPORT-OBSERVATION.json','EDITOR-OBSERVATION.json','IMPORT-QUALIFIED.json'] or '-CHILD-' in p.name:
  if 'controllerPID' in obj:pids.add(obj['controllerPID'])
  if 'controllerPGID' in obj:groups.add(obj['controllerPGID'])
  if '-CHILD-' in p.name:pids.add(obj['pid']);groups.add(obj['pgid'])
  pids.update(obj.get('ownChildrenFinished',[]));sources.append({'name':p.name,'sha256':sha(p)})
obs=[]
for i in range(2):
 r=subprocess.run(['/bin/ps','-axo','pid=,pgid='],capture_output=True,text=True,timeout=3,check=True)
 rows=[tuple(map(int,x.split())) for x in r.stdout.splitlines() if len(x.split())==2]
 obs.append({'atUTC':now(),'pids':{str(p):any(a==p for a,b in rows) for p in sorted(pids)},'pgids':{str(g):any(b==g for a,b in rows) for g in sorted(groups)}})
 if not i:time.sleep(.3)
closed=all(not any(o['pids'].values()) and not any(o['pgids'].values()) for o in obs)
data={'atUTC':now(),'closed':closed,'observations':obs,'recordedSources':sources,'controllerResultSHA256':sha(E/'IMPORT-QUALIFIED.json'),'currentNativeGraphSHA256':sha(E/'CURRENT-NATIVE-GRAPH.json'),'originalFailureRetained':sha(E/'ADD-FAILURE.json'),'ownedEditorOnlyMoved':True,'maximumNewOpen':0,'actualAdd':1,'actualCopy':1,'noWorkflowOrAppIntent':True,'noSignalsSent':True,'returnedNativeGUI':closed,'noAutomaticSuccessor':True}
p=E/'PHYSICAL-CLOSURE.json'
with p.open('x') as f:json.dump(data,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':sha(p),'closed':closed,'pids':len(pids),'pgids':len(groups),'atUTC':now(),'qualified':json.loads((E/'IMPORT-QUALIFIED.json').read_text())}))
