import pathlib,os,stat,hashlib,json,subprocess,shutil,datetime,time
started=time.monotonic()
source='/mnt/development/projects/evidence/notebook-sync-quality-d2f85ca0/qa-version-mac2-02/transport-inbox/notebook-qa-version-2026121001-d2f85ca0.tar.gz'
backup='/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/received/notebook-qa-version-2026121001-d2f85ca0.tar.gz'
expected='966f687614f799b53f8df693f099282c2ee0cdbbb24c4dee045e946435704bba'
remote="""import pathlib,os,stat,hashlib,json,socket
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04'
p=pathlib.Path(%r);a=p.lstat()
assert stat.S_ISREG(a.st_mode) and (a.st_uid,a.st_gid,a.st_ino,a.st_size)==(501,20,144292095,28583180)
h=hashlib.sha256()
fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
with os.fdopen(fd,'rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
b=p.lstat()
assert(a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
assert h.hexdigest()==%r
print(json.dumps({'path':str(p),'bytes':a.st_size,'sha256':h.hexdigest(),'inode':a.st_ino,'mtimeNS':a.st_mtime_ns,'ctimeNS':a.st_ctime_ns,'retained':True,'unchangedDuringRead':True}))
"""%(backup,expected)
r=subprocess.run(['sudo','-n','-u','ubuntu','ssh','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=8','scaleway-mac','/usr/bin/python3','-'],input=remote,capture_output=True,text=True,timeout=25)
assert r.returncode==0,(r.returncode,r.stderr)
backup_proof=json.loads(r.stdout)
p=pathlib.Path(source);a=p.lstat()
assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size==28583180
h=hashlib.sha256()
fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
with os.fdopen(fd,'rb') as f:
 assert(os.fstat(f.fileno()).st_dev,os.fstat(f.fileno()).st_ino)==(a.st_dev,a.st_ino)
 for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
assert h.hexdigest()==expected
handles=[]
for d in pathlib.Path('/proc').iterdir():
 if not d.name.isdigit():continue
 try:fds=list((d/'fd').iterdir())
 except FileNotFoundError:continue
 for f in fds:
  try:s=f.stat()
  except FileNotFoundError:continue
  if(s.st_dev,s.st_ino)==(a.st_dev,a.st_ino):handles.append(str(f))
assert not handles,handles
b=p.lstat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
free_before=shutil.disk_usage(p.parent).free
os.unlink(p)
assert not os.path.lexists(p)
free_after=shutil.disk_usage(p.parent).free
print(json.dumps({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'action':'RETIRED_ONE_VERIFIED_CLOSED_GCP_TRANSPORT_DUPLICATE','path':source,'bytes':a.st_size,'allocatedBytes':a.st_blocks*512,'sha256':expected,'device':a.st_dev,'inode':a.st_ino,'uid':a.st_uid,'gid':a.st_gid,'nlink':a.st_nlink,'openHandles':handles,'retainedExactCopy':backup_proof,'priorActualRestore':'Mac1 transfer18c75509 / FULL10560d9c; signed QA1001 app and raw receipts remain','removed':True,'freeBefore':free_before,'freeAfter':free_after,'observedDelta':free_after-free_before,'otherFileChanges':0,'elapsedSeconds':time.monotonic()-started}))
