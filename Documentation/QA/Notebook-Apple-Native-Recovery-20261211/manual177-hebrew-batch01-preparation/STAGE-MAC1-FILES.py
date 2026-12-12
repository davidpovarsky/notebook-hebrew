import pathlib,json,hashlib,base64,subprocess,shlex,os
B=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes')
P=B/'manual177-hebrew-batch01-preparation'
spec={'RUNNER.py':'1bcc0d4ce1bdbb96b5bdd2d11049b55c16a97a7c766b7504a1f6334a97c0879a','CONSENT-DRIVER.py':'2787a4b46cf6ed7c619e1fe9a529813b66ec7c33af5915f90510912b9063bade','PLAN-02.json':'7578fdb2851e5764d1f064655bd48bb19b07728cc3e0313c76ceb7703b60e7e7','MATERIALIZED177-EPOCH12-BINDING.diff':'1863ff22274974e920da9abf0fbccfa8191d8e9cfb8b4f2b86adfe58f041bc5c','BINDING-INVERSE-CHECK.json':'434a2213c63c464c7c499ac809e3b1fbe21ca8f716b5a18aef22044db7da04f6','MANUAL-177.cherri':'f6e9e24e06e5e3a09528d7b166dfe511d26fbc9169762d8a3128277398846e4e','MANUAL-177.signed.shortcut':'0f9ebf2524d890b42063906c8ffb9dfe120e6868872ff65561c68b4a8298d789','MANUAL-177.unsigned.shortcut':'98f1c43a17fbea096420e5df1e102800fd7845fe94ce2f1e50fbc7253b16966d'}
files=[]
for n,h in spec.items():
 b=(P/n).read_bytes();assert hashlib.sha256(b).hexdigest()==h;files.append({'name':n,'sha256':h,'bytes':len(b),'base64':base64.b64encode(b).decode()})
old=B/'manual175-nextbatch03-preparation/STAGED-COMPLETE-INPUTS.json'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='a4394f27718518a490b399bdefd527143437362c1bb7628cdd7eeaeaf75437be'
proofs=[x for x in json.loads(old.read_text())['staticRequiredInputs'] if '/qa-session6d04-recovery-control-run-05/' not in x['path'] and '/qa-manual175-copy-items01/' not in x['path']]
MB='/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/'
for n,h in {
'qa-session6d04-recovery-control-run-06/PHYSICAL-CLOSURE-FULL.json':'0c1036745ca8635778e4102983b8296ad0cbd11c1cbfe6737cd994caff805f07',
'qa-session6d04-recovery-control-run-06/LOCKED-DURABLE-RECONCILIATION.json':'89d160e5dfa5b01fe4ff008e28e443c6c3277d589ce3e4a94ee63ea437cb89e5',
'qa-session6d04-recovery-control-run-06/POST-RECOVERY-session-v2.json':'ca1d10e0d88058e2565b308d21500815d3bbf43d1230038247cde62163066532',
'qa-session6d04-recovery-control-run-06/RECOVERY-QUALIFIED.json':'04e6afbc485ffa81f267e04ba65d8ad22ff867c03dd9672a6c7f1fad8ea933d2',
'qa-manual177-materialized-import01/IMPORT-QUALIFIED.json':'e424ac8c4d51c492339613f47c76dfd5b5fdd8803596499219cc2a4f722d7736',
'qa-manual177-materialized-import01/CURRENT-NATIVE-GRAPH.json':'bd06903dde6ea1f35510cf52d5054391bffdd668c3d6009a43203a5ea0dfe2bc',
'qa-manual177-materialized-import01/PHYSICAL-CLOSURE.json':'f6527d259fbd34049730f587ad05348d18d4b811d4787196414c7f7cdf4bcaff'}.items():proofs.append({'path':MB+n,'sha256':h})
remote=r"""import pathlib,json,hashlib,base64,sys,os,subprocess,re,shutil,time,datetime,fcntl,resource
start=time.monotonic();v=json.loads(sys.stdin.buffer.read(2097152))
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence');E=B/'qa-manual177-hebrew-batch-01'
assert not os.path.lexists(E),'Existing namespace: inspect, no overwrite/retry'
def read(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
unknown=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:unknown.append(x)
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']));pct=int(re.search(r'free percentage:\s*(\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']));free=shutil.disk_usage(B).free
observation={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'unknownProducerRows':unknown,'actualFreeDiskBytes':free,'actualAvailableRAMBytes':ram*pct//100,'pressure':pressure,'ownMaxNewDiskBytes':33554432,'ownMaxRSSBytes':268435456,'peerFutureNewDiskBytes':536870912,'peerFutureRAMBytes':536870912,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560}
assert not unknown and pressure==1 and free>=4865392640 and ram*pct//100>=3489660928,observation
verified=[]
for x in v['proofs']:
 p=pathlib.Path(x['path']);assert p.is_file() and not p.is_symlink()
 assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],str(p)
 verified.append({'path':str(p),'sha256':x['sha256'],'bytes':p.stat().st_size})
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
try:
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert hashlib.sha256((L/'session-v2.json').read_bytes()).hexdigest()=='ca1d10e0d88058e2565b308d21500815d3bbf43d1230038247cde62163066532'
 assert hashlib.sha256((L/'state.json').read_bytes()).hexdigest()=='52d04e9631ea4263df4f0a3c0649c85bab4cf8c69dd32c6da0bcce7edbbcdc0f'
finally:os.close(fd)
E.mkdir();os.chown(E,501,20);out=[]
for x in v['files']:
 assert pathlib.PurePath(x['name']).name==x['name'];b=base64.b64decode(x['base64'],validate=True)
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];p=E/x['name']
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
 out.append({'path':str(p),'bytes':len(b),'sha256':x['sha256'],'uid':p.stat().st_uid,'gid':p.stat().st_gid})
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':out,'staticRequiredInputs':verified,'observation':observation,'noNativeOrProductAction':True,'admissionWritten':False,'helperPID':os.getpid(),'helperPGID':os.getpgrp(),'elapsedSeconds':time.monotonic()-start,'maxRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
assert o['elapsedSeconds']<120 and o['maxRSSBytes']<=268435456
p=E/'STAGED-COMPLETE-INPUTS.json'
with p.open('x') as f:json.dump(o,f,indent=2);f.write('\n')
os.chown(p,501,20);print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'receipt':o}))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],input=json.dumps({'files':files,'proofs':proofs}).encode(),capture_output=True,timeout=120)
assert r.returncode==0,r.stderr.decode(errors='replace')[:2500]
x=json.loads(r.stdout);p=P/'STAGED-COMPLETE-INPUTS.json'
with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
os.chown(p,999,999);print(json.dumps(x))
