import pathlib,json,hashlib,os,subprocess,time,datetime,selectors,signal
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-claim-recovery-01')
D=E/'OWNED-REQUEST-LOG-01';assert not D.exists()
start=time.monotonic();whole=30;limit=16*1024*1024
D.mkdir();os.chown(D,501,20)
predicate='(process == "tccd" OR process == "UserNotificationCenter") AND (eventMessage CONTAINS "65865" OR eventMessage CONTAINS "AppleEvents" OR eventMessage CONTAINS "Notes" OR eventMessage CONTAINS "sshd-keygen-wrapper")'
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 18:22:45+0000','--end','2026-12-11 18:23:05+0000','--info','--debug','--predicate',predicate]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v):
 p=D/n;b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':h(p),'bytes':len(b)}
entry=put('ENTRY.json',{'atUTC':now(),'PID':os.getpid(),'PGID':os.getpgrp(),'wholeSeconds':30,'maximumOutputBytes':limit,'maximumRSSForecastBytes':268435456,'argv':argv,'readOnly':True,'noAppleEventsNoTCCDatabaseNoGUI':True})
proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
child=put('PROCESS.json',{'atUTC':now(),'PID':proc.pid,'PGID':proc.pid,'startNewSession':True,'argv':argv})
sel=selectors.DefaultSelector();sel.register(proc.stdout,selectors.EVENT_READ,'stdout');sel.register(proc.stderr,selectors.EVENT_READ,'stderr')
outputs={'stdout':D/'RAW.json','stderr':D/'STDERR.txt'}
handles={k:p.open('xb')for k,p in outputs.items()};total=0;reason='NATURAL_EXIT';signals=[]
try:
 while sel.get_map():
  remaining=8-(time.monotonic()-start)
  if remaining<=0:reason='LOG_READ_TIMEOUT_8_SECONDS';break
  events=sel.select(min(.2,remaining))
  for key,_ in events:
   data=os.read(key.fileobj.fileno(),min(65536,limit-total+1))
   if not data:sel.unregister(key.fileobj);continue
   room=limit-total
   if len(data)>room:
    handles[key.data].write(data[:room]);total+=room;reason='OUTPUT_LIMIT_16_MIB';break
   handles[key.data].write(data);total+=len(data)
  if reason!='NATURAL_EXIT':break
finally:
 if proc.poll()is None:
  try:os.killpg(proc.pid,signal.SIGTERM);signals.append({'PGID':proc.pid,'signal':'SIGTERM','atUTC':now()})
  except ProcessLookupError:pass
  try:proc.wait(timeout=1)
  except subprocess.TimeoutExpired:
   try:os.killpg(proc.pid,signal.SIGKILL);signals.append({'PGID':proc.pid,'signal':'SIGKILL','atUTC':now()})
   except ProcessLookupError:pass
   proc.wait(timeout=1)
 else:proc.wait(timeout=1)
 for f in handles.values():f.flush();os.fsync(f.fileno());f.close()
 sel.close()
 for p in outputs.values():os.chown(p,501,20)
samples=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,pgid=,comm='],capture_output=True,text=True,timeout=min(3,whole-(time.monotonic()-start)),check=True).stdout
 rows=[v for line in raw.splitlines()if len(v:=line.split(None,2))==3 and(int(v[0])==proc.pid or int(v[1])==proc.pid)]
 samples.append({'atUTC':now(),'remainingChildRows':rows});assert not rows,rows
 if i==0:time.sleep(1)
raw=outputs['stdout'].read_bytes();parsed=None;parseError=None
try:parsed=json.loads(raw)
except Exception as ex:parseError=repr(ex)
events=[]
if isinstance(parsed,list):
 for index,r in enumerate(parsed):
  if isinstance(r,dict):events.append({'rawIndex':index,**{k:r.get(k)for k in ['timestamp','processID','processImagePath','senderImagePath','subsystem','category','eventMessage']}})
receipt=put('RESULT.json',{'atUTC':now(),'entry':entry,'process':child,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'argv':argv,'exitCode':proc.returncode,'reason':reason,'elapsedSeconds':round(time.monotonic()-start,3),'raw':{'path':str(outputs['stdout']),'sha256':h(outputs['stdout']),'bytes':len(raw)},'stderr':{'path':str(outputs['stderr']),'sha256':h(outputs['stderr']),'bytes':outputs['stderr'].stat().st_size},'outputTruncated':reason=='OUTPUT_LIMIT_16_MIB','parseError':parseError,'childClosureSamples':samples,'signals':signals,'noApplicationNotesOrGUIAction':True,'noTCCDatabaseAccess':True})
selection=put('SELECTION.json',{'atUTC':now(),'rawSHA256':h(outputs['stdout']),'events':events,'eventCount':len(events)})
print(json.dumps({'receipt':receipt,'selection':selection,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'events':events,'readOnly':True},ensure_ascii=False))
