import sys
sys.dont_write_bytecode=True
import os,time,json,hashlib,stat,resource
from pathlib import Path
START=time.monotonic();END=START+15
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
p=Path('/mnt/development/projects/otz-maya-v2-6302672b/swift633-runtime02/expanded/swift-6.3.3-RELEASE-ubuntu24.04/usr/bin/swiftc')
def meta(s):
 return {'device':s.st_dev,'inode':s.st_ino,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'nlink':s.st_nlink,'bytes':s.st_size,'mtimeNS':str(s.st_mtime_ns),'ctimeNS':str(s.st_ctime_ns)}
ps=Path('/proc/self/stat').read_text();tail=ps[ps.rfind(')')+2:].split()
entry={'pid':os.getpid(),'pgid':os.getpgrp(),'ppid':os.getppid(),'birthTicks':int(tail[19]),'uid':os.getuid(),'gid':os.getgid()}
print(json.dumps({'event':'ENTRY','process':entry,'path':str(p),'readOnly':True,'children':0}),flush=True)
assert os.getuid()==999 and 1003 in os.getgroups()
a=os.lstat(p);target=os.readlink(p);resolved=Path(os.path.realpath(p))
assert stat.S_ISLNK(a.st_mode) and a.st_uid==999 and target=='swift-driver' and resolved==p.parent/'swift-driver'
b=os.lstat(resolved);assert stat.S_ISREG(b.st_mode) and b.st_uid==999 and b.st_size==36934880
fd=os.open(resolved,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256()
try:
 assert meta(os.fstat(fd))==meta(b)
 while True:
  assert time.monotonic()<END
  block=os.read(fd,65536)
  if not block:break
  h.update(block)
 assert meta(os.fstat(fd))==meta(b)==meta(os.lstat(resolved))
finally:os.close(fd)
assert meta(os.lstat(p))==meta(a) and os.readlink(p)==target
assert h.hexdigest()=='4cf63a7ca8a5ea0ffe881db4735f517eb1e11de6d420bb2e17d50a48318e2bea'
result={'outcome':'EXACT_SWIFTC_LINK_READ','process':entry,'path':str(p),'link':meta(a),'linkTarget':target,'resolvedPath':str(resolved),'target':meta(b),'targetSHA256':h.hexdigest(),'sourceWrites':0,'runtimeWrites':0,'children':0,'backendInvoked':False,'compilerInvoked':False,'durationSeconds':time.monotonic()-START}
print(json.dumps(result,sort_keys=True),flush=True)
