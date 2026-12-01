from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,plistlib,re,hashlib,sys
d=Path('/Users/m1/builds/notebook-hebrew-release-20261127/validation/native-20261201/NormalControls-1e6abbf')
stage=d/'PRO-01-S07-Followup-Direct';stage.mkdir()
now=lambda:datetime.now(timezone.utc).isoformat()
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
held='17F90528-7D64-4CA2-B9A8-C0B7DCC85589'
target='F97C6F1C-1BC2-432F-9A7D-9E5FFFBEE7CE'
stateRoot=Path.home()/'Library/Application Support/AppleNotesSync'/target
dest=Path.home()/'Downloads/Notebook SDK 1e6 Fresh Acceptance 20261201'
app=d/'Notebook Hebrew QA 1e6.app/Contents/MacOS/Notebook'
assert dest.is_dir() and len(list(dest.rglob('*.md')))==5, 'Synthetic destination must be readable in the authorized host context'
assert digest(app)=='7490c8d08b13cd73e47bff929ff7fa21a9a1aae3e036ec683e832f1afdbdebd0'
assert subprocess.check_output(['/bin/ps','-p','37602','-o','comm='],text=True).strip()==str(app)
assert digest(d/'Outgoing/Additional/Notebook S07 Marker Replay Scope QA 1e6.shortcut')=='e1dc7ac0b79234d591148173b1c6e7d26a90e944363e4f229559485dfab456e0'
ps=subprocess.check_output(['/bin/ps','-axo','pid=,command='],text=True)
assert not any('/usr/bin/shortcuts run ' in line for line in ps.splitlines()),'A native Shortcut is already running'
defaults=plistlib.loads(subprocess.check_output(['/usr/bin/defaults','export','com.davidpovarsky.NotebookHebrew','-']))
cfg=json.loads(defaults['AppleNotesSync.configuration.v1'])
assert cfg['identifier']==target and cfg['destinationName']==dest.name and not cfg['automatically']
assert defaults['AppleNotesSync.direction.v2']=='both'
state=lambda:json.loads((stateRoot/'state.json').read_bytes())
before=state()
assert {x['id'] for x in before['outbox']}=={held} and set(before['outboxLeaseIDs'])=={held}
assert held not in before.get('acknowledged',[])
outbox=before['outbox'];leases=before['outboxLeaseIDs'];ack=before.get('acknowledged',[])
rows=subprocess.check_output(['/usr/bin/shortcuts','list','--show-identifiers'],text=True,timeout=20)
name='Notebook S07 Marker Replay Scope QA 1e6';shortcut='B50EB809-BC8E-4BE1-8D1D-751962C9DC96'
assert re.findall(r'^'+re.escape(name)+r' \(([A-F0-9-]{36})\)$',rows,re.M)==[shortcut]
r={'owner':'PRO-01 native_acceptance','conversationID':'conv-3b3f1c5888e048daa80dd707b6a202fc','sourceSHA':'1e6abbfbd22de34eef7d9ee634ec7a50000662ba','gate':'Supplemental native S07 content readback with uncertain outbox retained','state':'RUNNING','startedAt':now(),'shortcutUUID':shortcut,'beforeStateSHA256':digest(stateRoot/'state.json'),'beforeSessionSHA256':digest(stateRoot/'session-v2.json')}
def save():(stage/'run.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
save()
with (stage/'stdout.log').open('x') as so,(stage/'stderr.log').open('x') as se:
 p=subprocess.Popen(['/usr/bin/shortcuts','run',shortcut,'--output-path',str(stage/'output')],stdout=so,stderr=se)
 r['pid']=p.pid;save()
 try:r['exitCode']=p.wait(timeout=260)
 except subprocess.TimeoutExpired:
  p.terminate();r.update(exitCode=p.wait(timeout=10),timedOut=True)
after=state();ss=json.loads((stateRoot/'session-v2.json').read_bytes())
r.update(finishedAt=now(),state='ENDED',outboxUnchanged=after['outbox']==outbox,leaseUnchanged=after['outboxLeaseIDs']==leases,acknowledgedUnchanged=after.get('acknowledged',[])==ack,heldOperationACKed=held in after.get('acknowledged',[]),sessionStatus=ss['status'],sessionCommitted=len(ss['committed']),sessionTotal=len(ss['manifest']),afterStateSHA256=digest(stateRoot/'state.json'),afterSessionSHA256=digest(stateRoot/'session-v2.json'))
if (stage/'output').is_file():
 try:r['output']=json.loads((stage/'output').read_bytes())
 except Exception:r['outputSHA256']=digest(stage/'output')
files=list(dest.rglob('*.md'))
create=[p for p in files if p.name=='Notebook S07 Create 1e6 QA 20261201T1303Z.md']
append=[p for p in files if p.name=='Notebook Local QA 08 — PNG image.md']
r['createFileCount']=len(create);r['appendFileCount']=len(append)
if len(create)==len(append)==1:
 ct=create[0].read_text();at=append[0].read_text()
 r.update(createBodyCount=ct.count('NBQA_S07_CREATE_BODY_1E6_20261201T1303Z'),createMarkerCount=ct.lower().count('608c108d-8bb7-4a58-9b1e-2bda15a3064b'),appendBodyCount=at.count('NBQA_S07_PREWRITE_APPEND_1E6_20261201T1303Z'),appendMarkerCount=at.lower().count('91851ecf-6b9a-4327-b0ed-4a66f49bbe2e'))
 r['markdownSHA256']={p.name:digest(p) for p in create+append}
assets={p.suffix:set() for p in dest.rglob('*') if p.is_file() and p.suffix in ('.pdf','.png')}
for p in dest.rglob('*'):
 if p.is_file() and p.suffix in assets:assets[p.suffix].add(digest(p))
r['assets']={k:sorted(v) for k,v in assets.items()}
r['assetsPreserved']='c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f' in assets.get('.pdf',set()) and '64a28ab0c1f7f5001d70c989307eecc0a452b33eb97d0a3d5d8dfb0e9c56e435' in assets.get('.png',set())
if r['exitCode']==0 and r['outboxUnchanged'] and r['leaseUnchanged'] and r['acknowledgedUnchanged'] and not r['heldOperationACKed'] and r.get('createBodyCount')==r.get('createMarkerCount')==r.get('appendBodyCount')==r.get('appendMarkerCount')==1 and r['assetsPreserved']:
 r['state']='PASSED_NATIVE_S07_SUPPLEMENTAL_READBACK'
save();print(json.dumps(r,ensure_ascii=False))
