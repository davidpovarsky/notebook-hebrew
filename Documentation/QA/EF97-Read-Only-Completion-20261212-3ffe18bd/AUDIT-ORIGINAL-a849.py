
import os,sys,json,time,datetime,socket,subprocess,fcntl,stat,pathlib,hashlib,re
D=json.loads(sys.stdin.readline());T=time.monotonic();deadline=T+40;locks=[]
R={'pid':os.getpid(),'pgid':os.getpgrp(),'ppid':os.getppid(),'startedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'hostname':socket.gethostname(),'uid':os.getuid(),'gid':os.getgid(),'auditKind':'NEW_READ_ONLY_AUDIT','deletionAuthorized':False,'eligibility':'INCOMPLETE','errors':[]}
def run(a,t=3):
 rem=deadline-time.monotonic();assert rem>0,'active deadline'
 p=subprocess.run(a,capture_output=True,text=True,timeout=min(t,rem));return p
try:
 assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime(2026,12,11,17,50,tzinfo=datetime.timezone.utc),'START_BY_EXPIRED_NO_AUDIT_ENTRY'
 assert R['hostname']=='109bcd84-6a7a-475f-9c53-0cf427912d04' and R['uid']==501 and R['gid']==20,'identity'
 assert run(['/bin/launchctl','print','gui/501']).returncode==0,'Aqua'
 mp=run(['/usr/bin/memory_pressure','-Q']);m=re.search(r'System-wide memory free percentage:\s*(\d+)%',mp.stdout)
 mem=int(run(['/usr/sbin/sysctl','-n','hw.memsize']).stdout.strip());pr=int(run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).stdout.strip());v=os.statvfs('/Users/m1')
 R['resources']={'freeDisk':v.f_bavail*v.f_frsize,'freeMemoryPercent':int(m.group(1)) if m else None,'memoryBytes':mem,'pressure':pr}
 assert pr<4 and m and mem*int(m.group(1))/100>=3.375*1073741824 and R['resources']['freeDisk']>=4.5*1073741824+33554432,'resource fit'
 ps=run(['/bin/ps','-axo','pid=,ppid=,pgid=,uid=,comm=']);R['producers']=[x for x in ps.stdout.splitlines() if any(z in x.lower() for z in ['xcodebuild','swift-frontend','xctest','clang'])]
 assert ps.returncode==0 and not R['producers'],'unjoined producer'
 R['locks']=[]
 for p in ['/Users/m1/builds/notebook-sync-quality-d2f85ca0/notebookkit.operation.lock','/Users/m1/.local/state/mac-storage/locks/9aa15dc172618ae274839644.workspace.lock']:
  s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and str(pathlib.Path(p).resolve())==p
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(fd);R['locks'].append({'path':p,'inode':s.st_ino,'device':s.st_dev})
 lp=pathlib.Path('/Users/m1/.local/state/mac-storage/leases/ef97e46173f1b841d8f5e040.json');lb=lp.read_bytes();lh=hashlib.sha256(lb).hexdigest();R['lease']={'sha256':lh,'data':json.loads(lb)}
 assert lh=='b6ba4d754f9f532cfd00d9f4d2faa3f4ba014b1ace29f18e0c97cfcc730938bf','lease changed'
 R['directories']=[]
 for c in D['candidates'][:5]:
  p=c['path'];s=os.lstat(p);a={'path':p,'realpath':str(pathlib.Path(p).resolve()),'inode':s.st_ino,'device':s.st_dev,'uid':s.st_uid,'gid':s.st_gid,'files':0,'logicalBytes':0,'allocatedBytes':0,'symlinks':[],'hardlinks':[],'unexpectedOwners':[]}
  a['sameHistoricalIdentity']=all(a[k]==c[k] for k in ['realpath','inode','device','uid','gid']);R['directories'].append(a)
  assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode)
  for dr,dirs,files in os.walk(p,followlinks=False):
   assert time.monotonic()<deadline,'active deadline'
   for n in dirs+files:
    q=os.path.join(dr,n);z=os.lstat(q)
    if stat.S_ISLNK(z.st_mode):a['symlinks'].append(q)
    elif stat.S_ISREG(z.st_mode):
     a['files']+=1;a['logicalBytes']+=z.st_size;a['allocatedBytes']+=z.st_blocks*512
     if z.st_nlink>1:a['hardlinks'].append({'path':q,'nlink':z.st_nlink})
     if z.st_uid!=501 or z.st_dev!=a['device']:a['unexpectedOwners'].append(q)
 R['objects']={'expected':1872,'observed':0,'allocatedBytes':0,'mismatches':[]}
 for c in D['candidates']:
  for o in c['objectFiles']:
   assert time.monotonic()<deadline,'active deadline'
   p=o['path'];z=os.lstat(p)
   same=stat.S_ISREG(z.st_mode) and z.st_nlink==1 and z.st_dev==o['device'] and z.st_ino==o['inode'] and z.st_uid==o['uid'] and z.st_gid==o['gid'] and z.st_size==o['logicalBytes'] and z.st_mtime_ns==o['mtimeNS'] and stat.S_IMODE(z.st_mode)==o['mode']
   R['objects']['observed']+=1;R['objects']['allocatedBytes']+=z.st_blocks*512
   if not same:R['objects']['mismatches'].append(p)
 R['optionalA58']={'status':'NOT_CHECKED'}
 R['ProductsFullByteIdentity']={'status':'NOT_CHECKED','reason':'Cannot claim retention qualification without all260 current entries in both original and preserved trees'}
 R['handlesReferencesNonObjectMetadataAndNew710']={'status':'NOT_CHECKED','reason':'Future deletion is forbidden pending complete current qualification'}
 R['completedScope']='identity/resources/producer census/locks/finished lease/exact primary inventory only'
except Exception as e:R['errors'].append({'type':type(e).__name__,'message':str(e)})
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);os.close(f)
 R['ownLocksReleased']=True;R['endedUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat();R['elapsedSeconds']=time.monotonic()-T
 print(json.dumps(R,sort_keys=True))
