import os,sys,json,hashlib,stat,subprocess,datetime
q=json.loads(sys.argv[1]);kept=json.loads(sys.argv[2]);p=q['path'];parent=os.path.dirname(p)
assert p=='/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-import-01/five-pins15.tar.gz'
assert kept['retained'] and kept['sha256']==q['sha256'] and kept['size']==q['size'] and kept['mode']==q['mode'] and kept['uid']==501 and kept['gid']==20
assert kept['path']=='/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/inputs/five-pins15.tar.gz'
assert abs((datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(kept['recheckedAtUTC'])).total_seconds())<60
proofs={}
for n,sha in [('IMPORT-RESULT.json','37b3e4f7458d6973d431847936728ca9e83dc81255ef5fe9b6d54f1a59b228c3'),('STAGE-PHYSICAL-CLOSURE.json','802e56410bac0d156c00a0b4c234642d616b64c1f3a60cf0ba2907a896e56200')]:
 b=open(os.path.join(parent,n),'rb').read();assert hashlib.sha256(b).hexdigest()==sha;proofs[n]=sha
s=os.lstat(p)
assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==q['uid'] and s.st_gid==q['gid'] and s.st_ino==q['inode'] and s.st_dev==q['dev'] and s.st_size==q['size'] and s.st_mtime_ns==q['mtime_ns'] and stat.S_IMODE(s.st_mode)==q['mode']
h=hashlib.sha256()
with open(p,'rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
assert h.hexdigest()==q['sha256']
r=subprocess.run(['/usr/sbin/lsof','-nP','--',p],capture_output=True,text=True,timeout=10)
assert r.returncode==1 and not r.stdout.strip()
receipt=os.path.join(parent,'PACKET-RETIREMENT-20261211-2152.json');assert not os.path.lexists(receipt)
v=os.statvfs(parent);before=v.f_bavail*v.f_frsize
t=os.lstat(p);assert (t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
os.unlink(p)
v=os.statvfs(parent);after=v.f_bavail*v.f_frsize
out={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ONE_EXACT_VERIFIED_DUPLICATE_RETIRED','path':p,'sha256':h.hexdigest(),'logicalBytes':s.st_size,'allocatedBytes':s.st_blocks*512,'beforeFreeBytes':before,'afterFreeBytes':after,'observedFreeDeltaBytes':after-before,'retainedCopy':kept,'preservedProofs':proofs,'originalRestorationVerifiedEntries':1743,'originalImportAndStageReturned':True,'noOpenHandles':True,'otherPathsDeleted':False,'pid':os.getpid(),'pgid':os.getpgrp()}
with open(receipt,'x') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write(chr(10))
os.chown(receipt,501,20);os.chmod(receipt,0o644)
print(json.dumps(out))
