import os,json,hashlib,stat,subprocess,datetime,sys
q=json.loads(sys.argv[1]);p=q['path'];s=os.lstat(p)
assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==q['uid'] and s.st_gid==q['gid'] and s.st_ino==q['inode'] and s.st_dev==q['dev'] and s.st_size==q['size'] and s.st_mtime_ns==q['mtime_ns'] and stat.S_IMODE(s.st_mode)==q['mode']
h=hashlib.sha256()
with open(p,'rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
assert h.hexdigest()==q['sha256']
r=subprocess.run(['/usr/sbin/lsof','-nP','--',p],capture_output=True,text=True,timeout=10)
assert r.returncode==1 and not r.stdout.strip()
q.update({'recheckedAtUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'recheckPID':os.getpid(),'recheckPGID':os.getpgrp(),'retained':True})
print(json.dumps(q))
