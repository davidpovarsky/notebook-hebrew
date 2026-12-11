import pathlib,json,hashlib,os,datetime,subprocess,signal,fcntl,stat
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-04')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
M=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':h(p),'bytes':p.stat().st_size}
assert h(E/'PHYSICAL-CLOSURE.json')=='94480a8b59e911e6028c5c1d1da7c9752d77f991c1400a24338e0c1a993c7e80'
assert h(E/'LOCKED-DURABLE-READBACK.json')=='33d36ffbc0d0a8983aa73912ec645f0df5893284ccd8b005e6486d777234bc05'
consent={}
for n in ['CONSENT-ALLOW-01-INTENT.json','CONSENT-ALLOW-01-RESULT.json','CONSENT-STATE.json','CONSENT-DRIVER-RESULT-01.json','CONSENT-DRIVER-RESULT-02.json']:
 p=E/n;v=json.loads(p.read_text())
 consent[n]={'sha256':h(p),'bytes':p.stat().st_size,'data':{k:v.get(k) for k in ['atUTC','AXError','buttonLabel','actualPromptText','status','remainingNativeSeconds','allowCount','observerPID','observerPGID','finishedHelperPIDs','detail'] if k in v}}
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 dirs={}
 for p in [M,M/'Apple Notes']:
  s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode)
  with os.scandir(p) as entries:
   dirs[str(p)]=[{'name':x.name,'isFile':x.is_file(follow_symlinks=False),'isDirectory':x.is_dir(follow_symlinks=False),'isSymlink':x.is_symlink()} for x in entries]
  assert len(dirs[str(p)])<=10
 assert dirs[str(M/'Apple Notes')]==[],dirs
 sessionSHA=h(L/'session-v2.json');assert sessionSHA=='8c0bc78d56b3a621e9d054f6d8f410c7b38fec7025cecb332ee300c811a26611'
 completeness=save('MANAGED-DIRECTORY-READ-COMPLETENESS.json',{'atUTC':now(),'readOnly':True,'existingLockOpenedWithoutCreate':True,'lockDevInode':[os.fstat(fd).st_dev,os.fstat(fd).st_ino],'directScandirRaisesOnAnyError':True,'directoryEntries':dirs,'sessionSHA256':sessionSHA,'noFileWrittenToProductRoots':True})
finally:os.close(fd)
predicate='(processID == 97474 OR processID == 49292 OR processID == 97781) AND subsystem == "com.apple.shortcuts" AND (category == "RunningLifecycle" OR category == "Security" OR category == "Dialog" OR category == "XPCRunner")'
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 06:06:32+0000','--end','2026-12-11 06:07:40+0000','--info','--debug','--predicate',predicate]
out=E/'OWNED-NATIVE-LIFECYCLE-04.json';err=E/'OWNED-NATIVE-LIFECYCLE-04.stderr'
with out.open('xb') as f,err.open('xb') as g:
 p=subprocess.Popen(argv,stdout=f,stderr=g,start_new_session=True)
 try:p.wait(timeout=8)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:p.wait(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait(timeout=.2)
os.chown(out,501,20);os.chown(err,501,20)
lr=save('OWNED-NATIVE-LIFECYCLE-04-RECEIPT.json',{'atUTC':now(),'argv':argv,'processPID':p.pid,'exitCode':p.returncode,'bytes':out.stat().st_size,'sha256':h(out),'stderr':err.read_text()[:2048],'noAppOrGUIInvocation':True,'maximumBytes':2*1024*1024,'boundSatisfied':out.stat().st_size<=2*1024*1024})
assert p.returncode==0 and out.stat().st_size<=2*1024*1024,lr
data=json.loads(out.read_text());selected=[]
for i,row in enumerate(data):
 m=row.get('eventMessage','')
 if row.get('category')=='RunningLifecycle' or any(x in m.lower() for x in ['prompt','permission','selected','cancel','finish','workflow']):
  selected.append({'rawIndex':i,**{k:row.get(k) for k in ['timestamp','processID','category','eventMessage']}})
sel=save('OWNED-NATIVE-LIFECYCLE-04-SELECTION.json',{'sourceSHA256':h(out),'rawEventCount':len(data),'events':selected,'noUnobservedPromptTextInferred':True})
print(json.dumps({'consent':consent,'completeness':completeness,'logReceipt':lr,'selectionReceipt':sel,'events':selected[-60:]},ensure_ascii=False))
