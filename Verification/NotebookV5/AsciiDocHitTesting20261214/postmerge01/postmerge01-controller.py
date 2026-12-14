import pathlib,subprocess,json,hashlib,datetime,os,signal,time,re
root=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-table-hits')
ev=root/'postmerge01'/'evidence';ev.mkdir(parents=True,exist_ok=False)
plan=subprocess.run(['/Users/m1/.local/bin/mac-storage','plan','--workspace',str(root),'--project','Notebook','--profile','gilad-v5-asciidoc-hits','--dependency-file',str(root/'Packages/NotebookKit/Package.resolved'),'--dependency-file',str(root/'Packages/NotesSyncKit/Package.resolved')],capture_output=True,text=True,timeout=20)
(ev/'storage-plan.json').write_text(plan.stdout)
(ev/'storage-plan.stderr').write_text(plan.stderr)
if plan.returncode:raise RuntimeError('mac-storage plan refused: '+plan.stderr)
stage=json.loads((root/'STAGE.json').read_text())
def check():
 bad=[]
 for row in stage['files']:
  f=root/row['path']
  if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=row['sha256']:bad.append(row['path'])
 return bad
assert not check()
vm=subprocess.check_output(['vm_stat'],text=True)
pressure=subprocess.check_output(['sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True).strip()
assert pressure=='1',pressure
page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
available=sum(int(re.search(r'Pages '+n+r':\s+(\d+)',vm).group(1)) for n in ['free','inactive','speculative'])*page
free=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
assert available>20*1024**3 and free>24*1024**3,(available,free)
cmd=['swift','test','--skip-build','--package-path',str(root/'Packages/NotebookKit'),'--scratch-path',str(root/'.build'),'--force-resolved-versions','--jobs','2','--filter','AsciiDocTableHitTestingTests|RichTableLayoutTests|WeightedTableLayoutTests','--xunit-output',str(ev/'tests.xml')]
receipt={'source':stage['source'],'controllerPID':os.getpid(),'controllerPGID':os.getpgid(os.getpid()),'command':cmd,'startedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'availableRAMBytes':available,'freeDiskBytes':free,'ownedRAMForecastBytes':1024**3,'ownedNewDiskForecastBytes':256*1024**2,'sourceFiles':len(stage['files']),'sourceBeforeMatches':True,'route':'original swift test package on restored Mac1; isolated scratch, storage-plan recorded'}
(ev/'START.json').write_text(json.dumps(receipt,indent=2))
with (ev/'native.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=root,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 receipt.update({'pid':p.pid,'pgid':os.getpgid(p.pid)})
 (ev/'START.json').write_text(json.dumps(receipt,indent=2))
 timeout=False
 try:code=p.wait(timeout=120)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(p.pid,signal.SIGTERM)
  try:code=p.wait(timeout=20)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait(timeout=10)
receipt.update({'finishedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exitCode':code,'timedOut':timeout,'sourceAfterMismatches':check()})
try:os.killpg(p.pid,0);receipt['ownedGroupAbsent']=False
except ProcessLookupError:receipt['ownedGroupAbsent']=True
receipt['logSHA256']=hashlib.sha256((ev/'native.log').read_bytes()).hexdigest()
receipt['logBytes']=(ev/'native.log').stat().st_size
(ev/'RESULT.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt))
print((ev/'native.log').read_text()[-3500:])
