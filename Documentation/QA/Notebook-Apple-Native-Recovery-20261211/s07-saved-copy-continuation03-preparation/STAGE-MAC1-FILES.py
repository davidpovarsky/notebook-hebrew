import pathlib,json,hashlib,base64,subprocess,shlex,os
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-saved-copy-continuation03-preparation')
# Exact reviewed source bindings; no runtime admission or native action is created by this stage.
spec=[
('RUNNER.py', 'RUNNER.py', '3b2014f883e860130bc9f561e35916d5311e9f3ae3d0fd0e109e861063131cf0'),
('UI-PLAN.json', 'UI-PLAN.json', '0d8f914486ae6d56b1e8d04fbd700a269654c0907322e62ff731381987331e24'),
('OBSERVE-OWN-UI.py', 'OBSERVE-OWN-UI.py', '3be2105026441493f0a90cac54b95f8f60880795c89f678339e6882f268517f0'),
('UI-INPUT.py', 'UI-INPUT.py', '9bee313e98cd22333f6f491ba20afbb82cd146a048c85c1fe7454c1b1979b97b'),
('UI-CALL.py', 'UI-CALL.py', 'dee824495964b19f62315e9d64179c05fc52917b8b406e5e9ba39e9b037f32f7'),
('S07-STATE-FENCES.py', 'S07-STATE-FENCES.py', '05693ca8a04aee007d9afdbb30ed99169d9228bfa0014d5c9c829798d99c3bc4')]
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
proofs += [{'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/PHYSICAL-CLOSURE.json', 'sha256': '6ec020b3e1242c303c5a1e2a4e8b10e3ec2ad45bd0178bd8ee9d18280c20661d'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/PHYSICAL-TITLE-HIT-SUPPLEMENT.json', 'sha256': '22784ffccc91223bd6e345251e09bf449b793b705aedf5a6d2d7c9bebb684583'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/LOCKED-QUEUE-RECONCILIATION.json', 'sha256': '257b4be45a56375adc7c7a1480ea6245694e0de0c9ce28d9b32d9b2b7894a2d9'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/SAVED-BYTES-CHECKPOINT.json', 'sha256': '3efcdd7962db79948148f1a88f989fbf4296b32c18630ba0e2bf88432d512440'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-01-INTENT.json', 'sha256': '88408a7d4ff1c16e8879433bf050ce3f93c5c756a7ff171e8ace253988873513'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-01-RESULT.json', 'sha256': '1dcbb9cf3ce43a58bfdd9479a2ec80b5e4a2e84548b475dae07c3564dbd844f1'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-03-INTENT.json', 'sha256': '922cdc143dc94e1dc85492da58eb8f0a004e1decb15f57888d379342ba662df6'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-03-RESULT.json', 'sha256': 'eb6b1aa97754f096727f98516f1fe0369217930daecfb58d72e9b0947a8a88d5'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-04-INTENT.json', 'sha256': '082a6fbb8b4467c535e2c1fe765db98b62ad488ae1c7654b357c06db170263b1'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-INPUT-04-RESULT.json', 'sha256': '432711de0b77a63f7c4504afd5806e6116a9034ef94ceda0759f5d9b3ab0f740'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-OBSERVATION-07.json', 'sha256': 'b7d10e5bc4e46a87cec544366ba5f4bca719d3cb3e32ee4bcd9cf8b468c7b77c'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-new-ui-copy-01/UI-OBSERVATION-07-WINDOW-00.png', 'sha256': '8b3b72eb11a746d33f9556c0484b0ed33ff5887823fadbda157893cff78823fc'}]
proofs += [{'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/PHYSICAL-CLOSURE.json', 'sha256': 'bdfed190332643449ed77c6cb554e25c04f9737645252c57cc63d0e0daa90cb5'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/PHYSICAL-PARTIAL-REASON-SUPPLEMENT.json', 'sha256': '128932eb175979f65edaa835947241961535094c7cd92dda1ec553042fe9bcfd'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/LOCKED-QUEUE-RECONCILIATION.json', 'sha256': 'f3f5b6cf1198073f68dcbc1bc12ecfc68f1de52c6b4e752ba9925e60a89824a4'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/PHASE-RESULT.json', 'sha256': 'c8fb4c2bbe339929e45a99ac5b8068e0b7f4a2a7592f6694d752d141ed343dcf'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/UI-OBSERVATION-05.json', 'sha256': 'd4e370ad0a21414481bde0261810c452562dd53d9942ec6d5949b937cf523265'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-01/UI-OBSERVATION-05-WINDOW-00.png', 'sha256': '4c283c42c5dde633cfe1f9d9d5f5dd7342a041124f566329054897beba39dc92'}]
proofs += [{'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/PHYSICAL-CLOSURE.json', 'sha256': '699307b364b9ee3b794397b2ed7e11e3a887ed12f3f68dff9df7204c6b871220'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/PHYSICAL-METADATA-SUPPLEMENT.json', 'sha256': 'e43e55ad3e65f364cfe7b5618fe2c2b4eb2304bafe4c5fda093a25c2c5ddb82e'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/LOCKED-QUEUE-RECONCILIATION.json', 'sha256': 'e1293e7d64316fb77483042c6336bcdbb1c94f5afe0c233d86463e43b98884fb'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/PHASE-RESULT.json', 'sha256': 'ea93fbf2e5d707b44d4f74e7527d024da10f0261fa058934eee6f0af107033f0'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/UI-INPUT-06-INTENT.json', 'sha256': '738f804c171d1d280d22dbd523719d407efa1126e7f48c6c80aa9b95213b4f39'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/UI-INPUT-06-RESULT.json', 'sha256': 'e216ff941dc519a4076eaa22b00f9499af71ff95ddde2e009f8f4f1f743ad9c4'}, {'path': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02/SAVED-BYTES-CHECKPOINT.json', 'sha256': 'ae4b7e066c46c91d36c6a1f439149f56c345a81f95e25eada402157433e394da'}]
APP='/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app/'
proofs += [{'path':APP+n,'sha256':h}for n,h in {
'Contents/MacOS/Notebook':'e57534a6e9a1fd75fcddb80a08e1ea28781008698ece1322451d5148a0a0eb4b',
'Contents/Frameworks/NotebookKit.framework/Versions/A/NotebookKit':'87ffc1558a8b604d3f53ebb6c2abb31dc870fc95dc5c5d0522357da9ead99ead',
'Contents/Resources/Metadata.appintents/extract.actionsdata':'a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80'}.items()]
remote=r"""import pathlib,json,hashlib,base64,sys,os,subprocess,re,shutil,time,datetime,fcntl,resource
start=time.monotonic();v=json.loads(sys.stdin.buffer.read(2097152))
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence');E=B/'qa-s07-saved-copy-continuation-03'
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
