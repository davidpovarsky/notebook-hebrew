import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,stat
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6');A=R/'same-document-reload5-01';Q=R/'closed-appkit5-compiler-cache-qualification-02';E=R/'retire-closed-appkit5-three-caches-01';D=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert not(E/'PHYSICAL-CLOSURE.json').exists() and sha(E/'RESULT.json')=='77d4857a5de61cd97697df55f33f0f711766b50c32130d2cd1d889c2c9f16e46'
j=json.loads((E/'RESULT.json').read_text());assert j['controllerPID']==j['privatePG']==75107 and not j['deletionInvoked'] and j['pathsChanged']==[] and j['retiredPaths']==[]
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=8).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and(int(f[0])==75107 or int(f[2])==75107):rows.append(f)
 samples.append({'at':utc(),'remaining':rows});assert not rows
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 assert sha(Q/'PROTECTED-DERIVED-MANIFEST.json')=='bef4eb871a4b9e0154b4cd2a357c8200c2d63bd5819b56f53e6e5434234ae7c5'
 baseline=json.loads((Q/'PROTECTED-DERIVED-MANIFEST.json').read_text())
 for row in baseline['files']:
  p=D/row['path'];st=p.lstat();assert stat.S_IMODE(st.st_mode)==row['mode']
  if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target']
  else:assert stat.S_ISREG(st.st_mode)and st.st_size==row['bytes']and sha(p)==row['sha256']
 assert sha(Q/'ACCEPTED-RAW-MANIFEST.json')=='fc72af131952ac3ce0a36718c9f5890e041519c65857cc3eb18ded1a1d6bc159'
 raw=json.loads((Q/'ACCEPTED-RAW-MANIFEST.json').read_text())
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file()and p.stat().st_size==row['bytes']and stat.S_IMODE(p.stat().st_mode)==row['mode']and sha(p)==row['sha256']
 manifest=json.loads((A/'SOURCE.json').read_text());assert len(manifest['files'])==420
 for row in manifest['files']:
  p=R/'source'/row['path'];assert p.is_file()and sha(p)==row['sha256']and p.stat().st_mode&0o777==int(row['mode'],8)
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
st=os.statvfs('/System/Volumes/Data')
v={'at':utc(),'closed':True,'resultSHA256':sha(E/'RESULT.json'),'controllerPID':75107,'recordedPrivatePG':75107,'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'allCaptured14565EntriesSource420RawExact':True,'deletionInvoked':False,'retiredPaths':[],'currentAllocation':0,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,'classificationRefusal':'SDK .pcm uses observed Mach-O cffaedfe container; CPCH-only guard refused before mutation. No claim that this is not a compiled module.'}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}))
