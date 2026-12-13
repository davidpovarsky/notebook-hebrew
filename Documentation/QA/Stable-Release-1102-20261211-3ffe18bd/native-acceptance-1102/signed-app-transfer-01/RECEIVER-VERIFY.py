import os,json,pathlib,subprocess,datetime,shutil,socket,hashlib,tarfile,posixpath,plistlib,time,stat
root=pathlib.Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01')
packet=root/'received/notebook-qa-2026121102-57f8ff69.tar.gz'
out=root/'restored';app=out/'Notebook.app';records=[]
start=time.monotonic()
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==501
assert packet.is_file() and not packet.is_symlink() and packet.stat().st_size==28562789
assert hashlib.sha256(packet.read_bytes()).hexdigest()=='cb2520b52d3ee61b464d3edbd235e66089f3ae2c181df07e6c1361a692c9476a'
assert not out.exists()
def run(c,t=12):
 assert time.monotonic()-start<75
 p=subprocess.Popen(c,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);records.append({'pid':p.pid,'pgid':p.pid,'tool':c[0]})
 try:o,e=p.communicate(timeout=t)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,15)
  try:o,e=p.communicate(timeout=2)
  except subprocess.TimeoutExpired:os.killpg(p.pid,9);o,e=p.communicate(timeout=2)
  raise RuntimeError('bounded verification timed out')
 assert p.returncode==0,(c[0],p.returncode,e)
 return o,e
assert run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'])[0].strip()=='1'
assert shutil.disk_usage(root).free>=(AD['osDiskBytes']+AD['peerDiskBytes'])
expected={}
with tarfile.open(packet,'r:gz') as t:
 members=t.getmembers()
 assert len(members)==217
 for m in members:
  n=posixpath.normpath(m.name)
  assert not(n.startswith('../') or n.startswith('/') or n=='..')
  if m.issym():
   target=posixpath.normpath(posixpath.join(posixpath.dirname(n),m.linkname))
   assert not(target.startswith('../') or target.startswith('/') or target=='..')
  else:assert m.isfile() or m.isdir()
  if n.startswith('Notebook.app/') and (m.isfile() or m.issym()):
   rel=n[len('Notebook.app/'):]
   expected[rel]={'kind':'symlink','target':m.linkname} if m.issym() else {'kind':'file','size':m.size,'sha256':hashlib.sha256(t.extractfile(m).read()).hexdigest(),'mode':stat.S_IMODE(m.mode)}
assert len(expected)==134
out.mkdir(mode=0o700)
run(['/usr/bin/tar','-xpf',str(packet),'-C',str(out)],20)
actual={}
for base,dirs,files in os.walk(app,followlinks=False):
 for name in files+dirs:
  p=pathlib.Path(base)/name;rel=p.relative_to(app).as_posix()
  if p.is_symlink():actual[rel]={'kind':'symlink','target':os.readlink(p)}
  elif p.is_file():actual[rel]={'kind':'file','size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mode':stat.S_IMODE(p.stat().st_mode)}
assert actual==expected
targets=[app,app/'Contents/Frameworks/NotebookKit.framework']+sorted((app/'Contents/PlugIns').glob('*.appex'))
assert len(targets)==6
identities=[]
run(['/usr/bin/codesign','--verify','--strict','--deep',str(app)],15)
for p in targets:
 run(['/usr/bin/codesign','--verify','--strict',str(p)],10)
 o,e=run(['/usr/bin/codesign','-d','--verbose=4',str(p)],10)
 assert 'TeamIdentifier=NA6HPWARQ2' in o+e
 identities.append({'path':str(p.relative_to(out)),'strict':True,'team':'NA6HPWARQ2'})
for p in [app]+sorted((app/'Contents/PlugIns').glob('*.appex')):
 info=plistlib.loads((p/'Contents/Info.plist').read_bytes())
 assert info['CFBundleVersion']=='2026121102' and info['CFBundleShortVersionString']=='1.5.2'
main=plistlib.loads((app/'Contents/Info.plist').read_bytes())
assert main['CFBundleIdentifier']=='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
allocated=sum(p.lstat().st_blocks*512 for p in root.rglob('*') if not p.is_dir())
assert allocated<=134217728
result={'status':'TRANSFER_VERIFIED','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'commands':records,'elapsedSeconds':time.monotonic()-start,'packageSHA256':'cb2520b52d3ee61b464d3edbd235e66089f3ae2c181df07e6c1361a692c9476a','packageBytes':28562789,'appPath':str(app),'appMembers':len(actual),'allAppMembersByteExact':True,'identities':identities,'version':'1.5.2/2026121102','bundleIdentifier':main['CFBundleIdentifier'],'allocatedBytes':allocated,'freeBytesAfter':shutil.disk_usage(root).free,'appLaunched':False,'appRegistered':False,'signingOrProfilesChanged':False,'originalCopiesChanged':False}
(root/'TRANSFER-RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
(root/'TRANSFER-APP-MEMBERS.json').write_text(json.dumps(actual,indent=2)+'\n')
print(json.dumps(result))
