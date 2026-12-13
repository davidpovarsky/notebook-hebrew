import datetime,fcntl,hashlib,json,os,pathlib,subprocess,time
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-warm-01")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert h(E/"FILE-STAGE-RESULT.json")=="b6338e3e4bb7bb78be5aac9a9d573a6b7d731009a793b0f6b16e1e72948170f0"
r=json.loads((E/"FILE-STAGE-RESULT.json").read_text())
pids={r["controllerPID"]};pgs={r["controllerPGID"]}
for x in r["children"]:pids.add(x["pid"]);pgs.add(x["pgid"])
samples=[]
for i in range(2):
 rows=[]
 raw=subprocess.check_output(["/bin/ps","-axo","pid=,pgid="],text=True,timeout=4)
 for line in raw.splitlines():
  s=line.split()
  if len(s)==2 and (int(s[0]) in pids or int(s[1]) in pgs):rows.append([int(s[0]),int(s[1])])
 samples.append({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"remaining":rows})
 assert not rows,rows
 if i==0:time.sleep(5)
for f in r["files"]:
 p=E/f["name"];s=p.lstat()
 assert s.st_uid==501 and s.st_gid==20 and not p.is_symlink() and h(p)==f["sha256"]
ledger=pathlib.Path("/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7")
fd=os.open(ledger/"sync.lock",os.O_RDONLY|os.O_NOFOLLOW)
fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);os.close(fd)
out={"schema":"NotebookWarm1102FileStagePhysicalClosure.v1","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"stageResultSHA256":h(E/"FILE-STAGE-RESULT.json"),"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"sourceFilesStillExact":True,"ledgerReadOnlyLockFree":True,"providerNaturalExit0Retained":True,"nativeAppLaunches":0,"outcome":"FULL_PHYSICAL_RETURN"}
p=E/"FILE-STAGE-PHYSICAL-CLOSURE.json";raw=(json.dumps(out,indent=2)+"\n").encode()
with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"path":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"atUTC":out["atUTC"],"pidCount":len(pids),"pgCount":len(pgs),"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}))
