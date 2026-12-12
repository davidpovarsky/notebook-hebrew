import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime,stat,collections
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6');A=R/'same-document-reload5-01';E=R/'closed-appkit5-compiler-cache-qualification-02';D=pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb')as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert not(E/'PHYSICAL-CLOSURE.json').exists() and sha(E/'RESULT.json')=='d5fd7f3e048e2f328d9af5066db4f8054040c27422b5db9adba4f624b2523abd'
j=json.loads((E/'RESULT.json').read_text());assert j['controllerPID']==j['privatePG']==72610 and not j['deletionInvoked'] and j['pathsChanged']==[]
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=8).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and(int(f[0])==72610 or int(f[2])==72610):rows.append(f)
 samples.append({'at':utc(),'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 assert sha(E/'PROTECTED-DERIVED-MANIFEST.json')==j['protectedManifestSHA256']
 protected=json.loads((E/'PROTECTED-DERIVED-MANIFEST.json').read_text())
 for row in protected['files']:
  p=D/row['path']
  if row['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==row['target']
  else:assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256']
 assert sha(E/'ACCEPTED-RAW-MANIFEST.json')==j['rawManifestSHA256']
 raw=json.loads((E/'ACCEPTED-RAW-MANIFEST.json').read_text())
 for row in raw['files']:
  p=pathlib.Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and sha(p)==row['sha256']
 manifest=json.loads((A/'SOURCE.json').read_text());assert len(manifest['files'])==420
 for row in manifest['files']:
  p=R/'source'/row['path'];assert p.is_file() and sha(p)==row['sha256'] and p.stat().st_mode&0o777==int(row['mode'],8)
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
prefix=collections.defaultdict(lambda:{'files':0,'logicalBytes':0})
for row in protected['files']:
 if row['kind']=='file':
  for depth in [1,2,3]:
   parts=row['path'].split('/')
   if len(parts)>depth:
    x=prefix['/'.join(parts[:depth])];x['files']+=1;x['logicalBytes']+=row['bytes']
summary=[dict(path=k,**v)for k,v in sorted(prefix.items())if v['logicalBytes']>8*1024**2]
st=os.statvfs('/System/Volumes/Data')
v={'at':utc(),'closed':True,'resultSHA256':sha(E/'RESULT.json'),'controllerPID':72610,'recordedPrivatePG':72610,'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'source420AndAccepted5RawExact':True,'allCapturedDerived14565EntriesExact':True,'protectedRegularBytes':j['protectedRegularBytes'],'protectedManifestSHA256':j['protectedManifestSHA256'],'candidatePathsSelectedByInitialPattern':j['candidateCount'],'noDeletionCandidatePromoted':True,'deletionInvoked':False,'pathsChanged':[],'currentAllocation':0,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'freeDiskBytes':st.f_bavail*st.f_frsize,'nativeCasesExecuted':0,'currentDebugResolvesTo':j['debugRoot']}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n')
(E/'CAPTURED-PREFIX-SIZES.json').write_text(json.dumps({'at':utc(),'sourceManifestSHA256':j['protectedManifestSHA256'],'fromAlreadyCapturedFilesNotNewScan':True,'prefixes':summary},indent=2)+'\n')
print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json'),'prefixes':summary}))
