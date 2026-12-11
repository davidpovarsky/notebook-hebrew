import pathlib,hashlib,json,os,datetime,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-03')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'RUNNER.py')=='cbfe9783d24a93ca60e8dfb2e31532751206b31f4d7dd29568304dc82c1d8378'
assert sha(E/'PLAN-02.json')=='3f4f337ccf02bd226c0437c244d13038bd48e1b786681dc071ac3623827882da'
assert sha(E/'PHASE-ADMISSION.json')=='eaea9fada695f5add400f83d98a097146a5d6b803d96b22979f619d142ff2afe'
assert not (E/'DISPATCH-INTENT.json').exists() and not (E/'ONE-RUN-INTENT.json').exists() and not (E/'RUN-RESULT.json').exists()
p=E/'DISPATCH-INTENT.json'
with p.open('x') as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'maximumInvocations':1,'rootAdmissionSHA256':sha(E/'PHASE-ADMISSION.json'),'runnerSHA256':sha(E/'RUNNER.py'),'originalWholeSeconds':120,'nativeSeconds':60,'noReplayResetOrSuccessor':True},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
