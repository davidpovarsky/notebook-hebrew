"""Finite resolver custody adapter around the original BFT ownership helper with three explicit metadata bindings.
The original resolver and common phase/build/cleanup contracts are retained.
Original helper receipt labels include BFT; commands and this result explicitly identify resolve only.
"""
from pathlib import Path
import os,sys,json,hashlib,fcntl,signal,importlib.util,traceback
sys.dont_write_bytecode=True
ROOT=Path('/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c')
CONTROL=ROOT/'original-resolver13dc-no-maintenance-control'
EV=ROOT/'evidence-resolve-controller13dc-02'
CHILD_EV=ROOT/'evidence-resolve-sdk-13dc-01'
SDK=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6/Vendor/HanlinSDK')
LOCK=ROOT/'source/Verification/NotebookCurrentMountedMiniApps13DCV3/NotebookMountedMiniAppsNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved'
ORIGINAL=CONTROL/'BFT_CONTROLLER.bound-resolver.py'
SHA=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert SHA(ORIGINAL)=='ba5f8a11881f6d0e432af8d5147fe1b6a09aafb1524c2d5804f7ba8a5ce6ada9'
spec=importlib.util.spec_from_file_location('original_finite_custody',ORIGINAL)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Three explicit metadata bindings in the custody successor: current root identity, resolve phase set, capacity phase name.
# Every operational function remains unchanged after reversing those literals; predecessor bytes are preserved.
CONTROLS={'native_common.py':'cde6918819de573d7e971c86d61b447b49eb5429c1ffd42b597b4b1a4ba9cdd3','RESOLVE.py':'25b73efd7a4823cdbb5e571371945ea6befdc396a547c725bf89f8263b0cd7c2','BFT_CONTROLLER.original.py':'6f5f832bf5585d8dba839948f2c7a4b43e918f90d89e68c27663441dd4b54e75','BFT_CONTROLLER.bound-resolver.py':'ba5f8a11881f6d0e432af8d5147fe1b6a09aafb1524c2d5804f7ba8a5ce6ada9'}
def main():
 assert Path(__file__).resolve().parent==CONTROL and len(sys.argv)==3 and not CHILD_EV.exists()
 need,margin=map(float,sys.argv[1:])
 assert need==6 and margin>=8
 EV.mkdir(exist_ok=False)
 result={'schema':1,'phase':'original-mounted14-resolve13dc','state':'NOT_RUN','startedAt':m.utc(),'ownerAgentID':'agent-01487939bbb644a78cd91b7d62ec829b','originalCommandSeconds':600,'newWholeEnvelopeSeconds':1200,'initialMetadataSeconds':180,'cleanupSeconds':45,'native59':'NOT_RUN','native14':'NOT_RUN','BFT':'NOT_RUN','custodyReceiptLabelDisclosure':'The metadata-bound original BFT helper supervises the original RESOLVE command; its BFT-labelled custody receipts are not build evidence.'}
 operation=sdk_reader=None
 handlers={}
 try:
  operation=(ROOT/'mounted14-resolve-operation.lock').open('a');fcntl.flock(operation,fcntl.LOCK_EX|fcntl.LOCK_NB)
  sdk_reader=(SDK.parent.parent/'operation.lock').open('rb');fcntl.flock(sdk_reader,fcntl.LOCK_SH|fcntl.LOCK_NB)
  m.save(EV,'CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
  for name,wanted in CONTROLS.items():assert SHA(CONTROL/name)==wanted,name
  assert SHA(ROOT/'source-prepare03/RESULT.json')=='a5af218b3ed49748e42407ac66fce2250bf8f207cf7d8e0f73cfdbbafec6cced'
  assert SHA(ROOT/'source-prepare03/INDEPENDENT-CLOSURE.json')=='9a9eb93ff87bb7d06b18cc14405bdb39ab1ac9805bd41a98a617823436b47789'
  assert json.loads((ROOT/'source-prepare03/RESULT.json').read_text())['state']=='SOURCE_STAGE_AND_ORIGINAL_PREPARE_PASS'
  assert SHA(ROOT/'SOURCE-MANIFEST.json')=='9eabcbc11b6d9d0c0728dfcc3684fab198b295bbba6f089ba4795cf61124420d'
  assert SHA(ROOT/'RESOLVE-STORAGE-PLAN.json')=='15606ce4b11a557d9aa36f5c2a804c44f74db8b54766990c26c74239f8d911e6'
  assert SHA(LOCK)=='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
  forecast=json.loads((ROOT/'RESOLVER-ADMISSION13DC-02.json').read_text())
  assert forecast['phase']=='mounted14-resolve' and forecast['actualOperation']=='mounted14-resolve'
  assert forecast['ownNeedGiB']==need and forecast['ownRAMNeedGiB']==2
  assert forecast['foreignMarginGiB']>=4 and forecast['osMarginGiB']>=4
  assert forecast['foreignRAMMarginGiB']>=3.5 and forecast['osRAMMarginGiB']>=2.5
  assert forecast['foreignMarginGiB']+forecast['osMarginGiB']==margin
  env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',PYTHONDONTWRITEBYTECODE='1',NOTEBOOK_HANLIN_SDK_ROOT=str(SDK))
  assert os.getuid()==501 and m.metadata(['/bin/launchctl','managername'],env)=='Aqua' and m.metadata(['/bin/launchctl','manageruid'],env)=='501'
  m.save(EV,'CAPACITY-ADMISSION.json',m.capacity(forecast,env))
  def interrupted(number,frame):raise InterruptedError('Original resolver adapter interrupted by signal '+str(number))
  handlers={sig:signal.signal(sig,interrupted) for sig in (signal.SIGTERM,signal.SIGINT)}
  command=[sys.executable,'-B',str(CONTROL/'RESOLVE.py'),str(need),str(margin)]
  result['command']=command
  closure=m.supervise(command,ROOT/'source',env,EV,CHILD_EV,timeout=1200)
  result['supervision']=closure
  for name,wanted in CONTROLS.items():assert SHA(CONTROL/name)==wanted,name
  assert SHA(LOCK)=='1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108'
  p=CHILD_EV/'RESULT.json'
  if p.exists():result.update(originalResolverResultSHA256=SHA(p),originalResolverResult=json.loads(p.read_text()))
  if closure['exitCode']==0 and closure.get('ownedGroupsClosed') is True and closure['failure'] is None and result.get('originalResolverResult',{}).get('status')=='PASS_EXACT_DEPENDENCY_ADMISSION':
   result['state']='ORIGINAL_RESOLVE_PASS_PENDING_INDEPENDENT_PHYSICAL_CLOSURE'
  else:result['state']='ORIGINAL_RESOLVE_FAILED_OR_CLOSURE_UNQUALIFIED'
 except BaseException as error:result.update(state='CONTROLLER_FAILURE',error=repr(error),traceback=traceback.format_exc())
 finally:
  result['finishedAt']=m.utc();m.save(EV,'RESULT.json',result)
  for sig,handler in handlers.items():signal.signal(sig,handler)
  if sdk_reader is not None:sdk_reader.close()
  if operation is not None:operation.close()
  print(json.dumps(result),flush=True)
 return 0 if result['state']=='ORIGINAL_RESOLVE_PASS_PENDING_INDEPENDENT_PHYSICAL_CLOSURE' else 1
if __name__=='__main__':sys.exit(main())
