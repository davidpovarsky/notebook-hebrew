import pathlib,json,hashlib,os,datetime,subprocess,signal
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-01')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 p=E/n
 with p.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(E/'PHYSICAL-CLOSURE.json')=='1d8481702bfa227225adc9ff90fcf21f3b5ddd10441eee23f4e4f38fad1c00f3'
prompt=json.loads((E/'CONSENT-PROMPT-01.json').read_text());pid=prompt['CG']['pid']
predicate='(processID == 75929 OR processID == 75924 OR processID == '+str(pid)+') AND subsystem == "com.apple.shortcuts" AND (category == "RunningLifecycle" OR category == "Security" OR category == "Dialog" OR category == "XPCRunner")'
argv=['/usr/bin/log','show','--style','json','--start','2026-12-11 07:15:38+0000','--end','2026-12-11 07:16:09+0000','--info','--debug','--predicate',predicate]
out=E/'OWNED-NATIVE-LIFECYCLE.json';err=E/'OWNED-NATIVE-LIFECYCLE.stderr'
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
receipt=save('OWNED-NATIVE-LIFECYCLE-RECEIPT.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':argv,'helperPID':p.pid,'helperPGID':p.pid,'exitCode':p.returncode,'sourceSHA256':sha(out),'bytes':out.stat().st_size,'maxBytes':2*1024*1024,'stderr':err.read_text()[:2048],'noGUIOrAppInvocation':True})
assert p.returncode==0 and out.stat().st_size<=2*1024*1024
rows=json.loads(out.read_text());selected=[]
for i,row in enumerate(rows):
 m=row.get('eventMessage','')
 if row.get('category')=='RunningLifecycle' or any(x in m.lower() for x in ['output','result','error','finish','cancel','allow']):
  selected.append({'rawIndex':i,**{k:row.get(k) for k in ['timestamp','processID','category','eventMessage']}})
selection=save('OWNED-NATIVE-LIFECYCLE-SELECTION.json',{'sourceSHA256':sha(out),'events':selected,'count':len(rows)})
print(json.dumps({'receipt':receipt,'selection':selection,'events':selected},ensure_ascii=False))
