#!/usr/bin/env python3
"""Development Archive: immutable encrypted single-file copy, readback SHA-256, verified restore. Never removes source."""
import argparse,datetime,hashlib,json,os,pathlib,re,shutil,socket,stat,subprocess,sys,tempfile
P=pathlib.Path
HOME=P.home()
BIN=HOME/'.local'/'bin'/('rclone.exe' if os.name=='nt' else 'rclone')
REMOTE='dev_archive_crypt:'
CATS=('builds','archives','backups','IPA','evidence')
def call(args,**kw):
 return subprocess.run([str(BIN),*map(str,args)],check=True,**kw)
def emit(j):
 print(json.dumps({'schema':1,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':socket.gethostname(),**j},ensure_ascii=False),flush=True)
def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def identity(p):
 s=p.lstat()
 if not stat.S_ISREG(s.st_mode) or p.is_symlink():raise ValueError('source must be a regular file, not a symlink')
 return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def clean(s):
 if not s or s.startswith('/') or '\\' in s or ':' in s or any(not part or part in ('.','..') or any(ord(c)<32 for c in part) for part in s.split('/')):raise ValueError('invalid relative archive path')
 return s
def remote(s):
 s=clean(s)
 if s.split('/')[0] not in CATS:raise ValueError('invalid archive category')
 return REMOTE+s
def readhash(path):
 p=subprocess.Popen([str(BIN),'cat',path],stdout=subprocess.PIPE)
 h=hashlib.sha256();n=0
 try:
  with p.stdout as f:
   for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b);n+=len(b)
  if p.wait()!=0:raise RuntimeError('remote readback failed')
 except BaseException:
  if p.poll() is None:p.kill();p.wait()
  raise
 return h.hexdigest(),n
def check_scope(p):
 forbidden=('.ssh','.config','.appstoreconnect','keychains','private_keys','.secrets','credentials','secrets')
 parts=[x.lower() for x in p.parts]
 if any(x in forbidden for x in parts) or p.name.lower() in ('rclone.conf','development_archive_recovery.txt','.env') or p.suffix.lower() in ('.p8','.p12','.key','.pem','.keychain-db'):
  raise ValueError('credential or signing path is outside archive scope')
def main():
 a=argparse.ArgumentParser(description=__doc__)
 sub=a.add_subparsers(dest='cmd',required=True)
 sub.add_parser('status')
 put=sub.add_parser('put')
 put.add_argument('--category',choices=CATS,required=True);put.add_argument('--subpath',required=True);put.add_argument('--source',required=True);put.add_argument('--dry-run',action='store_true')
 get=sub.add_parser('get')
 get.add_argument('--remote',required=True);get.add_argument('--sha256',required=True);get.add_argument('--dest',required=True)
 j=a.parse_args()
 if not BIN.is_file():raise RuntimeError('authorized rclone binary missing: '+str(BIN))
 if j.cmd=='status':
  p=call(['lsf',REMOTE,'--dirs-only','--max-depth','1'],capture_output=True,text=True,timeout=40)
  dirs=sorted(p.stdout.splitlines())
  if not set(c+'/' for c in CATS)<=set(dirs):raise RuntimeError('archive category validation failed')
  emit({'status':'READY','remote':REMOTE,'categories':dirs});return
 if j.cmd=='put':
  src=P(j.source).absolute()
  check_scope(src);check_scope(src.resolve())
  ident=identity(src);target=remote(j.category+'/'+clean(j.subpath)+'/'+clean(src.name))
  h=digest(src)
  if identity(src)!=ident:raise RuntimeError('source changed while hashing')
  if j.dry_run:emit({'status':'DRY_RUN','source':str(src),'remote':target,'bytes':ident[2],'sha256':h});return
  call(['copyto',str(src),target,'--immutable','--no-traverse','--transfers','1','--checkers','2','--retries','2','--low-level-retries','3'])
  rh,n=readhash(target)
  if (rh,n)!=(h,ident[2]) or identity(src)!=ident or digest(src)!=h or identity(src)!=ident:raise RuntimeError('verification failed; original retained')
  emit({'status':'VERIFIED_OFFLOAD_OK','source':str(src),'remote':target,'bytes':n,'sha256':h,'local_deleted':False});return
 if not re.fullmatch('[a-fA-F0-9]{64}',j.sha256):raise ValueError('expected SHA-256 required')
 path=j.remote.removeprefix(REMOTE);target=remote(path);dest=P(j.dest).absolute();check_scope(dest);check_scope(dest.resolve())
 if dest.exists() or dest.is_symlink():raise FileExistsError('refusing to overwrite restore destination')
 dest.parent.mkdir(parents=True,exist_ok=True)
 fd,name=tempfile.mkstemp(prefix='.archive-restore-',dir=str(dest.parent));os.close(fd);temp=P(name)
 try:
  # No additional local archive copy beyond the temporary download.
  call(['copyto',target,str(temp),'--transfers','1','--checkers','2','--retries','2'])
  if digest(temp)!=j.sha256.lower():raise RuntimeError('restored SHA-256 mismatch')
  os.link(temp,dest)
  emit({'status':'VERIFIED_RESTORE_OK','remote':target,'destination':str(dest),'bytes':dest.stat().st_size,'sha256':j.sha256.lower()})
 finally:
  if temp.exists():temp.unlink()
if __name__=='__main__':
 try:main()
 except Exception as e:print('archive-object:',type(e).__name__,str(e),file=sys.stderr);sys.exit(2)
