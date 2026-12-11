import pathlib,json,hashlib,base64,os,subprocess,time,datetime
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-01')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'PHYSICAL-CLOSURE.json')=='656ac558d919c0626f91e4553d9c12ad5619645932275ddd6b41dcc9ad6e7249'
assert sha(E/'LOCKED-OUTGOING-RECOVERY.json')=='a11c9c079a8550fd75f419589bab3f67027c87fad3bebca72c15749e8c970c64'
pids=set();groups=set();sources=[]
for name in ['FOREGROUND-NOTIFICATION-READONLY.json','FOREGROUND-NOTIFICATION-IMAGE-RECEIPT.json']:
 p=E/name;x=json.loads(p.read_text());sources.append({'name':name,'sha256':sha(p)})
 for k in ['observerPID','operatorPID']:
  if isinstance(x.get(k),int):pids.add(x[k])
 for k in ['observerPGID','operatorPGID']:
  if isinstance(x.get(k),int):groups.add(x[k])
 for pid in x.get('finishedHelperPIDs',[]):
  assert isinstance(pid,int);pids.add(pid);groups.add(pid)
assert pids=={74867,74868,74869,74871,75229,75230},pids
assert groups=={74865,74868,74869,74871,75226,75230},groups
assert 38950 not in pids and 38950 not in groups
samples=[]
for i in range(2):
 s=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 rows=[z for l in s.splitlines()if len(z:=l.split(None,3))==4 and(int(z[0])in pids or int(z[2])in groups)]
 samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remainingRecordedRows':rows});assert not rows,rows
 if i==0:time.sleep(5)
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED','recordedPIDs':sorted(pids),'recordedPGIDs':sorted(groups),'samples':samples,'custodySources':sources,'basePhysicalSHA256':sha(E/'PHYSICAL-CLOSURE.json'),'lockedSHA256':sha(E/'LOCKED-OUTGOING-RECOVERY.json'),'notificationOwnerIsNotOurProcess':38950,'noSignals':True,'noInputs':True,'noAXOrAppleEventsOrTCCAccess':True,'allRecordedMetadataHelpersReturned':True,'wholePhaseAlreadyEnded':True}
p=E/'PHYSICAL-NOTIFICATION-OBSERVERS-SUPPLEMENT.json'
with p.open('x')as f:json.dump(o,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
files=[];total=0
for q in sorted(E.rglob('*')):
 assert not q.is_symlink()
 if q.is_file():
  b=q.read_bytes();total+=len(b);assert total<=2*1024*1024
  files.append({'relative':str(q.relative_to(E)),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'base64':base64.b64encode(b).decode()})
print(json.dumps({'MacEvidence':str(E),'totalBytes':total,'files':files,'supplement':{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size},'samples':samples}))
