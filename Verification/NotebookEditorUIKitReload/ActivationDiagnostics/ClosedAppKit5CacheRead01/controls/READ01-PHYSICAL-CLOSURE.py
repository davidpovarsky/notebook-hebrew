import pathlib,json,hashlib,os,fcntl,subprocess,time,datetime
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6');A=R/'same-document-reload5-01';E=R/'closed-appkit5-compiler-cache-qualification-01'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert not(E/'PHYSICAL-CLOSURE.json').exists() and sha(E/'RESULT.json')=='3f4db28244265db0d0f6207f6c0deeb83c7bebd1a419295b25155c86b548b386'
j=json.loads((E/'RESULT.json').read_text());assert j['controllerPID']==j['privatePG']==71486 and j['status']=='FAILED' and not j['deletionInvoked'] and j['pathsChanged']==[]
samples=[]
for n in range(2):
 rows=[]
 for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],text=True,timeout=8).splitlines():
  f=line.strip().split(None,3)
  if len(f)==4 and(int(f[0])==71486 or int(f[2])==71486):rows.append(f)
 samples.append({'at':utc(),'remaining':rows});assert not rows,rows
 if n==0:time.sleep(1)
handles=[]
try:
 for p in j['normalLocks']:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB);handles.append(h)
 assert sha(A/'RESULT.json')=='9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e'
 assert sha(A/'PHYSICAL-CLOSURE.json')=='c6f65447b6fe8ddc740c50f4cfd80a8e73ddde8f64824220852c892c185abf68'
 assert sha(A/'SOURCE.json')=='c533b1c523cf8e2ec1e927dd20012e2936bc7bdb6042016a3f05c3847822d297'
 assert sha(A/'storage-plan.json')=='3e43c2a7a0f30ee204c458e658528213fb420bee5aca48651922e23b852c181b'
 manifest=json.loads((A/'SOURCE.json').read_text());assert len(manifest['files'])==420
 for f in manifest['files']:
  p=R/'source'/f['path'];assert p.is_file() and sha(p)==f['sha256'] and p.stat().st_mode&0o777==int(f['mode'],8)
 assert sha(A/'native.log')=='04eb7429be44f15dffa8a89850f9b835f098504ad0d97f7aa004017c2f9f2e7a'
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
st=os.statvfs('/System/Volumes/Data')
v={'at':utc(),'closed':True,'controllerPID':71486,'recordedPrivatePG':71486,'resultSHA256':sha(E/'RESULT.json'),'absenceSamples':samples,'normalLocksFree':j['normalLocks'],'sourceFilesPreserved':420,'original5PASSResultAndRawPreserved':True,'candidateEnumerationStarted':False,'qualificationComplete':False,'deletionInvoked':False,'pathsChanged':[],'sourceOfRefusal':'Recorded free5,185,175,552 is below the conservative read disk threshold; original assertion text was not field-specific. No candidate scan or removal occurred.','failedDiskThresholdBytes':32*1024**2+int((.3125+.5+4)*1024**3),'recordedFailureFreeBytes':j['freeDiskBytes'],'currentFreeDiskBytes':st.f_bavail*st.f_frsize,'returned':{'RAMGiB':.25,'NEWBytes':32*1024**2},'currentAllocation':0,'noAutomaticSuccessor':True}
(E/'PHYSICAL-CLOSURE.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'physical':v,'sha256':sha(E/'PHYSICAL-CLOSURE.json')}))
