import sys
sys.dont_write_bytecode=True
import os,json,hashlib,stat,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
resource.setrlimit(resource.RLIMIT_NPROC,(0,0))
p=Path('/mnt/development/projects/evidence/notebook-root-sync-a192-3ffe18bd-01/clean-before.stdout')
st=os.lstat(p);assert stat.S_ISREG(st.st_mode) and st.st_uid==999 and st.st_size<=1048576
fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
try:
 b=os.read(fd,1048577);assert len(b)==st.st_size and os.fstat(fd).st_ino==st.st_ino
finally:os.close(fd)
print(json.dumps(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),text=b.decode('utf-8'),newGitCommand=False,newSourceObservation=False)),flush=True)
