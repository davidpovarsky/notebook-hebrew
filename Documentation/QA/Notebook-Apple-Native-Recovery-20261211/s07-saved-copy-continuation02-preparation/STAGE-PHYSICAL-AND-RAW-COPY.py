import pathlib,json,subprocess,shlex,os,hashlib
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-saved-copy-continuation02-preparation')
remote=r"""import pathlib,json,hashlib,os,subprocess,time,datetime
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-saved-copy-continuation-02')
s=E/'STAGED-COMPLETE-INPUTS.json';assert hashlib.sha256(s.read_bytes()).hexdigest()=='63018886a07280957ab4424fa3046413a9fbdb870f12e9d3d9ec03aae2847023'
v=json.loads(s.read_text());pid=v['helperPID'];pg=v['helperPGID'];obs=[]
for i in range(2):
 raw=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=4,check=True).stdout
 rows=[x.strip().split(None,3)for x in raw.splitlines()if x.strip()]
 live=[x for x in rows if int(x[0])in(pid,31414) or int(x[2])in(pg,31407)]
 unknown=[x for x in rows if len(x)==4 and pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest']]
 obs.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'liveStagePIDOrGroup':live,'newProducerRows':unknown})
 assert not live,obs[-1]
 if i==0:time.sleep(5)
checked=[]
for x in v['files']:
 p=pathlib.Path(x['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'] and (p.stat().st_uid,p.stat().st_gid)==(501,20)
 checked.append(x)
absence={n:not os.path.lexists(E/n)for n in ['PHASE-ADMISSION.json','LAUNCH-INTENT.json','LAUNCH-PROCESS.json','PHASE-RESULT.json']}
assert all(absence.values()),absence
o={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PHYSICALLY_CLOSED','stageReceiptSHA256':hashlib.sha256(s.read_bytes()).hexdigest(),'recordedStagePID':pid,'recordedStagePGID':pg,'additionalFreshGuardPID':31414,'additionalFreshGuardPGID':31407,'fullJoinedAdmissionSHA256':'a651df6b10442b0f8c2a91b0823702690c89071a3e26d1a55c96e29185c19e39','observations':obs,'filesReadback':checked,'nativePhaseAbsent':absence,'signals':0,'allFutureStageResourceScopeReturned':True,'noNativeOrGUIAllocation':True}
p=E/'STAGE-PHYSICAL-CLOSURE.json'
with p.open('x')as f:json.dump(o,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20);print(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'receipt':o}))
"""
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)],capture_output=True,timeout=20);assert r.returncode==0,r.stderr.decode(errors='replace')[:2000]
x=json.loads(r.stdout);p=P/'STAGE-PHYSICAL-CLOSURE.json'
with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
os.chown(p,999,999);print(json.dumps(x))

import base64
rawscript="from pathlib import Path\nimport json,base64,hashlib\nE=Path("+repr(x['path'])+").parent\nprint(json.dumps([{'name':n,'bytes':len((E/n).read_bytes()),'sha256':hashlib.sha256((E/n).read_bytes()).hexdigest(),'base64':base64.b64encode((E/n).read_bytes()).decode()}for n in ['STAGED-COMPLETE-INPUTS.json','STAGE-PHYSICAL-CLOSURE.json']]))"
z=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(rawscript)],capture_output=True,timeout=15,check=True)
rows=json.loads(z.stdout)
for row in rows:
 b=base64.b64decode(row.pop('base64'),validate=True);assert hashlib.sha256(b).hexdigest()==row['sha256']
 dest=P/(row['name'][:-5]+'.mac-raw.json')
 with dest.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(dest,999,999);row['localRawPath']=str(dest)
print(json.dumps({'byteExactRawReceipts':rows}))
