import ast,copy,datetime,hashlib,json,os,pathlib,subprocess,time,traceback
W=pathlib.Path('/mnt/development/projects/notebook-miniapps-action5-apphost03-yoav-3ebed39c')
P=W/'Tools/Validation/action5'
E=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c/ACTION5-CONTROL03-FIXTURES01')
E.mkdir()
SOURCE='bd550698e0cb80ffe3c5aeb39471cce46cb95c3d'
SEED='af310a76bacc76462ec56ce03593c27b9deab00aab35553740f352df337a2bdd'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(root,n,v): (pathlib.Path(root)/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
source=(P/'xcode_support.py').read_text()
assert sha(P/'xcode_support.py')=='5fc0d0b6d6080bb78e409f42782de0deea282c7289827583958bd58c6e0ce742'
old='''    def local_path(value):
        if isinstance(value,str) and Path(value).is_absolute():
            return str(Path(value).resolve())
        return None'''
new='''    def local_path(value):
        if isinstance(value,str) and Path(value).is_absolute():
            path = Path(value)
            if str(path)==value and path.resolve()==path and not path.is_symlink():
                return str(path)
        return None'''
assert source.count(old)==1
(P/'xcode_support.py').write_text(source.replace(old,new))
source=(P/'xcode_support.py').read_text()
tree=ast.parse(source)
selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('location_key','verify_dependencies')]
assert len(selected)==2
code=compile(ast.Module(body=selected,type_ignores=[]),str(P/'xcode_support.py'),'exec')
seed=json.loads((P/'original-Package.resolved').read_bytes())
assert sha(P/'original-Package.resolved')==SEED
pins={p['identity']:p for p in seed['pins']}; assert len(pins)==23
results=[]
def arrange(name):
 root=E/name;root.mkdir()
 for rel in ['sources/checkouts','sources/repositories','packages/repositories','derived']: (root/rel).mkdir(parents=True)
 queries={}; deps=[]; checkout={}; packages={}; sources={}
 for identity,pin in pins.items():
  sub=pin['location'].rstrip('/').removesuffix('.git').rsplit('/',1)[1]
  c=root/'sources/checkouts'/sub
  p=root/'packages/repositories'/(sub+'-'+hashlib.sha256(identity.encode()).hexdigest()[:8])
  s=root/'sources/repositories'/p.name
  for path in (c,p,s):path.mkdir()
  checkout[identity]=c;packages[identity]=p;sources[identity]=s
  def put(path,args,value):queries[(str(path),tuple(args))]=value
  for path in (p,s):
   put(path,['rev-parse','--is-bare-repository'],'true\n')
   put(path,['config','--get','remote.origin.url'],pin['location']+'\n')
   put(path,['cat-file','-e',pin['state']['revision']+'^{commit}'],'')
  put(c,['rev-parse','HEAD'],pin['state']['revision']+'\n')
  put(c,['status','--porcelain=v1','--untracked-files=all'],'')
  put(c,['config','--get','remote.origin.url'],str(s)+'\n')
  deps.append({'basedOn':None,'packageRef':{'identity':identity,'kind':'remoteSourceControl','location':pin['location'],'name':sub},'state':{'name':'sourceControlCheckout','checkoutState':copy.deepcopy(pin['state'])},'subpath':sub})
 workspace={'object':{'artifacts':[],'dependencies':deps,'prebuilts':[]},'version':6}
 save(root/'sources','workspace-state.json',workspace)
 return {'root':root,'queries':queries,'workspace':workspace,'checkouts':checkout,'packages':packages,'sources':sources,'calls':[]}
def execute(ctx,expected=True,repeats=1):
 root=ctx['root']
 raw_before=(root/'sources/workspace-state.json').read_bytes()
 def seed_metadata(*args):
  assert sha(P/'original-Package.resolved')==SEED
 def checked_output(command,timeout):
  assert command[:7]==['/usr/bin/env','GIT_NO_LAZY_FETCH=1','GIT_OPTIONAL_LOCKS=0','/usr/bin/git','--no-optional-locks','-C',command[6]]
  assert timeout==20
  key=(command[6],tuple(command[7:]))
  ctx['calls'].append(key)
  assert key in ctx['queries'],key
  value=ctx['queries'][key]
  if isinstance(value,BaseException):raise value
  return value
 ns={'Path':pathlib.Path,'json':json,'os':os,'time':time,'subprocess':subprocess,'now':now,'sha':sha,'save':save,'HERE':P,'SOURCE_SHA':SOURCE,'SEED_SHA':SEED,'seed_metadata':seed_metadata,'checked_output':checked_output}
 exec(code,ns)
 value=None;err=None;outputs=[]
 for i in range(repeats):
  try:
   current=ns['verify_dependencies'](root,W,{k:str(root/k) for k in ('sources','packages','derived')})
   outputs.append(current)
  except Exception as error:err=repr(error);break
 records=sorted(root.glob('DEPENDENCY-PROVENANCE-*.json')); vals=sorted(root.glob('DEPENDENCY-VALIDATION-*.json'))
 assert len(records)==len(vals)==(repeats if expected else 1)
 report=json.loads(records[-1].read_bytes()); qual=json.loads(vals[-1].read_bytes())
 assert report['status']=='COLLECTED'
 assert len(report['checkouts'])==23 and len(report['packageRepositories'])==23 and len(report['sourceRepositories'])==23
 assert (root/report['workspace']['rawReceipt']).read_bytes()==raw_before
 assert qual['captureSHA256']==sha(root/qual['capture'])
 assert len(ctx['calls'])>=23*3
 if expected:
  assert err is None,err
  assert qual['status']=='VERIFIED' and len(outputs[0])==23
  assert all(o==outputs[0] for o in outputs),'Receipt timestamps leaked into stable dependency equality'
 else:
  assert err is not None and qual['status']=='UNQUALIFIED'
 return {'expected':'VERIFIED' if expected else 'UNQUALIFIED','actual':qual['status'],'error':err,'queryCount':len(ctx['calls']),'all23CheckoutsAndBoth23BareInventoriesCaptured':True,'workspaceRawExact':True,'capture':str(records[-1].relative_to(E)),'captureSHA256':sha(records[-1]),'validation':str(vals[-1].relative_to(E)),'validationSHA256':sha(vals[-1]),'stableAcrossRepeatedSnapshots':repeats>1}
def test(name,configure=lambda c:None,expect=True,repeats=1):
 c=arrange(name);configure(c)
 save(c['root']/'sources','workspace-state.json',c['workspace'])
 detail=execute(c,expect,repeats)
 results.append({'name':name,'status':'PASS','detail':detail})
def q(c,scope,identity,args,value):c['queries'][(str(c[scope][identity]),tuple(args))]=value
try:
 test('01-original-private-source-bare-route',repeats=2)
 test('02-original-direct-remote-route',lambda c:[q(c,'checkouts',i,['config','--get','remote.origin.url'],p['location']+'\n') for i,p in pins.items()])
 test('03-private-source-bare-to-package-bare',lambda c:[q(c,'sources',i,['config','--get','remote.origin.url'],str(c['packages'][i])+'\n') for i in pins])
 test('04-first-url-mismatch-captures-all23',lambda c:q(c,'packages','a2ui',['config','--get','remote.origin.url'],'https://example.invalid/foreign.git\n'),False)
 test('05-foreign-checkout-path-refused',lambda c:q(c,'checkouts','a2ui',['config','--get','remote.origin.url'],'/foreign/cache/repositories/a2ui\n'),False)
 test('06-wrong-pinned-head-refused',lambda c:q(c,'checkouts','a2ui',['rev-parse','HEAD'],'0'*40+'\n'),False)
 test('07-dirty-checkout-refused',lambda c:q(c,'checkouts','a2ui',['status','--porcelain=v1','--untracked-files=all'],' M Package.swift\n'),False)
 test('08-nonbare-cache-refused',lambda c:q(c,'sources','a2ui',['rev-parse','--is-bare-repository'],'false\n'),False)
 test('09-wrong-workspace-pin-refused',lambda c:c['workspace']['object']['dependencies'][0]['state']['checkoutState'].update(revision='1'*40),False)
 test('10-duplicate-identity-refused',lambda c:c['workspace']['object']['dependencies'].__setitem__(1,copy.deepcopy(c['workspace']['object']['dependencies'][0])),False)
 test('11-query-failure-still-captures-all23',lambda c:q(c,'checkouts','a2ui',['config','--get','remote.origin.url'],subprocess.CalledProcessError(1,['git','config'],stderr='fixture missing origin')),False)
 def aliased(c):
  p=c['root']/'foreign-alias';p.symlink_to(c['sources']['a2ui'],target_is_directory=True)
  q(c,'checkouts','a2ui',['config','--get','remote.origin.url'],str(p)+'\n')
 test('12-symlink-origin-alias-refused',aliased,False)
 def symlinked(c):
  p=c['sources']['a2ui']; moved=c['root']/'foreign-source'
  p.rename(moved);p.symlink_to(moved,target_is_directory=True)
 test('13-symlink-bare-directory-refused',symlinked,False)
 before=subprocess.check_output(['git','-C',str(W),'show','012e3221d51a2f8bd20e1760d1e71083e0e095a3:Tools/Validation/action5/xcode_support.py'],text=True)
 def funcs(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 a,b=funcs(before),funcs(source)
 assert set(b)==set(a)|{'location_key'}
 assert all(a[k]==b[k] for k in a if k!='verify_dependencies')
 original=pathlib.Path('/mnt/development/projects/notebook-uikit-native-caret9-ci-ilan-3ebed39c/Tools/Validation/editor-uikit-native-caret9/original_uikit.py')
 assert sha(original)=='ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4'
 assert b['location_key']==funcs(original.read_text())['location_key']
 stable=['app_process.py','build_only.py','test_only.py','coordinator.py','submit_gui_job.py','product_retention.py','manifest.json','original-Package.resolved']
 for n in stable:
  assert (P/n).read_bytes()==subprocess.check_output(['git','-C',str(W),'show','012e3221d51a2f8bd20e1760d1e71083e0e095a3:Tools/Validation/action5/'+n])
 assert sha(P/'app_process.py')=='5e6f3d61914927c52666a81fcd2ac50fb57b490286df4aff3ee8a3a15b1bd9ca'
 results.append({'name':'14-original-unchanged-source-and-custody-bindings','status':'PASS','detail':{'unchangedXcodeDefinitions':sorted(set(a)-{'verify_dependencies'}),'unchangedControlFiles':stable,'locationKeyByteExactOriginal':True,'source2151PinsTestsDeadlinesUnchanged':True}})
 result={'schema':1,'at':now(),'status':'SOURCE_PROVENANCE_FIXTURES_PASS','sourceSHA':SOURCE,'xcodeSupportSHA256':sha(P/'xcode_support.py'),'originalUIKitSHA256':sha(original),'sourceFixtureScope':'Actual production functions with mocked bounded read-only Git outputs and real private fixture paths/workspace JSON; no Git network/Apple build/Native execution','fixtures':results,'AppleBuild':'NOT_RUN','NativeTests':'NOT_RUN','sourceOrPinsMutated':False}
 save(E,'RESULT.json',result)
 print(json.dumps({'status':result['status'],'fixtures':len(results),'sourceSHA256':sha(P/'xcode_support.py'),'receiptSHA256':sha(E/'RESULT.json'),'path':str(E)},ensure_ascii=False))
except BaseException as error:
 save(E,'FAILURE.json',{'at':now(),'error':repr(error),'traceback':traceback.format_exc(),'completed':results})
 raise
