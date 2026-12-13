"""Single fresh resource admission and original GUI resolver dispatch; no BFT autochain."""
from pathlib import Path
import os,sys,json,hashlib,fcntl,importlib.util,subprocess,time,shutil,signal,plistlib,traceback
sys.dont_write_bytecode=True
ROOT=Path('/Users/m1/builds/notebook-mounted14-13dc-yoav-v3-3ebed39c');CONTROL=ROOT/'original-resolver13dc-no-maintenance-control'
EV=ROOT/'resolver-entry13dc-02';CHILD_EV=ROOT/'evidence-resolve-controller13dc-02'
R=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6')
SHA=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
helper=R/'original-control-f871/run_union10_native_host.py'
assert SHA(helper)=='f8714617ac9e4a61a58756ec0be7191b254c72afbe2f6f1cac3a7ccce793eb68'
spec=importlib.util.spec_from_file_location('original_dispatch_custody',helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
PY='/opt/homebrew/bin/python3.12';name='mounted14-resolve13dc-yoav3ebed39c-02';label='com.notebook.qa.1e6.'+name
EXPECTED={'native_common.py':'cde6918819de573d7e971c86d61b447b49eb5429c1ffd42b597b4b1a4ba9cdd3','RESOLVE.py':'25b73efd7a4823cdbb5e571371945ea6befdc396a547c725bf89f8263b0cd7c2','BFT_CONTROLLER.original.py':'6f5f832bf5585d8dba839948f2c7a4b43e918f90d89e68c27663441dd4b54e75','BFT_CONTROLLER.bound-resolver.py':'ba5f8a11881f6d0e432af8d5147fe1b6a09aafb1524c2d5804f7ba8a5ce6ada9','RESOLVE_CONTROLLER.py':'70dfadfcb0a8f6ab0e5a385e54abd807e7fee85d6e8c5e8c67231b4a2c00acfd','CLOSE.py':'4ec96e247a903f0ece42efecde25134a1c360c2c64391b23064faabaa01a991b','submit_gui_job.py':'14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'}
def save(n,v):(EV/n).write_text(json.dumps(v,indent=2)+'\n')
def main():
 started=time.monotonic();assert Path(__file__).resolve().parent==CONTROL and not EV.exists() and not CHILD_EV.exists()
 EV.mkdir()
 result={'phase':'mounted14-resolve13dc-entry','state':'NOT_ENTERED','startedAt':m.utc(),'entryIdentity':m.process_identity(os.getpid()),'providerSeconds':1440,'originalResolverCommandSeconds':600,'controllerEnvelopeSeconds':1200,'entryWorkLimitSeconds':1320,'ownRAMGiB':2,'ownNewGiB':6,'native59':'NOT_RUN','native14':'NOT_RUN','BFT':'NOT_RUN'}
 lock=None;dispatched=False
 try:
  assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
  for n,h in EXPECTED.items():assert SHA(CONTROL/n)==h,n
  private_helper=ROOT/'managed-storage-no-maintenance13dc'
  for helper_name,helper_hash in {'mac_storage612.original.py': '612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9', 'mac_storage_no_maintenance.py': 'a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495', 'storage_pressure_v4.py': '6444822d29833c700ef25d8cc73c9afc474d589a6b66851bee5d1f237f3218c3', 'storage_retire_v4.py': '7119ab0db1026d2537d855b16d807d01a6b8705549080dd605ef530ec33eb15a'}.items():assert SHA(private_helper/helper_name)==helper_hash,helper_name
  assert SHA(ROOT/'source-prepare03/INDEPENDENT-CLOSURE.json')=='9a9eb93ff87bb7d06b18cc14405bdb39ab1ac9805bd41a98a617823436b47789'
  assert not Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6/original59-build-01').exists(),'Native59 BFT route entered; no concurrent mounted14 resolver'
  assert SHA('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6/inputs/OLD-OTZ-PREBOOT-QUALIFICATION.original.json')=='1f5f3a54b234de84db1baa6d1f5649e7fe551565f3b714aac8408382977c62f4'
  lock=(ROOT/'mounted14-entry-operation.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  rows={}
  for line in subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,rss=,comm='],text=True,timeout=10).splitlines():
   a=line.strip().split(None,4)
   if len(a)==5:
    pid,ppid,pgid,rss=map(int,a[:4]);rows[pid]={'pid':pid,'ppid':ppid,'pgid':pgid,'rssKiB':rss,'command':a[4]}
  heavy={p:r for p,r in rows.items() if Path(r['command']).name in {'xcodebuild','swift-test','swift-frontend','swiftc','clang','xctest'}}
  top=[]
  for pid,row in heavy.items():
   parent=row['ppid'];seen=set();covered=False
   while parent in rows and parent not in seen:
    if parent in heavy:covered=True;break
    seen.add(parent);parent=rows[parent]['ppid']
   if not covered:top.append(row)
  joined=[];unknown=[]
  for row in top:
   q=subprocess.run(['/usr/sbin/lsof','-a','-p',str(row['pid']),'-d','cwd','-Fn'],capture_output=True,text=True,timeout=5)
   cwd=[x[1:] for x in q.stdout.splitlines() if x.startswith('n')];identity=m.process_identity(row['pid'])
   if identity is None:continue
   record={'identity':identity,'cwd':cwd,'rssKiB':row['rssKiB']}
   if len(cwd)==1 and cwd[0].startswith('/Users/m1/builds/sqc'):record['forecastRAMGiB']=2.5;joined.append(record)
   else:unknown.append(record)
  assert not unknown,{'unboundHeavyRoots':unknown}
  peerRAM=1+2.5*max(1,len(joined));memory=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free
  needRAM=int((2+2.5+peerRAM)*1024**3);needDisk=int((6+4+4)*1024**3)
  admission={'at':m.utc(),'memory':memory,'freeDiskBytes':free,'requiredRAMBytes':needRAM,'requiredDiskBytes':needDisk,'SQCJoinedRoots':joined,'SQCMinimumRAMGiB':2.5,'ordinaryRAMGiB':.5,'LilachRAMGiB':.5,'foreignNewGiB':4,'osRAMGiB':2.5,'osNewGiB':4}
  result['admission']=admission;save('PREFLIGHT.json',result)
  assert memory['pressureLevel']<4 and memory['availableEstimateBytes']>=needRAM and free>=needDisk,'NOT_ENTERED_CAPACITY'
  assert SHA('/Users/m1/.local/share/mac-storage/mac_storage.py')=='612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9'
  plan=json.loads((ROOT/'RESOLVE-STORAGE-PLAN.json').read_text())
  lockpaths=[R/'operation.lock',Path('/Users/m1/.local/state/mac-storage/locks')/plan['workspace_lock_key'],Path('/Users/m1/.local/state/mac-storage/locks')/(plan['package_key']+'.packages.lock')]
  checked=[]
  for p in lockpaths:
   if not p.exists():assert p!=R/'operation.lock';checked.append({'path':str(p),'exists':False});continue
   f=p.open('rb');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);f.close();checked.append({'path':str(p),'exists':True,'normalLockFree':True})
  ownership='Current owner Yoav under Gilad V3; privatea84 source/derived4cf; Native59 BFT NOT_ENTERED and no own package384 writer. Actual locks checked; shared package384 selected by original mac-storage plan, no manual seeding. SQC minimum2.5RAM/3NEW retained, ordinary.5/.5 and Lilach.5/.5, OS2.5/4. Parentf56 oldOtz preboot removes only historical future6NEW. Unknown heavyroots refused.'
  forecast={'rootAgentID':'agent-84692119a8ba45c7bc5b4f066c54a93d','ownerAgentID':'agent-01487939bbb644a78cd91b7d62ec829b','phase':'mounted14-resolve','actualOperation':'mounted14-resolve','workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':ownership,'observedAtEpoch':time.time(),'ownNeedGiB':6,'foreignMarginGiB':4,'osMarginGiB':4,'ownRAMNeedGiB':2,'foreignRAMMarginGiB':peerRAM,'osRAMMarginGiB':2.5,'actualPeerRead':admission,'actualLockRead':checked}
  path=ROOT/'RESOLVER-ADMISSION13DC-02.json';assert not path.exists();path.write_text(json.dumps(forecast,indent=2)+'\n')
  args=[PY,'-B',str(CONTROL/'RESOLVE_CONTROLLER.py'),'6','8']
  m.EV=EV;m.PHASE='mounted14-resolver-dispatch';m.WHOLE_DEADLINE=started+1320
  rc,scope=m.run_owned([PY,'-B',str(CONTROL/'submit_gui_job.py'),name,*args],ROOT,dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=20,phase='submit-own-gui')
  assert rc==0 and scope['ownedGroupClosed'];dispatched=True
  plist=CONTROL/'GUI'/(name+'.plist');pv=plistlib.loads(plist.read_bytes());assert pv['Label']==label and pv['ProgramArguments']==args
  gui={'domain':'gui/501','label':label,'plist':str(plist),'plistSHA256':SHA(plist),'programArguments':args};save('GUI-BINDING.json',gui)
  result.update(state='ENTERED_ORIGINAL_RESOLVE',GUI=gui,controllerCommand=args,allocationEnteredAt=m.utc());save('ENTRY.json',result)
  while not (CHILD_EV/'RESULT.json').exists() and time.monotonic()-started<1320:time.sleep(.5)
  if not (CHILD_EV/'RESULT.json').exists():
   identpath=CHILD_EV/'CONTROLLER-IDENTITY.json';assert identpath.exists(),'No owned controller identity; no signal sent'
   ident=json.loads(identpath.read_text());now=m.process_identity(ident['pid']);assert m.same_process(ident,now)
   os.kill(ident['pid'],signal.SIGTERM);result['timeoutSignal']={'at':m.utc(),'identity':now,'signal':'SIGTERM','scope':'birth-matched-own-controller-only'}
   limit=time.monotonic()+70
   while not (CHILD_EV/'RESULT.json').exists() and time.monotonic()<limit:time.sleep(.5)
  assert (CHILD_EV/'RESULT.json').exists(),'Original resolver did not reach terminal receipt; retained and closure unqualified'
  ident=json.loads((CHILD_EV/'CONTROLLER-IDENTITY.json').read_text());limit=time.monotonic()+10
  while m.process_identity(ident['pid']) is not None and time.monotonic()<limit:time.sleep(.2)
  assert m.process_identity(ident['pid']) is None,'Own controller still live'
  rc,scope=m.run_owned([PY,'-B',str(CONTROL/'CLOSE.py')],ROOT,dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=60,phase='independent-physical-closure')
  result.update(closerExitCode=rc,closerOwnedClosure=scope,controllerResultSHA256=SHA(CHILD_EV/'RESULT.json'))
  if (CHILD_EV/'PHYSICAL-CLOSURE.json').exists():
   physical=json.loads((CHILD_EV/'PHYSICAL-CLOSURE.json').read_text());result['physicalClosureSHA256']=SHA(CHILD_EV/'PHYSICAL-CLOSURE.json');result['physicalState']=physical['state'];result['newBFTAdmissionEligible']=physical['newBFTAdmissionEligible']
  assert rc==0 and scope['ownedGroupClosed']
  result['state']='ORIGINAL_RESOLVE_CLOSED_BFT_SEPARATELY_GATED'
 except BaseException as error:result.update(state='FAILED_OR_NOT_ENTERED_PRESERVED',error=repr(error),traceback=traceback.format_exc(),GUIWasDispatched=dispatched)
 finally:
  if lock is not None:lock.close()
  result.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-started);save('RESULT.json',result);print(json.dumps(result),flush=True)
 return 0 if result['state']=='ORIGINAL_RESOLVE_CLOSED_BFT_SEPARATELY_GATED' else 1
if __name__=='__main__':sys.exit(main())
