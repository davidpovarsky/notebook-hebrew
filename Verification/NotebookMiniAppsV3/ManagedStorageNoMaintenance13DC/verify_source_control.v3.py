"""Source-only control checks. Synthetic child objects are fixtures, never Apple/native executions."""
from pathlib import Path
import argparse, ast, datetime, fcntl, hashlib, importlib.util, json, signal, sys, types
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
SUCCESSOR_SHA='a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495'
def load(name,file,wanted):
    p=HERE/file
    assert hashlib.sha256(p.read_bytes()).hexdigest()==wanted
    # Execute unchanged function AST only; unused Darwin clonefile bindings cannot load on Linux.
    tree=ast.parse(p.read_text())
    functions={'init','free','utc','atomic','log','within','sha','key_for','plan','run_build'}
    constants={'P','HOME','ROOT','CACHE','STATE','MANAGED','SHARED','GIB','WARN','URGENT','TARGET','PY'}
    nodes=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom))
        or isinstance(n,ast.FunctionDef) and n.name in functions
        or isinstance(n,ast.Assign) and all(isinstance(t,ast.Name) and t.id in constants for t in n.targets)]
    assert {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==functions
    module=types.ModuleType(name);module.__file__=str(p);sys.modules[name]=module
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),module.__dict__)
    return module
def configure(m,root):
    m.HOME=root;m.ROOT=root/'builds';m.CACHE=root/'caches';m.STATE=root/'state'
    m.MANAGED=m.CACHE/'managed';m.SHARED=m.MANAGED/'packages'
    m.ROOT.mkdir(parents=True,exist_ok=True);m.init()
    def fixture_metadata(command,timeout=20):
        assert command==['/usr/bin/xcodebuild','-version']
        return 'Xcode 27.0\nBuild version 27A266a\n'
    m.ok=fixture_metadata
def arguments(root,command=None,need=6,margin=8):
    workspace=root/'builds'/'owned-workspace';workspace.mkdir(exist_ok=True)
    dep=workspace/'Package.resolved';dep.write_text('{"pins":[],"version":3}\n')
    return argparse.Namespace(workspace=str(workspace),project='ControllerFixture',profile='source-only',
        dependency_file=[str(dep)],need_gib=need,margin_gib=margin,ephemeral=False,
        command=command or ['--','/usr/bin/xcodebuild','-resolvePackageDependencies','-jobs','2'])
def unlocked(m,p):
    with (m.STATE/'locks'/p['workspace_lock_key']).open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def main():
    base=Path(sys.argv[1]).resolve();base.mkdir(exist_ok=False)
    a=load('fixture_original','mac_storage612.original.py',ORIGINAL_SHA)
    b=load('fixture_successor','mac_storage_no_maintenance.py',SUCCESSOR_SHA)
    configure(a,base/'plan');configure(b,base/'plan');args=arguments(base/'plan')
    assert a.plan(args)==b.plan(args)
    result={'schema':1,'scope':'Python source-control fixtures executing unchanged selected function AST; unused Darwin module bindings omitted, toolchain metadata and child objects synthetic, no xcodebuild process executed',
        'syntheticChildPID':424242,'originalSHA256':ORIGINAL_SHA,'successorSHA256':SUCCESSOR_SHA,'cases':[]}
    result['cases'].append({'name':'original plan parity','status':'PASS'})
    for name,kind in [('insufficient-capacity','low'),('spawn-failure','spawn'),
                      ('child-success-low-disk','success'),('child-failure-low-disk','failure'),
                      ('managed-path-override-refused','path'),('negative-estimate-refused','negative')]:
        root=base/name;configure(b,root);args=arguments(root);calls=[];maintenance=[]
        if kind=='path':args.command+=['-derivedDataPath','/not-an-allowed-override']
        if kind=='negative':args.need_gib=-1
        b.free=lambda:(4 if kind=='low' else 24)*1024**3
        def forbidden(*args,**kwargs):
            maintenance.append((args,kwargs));raise AssertionError('maintenance must never be called')
        b.maintain=forbidden
        class Child:
            pid=424242
            def wait(self,*args,**kwargs):return 65 if kind=='failure' else 0
            def poll(self):return self.wait()
            def send_signal(self,number):raise AssertionError('terminal fixture cannot require signaling')
        def popen(command,**kwargs):
            calls.append({'command':command,'cwd':kwargs.get('cwd')})
            if kind=='spawn':raise FileNotFoundError('intentional source-only spawn failure')
            if kind in {'low','path','negative'}:raise AssertionError('refusal must happen before Popen')
            return Child()
        b.subprocess=types.SimpleNamespace(Popen=popen)
        prior={n:signal.getsignal(n) for n in (signal.SIGTERM,signal.SIGINT)}
        error=None;code=None
        try:
            try:code=b.run_build(args)
            except (RuntimeError,ValueError,FileNotFoundError) as exc:error=type(exc).__name__+': '+str(exc)
        finally:
            for n,h in prior.items():signal.signal(n,h)
        assert not maintenance
        plan=b.plan(args);lease=b.STATE/'leases'/(plan['job_key']+'.json')
        if kind in {'low','path','negative'}:
            assert error and not calls and not lease.exists()
        else:
            assert len(calls)==1
            expected=['/usr/bin/xcodebuild','-resolvePackageDependencies','-jobs','2',
                '-derivedDataPath',plan['derived'],'-clonedSourcePackagesDirPath',plan['sources'],
                '-packageCachePath',plan['packages']]
            assert calls[0]=={'command':expected,'cwd':plan['workspace']}
            rec=json.loads(lease.read_text())
            assert rec['state']=='finished' and rec['exit_code']==({'spawn':125,'success':0,'failure':65}[kind])
            audit=[json.loads(l) for l in (b.STATE/'audit.jsonl').read_text().splitlines()]
            assert [r['action'] for r in audit]==['managed-build-finished','post-build-maintenance-suppressed']
            assert audit[-1]['maintenance_enabled'] is False
            if kind=='spawn':assert error and 'child_pid' not in rec
            else:assert error is None and code==({'success':0,'failure':65}[kind])
        unlocked(b,plan)
        result['cases'].append({'name':name,'status':'PASS','actualChildProcesses':0,
            'syntheticPopenCalls':len(calls),'maintenanceCalls':len(maintenance),'workspaceLockFree':True,
            'expectedError':error,'returnedCode':code})
    result.update(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS_SOURCE_CONTROL_CHECKS',
        nativeAppleTests='NOT_RUN',globalHelperWrites=0,sharedCacheWrites=0)
    (base/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
