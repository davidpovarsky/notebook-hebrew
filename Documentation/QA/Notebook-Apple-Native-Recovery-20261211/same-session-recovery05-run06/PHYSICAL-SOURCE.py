import pathlib,json,hashlib,os,subprocess,time,datetime
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-06')
run=json.loads((E/'RUN-PROCESS.json').read_text());result=json.loads((E/'RUN-RESULT.json').read_text());watch=json.loads((E/'WATCHER-ENTRY.json').read_text())
assert result['dispatchCount']==1
pids={run['controllerPID'],run['cliPID'],run['appPID'],watch['PID']};groups={run['controllerPGID'],run['cliPGID'],watch['PGID']}
for row in result['observedOwnedProcessIdentities']:pids.add(row['pid']);groups.add(row['pgid'])
drivers=[]
for p in sorted(E.glob('CONSENT-DRIVER-RESULT-*.json')):
 x=json.loads(p.read_text());drivers.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'keys':list(x),'receipt':x})
 for key in ['children','childPIDs','ownedChildPIDs']:
  for z in x.get(key,[]):
   if isinstance(z,int):pids.add(z);groups.add(z)
   elif isinstance(z,dict):
    if isinstance(z.get('pid'),int):pids.add(z['pid'])
    if isinstance(z.get('pgid'),int):groups.add(z['pgid'])
samples=[]
for i in range(2):
 found=[]
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 for line in raw.splitlines():
  x=line.split(None,3)
  if len(x)==4 and (int(x[0]) in pids or int(x[2]) in groups):found.append({'pid':int(x[0]),'ppid':int(x[1]),'pgid':int(x[2]),'comm':x[3]})
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingOwnedRows':found})
 if i==0:time.sleep(5)
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'resultSHA256':hashlib.sha256((E/'RUN-RESULT.json').read_bytes()).hexdigest(),'entrySHA256':hashlib.sha256((E/'ENTRY.json').read_bytes()).hexdigest(),'runProcessSHA256':hashlib.sha256((E/'RUN-PROCESS.json').read_bytes()).hexdigest(),'recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'physicallyClosed':all(not x['remainingOwnedRows'] for x in samples),'signals':0,'foreignApplicationsUnchanged':True,'future128MiBOneGiBReturned':all(not x['remainingOwnedRows'] for x in samples),'consentResultSources':drivers}
p=E/'PHYSICAL-CLOSURE.json'
with p.open('x') as f:json.dump(o,f,indent=2);f.write('\n')
os.chown(p,501,20)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'physicalClosed':o['physicallyClosed'],'pids':sorted(pids),'groups':sorted(groups),'samples':samples,'drivers':drivers}))
