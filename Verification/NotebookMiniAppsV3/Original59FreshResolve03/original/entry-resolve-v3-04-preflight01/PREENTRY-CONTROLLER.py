from pathlib import Path
import os,sys,json,hashlib,datetime,subprocess,importlib.util,time,shutil,re,traceback
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6')
P=H/'entry-resolve-v3-04-preflight01'
E=H/'entry-resolve-v3-04'
EV=H/'original59-resolve-03'
ENTRY=H/'control/ENTRY-RESOLVE-V3-04.py'
C=H/'control/run_union10_native_host.no-maintenance-v3.py'
V=H/'control/physical_close.no-maintenance-v3.py'
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
assert not os.path.lexists(P) and not os.path.lexists(E) and not os.path.lexists(EV)
P.mkdir(mode=0o700)
(P/'PREENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes())
def save(name,value):
 (P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
r={'at':now(),'state':'PRECHECK_ONLY','scope':'Exact f3 original entry after actual Shira16 return; no source/controller/guard changes','pid':os.getpid(),'pgid':os.getpgrp(),'sourceEntrySHA256':'f3cd3ea33f1419a4a15dd0a51b9a27fa6e6c693d09c593ff53ed2700b45f9097','observations':[],'pendingLeases':[],'sharedMacMutations':'Own preflight evidence only before exec; no foreign source/cache/lease/device mutation'}
save('PRECHECK-START.json',r)
try:
 assert os.getpgrp()==os.getpid(), 'Preflight requires its own provider process group'
 assert sha(ENTRY)==r['sourceEntrySHA256']
 assert sha(C)=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026'
 assert sha(V)=='34501118f5a272e7ceca93acadf6cc21dfb5f34729c9cc479c4a24e076cb5db6'
 assert sha(H/'control/submit_gui_job.py')=='14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca'
 assert sha(H/'control-stage-native59-v3-01/INDEPENDENT-SOURCE-RETURN.json')=='80399743f177ca0493a25c401097f8a0fc0af92c48145f0471bc6f49a2602bca'
 assert sha(H/'control/INSTALLATION13DC-ACTUAL-V3.json')=='944f34ead86869176305caf20ff324b4b1f1531876c0fef78a752cc8715c36a1'
 for n,h in {'mac_storage612.original.py':'612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9','mac_storage_no_maintenance.py':'a8fb86bf909080d85d1616b6dea26d544e61554fdf5eae979559fcad3bf91495','storage_pressure_v4.py':'6444822d29833c700ef25d8cc73c9afc474d589a6b66851bee5d1f237f3218c3','storage_retire_v4.py':'7119ab0db1026d2537d855b16d807d01a6b8705549080dd605ef530ec33eb15a'}.items():
  assert sha(H/'control/managed-storage-no-maintenance13dc'/n)==h,n
 sp=importlib.util.spec_from_file_location('original_custody_preentry04',C);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 originalq="{\n  \"at\": \"2026-12-13T17:40:17.106835+00:00\",\n  \"hostID\": \"host_a7a5c99a2800101b\",\n  \"scope\": \"Only pre-boot original otz-expo-archive-preparation-66505ff9 invocation\",\n  \"state\": \"HISTORICAL_PROCESS_GENERATION_ENDED_BY_HOST_REBOOT\",\n  \"observations\": [\n    {\n      \"at\": \"2026-12-13T17:40:16.788405+00:00\",\n      \"leaseSHA256\": \"e4e0c4792bf921423175a0a07c204c41eca039bd6c7f47a43342ccce9c690cb9\",\n      \"leaseBytes\": 422,\n      \"leaseMtimeUTC\": \"2026-12-09T23:20:35.869308+00:00\",\n      \"lease\": {\n        \"state\": \"running\",\n        \"workspace\": \"/Users/m1/builds/otz-host-current-492f9042/source\",\n        \"project\": \"Maktabah / Otzaria\",\n        \"profile\": \"original-archive-input-only-signed-source\",\n        \"pid\": 11085,\n        \"started\": \"2026-12-09T23:16:41.515896+00:00\",\n        \"estimate_incremental_bytes\": 6442450944,\n        \"before_bytes\": 21409800192,\n        \"owner\": \"conv-66505ff99372404aac895a68ecb356d2\",\n        \"ephemeral\": false,\n        \"child_pid\": 13818\n      },\n      \"bootRaw\": \"{ sec = 1796919445, usec = 117892 } Thu Dec 10 17:17:25 2026\",\n      \"bootEpoch\": 1796919445.117892,\n      \"bootUTC\": \"2026-12-10T16:17:25.117892+00:00\",\n      \"pidQueryExit\": 1,\n      \"pidQueryOutput\": \"\",\n      \"pidQueryStderr\": \"\"\n    },\n    {\n      \"at\": \"2026-12-13T17:40:17.106588+00:00\",\n      \"leaseSHA256\": \"e4e0c4792bf921423175a0a07c204c41eca039bd6c7f47a43342ccce9c690cb9\",\n      \"leaseBytes\": 422,\n      \"leaseMtimeUTC\": \"2026-12-09T23:20:35.869308+00:00\",\n      \"lease\": {\n        \"state\": \"running\",\n        \"workspace\": \"/Users/m1/builds/otz-host-current-492f9042/source\",\n        \"project\": \"Maktabah / Otzaria\",\n        \"profile\": \"original-archive-input-only-signed-source\",\n        \"pid\": 11085,\n        \"started\": \"2026-12-09T23:16:41.515896+00:00\",\n        \"estimate_incremental_bytes\": 6442450944,\n        \"before_bytes\": 21409800192,\n        \"owner\": \"conv-66505ff99372404aac895a68ecb356d2\",\n        \"ephemeral\": false,\n        \"child_pid\": 13818\n      },\n      \"bootRaw\": \"{ sec = 1796919445, usec = 117892 } Thu Dec 10 17:17:25 2026\",\n      \"bootEpoch\": 1796919445.117892,\n      \"bootUTC\": \"2026-12-10T16:17:25.117892+00:00\",\n      \"pidQueryExit\": 1,\n      \"pidQueryOutput\": \"\",\n      \"pidQueryStderr\": \"\"\n    }\n  ],\n  \"basis\": \"The original parent, child and their contemporaneous process generation cannot survive this later host boot. The two named PIDs are also absent in both current observations.\",\n  \"historicalFutureIncrementalBytes\": 0,\n  \"oldForecastBytes\": 6442450944,\n  \"leaseStatePreserved\": \"running\",\n  \"sourceCustodyAndOriginalResult\": \"UNKNOWN_NOT_REQUALIFIED\",\n  \"retainedBytesFreed\": 0,\n  \"newOtzAllocationOrPendingProposal\": \"NOT_IN_SCOPE\",\n  \"leaseOrSourceModified\": false,\n  \"signalsSent\": [],\n  \"newNativeOrBuildAcceptance\": false\n}\n"
 assert hashlib.sha256(originalq.encode()).hexdigest()=='1f5f3a54b234de84db1baa6d1f5649e7fe551565f3b714aac8408382977c62f4'
 (P/'OLD-OTZ-QUALIFICATION.original.json').write_text(originalq)
 oq=json.loads(originalq)
 assert oq['historicalFutureIncrementalBytes']==0 and oq['sourceCustodyAndOriginalResult']=='UNKNOWN_NOT_REQUALIFIED' and not oq['leaseOrSourceModified']
 lease=Path('/Users/m1/.local/state/mac-storage/leases/f2fd275075ae854207fff4c7.json')
 ret=Path('/Users/m1/builds/pinkha-shira-v3-49d39a71/bft-attempt16/INDEPENDENT-RETURN.json')
 result=ret.parent/'RESULT.json'
 expectedlease='926619216e77f4911c6db783b2f690546d2a15ffc66fab0b3eb5bba5e8fc9630'
 assert sha(lease)==expectedlease
 assert sha(ret)=='4492d3eb80ebc9655896135525549232a7bdafa59ecabea6981fc1f0aa9362d6'
 assert sha(result)=='bfcf49a7e9263e142a84310bb91482190ca212d354390a697eb0373a8f249072'
 lv=json.loads(lease.read_text());rv=json.loads(ret.read_text())
 assert lv['state']=='finished' and lv['pid']==82062 and lv['child_pid']==82068
 assert rv['returned'] is True and rv['workspaceLockFree'] is True and rv['ownFutureRAMBytes']==rv['ownFutureNEWBytes']==0
 assert len(rv['observations'])==2 and all(x['present']==[] for x in rv['observations'])
 assert rv['originalResult']['sha256']==sha(result) and rv['lease']['sha256']==expectedlease
 for p in [lease,ret,result]:(P/('SHIRA16-'+p.name)).write_bytes(p.read_bytes())
 r['qualifiedShira16']={'returnSHA256':sha(ret),'resultSHA256':sha(result),'leaseSHA256':expectedlease,'providerJob':rv['providerJob'],'sourceMessage':'msg-450225f6216d42bf89135cb0417f4757','nextBFT17':'Proposal NOT_ENTERED in source message; not a standing allocation'}
 bootraw=subprocess.check_output(['/usr/sbin/sysctl','-n','kern.boottime'],text=True,timeout=5)
 bm=re.search(r'sec\s*=\s*(\d+)',bootraw);assert bm
 boot=int(bm.group(1))
 oldlease=Path('/Users/m1/.local/state/mac-storage/leases/otz-expo-archive-preparation-66505ff9.json')
 oldhash='e4e0c4792bf921423175a0a07c204c41eca039bd6c7f47a43342ccce9c690cb9'
 assert sha(oldlease)==oldhash
 oldv=json.loads(oldlease.read_text())
 assert datetime.datetime.fromisoformat(oldv['started']).timestamp()<boot
 assert oldv['pid']==11085 and oldv['child_pid']==13818
 assert m.process_identity(11085) is None and m.process_identity(13818) is None
 r['oldOtzFutureOnly']={'rootQualificationSHA256':hashlib.sha256(originalq.encode()).hexdigest(),'leaseSHA256':oldhash,'bootRaw':bootraw,'historicalFutureNEWGiB':0,'leaseUnchanged':True,'newOtzScopeReturned':False,'sourceCustody':'UNKNOWN_NOT_REQUALIFIED'}
 for sample in range(2):
  identities={str(pid):m.process_identity(pid) for pid in rv['observedPIDs']}
  groups={}
  for pg in rv['observedPGIDs']:
   z=subprocess.run(['/bin/ps','-g',str(pg),'-o','pid=,ppid=,pgid=,uid=,comm='],text=True,capture_output=True,timeout=5)
   assert z.returncode in [0,1] and not z.stderr
   groups[str(pg)]={'exit':z.returncode,'raw':z.stdout}
  observed={'at':now(),'sample':sample+1,'identities':identities,'groups':groups}
  r['observations'].append(observed);save('PRECHECK-PROGRESS.json',r)
  assert all(x is None for x in identities.values()) and all(not x['raw'].strip() for x in groups.values())
  if sample==0:time.sleep(.2)
 for p in sorted(lease.parent.glob('*.json')):
  b=p.read_bytes();v=json.loads(b);state=str(v.get('state',''))
  if state not in ['running','queued','reserved','preparing','starting','active']:continue
  row={'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'value':v}
  r['pendingLeases'].append(row)
  assert p==oldlease and row['sha256']==oldhash,'Unknown current pending/active lease; refuse without inferring return'
 r['memory']=m.memory_state();r['diskFreeBytes']=shutil.disk_usage('/System/Volumes/Data').free
 r['minimumWithHeldSQC']={'RAMGiB':6.5,'NEWGiB':11.5,'ownRAMGiB':1,'ownNEWGiB':4,'OS_RAM_GiB':2.5,'OS_NEW_GiB':4,'ordinaryRAMGiB':.5,'ordinaryNEWGiB':.5,'heldSQC_RAM_GiB':2.5,'heldSQC_NEW_GiB':3}
 assert r['memory']['pressureLevel']!=4 and r['memory']['availableEstimateBytes']>=6.5*1024**3
 assert r['diskFreeBytes']>=11.5*1024**3
 # The unchanged original entry performs its own whole-heavy-root join and fresh
 # original memory admission, and the original worker repeats them at entry.
 assert sha(lease)==expectedlease and sha(ret)==r['qualifiedShira16']['returnSHA256']
 assert not os.path.lexists(E) and not os.path.lexists(EV) and sha(ENTRY)==r['sourceEntrySHA256']
 r.update(state='EXACT_ORIGINAL_ENTRY_EXEC_INTENT',execAt=now(),command=['/opt/homebrew/bin/python3.12','-B',str(ENTRY)],originalResolveSeconds=240,originalWholeSeconds=360,swiftJobs=2,noBFTOrNativeSuccessor=True)
 save('PRECHECK-RESULT.json',r)
 print(json.dumps({'at':r['execAt'],'state':r['state'],'pid':os.getpid(),'pgid':os.getpgrp(),'precheckPath':str(P),'precheckSHA256':sha(P/'PRECHECK-RESULT.json'),'entrySHA256':sha(ENTRY),'resourceMinimum':r['minimumWithHeldSQC'],'native':'NOT_RUN','actualResolveEntry':'Original controller ENTRY receipt still required'}),flush=True)
 os.execv('/opt/homebrew/bin/python3.12',['/opt/homebrew/bin/python3.12','-B',str(ENTRY)])
except BaseException as error:
 r.update(state='NOT_ENTERED_PRECHECK_FAILURE',error=repr(error),traceback=traceback.format_exc(),finishedAt=now())
 save('PRECHECK-RESULT.json',r);print(json.dumps(r,ensure_ascii=False),flush=True);raise
