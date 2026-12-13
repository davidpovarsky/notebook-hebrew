import os,sys,json,pathlib,subprocess,hashlib,time,datetime,traceback,re,shutil
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).parent
PLAN=json.loads((ROOT/'PLAN.json').read_text())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,data):
 p=ROOT/name
 with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def allocated():
 total=0
 for base,dirs,files in os.walk(ROOT):
  for name in files:total+=(pathlib.Path(base)/name).lstat().st_blocks*512
 return total
def verify_source():
 for x in PLAN['sourceFiles']:
  assert sha(ROOT/'source/NotesSyncKit'/x['relative'])==x['sha256'],x['relative']
def verify_runtime():
 for name,expected in PLAN['runtimeHashes'].items():assert sha(pathlib.Path(PLAN['runtimeBin'])/name)==expected,name
result={'sourceCommit':PLAN['sourceCommit'],'startedAt':now(),'commands':[],'status':'RUNNING','testsExecuted':0}
try:
 assert os.getuid()==999
 result['cgroup']=pathlib.Path('/proc/self/cgroup').read_text().strip()
 verify_source();verify_runtime()
 env=os.environ.copy()
 env.update({'TMPDIR':str(ROOT/'tmp'),'XDG_CACHE_HOME':str(ROOT/'spm-cache'),'CLANG_MODULE_CACHE_PATH':str(ROOT/'module-cache'),'SWIFTPM_MODULECACHE_OVERRIDE':str(ROOT/'module-cache'),'GIT_OPTIONAL_LOCKS':'0','GIT_ALLOW_PROTOCOL':'file','PYTHONDONTWRITEBYTECODE':'1','SWIFT_EXEC':str(pathlib.Path(PLAN['runtimeBin'])/'swiftc')})
 for name,argv in [('BUILD',PLAN['buildCommand']),('TEST',PLAN['testCommand'])]:
  cmd={'name':name,'argv':argv,'startedAt':now()}
  with (ROOT/(name+'.stdout.log')).open('xb') as out,(ROOT/(name+'.stderr.log')).open('xb') as err:
   p=subprocess.Popen(argv,stdout=out,stderr=err,env=env,cwd=ROOT)
   cmd['pid']=p.pid
   cmd['returncode']=p.wait()
   out.flush();os.fsync(out.fileno());err.flush();os.fsync(err.fileno())
  cmd['endedAt']=now();result['commands'].append(cmd)
  save(name+'.RESULT.json',cmd)
  assert cmd['returncode']==0,name+' failed'
  assert allocated()<PLAN['allocationCapBytes'],'Own allocation cap exceeded'
 verify_source();verify_runtime()
 dep=ROOT/'build/checkouts/SwiftSoup'
 result['dependencyRevision']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=dep,text=True).strip()
 result['dependencyStatus']=subprocess.check_output(['git','status','--porcelain'],cwd=dep,text=True)
 assert result['dependencyRevision']==PLAN['dependencyRevision'] and not result['dependencyStatus']
 text=(ROOT/'TEST.stdout.log').read_text()+(ROOT/'TEST.stderr.log').read_text()
 events=re.findall(r"Test Case '([^']+)' (started|passed|failed)",text)
 result['testEvents']=events
 started=[n for n,s in events if s=='started'];passed=[n for n,s in events if s=='passed'];failed=[n for n,s in events if s=='failed']
 assert len(started)==5 and len(passed)==5 and len(set(started))==5 and not failed,(started,passed,failed)
 for selector in PLAN['selectors']:
  method=selector.rsplit('/',1)[1]
  assert sum(n.endswith('.'+method) for n in started)==1,selector
 result.update({'status':'PASS','testsExecuted':len(started),'testFailures':0,'sourceUnchanged':True,'runtimeUnchanged':True})
except BaseException as e:
 result['status']='FAIL';result['error']=str(e);result['traceback']=traceback.format_exc()
finally:
 result['endedAt']=now();result['allocatedBytes']=allocated()
 result['artifacts']={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in ROOT.iterdir() if p.is_file() and p.name.endswith(('.log','.json','.py'))}
 save('RESULT.json',result)
 print(json.dumps({k:result[k] for k in ['status','sourceCommit','startedAt','endedAt','testsExecuted','allocatedBytes']}),flush=True)
sys.exit(0 if result['status']=='PASS' else 1)
