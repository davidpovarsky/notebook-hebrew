import os,sys,json,hashlib,subprocess,stat,datetime
p=sys.argv[1];expected='a43ec6ec3db11c1319426292cdd47c072fc1e9802953b4a11f183815b5da2ce3'
s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==501 and s.st_gid==20 and s.st_size==53221539
h=hashlib.sha256()
with open(p,'rb') as f:
 for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
assert h.hexdigest()==expected
r=subprocess.run(['/usr/sbin/lsof','-nP','--',p],capture_output=True,text=True,timeout=10)
assert r.returncode==1 and not r.stdout.strip(),(r.returncode,r.stdout[-1000:],r.stderr[-1000:])
t=os.lstat(p);assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)
near=[]
for n in sorted(os.listdir(os.path.dirname(p))):
 q=os.path.join(os.path.dirname(p),n)
 if n.endswith('.json') and os.path.getsize(q)<100000:
  b=open(q,'rb').read();d=json.loads(b)
  near.append({'name':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'keys':list(d)[:30] if isinstance(d,dict) else [],'status':d.get('status') if isinstance(d,dict) else None,'result':d.get('result') if isinstance(d,dict) else None})
print(json.dumps({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'path':p,'sha256':h.hexdigest(),'size':s.st_size,'allocated':s.st_blocks*512,'dev':s.st_dev,'inode':s.st_ino,'uid':s.st_uid,'gid':s.st_gid,'mode':stat.S_IMODE(s.st_mode),'nlink':s.st_nlink,'mtime_ns':s.st_mtime_ns,'noHandles':True,'pid':os.getpid(),'pgid':os.getpgrp(),'freeBytes':os.statvfs(p).f_bavail*os.statvfs(p).f_frsize,'nearbyReceipts':near}))
