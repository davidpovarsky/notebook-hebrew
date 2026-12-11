import pathlib,json,hashlib,os,datetime,time,subprocess,signal,plistlib
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-01')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
M=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes')
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
assert hashlib.sha256((E/'PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='b80ab7d270680c00172212d819ad605b267cbd2a77afc05b3a60a234157d8d3b'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
p=subprocess.Popen(pre+['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:o,e=p.communicate(timeout=4)
except subprocess.TimeoutExpired:
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 o,e=p.communicate(timeout=.3);raise
assert p.returncode==0,(p.returncode,e.decode())
prefs=plistlib.loads(o);cfg={'configuration':json.loads(prefs['AppleNotesSync.configuration.v1']),'direction':prefs['AppleNotesSync.direction.v2'],'batchSize':prefs['AppleNotesSync.batchSize.v2']}
before=json.loads((E/'FRESH-ADMISSION-SCOPE.json').read_text())['configuration']
rows=[]
for i in range(2):
 row={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ledgerLexicallyExists':os.path.lexists(L),'managedRootLexicallyExists':os.path.lexists(M)}
 for root in [L,M]:
  assert all(not x.is_symlink() for x in root.parents)
 rows.append(row)
 if not i:time.sleep(.25)
assert all(not x['ledgerLexicallyExists'] and not x['managedRootLexicallyExists'] for x in rows),rows
state=save('DURABLE-ABSENCE-RECONCILIATION.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physicalClosureSHA256':'b80ab7d270680c00172212d819ad605b267cbd2a77afc05b3a60a234157d8d3b','observations':rows,'currentConfiguration':cfg,'configurationExactlyUnchanged':cfg==before,'noLedgerOrDestinationCreated':True,'noStateLockCreatedOrClaimedBecauseOwnedLedgerAbsent':True,'noImportedFilesOrACKExistInOwnedNamespace':True,'noApplicationWorkflowOrNotesMutationByObserver':True,'actualNativeInvocationStillTimedOutWithoutOutput':True,'noRetryAuthorizedByThisReceipt':True,'observerPID':os.getpid(),'defaultsHelperPID':p.pid,'defaultsHelperExited':True})
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 04:33:25+0000','--end','2026-12-11 04:34:29+0000','--info','--debug','--predicate','processID == 25310 OR processID == 25318 OR processID == 25320 OR processID == 25449']
out=E/'OWNED-NATIVE-LOG.json';err=E/'OWNED-NATIVE-LOG.stderr'
with out.open('xb') as f,err.open('xb') as g:
 proc=subprocess.Popen(argv,stdout=f,stderr=g,start_new_session=True)
 try:proc.wait(timeout=8)
 except subprocess.TimeoutExpired:
  try:os.killpg(proc.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:proc.wait(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(proc.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   proc.wait(timeout=.2)
os.chown(out,501,20);os.chown(err,501,20)
assert out.stat().st_size<=2*1024*1024,'Owned diagnostic output exceeded2MiB'
logreceipt=save('OWNED-NATIVE-LOG-RECEIPT.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':argv,'processPID':proc.pid,'processPGID':proc.pid,'exitCode':proc.returncode,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'stderr':err.read_text(),'ownedDiagnosticOnly':True,'noGUIOrAppInvocation':True})
messages=[]
if proc.returncode==0:
 try:
  data=json.loads(out.read_text())
  for row in data:
   if isinstance(row,dict) and any(w in row.get('eventMessage','').lower() for w in ['intent','workflow','error','permission','denied','fail','endpoint','connect']):
    messages.append({k:row.get(k) for k in ['timestamp','processID','subsystem','category','eventMessage']})
 except Exception as ex:messages=[{'parseError':repr(ex)}]
print(json.dumps({'durableReadback':state,'configurationExactlyUnchanged':cfg==before,'logReceipt':logreceipt,'logBytes':out.stat().st_size,'logExitCode':proc.returncode,'messageCount':len(messages),'firstMessages':messages[:25],'lastMessages':messages[-15:]},ensure_ascii=False))
