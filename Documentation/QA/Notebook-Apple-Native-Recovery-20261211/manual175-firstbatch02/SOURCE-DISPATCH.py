import pathlib,hashlib,json,os,datetime,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-02')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'RUNNER.py')=='1bf0ddf2729c37d3a84a85ddce75040905eedda28271a8bee51c90b6fa66a99a'
assert sha(E/'PLAN-02.json')=='559ee7288b74034056ba51554b37f7533a6fc4752bfdc5ecf5350d5db8d9ad3b'
assert sha(E/'PHASE-ADMISSION.json')=='9d0b59b72e612d4dce549cb66ed140c064f785ab0e8309573643b8ff8041cc69'
assert not (E/'DISPATCH-INTENT.json').exists() and not (E/'ONE-RUN-INTENT.json').exists() and not (E/'RUN-RESULT.json').exists()
p=E/'DISPATCH-INTENT.json'
with p.open('x') as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'maximumInvocations':1,'rootAdmissionSHA256':sha(E/'PHASE-ADMISSION.json'),'runnerSHA256':sha(E/'RUNNER.py'),'originalWholeSeconds':120,'nativeSeconds':60,'noReplayResetOrSuccessor':True},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
