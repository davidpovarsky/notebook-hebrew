import os,sys,time,json,datetime,hashlib,subprocess,stat,importlib.util
from pathlib import Path
END=datetime.datetime.fromisoformat('2026-12-12T13:23:15.000+00:00').timestamp()
start=time.monotonic();assert sys.platform=='darwin' and os.getuid()==0
if os.getpgrp()!=os.getpid():os.setsid()
module=Path('/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py')
assert hashlib.sha256(module.read_bytes()).hexdigest()=='cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059'
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('exact_owned_identity',module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
identity=m.process_identity(os.getpid())
pids={73373,73370};groups={73373}
R=Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/gcp-cold-packs-20261212-3ffe18bd-01')
samples=[];helpers=[]
for i in range(2):
 assert time.time()<END-2 and time.monotonic()-start<8
 q=subprocess.Popen(['/bin/ps','-axo','pid=,ppid=,pgid='],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 ident=m.process_identity(q.pid)
 try:a,b=q.communicate(timeout=min(2,END-time.time()-2))
 except BaseException:
  q.kill();q.wait();raise
 assert q.returncode==0 and len(a)+len(b)<131072
 rows=[]
 for line in a.decode().splitlines():
  f=line.split()
  if len(f)==3 and (int(f[0]) in pids or int(f[2]) in groups):rows.append([int(x) for x in f])
 helpers.append({'identity':ident,'exitCode':q.returncode,'leaderAfter':m.process_identity(q.pid),'groupStillExists':m.group_exists(q.pid)})
 assert helpers[-1]['leaderAfter'] is None and helpers[-1]['groupStillExists'] is False
 sample={'at':m.utc(),'remainingKnownRows':rows,'ownedNamespaceAbsent':not os.path.lexists(R)}
 samples.append(sample)
 assert not rows and sample['ownedNamespaceAbsent']
 if i==0:time.sleep(.6)
print(json.dumps({'schema':1,'at':m.utc(),'outcome':'FULL_RETURN_OF_PRE_ADMISSION_REFUSAL','originalProvider':'job_1879759bf649','originalProviderExitCode':1,'originalFailurePreserved':True,'originalInputsOrHelperInvoked':False,'priorKnownPIDs':sorted(pids),'priorKnownPGIDs':sorted(groups),'observations':samples,'readOnlyObserverIdentity':identity,'observerSubprocesses':helpers,'observerProviderNaturalTerminalRequired':True,'GCPWrites':False,'MacWrites':False,'noRetry':True,'wholeDeadlineUTC':'2026-12-12T13:23:15.000+00:00','withinOriginalDeadline':time.time()<=END,'elapsedSeconds':time.monotonic()-start}),flush=True)
