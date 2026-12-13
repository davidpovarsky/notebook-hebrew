import sys
sys.dont_write_bytecode=True
import os,time,stat,json,hashlib,resource,datetime,shutil
from pathlib import Path
START=time.monotonic();END=START+25
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
resource.setrlimit(resource.RLIMIT_NPROC,(0,0))
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-03')
def proc_id():
 t=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
 return dict(pid=os.getpid(),pgid=int(t[2]),birthTicks=int(t[19]),uid=os.getuid(),gid=os.getgid())
print(json.dumps(dict(event='RETAINED_PIF_METADATA_ENTRY',identity=proc_id(),childrenAllowed=0,compiler=False,tests=False,writes=False)),flush=True)
assert os.getuid()==999 and 1003 in os.getgroups()
mem={x.split(':',1)[0]:int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')}
fresh=dict(availableRAM=mem['MemAvailable'],freeDisk=shutil.disk_usage(ROOT).free)
assert fresh['availableRAM']>=9529458688 and fresh['freeDisk']>=7876902912
def identity(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,bytes=s.st_size,mtimeNS=str(s.st_mtime_ns),ctimeNS=str(s.st_ctime_ns))
def read(p,maximum):
 assert time.monotonic()<END
 s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and s.st_uid==999 and s.st_size<=maximum,str(p)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  assert identity(os.fstat(fd))==identity(s)
  data=b''
  while True:
   assert time.monotonic()<END
   b=os.read(fd,65536)
   if not b:break
   data+=b;assert len(data)<=maximum
  assert len(data)==s.st_size and identity(os.fstat(fd))==identity(s)==identity(os.lstat(p))
 finally:os.close(fd)
 return data,identity(s)
for name,pin in [('RESULT.json','8fb4bb5c6dba7cca2c124c6ed87ece751619437dd17da0c19d0c5ba637d8cf83'),('PHYSICAL-CLOSURE.json','b5c8db762c97c07d2ec60e4e9631c8bb15ce1afff49afb2d5772b21c3cb61c7f')]:
 b,_=read(ROOT/name,1048576);assert hashlib.sha256(b).hexdigest()==pin
for p in [ROOT,ROOT/'build']:
 s=os.lstat(p);assert stat.S_ISDIR(s.st_mode) and s.st_uid==999,str(p)
pif=ROOT/'build/manifest.pif'
result=dict(schema='NotebookRetainedSwiftBuildPIFRead.v1',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),path=str(pif),identity=proc_id(),freshCapacity=fresh,readOnly=True,compilerStarted=False,testsRun=False,children=0)
try:s=os.lstat(pif)
except FileNotFoundError:
 result['exactPathAbsent']=True;result['fallbackMetadata']=[]
 for base in [ROOT/'build',ROOT/'build/out']:
  for e in sorted(os.scandir(base),key=lambda x:x.name):
   assert time.monotonic()<END and len(result['fallbackMetadata'])<128
   s=os.lstat(e.path)
   result['fallbackMetadata'].append(dict(path=str(Path(e.path).relative_to(ROOT)),identity=identity(s),symlinkTarget=os.readlink(e.path) if stat.S_ISLNK(s.st_mode) else None))
else:
 raw,before=read(pif,16777216)
 data=json.loads(raw)
 result.update(exactPathAbsent=False,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),fileIdentity=before,topType=type(data).__name__,topCount=len(data),matches=[])
 def inspect(x,path):
  assert time.monotonic()<END
  if isinstance(x,dict):
   vals=[x.get(k) for k in ['name','productName','productReferenceName','identifier','guid','GUID']]
   if any(isinstance(v,str) and 'NotesRichImportTests' in v for v in vals):
    encoded=json.dumps(x,ensure_ascii=False,sort_keys=True)
    assert len(result['matches'])<32
    if len(encoded.encode())<=65536:result['matches'].append(dict(jsonPath=path,record=x,recordComplete=True))
    else:result['matches'].append(dict(jsonPath=path,keys=list(x),recordSHA256=hashlib.sha256(encoded.encode()).hexdigest(),recordBytes=len(encoded.encode()),recordComplete=False))
   for k,v in x.items():inspect(v,path+'/'+str(k))
  elif isinstance(x,list):
   for i,v in enumerate(x):inspect(v,path+'/'+str(i))
 inspect(data,'')
 result['literalRunnerOccurrences']=raw.count(b'NotesRichImportTests-test-runner')
 result['rawIdentityStable']=identity(os.lstat(pif))==before
result.update(duration=time.monotonic()-START,maxRSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,writes=0)
out=json.dumps(result,ensure_ascii=False,sort_keys=True)
assert len(out.encode())<=1048576 and time.monotonic()<END
print(out,flush=True)
