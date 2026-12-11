import pathlib,hashlib,json,os,datetime,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-01')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/'RUNNER.py')=='3c13808350eebf433cf005546a1cf561447a8ea28b5926126642f728ee34bacb'
assert sha(E/'PLAN-02.json')=='bfc9ac518b7ac23df8b1a27a488fede7475d95a62ca6a53d8af86b05046d74cc'
assert sha(E/'PHASE-ADMISSION.json')=='4d0e42a4e9b4203c83993a1db26a3780ecc7eb41a741eeb787351daa25adb36a'
assert not (E/'DISPATCH-INTENT.json').exists() and not (E/'ONE-RUN-INTENT.json').exists() and not (E/'RUN-RESULT.json').exists()
p=E/'DISPATCH-INTENT.json'
with p.open('x') as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'maximumInvocations':1,'rootAdmissionSHA256':sha(E/'PHASE-ADMISSION.json'),'runnerSHA256':sha(E/'RUNNER.py'),'originalWholeSeconds':120,'nativeSeconds':60,'noReplayResetOrSuccessor':True},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
runpy.run_path(str(E/'RUNNER.py'),run_name='__main__')
