import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-01')
AD=json.loads("{\"admitted\":true,\"authority\":\"ROOT-GCP-NOTESRICHIMPORT-TESTS43-01\",\"sourceCommit\":\"43d15a35ad0ccd773c73b8f75cd3dba18da3c852\",\"controllerSHA256\":\"a35e3da790d1a0e1af4b751f10d4b52c2a5d1c648ad67eda8fddc11d1243d65d\",\"planSHA256\":\"002118c76f008165ae5b695d3e5fe27a30aa6b06ed76040fac60bf2aaddec2d0\",\"preflightSHA256\":\"e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179\",\"rootBroadcastReceipt\":\"msg-ee7a951d120a4e5aa07445686021b09c\",\"admittedEpoch\":1797148983.128,\"activeEpoch\":1797149523.128,\"deadlineEpoch\":1797149583.128,\"ownRAMBytes\":2415919104,\"newBytesCap\":1073741824,\"OSRAMBytes\":1610612736,\"OSDiskBytes\":4294967296,\"ordinaryRAMBytes\":536870912,\"ordinaryDiskBytes\":134217728,\"peerRAMBytes\":2684354560,\"peerDiskBytes\":2248146944,\"peers\":{\"disposition\":\"Conservative proposal reservations; not claims of active work\",\"shortcutsOpenUI\":{\"ramBytes\":2147483648,\"newBytes\":2147483648,\"status\":\"conditional; retained\"},\"shortcutsPhaseOne\":{\"ramBytes\":134217728,\"newBytes\":67108864,\"status\":\"existing conservative stage floor retained\"},\"shortcutsPhaseTwo\":{\"ramBytes\":134217728,\"newBytes\":16777216,\"status\":\"additional conditional read/stage retained\"},\"old902\":{\"ramBytes\":268435456,\"newBytes\":16777216,\"status\":\"historical unknown retained\"},\"rootPeerCourtesy\":\"msg-2af27268711d4e03b4bb2f37051e9aec\",\"totalRequiredRAMBytes\":7247757312,\"totalRequiredDiskBytes\":7751073792}}")
assert AD['admitted'] is True and AD['authority']=='ROOT-GCP-NOTESRICHIMPORT-TESTS43-01'
assert AD['sourceCommit']=='43d15a35ad0ccd773c73b8f75cd3dba18da3c852'
assert AD['controllerSHA256']=='a35e3da790d1a0e1af4b751f10d4b52c2a5d1c648ad67eda8fddc11d1243d65d'
assert AD['planSHA256']=='002118c76f008165ae5b695d3e5fe27a30aa6b06ed76040fac60bf2aaddec2d0' and AD['preflightSHA256']=='e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179'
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
