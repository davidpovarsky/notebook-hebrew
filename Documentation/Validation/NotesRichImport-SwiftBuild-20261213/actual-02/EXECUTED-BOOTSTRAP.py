import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-02')
AD=json.loads("{\"admitted\":true,\"authority\":\"ROOT-GCP-NOTESRICHIMPORT-TESTS43-02\",\"sourceCommit\":\"43d15a35ad0ccd773c73b8f75cd3dba18da3c852\",\"controllerSHA256\":\"42c3c1f7e3af69c0d559a0b5d4fc08e0625cfe94516c0a024dc166d00a3582c3\",\"planSHA256\":\"8b3dd28ded0a7856234a0b01c435678e9ada91bb12cb535c92fccbd841bd30bd\",\"preflightSHA256\":\"e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179\",\"rootBroadcastReceipt\":\"msg-5544dd75dfed48209885f0f8c7533ec8\",\"admittedEpoch\":1797150501.155,\"activeEpoch\":1797151041.155,\"deadlineEpoch\":1797151101.155,\"ownRAMBytes\":2415919104,\"newBytesCap\":1073741824,\"OSRAMBytes\":1610612736,\"OSDiskBytes\":4294967296,\"ordinaryRAMBytes\":536870912,\"ordinaryDiskBytes\":134217728,\"peerRAMBytes\":4294967296,\"peerDiskBytes\":2248146944,\"peers\":{\"disposition\":\"Current owner numeric forecasts retained conservatively; proposals are not labeled actual execution\",\"Nadav\":{\"ramBytes\":3221225472,\"newBytes\":268435456,\"status\":\"Conditional Git materialization forecast; actual entry not yet held\",\"ownerMessage\":\"msg-0a87366078834179b16873131647203e\",\"prior1GiBPhaseReturned\":true},\"CoreRoot\":{\"ramBytes\":268435456,\"newBytes\":2097152,\"status\":\"Terminal not yet held; retained\"},\"Asaf\":{\"ramBytes\":536870912,\"newBytes\":134217728,\"status\":\"I/O proposal; actual entry not held\"},\"old902\":{\"ramBytes\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"Shortcuts\":{\"ramBytes\":0,\"newBytes\":0,\"status\":\"Project2GiB/2GiB and both small phases returned according to current owner handoff\",\"returnReceiptPrefix\":\"57935f19\"},\"knownPeerDiskBytes\":421527552,\"additionalUnchangedConservativeDiskFloorBytes\":1826619392,\"totalRequiredRAMBytes\":8858370048,\"totalRequiredDiskBytes\":7751073792},\"ready\":{\"at\":\"2026-12-13T08:26:09.043650+00:00\",\"stdoutSHA256\":\"20ef70df572680fc110216ab9b417add9b62ce7694084fb6d6cab5ed8502c533\",\"sourceSHA256\":\"c3680b6b984b9505a75239fb97a954ffbf0a39f4a564a4d4182991edc0d9fc6b\"}}")
assert AD['admitted'] is True and AD['authority']=='ROOT-GCP-NOTESRICHIMPORT-TESTS43-02'
assert AD['sourceCommit']=='43d15a35ad0ccd773c73b8f75cd3dba18da3c852'
assert AD['controllerSHA256']=='42c3c1f7e3af69c0d559a0b5d4fc08e0625cfe94516c0a024dc166d00a3582c3'
assert AD['planSHA256']=='8b3dd28ded0a7856234a0b01c435678e9ada91bb12cb535c92fccbd841bd30bd' and AD['preflightSHA256']=='e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179'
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
