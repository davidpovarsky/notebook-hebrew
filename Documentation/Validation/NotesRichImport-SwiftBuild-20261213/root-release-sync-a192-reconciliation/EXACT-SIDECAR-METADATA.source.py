import sys
sys.dont_write_bytecode=True
import os,stat,json,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
resource.setrlimit(resource.RLIMIT_NPROC,(0,0))
root=Path('/mnt/development/projects/notebook-sync-release-3ffe18bd')
rows=[]
for relative in ['Tools/Localization/ui-he.json.zst','Tools/Shortcuts/cherri-webarchive-materialized-20261211/EXPECTED-GRAPH.json.zst']:
 p=root/relative;s=os.lstat(p)
 rows.append(dict(path=str(p),regular=stat.S_ISREG(s.st_mode),symlink=stat.S_ISLNK(s.st_mode),uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,bytes=s.st_size,allocatedBytes=s.st_blocks*512,mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino,atimeNS=str(s.st_atime_ns),mtimeNS=str(s.st_mtime_ns),ctimeNS=str(s.st_ctime_ns)))
print(json.dumps(dict(rows=rows,opaqueContentRead=False,children=0,writes=0)),flush=True)
