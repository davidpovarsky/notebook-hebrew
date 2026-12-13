import pathlib,json,hashlib,base64,subprocess,shlex,os
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-ui-copy-preparation')
# Exact reviewed source bindings; no runtime admission or native action is created by this stage.
spec=[
('RUNNER.py', 'RUNNER.py', '85bf3b25454171cdebf56db7d0e28ce40154c617bd88f54fa319b16848f5d4d0'),
('UI-PLAN.json', 'UI-PLAN.json', '1b86c06c6d977b68acee8bee7d836a08d02d1649843a1a8a0710d861da5cb131'),
('OBSERVE-OWN-UI.py', 'OBSERVE-OWN-UI.py', '149e6903ea96c373d92c3534b362687c3f707d7f064fe3ef09c48f40b9a61942'),
('UI-INPUT.py', 'UI-INPUT.py', '5fa32f154fd28a3f21b3e6fbaff68ad5a639a333d14cf7777215b022ac7f48ae'),
('UI-CALL.py', 'UI-CALL.py', '86b073adc6c55b2eb1f1c193b9d46da739472de296b610d50956528a7d8df75e'),
('S07-STATE-FENCES.py', 'S07-STATE-FENCES.py', '6ca7ab8ea242e6bf09c2dc8330eec20cefbbb2f336c0dbfd476348ed7caf1680')]
files=[]
for name,source,h in spec:
 b=(P/source).read_bytes();assert hashlib.sha256(b).hexdigest()==h
 files.append({'name':name,'sha256':h,'bytes':len(b),'base64':base64.b64encode(b).decode()})
MB='/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/'
proofs=[{'path':MB+n,'sha256':h}for n,h in {
'qa-managed-notes-ui-cold-01/PHYSICAL-CLOSURE.json':'7ab3f1699febd55e7f149742ac22396515cb817d07eeec931c53cac28016bc94',
'qa-managed-notes-ui-cold-01/LOCKED-NOTES-PRESERVATION.json':'6517d115314de2716e75200d38470db9f4ca123e58e02b9db8b19acf9c4958c6',
'qa-managed-notes-ui-cold-01/UI-DONE.json':'08047853a8a59deac132227f9ccaa62fe47734fdce754d363a390176c3f6c77e',
'qa-managed-notes-ui-warm-01/PHYSICAL-CLOSURE.json':'4061e48f952522527d02d6b9d5ac0c57845e542510bffb0f0036874c0475a995',
'qa-managed-notes-ui-warm-01/LOCKED-NOTES-PRESERVATION.json':'3a0d9f73fec83f114900f1d5eac1cd6305c5177860bc5ec7626d3a3ef2458d3d',
'qa-managed-notes-ui-warm-01/UI-DONE.json':'7a0431b66b32967916da82f65307a501275a84e7f5d6842832b9fbe6203a1e6a',
'qa-manual177-hebrew-batch-01/PHYSICAL-CLOSURE.json':'bf41ade20440f4382b132bed4936abafdb37435a4691d24105a0299c114a8f4b',
'qa-manual177-hebrew-batch-01/LOCKED-DURABLE-RECONCILIATION.json':'45ef86cf2a9a649f70cb2284dad38545e4d56a216ab7b55919b99ada1dd8b918',
'qa-manual177-hebrew-batch-01/POST-BATCH-session-v2.json':'2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067',
'qa-manual177-hebrew-batch-01/POST-BATCH-state.json':'5abc5f8e56bb059ef24a2a96222dc06786ff47ca541959372c6fdb5e7db50a0b',
'shortcuts-raw-webarchive-v1-attempt03/PICKER-HELPER-03.py':'8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0'}.items()]
APP='/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app/'
proofs += [{'path':APP+n,'sha256':h}for n,h in {
'Contents/MacOS/Notebook':'e57534a6e9a1fd75fcddb80a08e1ea28781008698ece1322451d5148a0a0eb4b',
'Contents/Frameworks/NotebookKit.framework/Versions/A/NotebookKit':'87ffc1558a8b604d3f53ebb6c2abb31dc870fc95dc5c5d0522357da9ead99ead',
'Contents/Resources/Metadata.appintents/extract.actionsdata':'a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80'}.items()]
remote=r"""import pathlib,json,hashlib,base64,sys,os,subprocess,re,shutil,time,datetime,fcntl,resource
start=time.monotonic();v=json.loads(sys.stdin.buffer.read(2097152))
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence');E=B/'qa-s07-new-ui-copy-01'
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
 assert hashlib.sha256((L/'session-v2.json').read_bytes()).hexdigest()=='2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
 assert hashlib.sha256((L/'state.json').read_bytes()).hexdigest()=='5abc5f8e56bb059ef24a2a96222dc06786ff47ca541959372c6fdb5e7db50a0b'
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
with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
os.chown(p,999,999);print(json.dumps(x))
