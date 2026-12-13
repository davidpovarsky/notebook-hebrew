import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,stat
from pathlib import Path
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-05')
AD=json.loads("{\"admitted\":true,\"authority\":\"ROOT-GCP-NOTESRICHIMPORT-INTEGRATED11-05\",\"sourceCommit\":\"e289b8a83c7f02bd208ae63bbf2ab3eab20eb883\",\"controllerSHA256\":\"2194ef41664d06bde1d05473d2a43a6b31a42cf5a8f2f525d56806385dccc8ff\",\"planSHA256\":\"d66fd1d9c482a909b818046e74149e310a1cd151226d373f89f629d0332c0183\",\"preflightSHA256\":\"e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179\",\"rootBroadcastReceipt\":\"msg-6b548dc5d9c14e529167daf5339ed7bf\",\"admittedEpoch\":1797155844.807,\"activeEpoch\":1797156384.807,\"deadlineEpoch\":1797156444.807,\"ownRAMBytes\":2415919104,\"newBytesCap\":1073741824,\"OSRAMBytes\":1610612736,\"OSDiskBytes\":4294967296,\"ordinaryRAMBytes\":536870912,\"ordinaryDiskBytes\":134217728,\"peerRAMBytes\":3758096384,\"peerDiskBytes\":2516582400,\"peers\":{\"sourceReviewCommit\":\"a21d1742d2a702e7742c02d21e9ca667a77bc6d0\",\"rootLatestNotice\":\"Root09:55; Shortcuts743f2e85 actual09:50:31; NadavDocs883dea7e actual09:52:31\",\"OS\":{\"ram\":1610612736,\"disk\":4294967296},\"ordinary\":{\"ram\":536870912,\"disk\":134217728},\"own\":{\"ram\":2415919104,\"newBytes\":1073741824},\"Shortcuts\":{\"ram\":2415919104,\"newBytes\":2164260864,\"status\":\"Actual original execution entered09:50:31; no return held\"},\"NadavDocs\":{\"ram\":536870912,\"newBytes\":268435456,\"status\":\"Distinct Docs baseline source phase entered09:52:31; no return held; original120s does not imply return\"},\"Yonatan\":{\"ram\":536870912,\"newBytes\":67108864,\"status\":\"Next serial proof archive forecast unentered; prior finalS .5/256 returned09:44:39\"},\"old902\":{\"ram\":268435456,\"newBytes\":16777216,\"status\":\"Historical unknown retained\"},\"returned\":{\"NadavPrior\":\"Runtime1.5/1 and helper.25/4 returned09:35/09:40; distinct from Docs phase\",\"CoreAST\":\"Qualified prior return\",\"Transit\":\"Qualified prior return\",\"actual04\":\"Root accepted33-check exact prospective return09:40:15;125939712B retained\"},\"peerRAMBytes\":3758096384,\"peerDiskBytes\":2516582400,\"requiredRAM\":8321499136,\"requiredDisk\":8019509248,\"runtimeAdmitted\":true},\"ready\":{\"sourceSHA256\":\"59157b9e1a7d09917a4f8eda8b20392f5badc485e7b33bc5664d6ccedde92725\",\"stdoutSHA256\":\"a75d737aef6d64ad54d1f506c2a88bf5f9a3ed9be84efcb33cd6e20989c0bce2\",\"providerSHA256\":\"21c15209c852ab475d7be39afb2ae19ad7f188429102cd17ea294d441d3af755\",\"at\":\"2026-12-13T09:56:02.198523+00:00\"},\"sourceReviewCommit\":\"a21d1742d2a702e7742c02d21e9ca667a77bc6d0\"}")
assert AD['admitted'] is True and AD['authority']=='ROOT-GCP-NOTESRICHIMPORT-INTEGRATED11-05'
assert AD['sourceCommit']=='e289b8a83c7f02bd208ae63bbf2ab3eab20eb883'
assert AD['controllerSHA256']=='2194ef41664d06bde1d05473d2a43a6b31a42cf5a8f2f525d56806385dccc8ff'
assert AD['planSHA256']=='d66fd1d9c482a909b818046e74149e310a1cd151226d373f89f629d0332c0183' and AD['preflightSHA256']=='e939b1012795d66dba6067642012f364b0d41345d3f32850f178888f23426179'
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
