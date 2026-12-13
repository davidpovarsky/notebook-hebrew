import sys
sys.dont_write_bytecode=True
import os,json,stat,hashlib,signal,resource,socket
from pathlib import Path
signal.alarm(20)
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
assert socket.gethostname()=='development-server' and os.geteuid()==0
E=Path("/mnt/development/projects/evidence/notebook-cache-archive-qualify01-26e7cb82-20261213-3ffe18bd/actual-01")
NAMES=json.loads("[\"TRANSPORT-RESULT.json\",\"PHYSICAL-CLOSURE.json\",\"import-STDERR.log\",\"import-STDOUT.log\",\"import-SSH-ENTRY.json\",\"import-PHYSICAL-STDOUT.log\",\"import-PHYSICAL-STDERR.log\",\"ADMISSION.actual.json\"]")
rows={};total=0
for name in NAMES:
 p=E/name
 fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==0
  b=f.read(65537);t=os.fstat(f.fileno())
 assert len(b)==s.st_size<=65536
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 total+=len(b);assert total<=98304
 rows[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'content':b.decode('utf-8'),'identity':{'device':str(s.st_dev),'inode':str(s.st_ino),'mtimeNS':str(s.st_mtime_ns),'ctimeNS':str(s.st_ctime_ns)}}
signal.alarm(0)
print(json.dumps({'schema':'NotebookExactGCPRawCustody.v1','files':rows,'totalBytes':total,'childrenLaunched':0,'MacCalls':0,'filesystemWrites':False},separators=(',',':')),flush=True)
