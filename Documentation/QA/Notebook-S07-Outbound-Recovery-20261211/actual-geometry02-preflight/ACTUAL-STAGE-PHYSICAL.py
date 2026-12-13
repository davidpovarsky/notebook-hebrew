import pathlib,json,hashlib,subprocess,shlex,os,datetime,base64
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-claim-recovery02-geometry-preparation')
def gcpsample():
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 rows=[]
 for line in raw.splitlines():
  x=line.split(None,3)
  if len(x)==4 and(int(x[0])==1419270 or int(x[2])==1419269):rows.append(x)
 return {'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedRows':rows}
gs=[gcpsample()]
remote="""import pathlib,subprocess,json,time,datetime,hashlib,os,base64
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-02')
p=E/'STAGED-COMPLETE-INPUTS.json';b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='b037feee7589d10a55e7909386de55e255a516380e854f9d6991a1709d4ebe49'
v=json.loads(b);pids=[90596,90617];groups=[90589,90610];samples=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 rows=[]
 for line in raw.splitlines():
  x=line.split(None,3)
  if len(x)==4 and(int(x[0])in pids or int(x[2])in groups):rows.append(x)
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedRows':rows})
 if i==0:time.sleep(5)
out={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED'if all(not s['remainingRecordedRows']for s in samples)else'NOT_CLOSED','recordedPIDs':pids,'recordedPGIDs':groups,'samples':samples,'stageReceiptSHA256':hashlib.sha256(b).hexdigest(),'files':[],'signals':0,'noAppOrNativeAdmission':True}
for x in v['files']:
 q=pathlib.Path(x['path']);assert q.stat().st_uid==501 and q.stat().st_gid==20 and hashlib.sha256(q.read_bytes()).hexdigest()==x['sha256'];out['files'].append(x)
q=E/'STAGE-PHYSICAL-CLOSURE.json'
with q.open('x')as f:json.dump(out,f,indent=2);f.write('\\n');f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
print(json.dumps({'physical':{'path':str(q),'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'rawBase64':base64.b64encode(q.read_bytes()).decode()},'stageRawBase64':base64.b64encode(b).decode(),'receipt':out}))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,text=True,timeout=20);assert r.returncode==0,r.stderr[-2000:]
x=json.loads(r.stdout);gs.append(gcpsample());assert all(not v['remainingRecordedRows']for v in gs) and x['receipt']['status']=='PHYSICALLY_CLOSED'
for n,encoded in [('STAGED-COMPLETE-INPUTS.mac-raw.json',x['stageRawBase64']),('STAGE-PHYSICAL-CLOSURE.mac-raw.json',x['physical']['rawBase64'])]:
 p=P/n
 with p.open('xb')as f:f.write(base64.b64decode(encoded,validate=True))
 os.chown(p,999,999)
out={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'FULLY_RETURNED','GCPRecordedPID':1419270,'GCPRecordedPGID':1419269,'GCPSamples':gs,'MacPhysical':{k:v for k,v in x['physical'].items()if k!='rawBase64'},'MacReceipt':x['receipt'],'nativeAdmission':False,'futureScopeReturned':{'RAMBytes':268435456,'newDiskBytes':33554432}}
p=P/'STAGE-PHYSICAL-CLOSURE.json'
with p.open('x')as f:json.dump(out,f,indent=2);f.write('\n')
os.chown(p,999,999)
print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'MacPhysical':out['MacPhysical'],'status':out['status'],'GCPSamples':gs,'MacSamples':x['receipt']['samples']}))
