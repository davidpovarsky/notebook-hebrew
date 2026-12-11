import pathlib,json,hashlib,datetime,time,os
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-01')
r=json.loads((E/'RUN-RESULT.json').read_text());p=json.loads((E/'RUN-PROCESS.json').read_text())
assert hashlib.sha256((E/'RUN-RESULT.json').read_bytes()).hexdigest()=='bfc3bd80f3c1515d4599ee08ba40413b02a7d42a65faa701e4ef6f74919e729b'
pids={p['controllerPID'],p['cliPID'],p['appPID']};pgids={p['controllerPGID'],p['cliPGID']}
for row in r['observedOwnedProcessIdentities']:
 pids.add(row['pid'])
 if row['pgid']>1:pgids.add(row['pgid'])
def probe(n,group=False):
 try:(os.killpg if group else os.kill)(n,0);return True
 except ProcessLookupError:return False
observations=[]
for index in range(2):
 observations.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pids':{str(n):probe(n) for n in sorted(pids)},'pgids':{str(n):probe(n,True) for n in sorted(pgids)}})
 if not index:time.sleep(.4)
closed=all(not x for row in observations for key in ('pids','pgids') for x in row[key].values())
data={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':'qa-manual175-firstbatch-01','allRecordedOwnedPIDsAndGroupsAbsentTwice':closed,'observations':observations,'runResultSHA256':'bfc3bd80f3c1515d4599ee08ba40413b02a7d42a65faa701e4ef6f74919e729b','observedProcessIdentities':r['observedOwnedProcessIdentities'],'signalsSent':False,'nativeInvocations':1,'noRetryResetResumeOrSuccessor':True,'nativeOutcome':'UNCERTAIN_REQUIRES_LOCKED_DURABLE_READBACK'}
f=E/'PHYSICAL-CLOSURE.json'
with f.open('x') as h:json.dump(data,h,indent=2);h.write('\n');h.flush();os.fsync(h.fileno())
os.chown(f,501,20)
logs={}
for name in ['RUN-STDOUT.txt','RUN-STDERR.txt']:
 path=E/name;assert path.stat().st_size<=65536;logs[name]=path.read_text()
state=json.loads((E/'OWNED-STATE-READBACK.json').read_text()) if (E/'OWNED-STATE-READBACK.json').exists() else None
print(json.dumps({'closureSHA256':hashlib.sha256(f.read_bytes()).hexdigest(),'closed':closed,'observations':observations,'nativeError':r['error'],'reason':r['reason'],'samples':len(r['samples']),'firstSample':r['samples'][0] if r['samples'] else None,'lastSample':r['samples'][-1] if r['samples'] else None,'logs':logs,'unlockedRunnerReadback':state},ensure_ascii=False))
