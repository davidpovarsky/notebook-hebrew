"""New bounded result-custody binding for persisted original native entry -> physical sequencing.
This reads only the exact completed native evidence; it does not test, create devices, or accept results.
"""
from pathlib import Path
import os,stat,socket,json,hashlib,base64,datetime,time
ACTUAL=json.loads("__ACTUAL_NATIVE_TERMINAL_JSON__")
started=time.monotonic()
absolute=datetime.datetime.fromisoformat(ACTUAL["absoluteDeadlineUTC"])
end=min(started+10,started+(absolute-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
ev=Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03/evidence/callback-native-mac1-02")
assert ACTUAL["entryNaturalTerminal"] is True and ACTUAL["entryExitCode"] in (0,1)
for p in (ev,)+tuple(ev.parents):
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not stat.S_ISLNK(s.st_mode)
assert ev.lstat().st_uid==501 and ev.lstat().st_gid==20
def read(name,cap):
 assert time.monotonic()<end
 p=ev/name;s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and not stat.S_ISLNK(s.st_mode)
 assert (s.st_uid,s.st_gid,s.st_nlink)==(501,20,1) and 0<s.st_size<=cap
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 identity=lambda v:(v.st_dev,v.st_ino,v.st_uid,v.st_gid,v.st_mode,v.st_nlink,v.st_size,v.st_mtime_ns)
 try:
  f=os.fstat(fd);assert stat.S_ISREG(f.st_mode) and identity(f)==identity(s)
  chunks=[];total=0
  while True:
   assert time.monotonic()<end
   b=os.read(fd,min(65536,cap+1-total))
   if not b:break
   chunks.append(b);total+=len(b);assert total<=cap
  raw=b"".join(chunks)
  assert len(raw)==s.st_size and identity(os.fstat(fd))==identity(s) and identity(p.lstat())==identity(s)
 finally:os.close(fd)
 return raw
adraw=read("ADMISSION.json",131072)
assert hashlib.sha256(adraw).hexdigest()==ACTUAL["admissionSHA256"]
a=json.loads(adraw);assert a["absoluteDeadlineUTC"]==ACTUAL["absoluteDeadlineUTC"]
result=read("RESULT.json",1048576);r=json.loads(result)
launch=read("LAUNCH-RESULT.json",131072);lr=json.loads(launch)
assert r["admission"]==a and r["sourceSHA"]==a["sourceSHA"]=="57f8ff693807700e6dc9f177a845c5f1ebc38a91"
assert lr["state"]=="WRAPPER_TERMINAL" and lr["exitCode"]==ACTUAL["entryExitCode"]
assert lr["wrapperPID"]==ACTUAL["wrapperPID"] and lr["wrapperPGID"]==ACTUAL["wrapperPGID"]
assert time.monotonic()<end
print(json.dumps({"schema":"NotebookNativeTerminalCustody.v1","resultPath":str(ev/"RESULT.json"),
 "resultSHA256":hashlib.sha256(result).hexdigest(),"resultBytes":len(result),
 "resultBase64":base64.b64encode(result).decode(),"launchResultSHA256":hashlib.sha256(launch).hexdigest(),
 "workerOutcome":r["outcome"],"admissionSHA256":hashlib.sha256(adraw).hexdigest(),
 "readOnly":True,"acceptanceClaimed":False,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),
 "elapsedSeconds":time.monotonic()-started,"wholeDeadlineUTC":ACTUAL["absoluteDeadlineUTC"]}),flush=True)

# The same process now binds and runs the unchanged reviewed physical body.
# There is no extra child, second native invocation, or unrecorded process group.
template=base64.b64decode(ACTUAL["physicalTemplateBase64"],validate=True)
assert hashlib.sha256(template).hexdigest()=="ab3c83bebec344b3fa160d644afd157f8c6125fc248819a316906dda46884a10"
physical=template.decode()
physical=physical.replace('"ROOT_FILL_ACTUAL_RESULT_SHA256"',repr(hashlib.sha256(result).hexdigest()))
physical=physical.replace("ROOT_FILL_PROVIDER_EXIT_CODE",str(ACTUAL["entryExitCode"]))
physical=physical.replace('"ROOT_FILL_ACTUAL_PROVIDER_JOB"',repr(ACTUAL["entryTransportReference"]))
physical=physical.replace('"ROOT_FILL_PROVIDER_FINISHED_AT"',repr(ACTUAL["entryFinishedAt"]))
assert "ROOT_FILL_" not in physical and time.monotonic()<end
exec(compile(physical,"NATIVE-PHYSICAL.bound.py","exec"),{"__name__":"__main__"})
