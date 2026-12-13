from pathlib import Path
import os,sys,json,hashlib,importlib.util,time
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6')
E=H/'entry-late-return-v3-01'
V=Path('/Users/m1/sentinelx/uploads/NOTEBOOK-NATIVE59-LATE-RECOVERY385-3ebed39c.py')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(V)=='385bab87c5d378dbc33ace6b706170d44cd9dbd4f64e0e08eaca8c49566876d2'
assert sha(H/'original59-resolve-02/PHYSICAL-CLOSURE.json')=='f1ee537f8b7e6914898d76f0e2352eba8f7a280dac61c5943aec312e186a325d'
assert not E.exists() and os.getuid()==501
p=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6/original-control-f871/run_union10_native_host.py')
assert sha(p)=='f8714617ac9e4a61a58756ec0be7191b254c72afbe2f6f1cac3a7ccce793eb68'
sp=importlib.util.spec_from_file_location('late_readback_outer',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes())
m.EV=E;m.PHASE='independent-late-return';m.WHOLE_DEADLINE=time.monotonic()+110
m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'state':'ENTERED','at':m.utc(),'kind':'New physical qualification only; old phase deadline and failed status unchanged','RAMGiB':.25,'NEWGiB':.005,'resolver':False,'build':False,'native':False,'sourceSHA256':sha(V)}
m.save('ENTRY.json',r)
try:
 rc,closed=m.run_owned(['/opt/homebrew/bin/python3.12','-B',str(V),'resolve','--attempt','2'],H,m.ENV,timeout=90,phase='late-physical-verification')
 q=H/'original59-resolve-02/PHYSICAL-CLOSURE-LATE-V3-01.json'
 r.update(exitCode=rc,closure=closed,lateReceiptPath=str(q),lateReceiptSHA256=sha(q) if q.exists() else None)
 if q.exists():
  f=json.loads(q.read_text())
  r.update(physicalState=f['state'],newBuildAdmissionEligible=f['newBuildAdmissionEligible'],originalWholeSatisfied=f['originalWholeSatisfied'],originalNextPhaseEligible=f['nextPhaseEligible'],failure=f['failure'])
 r['state']='COMPLETE' if rc==0 and r.get('newBuildAdmissionEligible') else 'FAILED_PRESERVED'
except BaseException as e:r.update(state='FAILED_PRESERVED',error=repr(e))
finally:
 r['finishedAt']=m.utc();m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
