import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-03')
AD=json.loads("{\"admitted\":true,\"authority\":\"ROOT-GCP-NOTESRICHIMPORT-TESTS43-03\",\"sourceCommit\":\"43d15a35ad0ccd773c73b8f75cd3dba18da3c852\",\"controllerSHA256\":\"5e3f1d31f2548d27dbd6f337f8c528ffbe6e7c4a33a4e6b85359c26a84344f84\",\"planSHA256\":\"0d21209102fc04ccf41b57ca5c7d5878a683802555253277f30f3a7c134189d3\",\"preflightSHA256\":\"e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179\",\"rootBroadcastReceipt\":\"msg-d526ee2cf2284ab29d50f7e2103b72b5\",\"admittedEpoch\":1797151870.008,\"activeEpoch\":1797152410.008,\"deadlineEpoch\":1797152470.008,\"ownRAMBytes\":2415919104,\"newBytesCap\":1073741824,\"OSRAMBytes\":1610612736,\"OSDiskBytes\":4294967296,\"ordinaryRAMBytes\":536870912,\"ordinaryDiskBytes\":134217728,\"peerRAMBytes\":4966055936,\"peerDiskBytes\":2373976064,\"peers\":{\"disposition\":\"Current owner numeric forecasts retained conservatively; proposals are not labeled actual execution\",\"NadavB01\":{\"ramBytes\":3221225472,\"newBytes\":2147483648,\"status\":\"Future owner forecast; current entry not held\"},\"Yonatan\":{\"ramBytes\":536870912,\"newBytes\":67108864,\"status\":\"Separate owner forecast; current entry not held\"},\"CoreAST\":{\"ramBytes\":402653184,\"newBytes\":8388608,\"status\":\"Future AST04 proposal; no entry held\"},\"Asaf\":{\"ramBytes\":536870912,\"newBytes\":134217728,\"status\":\"Future I/O proposal; no entry held\"},\"old902\":{\"ramBytes\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"Shortcuts\":{\"ramBytes\":0,\"newBytes\":0,\"status\":\"Prior project and small phases returned; not charged again\"},\"priorNadavSourcePreparation\":{\"ramBytes\":0,\"newBytes\":0,\"status\":\"Returned; not charged again\"},\"priorCoreFixture\":{\"ramBytes\":0,\"newBytes\":0,\"status\":\"Returned; not charged again\"},\"totalRequiredRAMBytes\":9529458688,\"totalRequiredDiskBytes\":7876902912},\"ready\":{\"at\":\"2026-12-13T08:49:41.242431+00:00\",\"stdoutSHA256\":\"e9dd2c36aa7bb2049b0d29c466654c4a603594768b9df0638e36564696430be9\",\"sourceSHA256\":\"a781d251a5939a0b996b0dca65bc05a9ceee43b30489302904bbdb197c6b8466\"},\"accountingFunctionCheck\":{\"rootReportedCasesPassed\":5,\"productTestsExecuted\":0,\"functionSHA256\":\"c63f4bb38685e2fbd0a473a6e233e77ba13b17418a958a394a3e44b5a36279a8\",\"custodySHA256\":\"f66f75d71b08442b8927cbd6f49b523fff6abf4cdf7f62664e3f0b25226145e6\"}}")
assert AD['admitted'] is True and AD['authority']=='ROOT-GCP-NOTESRICHIMPORT-TESTS43-03'
assert AD['sourceCommit']=='43d15a35ad0ccd773c73b8f75cd3dba18da3c852'
assert AD['controllerSHA256']=='5e3f1d31f2548d27dbd6f337f8c528ffbe6e7c4a33a4e6b85359c26a84344f84'
assert AD['planSHA256']=='0d21209102fc04ccf41b57ca5c7d5878a683802555253277f30f3a7c134189d3' and AD['preflightSHA256']=='e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179'
assert isinstance(AD['rootBroadcastReceipt'],str) and AD['rootBroadcastReceipt']
assert time.time()>=AD['admittedEpoch'] and time.time()<AD['activeEpoch']
assert abs(AD['deadlineEpoch']-AD['admittedEpoch']-600)<0.001 and abs(AD['activeEpoch']-AD['admittedEpoch']-540)<0.001
assert os.getuid()==999 and 1003 in os.getgroups()
for name,pin in [('CONTROL.py',AD['controllerSHA256']),('PLAN.json',AD['planSHA256']),('PREFLIGHT.json',AD['preflightSHA256'])]:
 p=ROOT/name;s=os.lstat(p);assert stat.S_ISREG(s.st_mode) and s.st_uid==999 and s.st_size<1048576
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  b=os.read(fd,1048577);assert len(b)==s.st_size and hashlib.sha256(b).hexdigest()==pin
  assert os.fstat(fd).st_ino==s.st_ino==os.lstat(p).st_ino
 finally:os.close(fd)
raw=(json.dumps(AD,sort_keys=True,indent=2)+'\n').encode()
fd=os.open(ROOT/'ADMISSION.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
try:
 view=memoryview(raw)
 while view:
  n=os.write(fd,view);view=view[n:]
 os.fsync(fd)
finally:os.close(fd)
fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:os.fsync(fd)
finally:os.close(fd)
print(json.dumps({'event':'ADMISSION_BOUND','pid':os.getpid(),'epoch':time.time(),'deadline':AD['deadlineEpoch'],'sha256':hashlib.sha256(raw).hexdigest()}),flush=True)
os.execv('/usr/bin/python3',['/usr/bin/python3','-B',str(ROOT/'CONTROL.py'),'controller'])
