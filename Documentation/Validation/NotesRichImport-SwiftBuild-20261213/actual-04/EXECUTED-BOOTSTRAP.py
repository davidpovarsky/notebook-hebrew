import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-04')
AD=json.loads("{\"admitted\":true,\"authority\":\"ROOT-GCP-NOTESRICHIMPORT-TESTS43-04\",\"sourceCommit\":\"43d15a35ad0ccd773c73b8f75cd3dba18da3c852\",\"controllerSHA256\":\"dc4e6ac2d9659b352ef416603aba84883fa324fde7eaff16c8d9a494b39769ae\",\"planSHA256\":\"8e198feb114c27cc9713b0ac3380a5e9cac29f66a78dd1416088af8ca687f189\",\"preflightSHA256\":\"e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179\",\"rootBroadcastReceipt\":\"msg-5d9830b0675c4d60a7f324fede2f7bed\",\"admittedEpoch\":1797154309.912,\"activeEpoch\":1797154849.912,\"deadlineEpoch\":1797154909.912,\"ownRAMBytes\":2415919104,\"newBytesCap\":1073741824,\"OSRAMBytes\":1610612736,\"OSDiskBytes\":4294967296,\"ordinaryRAMBytes\":536870912,\"ordinaryDiskBytes\":134217728,\"peerRAMBytes\":4563402752,\"peerDiskBytes\":3305111552,\"peers\":{\"sourceReviewCommit\":\"f9cd1a7704e8b92d7bb6f35baab0aed8b97ac7bc\",\"metadataErratumCommit\":\"c8d7fac9c2dea8a066908d9173bc4fd8b387b253\",\"rootLatestNotice\":\"Shortcuts de3520a870e8473b9109a83496222e80 at09:16:44; Nadav e4468fe1 at09:14:38\",\"OS\":{\"ram\":1610612736,\"disk\":4294967296},\"ordinary\":{\"ram\":536870912,\"disk\":134217728},\"own\":{\"ram\":2415919104,\"newBytes\":1073741824},\"Nadav\":{\"ram\":1610612736,\"newBytes\":1073741824,\"status\":\"Finite source copy notice retained pending real return\"},\"Shortcuts\":{\"ram\":2147483648,\"newBytes\":2147483648,\"status\":\"Conservative serial max; actual TS source256MiB/80MiB notice, later2GiB/2GiB phase unentered\"},\"Yonatan\":{\"ram\":536870912,\"newBytes\":67108864,\"status\":\"Separate forecast retained\"},\"old902\":{\"ram\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"returned\":{\"CoreAST\":\"de8f215c09:13:51\",\"Transit\":\"9437974d09:11:16\",\"oldNadav\":\"Prior scopes returned; not double charged\"},\"requiredRAM\":9126805504,\"requiredDisk\":8808038400,\"runtimeAdmitted\":true},\"ready\":{\"at\":\"2026-12-13T09:29:06.560539+00:00\",\"stdoutSHA256\":\"6812bc3c2b17a04d79eaeacf5f5f2e51367392829fb0063f22fdd8e6de1f7fc7\",\"sourceSHA256\":\"cf369614fad70d83b13bebd551df56b786cb2a801bffdc02cbfcd5c53797ae6b\",\"providerSHA256\":\"9fd0d336a05553a2212e2720a7bdb6ef6b93788052bbac12b48259e37364d95f\"},\"continuation\":{\"sourceReviewCommit\":\"f9cd1a7704e8b92d7bb6f35baab0aed8b97ac7bc\",\"metadataErratumCommit\":\"c8d7fac9c2dea8a066908d9173bc4fd8b387b253\",\"priorActualCommit\":\"7394ff8e69985fd1f679ddf1984466f0d05a1a05\",\"priorPIFSHA256\":\"03493e1da66f5ce88653ecc2c43ffe699fb46ac5d04e6c494fe92e52ae81c545\",\"priorRetainedBytesNotFreed\":119701504,\"priorActualOutcome\":\"FAILED; six NOT_RUN; prior prospective return separately qualified\"}}")
assert AD['admitted'] is True and AD['authority']=='ROOT-GCP-NOTESRICHIMPORT-TESTS43-04'
assert AD['sourceCommit']=='43d15a35ad0ccd773c73b8f75cd3dba18da3c852'
assert AD['controllerSHA256']=='dc4e6ac2d9659b352ef416603aba84883fa324fde7eaff16c8d9a494b39769ae'
assert AD['planSHA256']=='8e198feb114c27cc9713b0ac3380a5e9cac29f66a78dd1416088af8ca687f189' and AD['preflightSHA256']=='e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179'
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
