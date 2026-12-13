import pathlib,json,hashlib,os,datetime,subprocess,shlex,base64
R=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-dc2c86-run01')
remote=r"""import pathlib,json,hashlib,os,datetime,subprocess,signal,base64,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-dc2c86-run01')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(E/'PHYSICAL-CLOSURE.json')=='1dde1ca31cf4a97e20a52e5a585740f017d6457f5a0851b7630b4d3d00591f7d'
assert h(E/'LOCKED-OUTBOX-RECONCILIATION.json')=='6a2aa7fb934ac2e024a4c5af5b525224237093f318da332e47f8df7fc1c60ef2'
predicate='(processID == 64296 OR processID == 64501 OR processID == 64295 OR processID == 64280) AND subsystem == "com.apple.shortcuts" AND (category == "RunningLifecycle" OR category == "Security" OR category == "Dialog" OR category == "XPCRunner")'
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 18:18:10+0000','--end','2026-12-11 18:19:18+0000','--info','--debug','--predicate',predicate]
out=E/'OWNED-NATIVE-LIFECYCLE-01.json';err=E/'OWNED-NATIVE-LIFECYCLE-01.stderr'
def put(n,v):
 p=E/n
 with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':h(p),'bytes':p.stat().st_size}
start=datetime.datetime.now(datetime.timezone.utc).isoformat();signals=[]
with out.open('xb')as f,err.open('xb')as g:
 proc=subprocess.Popen(argv,stdout=f,stderr=g,start_new_session=True)
 try:proc.wait(timeout=8)
 except subprocess.TimeoutExpired:
  try:os.killpg(proc.pid,signal.SIGTERM);signals.append({'pid':proc.pid,'pgid':proc.pid,'signal':'SIGTERM'})
  except ProcessLookupError:pass
  try:proc.wait(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(proc.pid,signal.SIGKILL);signals.append({'pid':proc.pid,'pgid':proc.pid,'signal':'SIGKILL'})
   except ProcessLookupError:pass
   proc.wait(timeout=.2)
os.chown(out,501,20);os.chown(err,501,20)
samples=[]
for k in range(2):
 rows=subprocess.run(['/bin/ps','-axo','pid=,pgid=,args='],capture_output=True,text=True,timeout=3,check=True).stdout
 remaining=[s for line in rows.splitlines()if len(s:=line.split(None,2))==3 and(int(s[0])==proc.pid or int(s[1])==proc.pid)]
 assert not remaining,remaining
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remaining':remaining})
 if k==0:time.sleep(1)
lr=put('OWNED-NATIVE-LIFECYCLE-01-RECEIPT.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'startedAtUTC':start,'argv':argv,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'processPID':proc.pid,'processPGID':proc.pid,'exitCode':proc.returncode,'bytes':out.stat().st_size,'sha256':h(out),'stderr':err.read_text()[:2048],'noAppOrGUIInvocation':True,'maximumBytes':2097152,'boundSatisfied':out.stat().st_size<=2097152,'signals':signals,'readChildClosure':samples})
assert proc.returncode==0 and out.stat().st_size<=2097152,lr
data=json.loads(out.read_text());selected=[]
for i,row in enumerate(data):
 m=row.get('eventMessage','')
 if row.get('category')=='RunningLifecycle' or any(x in m.lower()for x in ['prompt','permission','cancel','finish','workflow']):
  selected.append({'rawIndex':i,**{k:row.get(k)for k in ['timestamp','processID','category','eventMessage']}})
sel=put('OWNED-NATIVE-LIFECYCLE-01-SELECTION.json',{'sourceSHA256':h(out),'rawEventCount':len(data),'events':selected,'noUnobservedPromptTextInferred':True})
files=[]
for p in [out,err,E/'OWNED-NATIVE-LIFECYCLE-01-RECEIPT.json',E/'OWNED-NATIVE-LIFECYCLE-01-SELECTION.json']:
 b=p.read_bytes();files.append({'name':p.name,'sha256':h(p),'bytes':len(b),'base64':base64.b64encode(b).decode()})
print(json.dumps({'logReceipt':lr,'selectionReceipt':sel,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'events':selected,'files':files},ensure_ascii=False))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,text=True,timeout=20)
assert r.returncode==0,r.stderr[:4000]
v=json.loads(r.stdout);files=[]
for x in v.pop('files'):
 b=base64.b64decode(x.pop('base64'),validate=True);assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
 p=R/x['name']
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,999,999);files.append(x)
remote2="import subprocess,json,time,datetime\nsamples=[]\nfor k in range(2):\n o=subprocess.run(['/bin/ps','-axo','pid=,pgid=,args='],capture_output=True,text=True,timeout=3,check=True).stdout\n rows=[s for l in o.splitlines()if len(s:=l.split(None,2))==3 and(int(s[0])=="+str(v['observerPID'])+" or int(s[1])=="+str(v['observerPGID'])+")]\n assert not rows,rows\n samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows})\n if k==0:time.sleep(1)\nprint(json.dumps({'status':'PHYSICALLY_CLOSED','observerPID':"+str(v['observerPID'])+",'observerPGID':"+str(v['observerPGID'])+",'samples':samples,'noApplicationNotesOrGUIAction':True}))"
q=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote2)],capture_output=True,text=True,timeout=10);assert q.returncode==0,q.stderr[:2000]
closure=json.loads(q.stdout);closure['logReceipt']=v['logReceipt'];closure['files']=files
b=(json.dumps(closure,ensure_ascii=False,indent=2)+'\n').encode();p=R/'LIFECYCLE-READ-PHYSICAL-CLOSURE.json'
with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
os.chown(p,999,999)
print(json.dumps({'logReceipt':v['logReceipt'],'selectionReceipt':v['selectionReceipt'],'physical':{'path':str(p),'sha256':hashlib.sha256(b).hexdigest()},'events':v['events']},ensure_ascii=False))
