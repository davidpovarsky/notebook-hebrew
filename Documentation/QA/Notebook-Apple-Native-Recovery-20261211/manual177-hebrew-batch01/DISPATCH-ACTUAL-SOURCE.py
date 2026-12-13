import pathlib,json,hashlib,datetime,os,subprocess,re,shutil,runpy
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual177-hebrew-batch-01")
now=datetime.datetime.now(datetime.timezone.utc)
assert now<=datetime.datetime.fromisoformat('2026-12-11T13:50:57+00:00'),'Root start-by expired; native0'
for n,h in {"RUNNER.py":"1bcc0d4ce1bdbb96b5bdd2d11049b55c16a97a7c766b7504a1f6334a97c0879a","CONSENT-DRIVER.py":"2787a4b46cf6ed7c619e1fe9a529813b66ec7c33af5915f90510912b9063bade","PLAN-02.json":"7578fdb2851e5764d1f064655bd48bb19b07728cc3e0313c76ceb7703b60e7e7","STAGED-COMPLETE-INPUTS.json":"db3b6a5c9f35dfd5dbe3fef7648c3c6bf40d02e5b39cffb336917722401aba27","FILE-STAGE-PHYSICAL.json":"bf6c0dedd4bd152ffe15512c1c0417c2991fc689e57d0ce2050eb309432b968c"}.items():
 assert not (E/n).is_symlink() and hashlib.sha256((E/n).read_bytes()).hexdigest()==h,n
for n in ['PHASE-ADMISSION.json','ENTRY.json','APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json','CLI-OUTPUT.txt']:assert not os.path.lexists(E/n),n
def read(a):return subprocess.run(a,capture_output=True,text=True,timeout=3,check=True).stdout
rows=[]
for line in read(['/bin/ps','-axo','pid=,ppid=,pgid=,comm=']).splitlines():
 x=line.split(None,3)
 if len(x)==4 and (pathlib.Path(x[3]).name in ['xcodebuild','swift-build','swift-frontend','swiftc','clang','clang++','ld','xctest'] or x[0]=='80029'):rows.append(x)
assert not rows,('Unjoined or specifically unresolved producer; no reclassification or signal',rows)
pressure=int(read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']));pct=int(re.search(r'free percentage:\s*(\d+)%',read(['/usr/bin/memory_pressure','-Q'])).group(1));ram=int(read(['/usr/sbin/sysctl','-n','hw.memsize']))
free=shutil.disk_usage(E).free
assert pressure==1 and free>=4966055936 and ram*pct//100>=4294967296,{'pressure':pressure,'free':free,'ram':ram*pct//100}
a=json.loads("{\"phase\":\"qa-manual177-hebrew-batch-01\",\"authorizedByRoot\":true,\"rootConversation\":\"conv-3ffe18bd91cf4ed6903e9176b701739a\",\"rootGrantMessage\":\"msg-40e78e31effc4bdb801561e2105ae130\",\"maxSeconds\":60,\"maxActiveSeconds\":80,\"maxEnvelopeSeconds\":120,\"ownMaxNewDiskBytes\":134217728,\"ownMaxRSSBytes\":1073741824,\"nativeUUID\":\"8C8FACEA-CBDF-4294-BB16-3742FEF2212A\",\"signedSHA256\":\"0f9ebf2524d890b42063906c8ffb9dfe120e6868872ff65561c68b4a8298d789\",\"exclusiveNativeRunCustody\":true,\"appSourceSHA\":\"f0b1de974750e5430bdfc747a3568e60aaba4f57\",\"runnerSHA256\":\"1bcc0d4ce1bdbb96b5bdd2d11049b55c16a97a7c766b7504a1f6334a97c0879a\",\"promptDriverSHA256\":\"2787a4b46cf6ed7c619e1fe9a529813b66ec7c33af5915f90510912b9063bade\",\"planSHA256\":\"7578fdb2851e5764d1f064655bd48bb19b07728cc3e0313c76ceb7703b60e7e7\",\"currentNativeGraphSHA256\":\"bd06903dde6ea1f35510cf52d5054391bffdd668c3d6009a43203a5ea0dfe2bc\",\"priorPhysicalClosureSHA256\":\"0c1036745ca8635778e4102983b8296ad0cbd11c1cbfe6737cd994caff805f07\",\"priorReconciliationSHA256\":\"89d160e5dfa5b01fe4ff008e28e443c6c3277d589ce3e4a94ee63ea437cb89e5\",\"priorSessionSHA256\":\"ca1d10e0d88058e2565b308d21500815d3bbf43d1230038247cde62163066532\",\"priorStateSHA256\":\"52d04e9631ea4263df4f0a3c0649c85bab4cf8c69dd32c6da0bcce7edbbcdc0f\",\"osDiskReserveBytes\":4294967296,\"osRAMReserveBytes\":2684354560,\"peerFutureNewDiskBytes\":536870912,\"peerFutureRAMBytes\":536870912,\"maximumStandardAllowActions\":11,\"noAutomaticSuccessor\":true}")
a.update(atUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),actualFreeDiskBytes=free,actualAvailableRAMBytes=ram*pct//100,actualPressure=pressure,unknownProducerRows=rows)
for n,v in [('PHASE-ADMISSION.json',a),('ENTRY.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'runnerSHA256':a['runnerSHA256'],'rootGrantMessage':a['rootGrantMessage'],'maxWholeSeconds':120,'maximumNativeDispatch':1})]:
 with (E/n).open('x') as f:json.dump(v,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(E/n,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')