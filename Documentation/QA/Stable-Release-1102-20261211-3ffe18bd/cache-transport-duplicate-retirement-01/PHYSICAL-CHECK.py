import os,json,subprocess,time,hashlib,datetime
p="/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-import-01/PACKET-RETIREMENT-20261211-2152.json"
samples=[]
for i in range(2):
 r=subprocess.run(['/bin/ps','-axo','pid=,pgid=,command='],capture_output=True,text=True,check=True,timeout=5)
 rows=[]
 for x in r.stdout.splitlines():
  a=x.strip().split(None,2)
  if len(a)>=2 and (int(a[0]) in [28716,28715] or int(a[1])==28715):rows.append(x)
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRows':rows});assert not rows
 if i==0:time.sleep(5)
b=open(p,'rb').read();d=json.loads(b);assert not os.path.lexists(d['path'])
for n,sha in d['preservedProofs'].items():assert hashlib.sha256(open(os.path.join(os.path.dirname(p),n),'rb').read()).hexdigest()==sha
v=os.statvfs(p)
print(json.dumps({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'FULLY_RETURNED','retirementReceiptSHA256':hashlib.sha256(b).hexdigest(),'retirementReceipt':d,'samples':samples,'freeBytes':v.f_bavail*v.f_frsize,'observerPID':os.getpid(),'observerPGID':os.getpgrp()}))
