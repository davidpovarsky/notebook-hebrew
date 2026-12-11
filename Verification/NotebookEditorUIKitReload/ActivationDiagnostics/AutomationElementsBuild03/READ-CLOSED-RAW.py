import pathlib,json,hashlib,tarfile,io,sys,stat,os,fcntl,datetime
R=pathlib.Path('/Users/m1/builds/notebook-editor-uikit-5d1c1ec6')
pins={'native-uikit4-automation01-source-stage-01': 'f4441ba21d0655c8028cc9390945d5cb82e197953ef6276aacfe060234aa44b0', 'native-uikit4-diagnostic-build-03': '849eab8662457e3c0957f654b9479130db5aef7e7f854866508b27d6b2550df1'}
h=lambda b:hashlib.sha256(b).hexdigest()
f=(R/'native-operation.lock').open('r+');fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
try:
 rows=[];files=[]
 for name,digest in pins.items():
  assert h((R/name/'PHYSICAL-CLOSURE.json').read_bytes())==digest
  files.extend(p for p in (R/name).rglob('*') if p.is_file())
 files.extend(p for p in (R/'native-uikit4-automation01').iterdir() if p.is_file())
 files.extend([R/'SOURCE-MANIFEST-RELOAD4-FORMAT02.json',R/'SOURCE-MANIFEST-RELOAD4-AUTOMATION01.json'])
 assert len({str(p) for p in files})==len(files)
 total=sum(p.stat().st_size for p in files);assert total<64*1024**2,total
 buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode='w:gz')as t:
  for p in sorted(files):
   assert not p.is_symlink() and p.resolve().is_relative_to(R)
   data=p.read_bytes();mode=stat.S_IMODE(p.stat().st_mode);rel=str(p.relative_to(R))
   row={'path':rel,'bytes':len(data),'mode':mode,'sha256':h(data)};rows.append(row)
   info=tarfile.TarInfo(rel);info.size=len(data);info.mode=mode;info.mtime=int(p.stat().st_mtime);t.addfile(info,io.BytesIO(data))
  proof={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceRoot':str(R),'closedPhasePins':pins,'files':rows,'fileCount':len(rows),'fileBytes':total,'synchronousReadPID':os.getpid(),'noChildNoMacMutation':True}
  data=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode();info=tarfile.TarInfo('__RAW-MANIFEST__.json');info.size=len(data);info.mode=0o644;t.addfile(info,io.BytesIO(data))
 for row in rows:assert h((R/row['path']).read_bytes())==row['sha256']
 out=buf.getvalue()
finally:fcntl.flock(f,fcntl.LOCK_UN);f.close()
sys.stdout.buffer.write(out)
