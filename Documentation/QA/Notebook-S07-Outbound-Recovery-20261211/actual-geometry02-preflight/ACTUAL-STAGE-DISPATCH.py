import pathlib,json,hashlib,subprocess,shlex,datetime,os,io,contextlib,time
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-claim-recovery02-geometry-preparation')
s=P/'STAGE-MAC1-FILES.py';assert hashlib.sha256(s.read_bytes()).hexdigest()=='1b8b9f652b5dc454e2188d13c56f44e962cb4517999b7560d75edfd127536ff8'
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T19:55:00+00:00')
remote="""import pathlib,os,json,subprocess,re,datetime,socket
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04'
receipt=pathlib.Path('/Users/m1/builds/notebook-authoring-e56-5d1c1ec6/original-swiftpm-build20-02/PHYSICAL-CLOSURE.json')
import hashlib
assert hashlib.sha256(receipt.read_bytes()).hexdigest()=='24162c8d9febe545314cbd49e3a25572cc1866b3df5fdfe2405361c9cc3d644f'
def read(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
rows=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.PurePath(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:rows.append(x)
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
pct=int(re.search(r'free percentage:\\s*(\\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']))
free=int(read(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
v={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'helperPID':os.getpid(),'helperPGID':os.getpgrp(),'pressure':pressure,'memoryFreePercent':pct,'availableRAMBytes':ram*pct//100,'freeDiskBytes':free,'unknownProducerRows':rows,'InspectorFullSHA256':hashlib.sha256(receipt.read_bytes()).hexdigest(),'InspectorFutureScope':0,'peerFutureNewDiskBytes':553648128,'peerFutureRAMBytes':805306368,'transitConservativeRAMBytes':268435456,'transitConservativeNewBytes':16777216,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'ownNewDiskBytes':33554432,'ownRAMBytes':268435456}
v['fits']=not rows and pressure==1 and free>=v['peerFutureNewDiskBytes']+v['osDiskReserveBytes']+v['ownNewDiskBytes'] and v['availableRAMBytes']>=v['peerFutureRAMBytes']+v['osRAMReserveBytes']+v['ownRAMBytes']
print(json.dumps(v))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,text=True,timeout=20);assert r.returncode==0,r.stderr[-2000:]
join=json.loads(r.stdout)
p=P/'GEOMETRY02-JOIN-PREFLIGHT-02.json'
with p.open('x')as f:json.dump(join,f,indent=2);f.write('\n')
os.chown(p,999,999)
assert join['fits'],join
entry={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'GCPPID':os.getpid(),'GCPPGID':os.getpgrp(),'stageSHA256':hashlib.sha256(s.read_bytes()).hexdigest(),'maxSeconds':120,'rootGrantStartBy':'2026-12-11T19:55:00Z','join':join,'oneStageOnly':True,'noNativeAdmission':True}
p=P/'GEOMETRY02-STAGE-DISPATCH-ENTRY.json'
with p.open('x')as f:json.dump(entry,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,999,999)
start=time.monotonic();out=io.StringIO()
with contextlib.redirect_stdout(out):
 ns={'__name__':'__main__','__file__':str(s)};exec(compile(s.read_text(),str(s),'exec'),ns,ns)
v=json.loads(out.getvalue())
print(json.dumps({'status':'STAGE_COMPLETE','entry':entry,'elapsedSeconds':time.monotonic()-start,'MacReceipt':{'path':v['path'],'sha256':v['sha256']},'MacPID':v['receipt']['helperPID'],'MacPGID':v['receipt']['helperPGID'],'files':v['receipt']['files'],'sourceGuardObservation':v['receipt']['observation'],'noNativeAdmission':True}))
