import pathlib,json,hashlib,subprocess,os,stat,fcntl,time,re,datetime,base64,shutil
r=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-table-hits');e=r/'postmerge01/evidence'
result=json.loads((e/'RESULT.json').read_text());caller=json.loads((r/'postmerge01-caller-return.json').read_text());stage=json.loads((r/'STAGE.json').read_text())
assert result['source']==stage['source']=='2aa866537d5b7bbe4d7f10b705fe1315b6d9e2aa'
assert result['exitCode']==0 and not result['timedOut'] and not result['sourceAfterMismatches'] and caller['controllerExit']==0
log=(e/'native.log').read_text()
cases=[[c.split('.')[-1],m,s] for c,m,s in re.findall(r"Test Case '-\[([^ ]+) ([^\]]+)\]' (passed|failed)",log)]
expected=json.loads((r/'candidate02/evidence/INDEPENDENT-CLOSURE.json').read_text())['cases']
assert len(cases)==10 and len(set((c,m) for c,m,s in cases))==10 and sorted(cases)==sorted(expected),(cases,expected)
assert ' skipped ' not in log
ids=set([caller['outerPID'],caller['controllerPID'],result['pid']])
ids.update(int(x) for x in re.findall(r'xctest\[(\d+):',log))
groups=set([caller['outerPGID'],caller['controllerPGID'],result['pgid']])
observations=[]
for n in range(2):
 ps=subprocess.check_output(['ps','-axo','pid,ppid,pgid,rss,command'],text=True)
 present=[];namespace=[]
 for line in ps.splitlines()[1:]:
  v=line.split(None,4)
  if len(v)!=5:continue
  if int(v[0]) in ids or int(v[2]) in groups:present.append(line)
  if str(r) in v[4] and any(k in v[4] for k in ['swift','xctest','controller.py']):namespace.append(line)
 observations.append({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'present':present,'namespace':namespace})
 assert not present and not namespace
 if n==0:time.sleep(.3)
lockpath=pathlib.Path('/Users/m1/.local/state/mac-storage/locks/7dde88c64d39aed3cd6f4fef.workspace.lock')
with lockpath.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 for v in stage['files']:
  p=r/v['path'];assert p.is_file() and p.stat().st_size==v['bytes'] and stat.S_IMODE(p.stat().st_mode)==v['mode'] and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'],v['path']
 manifest=json.loads((r/'candidate02/evidence/RETAINED-PRODUCTS.json').read_text());prod=pathlib.Path(manifest['root']);actual=[]
 for p in sorted(prod.rglob('*')):
  st=p.lstat();row={'path':str(p.relative_to(prod)),'kind':'symlink' if p.is_symlink() else 'directory' if p.is_dir() else 'file','mode':stat.S_IMODE(st.st_mode)}
  if row['kind']=='symlink':row['target']=os.readlink(p)
  elif row['kind']=='file':row.update(bytes=st.st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
  actual.append(row)
 assert actual==manifest['records'] and len(actual)==220
 deps=caller['dependenciesAfter']
 for v in deps:
  p=r/'.build/checkouts'/v['identity']
  assert subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()==v['revision']
  assert not subprocess.check_output(['git','-C',str(p),'status','--porcelain'],text=True)
 retained=[]
 for name,digest in [('baseline02-products.tar.gz','9a601f04cd9f7ae14ccce34039078a9f49b665f1786f6332e7d45c1b07bcb7f1'),('candidate02-products.tar.gz','4fc2e65188a146ba6f5bc19250bc7919dda12d12d916aca8243f37e2b8c0788e')]:
  p=r/name;h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==digest
  retained.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h})
 out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':stage['source'],'startedUTC':result['startedUTC'],'finishedUTC':result['finishedUTC'],'nativePassed':10,'nativeFailed':0,'cases':cases,'logSHA256':hashlib.sha256((e/'native.log').read_bytes()).hexdigest(),'sourceFiles':len(stage['files']),'sourceBytesModesExact':True,'retainedProductRecords':220,'retainedProductsExact':True,'dependencies':deps,'observedIDs':sorted(ids),'observedGroups':sorted(groups),'observations':observations,'workspaceLockFree':True,'retainedArchives':retained,'futureRAMGiB':0,'futureNEWGiB':0}
 assert not (e/'INDEPENDENT-CLOSURE.json').exists()
 (e/'INDEPENDENT-CLOSURE.json').write_text(json.dumps(out,indent=2)+'\n')
 for name in ['postmerge01-controller.py','postmerge01-context.json','postmerge01-resumption.json','postmerge01-caller.json','postmerge01-caller-return.json']:
  shutil.copy2(r/name,e/name)
 (e/'SOURCE-MANIFEST.json').write_text(json.dumps(stage,indent=2)+'\n')
 shutil.copy2(r/'candidate02/evidence/RETAINED-PRODUCTS.json',e/'RETAINED-CANDIDATE-PRODUCTS.json')
 files=[{'path':str(p.relative_to(e)),'mode':stat.S_IMODE(p.stat().st_mode),'base64':base64.b64encode(p.read_bytes()).decode()} for p in sorted(e.rglob('*')) if p.is_file()]
 print(json.dumps({'closure':out,'files':files}))
