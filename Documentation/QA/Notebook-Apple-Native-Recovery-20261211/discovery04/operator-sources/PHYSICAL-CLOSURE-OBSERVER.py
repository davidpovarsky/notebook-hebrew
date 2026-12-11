import pathlib,json,hashlib,os,subprocess,datetime,time
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-version02-discovery-04')
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
p=json.loads((E/'LAUNCH-PROCESS.json').read_text());result=json.loads((E/'PHASE-RESULT.json').read_text())
assert result['appAbsent'] is True and result['reason']=='OPERATOR_COMPLETED_DISCOVERY'
ids={p['appPID'],p['controllerPID'],63259};groups={p['controllerPGID'],63259}
for n in ['NORMAL-OPEN-RESULT.json','NORMAL-TERMINATE.json']:
 v=json.loads((E/n).read_text())
 if isinstance(v.get('pid'),int):ids.add(v['pid']);groups.add(v['pid'])
def exists(x,group=False):
 try:(os.killpg if group else os.kill)(x,0);return True
 except ProcessLookupError:return False
observations=[]
for index in range(2):
 q=subprocess.run(['/bin/ps','-ww','-p',','.join(map(str,sorted(ids))),'-o','pid=,ppid=,pgid=,comm='],capture_output=True,text=True,timeout=2)
 obs={'atUTC':now(),'psExitCode':q.returncode,'psStdout':q.stdout,'psStderr':q.stderr,'pids':{str(x):exists(x) for x in sorted(ids)},'groups':{str(x):exists(x,True) for x in sorted(groups)}}
 assert q.returncode in (0,1) and not any(obs['pids'].values()) and not any(obs['groups'].values()),obs
 observations.append(obs)
 if index==0:time.sleep(.4)
ledger=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
managed=pathlib.Path('/Users/m1/Library/Application Support/com.davidpovarsky.NotebookHebrew.QA.d2f85ca0/Imported Notes')
v={'atUTC':now(),'phase':'qa-version02-discovery-04','providerJob':'job_cf07d4d371c0','phaseResultSHA256':hashlib.sha256((E/'PHASE-RESULT.json').read_bytes()).hexdigest(),'phaseResult':result,'observations':observations,'allRecordedOwnedPIDsAndGroupsAbsentTwice':True,'signalsSent':[],'noNewLaunch':True,'noGUIInputInClosure':True,'freshLedgerExists':ledger.exists(),'managedImportedNotesExists':managed.exists(),'foregroundAndResourceHandback':True}
f=E/'PHYSICAL-CLOSURE.json'
with f.open('x') as h:json.dump(v,h,indent=2);h.write('\n');h.flush();os.fsync(h.fileno())
os.chown(f,501,20)
print(json.dumps({'receipt':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'closure':v},ensure_ascii=False))
