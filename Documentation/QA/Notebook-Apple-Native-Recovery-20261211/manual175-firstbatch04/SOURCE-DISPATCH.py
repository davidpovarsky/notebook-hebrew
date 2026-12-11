import pathlib,hashlib,json,os,datetime,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-04')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'RUNNER.py')=='d76bda0b61c066f8acb780e191be18eb8b7741386a741042c151fa94256b9146'
assert sha(E/'PLAN-02.json')=='946c9d2a90746d0ea3e3755bda12b0d70be419aebfbff33308118827c9e02908'
assert sha(E/'PHASE-ADMISSION.json')=='51493650a8ed44591d66ee3bd8db657fc9ff8e4021c03122d8425896ecb84627'
assert not (E/'DISPATCH-INTENT.json').exists() and not (E/'ONE-RUN-INTENT.json').exists() and not (E/'RUN-RESULT.json').exists()
p=E/'DISPATCH-INTENT.json'
with p.open('x') as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'maximumInvocations':1,'rootAdmissionSHA256':sha(E/'PHASE-ADMISSION.json'),'runnerSHA256':sha(E/'RUNNER.py'),'originalWholeSeconds':120,'nativeSeconds':60,'noReplayResetOrSuccessor':True},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
