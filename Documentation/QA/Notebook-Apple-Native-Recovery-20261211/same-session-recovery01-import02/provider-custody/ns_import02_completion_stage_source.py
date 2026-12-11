import pathlib,json,base64,hashlib,subprocess,shlex,os,datetime
S=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/same-session-recovery01-preparation/import02-completion01')
files=[]
for n in ['RECOVERY-CONTROL-IMPORT.py','IMPORT-PLAN.json','IMPORT-LAUNCHER.py']:
 p=S/n;b=p.read_bytes();files.append({'name':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'b64':base64.b64encode(b).decode()})
target='/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01'
remote="""import pathlib,json,sys,os,base64,hashlib,datetime,subprocess,re
v=json.loads(sys.stdin.read());D=pathlib.Path(v['target']);assert not os.path.lexists(D)
assert all(not p.is_symlink() for p in D.parents)
D.mkdir();os.chown(D,501,20);rows=[]
for x in v['files']:
 b=base64.b64decode(x['b64'],validate=True);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
 p=D/x['name']
 with p.open('xb') as f:f.write(b)
 os.chown(p,501,20);s=p.stat();rows.append({'name':x['name'],'bytes':s.st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'uid':s.st_uid,'gid':s.st_gid})
def cmd(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
pressure=int(cmd(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
disk=int(cmd(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
memory=cmd(['/usr/bin/memory_pressure','-Q']);pct=int(re.search(r'free percentage:\\s*(\\d+)%',memory).group(1))
physical=int(cmd(['/usr/sbin/sysctl','-n','hw.memsize']))
a={'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'delegatedAdmission':'Root explicitly authorized worker-issued fresh admission for exact existing-preview correction after actual fit and old closure.','phase':'qa-session6d04-recovery-control-import02-complete01','exclusiveNativeGUI':True,'maxEnvelopeSeconds':60,'ownMaxNewDiskBytes':33554432,'ownMaxRSSBytes':268435456,'operatorSHA256':'760b3d8cae6584253b6d9fa62c23ce0b4df4c146b17eecdd564e5b2fed7136bd','planSHA256':'c71888ac220ae14de3f4841c562eb178f0f4bc1da3711cce437d1cb1876ca811','signedSHA256':'555ab33e44ca2508c6517c2f0bd6b6cc1fd90b4c261e7c294eb15b3067208dab','maximumOpen':0,'reuseExistingPreview':True,'maximumAddShortcut':1,'maximumCopy':1,'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'osDiskReserveBytes':4*1024**3,'osRAMReserveBytes':2*1024**3,'peerFutureNewDiskBytes':int(5.125*1024**3),'peerFutureRAMBytes':int(4.25*1024**3),'peers':{'callbackBFT04':{'newDiskGiB':3,'ramGiB':3},'signExport':{'newDiskGiB':2,'ramGiB':.75},'metadata':{'newDiskGiB':.125,'ramGiB':.5}},'actualPressure':pressure,'actualFreeDiskBytes':disk,'actualEstimatedFreeRAMBytes':physical*pct//100,'actualRAMPercent':pct,'physicalRAMBytes':physical,'priorPhysicalClosureSHA256':'701f34153b857a62a9eff3115a62cb9c854ddf2ae2264b4c8f76af2a3ef86133'}
a['requiredDiskBytes']=a['ownMaxNewDiskBytes']+a['peerFutureNewDiskBytes']+a['osDiskReserveBytes'];a['requiredRAMBytes']=a['ownMaxRSSBytes']+a['peerFutureRAMBytes']+a['osRAMReserveBytes']
fit=pressure==1 and disk>=a['requiredDiskBytes'] and a['actualEstimatedFreeRAMBytes']>=a['requiredRAMBytes']
p=D/('PHASE-ADMISSION.json' if fit else 'NOT-ADMITTED-CAPACITY.json')
with p.open('x') as f:json.dump(a,f,indent=2);f.write('\\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({'target':str(D),'files':rows,'admitted':fit,'admissionPath':str(p),'admissionSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'admission':a,'noGUIYet':True}))
"""
argv=['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)]
r=subprocess.run(argv,input=json.dumps({'target':target,'files':files}),capture_output=True,text=True,timeout=20,check=True);v=json.loads(r.stdout)
p=S/'MAC-STAGE-AND-ADMISSION.json'
with p.open('x') as f:json.dump(v,f,indent=2);f.write('\n')
os.chown(p,999,999)
print(json.dumps({'stageReceiptSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'stage':v}))
