import os,sys,pathlib,json,hashlib,datetime,shutil,subprocess
PREFLIGHT=ROOT_FILL_FRESH_DUAL_HOST_READ
AD=ROOT_FILL_FRESH_ROOT_ADMISSION
W=pathlib.Path("/mnt/development/projects/notebook-apple-evidence-delivery-3ffe18bd/Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/unsigned-archive-transfer-01")
B=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd')
C=B/'stable-release-1102-unsigned-archive-transfer-01-control';E=B/'stable-release-1102-unsigned-archive-transfer-01'
now=datetime.datetime.now(datetime.timezone.utc)
assert AD['rootGranted'] is True and AD['owner']=='/root/apple_notes_sync'
assert now<=datetime.datetime.fromisoformat(AD['startByUTC'])
assert AD['currentDualHostPeerJoinConfirmed'] and AD['noUnreconciledPacketWriter']
assert 0<=(now-datetime.datetime.fromisoformat(PREFLIGHT['atUTC'])).total_seconds()<=120,'Fresh dual-host check expired before entry'
assert not C.exists()and not E.exists()
assert shutil.disk_usage(B).free>=98*1024**2+AD['peerGCPBudgetBytes']
mem={k:int(v.strip().split()[0])*1024 for k,v in (x.split(':',1)for x in pathlib.Path('/proc/meminfo').read_text().splitlines())}
assert mem['MemAvailable']>=AD['gcpPeerRAMForecastBytes']+268435456,'Fresh GCP peer plus original own.25GiB does not fit'
for h in PREFLIGHT['hosts']:
 assert h['exit']==0 and h['result']['capacityFits'] and h['result']['pressure']==1
 # Retained simulator service daemons are not new compiler allocations.
 assert not [x for x in h['result']['heavyRows']if not any(k in pathlib.PurePosixPath(x['command']).name.lower()for k in ('coresimulatorservice','simulatortrampoline','coresimulatorbridge'))]
src=next(x['result']for x in PREFLIGHT['hosts']if x['role']=='source');dst=next(x['result']for x in PREFLIGHT['hosts']if x['role']=='target')
assert src['packet']['noOpenHandles']and dst['target']['lexicallyAbsent']and dst['target']['parentNotSymlink']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(W/'STREAM-UNSIGNED-ARCHIVE.py')=='e0b3e6c845ca5a813d4b759763205248f06d1a61df98fbf6e7996f5c777f63b8'
assert sha(W/'STREAM-PLAN.json')=='892786ef568f79d547ad26e9fd0c79d6b1643b9b8a28b09347a3923dc80ff4f5'
if os.getpgrp()!=os.getpid():os.setsid()
C.mkdir();os.chown(C,999,1003)
def save(n,d):
 p=C/n;raw=(json.dumps(d,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(raw)
 os.chown(p,999,1003);return hashlib.sha256(raw).hexdigest()
ph=save('DUAL-HOST-PREFLIGHT.json',PREFLIGHT)
ad=dict(AD)
assert ad['totalSeconds']==180 and ad['workSeconds']==150
assert ad['ownNewDiskBytes']==134217728 and ad['ownRAMBytes']==268435456
assert ad['planSHA256']==sha(W/'STREAM-PLAN.json') and ad['controllerSHA256']==sha(W/'STREAM-UNSIGNED-ARCHIVE.py')
assert 0<(datetime.datetime.fromisoformat(ad['latestWholeStopUTC'])-now).total_seconds()<=180
assert src['hostname']=='b9c3396a-d75c-4700-870e-9cb7387c97ae' and dst['hostname']=='109bcd84-6a7a-475f-9c53-0cf427912d04'
assert src['requiredDiskBytes']==ad['Mac2ResourceJoin']['requiredDiskBytes']
assert src['requiredRAMBytes']==ad['Mac2ResourceJoin']['requiredRAMBytes']
assert dst['requiredDiskBytes']==ad['osDiskBytes']+ad['peerDiskBytes']+ad['ownNewDiskBytes']
assert dst['requiredRAMBytes']==ad['osRAMBytes']+ad['peerRAMBytes']+ad['ownRAMBytes']
pl=json.loads((W/'STREAM-PLAN.json').read_bytes())
assert src['packet']['path']==pl['sourcePacketPath']
assert src['packet']['sha256']==pl['packetSHA256'] and src['packet']['bytes']==pl['packetBytes']
assert dst['target']['path']==str(pathlib.Path(pl['targetPacketPath']).parent.parent)
ad.update(actualPreflightSHA256=ph,actualPreflightPath=str(C/'DUAL-HOST-PREFLIGHT.json'),gcpMemAvailableBytes=mem['MemAvailable'])
ah=save('ADMISSION.json',ad)
entry={'atUTC':now.isoformat(),'pid':os.getpid(),'pgid':os.getpgrp(),'admissionSHA256':ah,'wholeDeadlineUTC':ad['latestWholeStopUTC'],'sourcePacketBytes':pl['packetBytes'],'sourcePacketSHA256':pl['packetSHA256'],'evidence':str(E)}
save('DISPATCH.json',entry)
print(json.dumps({'status':'DISPATCHING_ORIGINAL_STREAM','entry':entry}),flush=True)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.execv(sys.executable,[sys.executable,str(W/'STREAM-UNSIGNED-ARCHIVE.py'),str(C/'ADMISSION.json'),str(E)])
