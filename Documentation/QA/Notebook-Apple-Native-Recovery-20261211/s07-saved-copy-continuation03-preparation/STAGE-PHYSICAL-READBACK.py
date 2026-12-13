import pathlib,subprocess,shlex,json,hashlib,base64,os
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-saved-copy-continuation03-preparation')
remote=r"""import pathlib,subprocess,json,hashlib,os,time,datetime,fcntl,base64
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-03')
p=E/'STAGED-COMPLETE-INPUTS.json';b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='a40a0dacbf6a6b12b59a143e2ea1ae4b054df471fe0c8bfa34928ef5824fe458'
stage=json.loads(b);pid=stage['helperPID'];pg=stage['helperPGID'];samples=[]
for i in range(2):
 rows=[]
 for line in subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout.splitlines():
  x=line.split(None,3)
  if len(x)==4 and(int(x[0])==pid or int(x[2])==pg):rows.append(x)
 assert not rows,rows
 L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
 fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  h={n:hashlib.sha256((L/n).read_bytes()).hexdigest()for n in ['session-v2.json','state.json']}
  assert h=={'session-v2.json':'2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067','state.json':'5abc5f8e56bb059ef24a2a96222dc06786ff47ca541959372c6fdb5e7db50a0b'}
 finally:os.close(fd)
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'recordedPIDs':[pid],'recordedPGIDs':[pg],'matchingRows':rows,'existingLedgerLockFree':True,'protectedHashes':h})
 if i==0:time.sleep(1)
for f in stage['files']:
 q=pathlib.Path(f['path']);assert q.stat().st_uid==501 and q.stat().st_gid==20 and hashlib.sha256(q.read_bytes()).hexdigest()==f['sha256']
assert all(not os.path.lexists(E/n)for n in ['PHASE-ADMISSION.json','ENTRY.json','APP-PROCESS.json','PHASE-RESULT.json'])
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED','stageSHA256':hashlib.sha256(b).hexdigest(),'samples':samples,'allSixInputsHashExact501_20':True,'nativeAdmissionAbsent':True,'appWorkflowGUIActions':0,'helperPID':os.getpid(),'helperPGID':os.getpgrp(),'signals':0,'noFutureReservation':True}
q=E/'STAGE-PHYSICAL-CLOSURE.json'
with q.open('x')as f:json.dump(o,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({'files':[{'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'base64':base64.b64encode(p.read_bytes()).decode()}for p in [p,q]]}))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,text=True,timeout=20)
assert r.returncode==0,r.stderr[:3000]
v=json.loads(r.stdout);out=[]
for x in v['files']:
 b=base64.b64decode(x['base64'],validate=True);assert hashlib.sha256(b).hexdigest()==x['sha256']
 p=P/(x['name'].removesuffix('.json')+'.mac-raw.json')
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,999,999);out.append({'path':str(p),'bytes':len(b),'sha256':x['sha256'],'receipt':json.loads(b)if x['name']=='STAGE-PHYSICAL-CLOSURE.json'else None})
print(json.dumps({'rawMacFiles':out}))
