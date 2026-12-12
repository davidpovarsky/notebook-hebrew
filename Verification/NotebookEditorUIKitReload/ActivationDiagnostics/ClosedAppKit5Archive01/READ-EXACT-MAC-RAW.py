import os,sys,pathlib,json,hashlib,struct,base64,fcntl,time
sys.dont_write_bytecode=True
R=pathlib.Path('/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6'); C=R/'archive-appkit5-proof-capture-01'
assert os.getuid()==501
if os.getpgrp()!=os.getpid():os.setsid()
locks=[];t=time.monotonic()
try:
 for p in [R/'.workspace.lock',R/'same-document-reload5-01/.run.lock',pathlib.Path('/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33/.lock')]:
  assert p.is_file() and not p.is_symlink();f=p.open('r+');fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB);locks.append(f)
 items=[]
 for name in ['APPKIT5-ARCHIVE-RAW01.tar.gz','RAW-MANIFEST.json','RESULT.json']:
  p=C/name;assert p.is_file() and not p.is_symlink();b=p.read_bytes();items.append((name,b,hashlib.sha256(b).hexdigest(),p.stat().st_mode&0o7777))
 assert items[0][2]=='a6b5c0cebf345021971c4c34c617a0ecd4942a8adfaa782f0b973da27d07da24' and len(items[0][1])==975495
 assert items[1][2]=='353266634c519b1f83acd124c52f59111008c328e57cc86cc57350022df44229'
 h=json.dumps({'reader':{'pid':os.getpid(),'pgid':os.getpgrp()},'files':[{'name':n,'bytes':len(b),'sha256':s,'mode':m} for n,b,s,m in items],'readOnly':True}).encode()
 sys.stdout.buffer.write(struct.pack('!I',len(h)));sys.stdout.buffer.write(h)
 for n,b,s,m in items:
  assert time.monotonic()-t<20;sys.stdout.buffer.write(b)
 sys.stdout.buffer.flush()
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
