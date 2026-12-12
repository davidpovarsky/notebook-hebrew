import pathlib,json,hashlib,base64,tarfile,io,stat,fcntl,datetime
R=pathlib.Path('/Users/m1/builds/hanlin-reviewed-mediab318-5d1c1ec6')
names=['retire-closed-native10-32a-mac2-ui12ad-01','retire-closed-native10-32a-mac2-ui12ad-02']
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert sha(R/names[0]/'RESULT.json')=='52c5f6c614d35c395536ffaca3f4e4e0f1ddcc17ce5118bf037ad319e1019ae0'
assert sha(R/names[0]/'PHYSICAL-CLOSURE-01.json')=='b82f09dd22204c22e44243541728965003863f6e5b2d752ab6c1437ec5587169'
assert sha(R/names[1]/'RESULT.json')=='6fd83b629d969ab47eb8bba8ea48bd1c860c18729eaf50b59fb58473e5ee6d46'
assert sha(R/names[1]/'PHYSICAL-CLOSURE-01.json')=='02a0d3d731a184e09dd63c0e22b10234b1a5ffc8378899b3659b23db8ae56300'
locks=json.loads((R/names[1]/'RESULT.json').read_text())['normalLocks'];handles=[]
try:
 for p in locks:
  h=open(p,'r+');fcntl.flock(h,fcntl.LOCK_SH|fcntl.LOCK_NB);handles.append(h)
 rows=[]
 for name in names:
  root=R/name;assert root.is_dir()and not root.is_symlink()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink(),str(p)
   if not p.is_file():continue
   z=p.stat();rows.append({'path':str(p.relative_to(R)),'bytes':z.st_size,'mode':stat.S_IMODE(z.st_mode),'sha256':sha(p)})
 assert len(rows)<512 and sum(x['bytes']for x in rows)<16*1024**2
 manifest={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'roots':names,'files':rows,'bytes':sum(x['bytes']for x in rows),'sourceRoot':str(R),'originalNative10RawUntouched':True}
 payload=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
 with tarfile.open(fileobj=out,mode='w:gz')as t:
  info=tarfile.TarInfo('CLOSED-RAW-MANIFEST.json');info.size=len(payload);info.mode=0o644;t.addfile(info,io.BytesIO(payload))
  for row in rows:
   p=R/row['path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']and len(b)==row['bytes']
   info=tarfile.TarInfo(row['path']);info.size=len(b);info.mode=row['mode'];t.addfile(info,io.BytesIO(b))
 archive=out.getvalue();assert len(archive)<8*1024**2
finally:
 for h in reversed(handles):fcntl.flock(h,fcntl.LOCK_UN);h.close()
print(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archiveSHA256':hashlib.sha256(archive).hexdigest(),'archiveBytes':len(archive),'manifest':manifest,'archive':base64.b64encode(archive).decode(),'locksReleased':True}))
