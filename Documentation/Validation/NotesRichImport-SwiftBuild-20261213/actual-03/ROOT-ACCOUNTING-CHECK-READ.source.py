import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat,resource
from pathlib import Path
START=time.monotonic();END=START+15
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
BASE=Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/root-accounting03-fault-check-01')
def read(p):
 s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and s.st_size<=131072
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  raw=os.read(fd,131073);assert len(raw)==s.st_size and os.fstat(fd).st_ino==s.st_ino==os.lstat(p).st_ino
 finally:os.close(fd)
 return raw
st=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
identity=dict(pid=os.getpid(),pgid=os.getpgrp(),birthTicks=int(st[19]),uid=os.getuid())
print(json.dumps(dict(event='OWNED_ROOT_CHECK_RECEIPT_READ',identity=identity,children=0)),flush=True)
raw=read(BASE/'CUSTODY.json')
assert len(raw)==1152 and hashlib.sha256(raw).hexdigest()=='f66f75d71b08442b8927cbd6f49b523fff6abf4cdf7f62664e3f0b25226145e6'
names=sorted(os.listdir(BASE));assert len(names)==7 and all('/' not in n for n in names)
rows=[]
for n in names:
 assert time.monotonic()<END
 b=read(BASE/n);rows.append(dict(name=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),text=b.decode('utf-8')))
assert sum(x['bytes'] for x in rows)<1048576
assert read(BASE/'CUSTODY.json')==raw
print(json.dumps(dict(outcome='SEVEN_EXISTING_ROOT_RECEIPTS_READ',identity=identity,files=rows,writes=0,children=0,compiler=False,service=False,productTestsExecuted=0,elapsed=time.monotonic()-START),sort_keys=True),flush=True)
