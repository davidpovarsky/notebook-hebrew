import signal,datetime
def outerTimeout(signum,frame):raise TimeoutError('Original exact stage external58s envelope expired')
signal.signal(signal.SIGALRM,outerTimeout);signal.alarm(58)
assert datetime.datetime.now(datetime.timezone.utc)<=datetime.datetime.fromisoformat('2026-12-11T16:24:00+00:00'),'No late stage entry'
import pathlib,json,hashlib,subprocess,shlex,os,datetime
S=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-saved-copy-continuation02-preparation/STAGE-MAC1-FILES.py')
assert hashlib.sha256(S.read_bytes()).hexdigest()=='80e13617af780b580f3e24dc56f4478b8f24b82ea69a67ccf0ef59f6f2d25c2f'
q=S.parent/'STAGE-JOINED-ADMISSION.json';assert not q.exists()
remote=r"""import pathlib,subprocess,re,shutil,json,os,datetime,resource
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence')
assert not os.path.lexists(B/'qa-s07-saved-copy-continuation-02')
def r(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
unknown=[]
for line in r(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']:unknown.append(x)
gauge=[]
rows={}
for line in r(['/bin/ps','-axo','pid=,ppid=,pgid=,args=']).splitlines():
 x=line.split(None,3)
 if len(x)==4:rows[int(x[0])]=x
ancestors=set();pid=os.getpid()
while pid in rows and pid not in ancestors:
 ancestors.add(pid);pid=int(rows[pid][1])
for pid,x in rows.items():
 if pid not in ancestors and re.search(r'/Users/m1/builds/[^\\s]*gauge[^\\s]*',x[3],re.I):gauge.append(x)
pressure=int(r(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']));pct=int(re.search(r'free percentage:\s*(\d+)%',r(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(r(['/usr/sbin/sysctl','-n','hw.memsize']));free=shutil.disk_usage(B).free
v={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'unknownProducerRows':unknown,'observedGaugeRows':gauge,'pressure':pressure,'freeDiskBytes':free,'availableRAMBytes':ram*pct//100,'ownNewDiskBytes':33554432,'ownRAMBytes':268435456,'peerFutureNewDiskBytes':5536870912,'peerFutureRAMBytes':2684354560,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'requiredDiskBytes':9865392640,'requiredRAMBytes':5637144576,'noNativeAction':True}
v['knownGaugePrep']={'PID':30428,'PGID':30428,'scope':'429265','newDiskBytes':5000000000,'RAMBytes':2147483648,'compilerPhaseAdmitted':False}
v['admitted']=not unknown and all(int(x[2])==30428 for x in gauge) and pressure==1 and free>=v['requiredDiskBytes']and ram*pct//100>=v['requiredRAMBytes']
print(json.dumps(v))
"""
c=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,timeout=30,check=True)
v=json.loads(c.stdout);v['rootAuthorization']='root-S07-cont02-stage-20261211T1620-refresh: exact02 source stage only, full Gauge prep5,000,000,000B NEW/2GiB RAM plus ordinary.5/.5; external58s whole envelope; no native admission';v['returnedPeerPhysical']={'mountedBFT':'55aeba1c8d46065c066ea0571d6e4d21713d8ba8c4a77de139523ddbc18eee62','priorS07':'bdfed190332643449ed77c6cb554e25c04f9737645252c57cc63d0e0daa90cb5','priorSupplement':'128932eb175979f65edaa835947241961535094c7cd92dda1ec553042fe9bcfd'};v['stageSourceSHA256']=hashlib.sha256(S.read_bytes()).hexdigest();v['innerLegacyOrdinaryFloorRetainedAndSupplemented']=True
with q.open('x')as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(q,999,999);print(json.dumps({'joinedAdmission':v,'receiptSHA256':hashlib.sha256(q.read_bytes()).hexdigest()}),flush=True)
assert v['admitted'],'No stage dispatched; actual full joined resource guard refused'
assert (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(v['atUTC'])).total_seconds()<=120
exec(compile(S.read_text(),str(S),'exec'),{'__name__':'__main__'})

signal.alarm(0)
