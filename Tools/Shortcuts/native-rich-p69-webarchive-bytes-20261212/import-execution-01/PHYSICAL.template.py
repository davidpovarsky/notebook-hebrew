"""Independent p69 import helper closure; no UI action or Shortcut execution."""
from pathlib import Path
import os,sys,json,time,datetime,hashlib,subprocess,stat,fcntl
Q=Path(__file__).parent
PLAN=json.loads((Q/"PLAN.import.json").read_text());E=Path(PLAN["evidenceRoot"])
REQ=json.loads(sys.argv[1]);mode=REQ["mode"];assert mode in ("observe","add")
end=REQ["deadlineEpoch"]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read_raw(path,limit):
    p=Path(path)
    assert all(not q.is_symlink() for q in (p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and s.st_nlink==1 and s.st_size<=limit
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read(limit+1)
        t=os.fstat(fd)
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size
        return b
    finally:os.close(fd)

record={"schema":"NotebookP69ImportPhysical.v1","mode":mode,"outcome":"HANDOFF_REQUIRED","atUTC":now(),"knownPIDs":[],"knownPGIDs":[],"checks":[],"protectedRetentionVerifiedFromWorker":False,"providerNaturalTerminalRequired":True}
try:
 assert os.geteuid()==0 and time.time()+1<end
 assert str(Q)==PLAN["controlRoot"] and Q.is_dir() and E.is_dir() and not Q.is_symlink() and not E.is_symlink()
 resultRaw=read_raw(E/(mode.upper()+"-RESULT.json"),131072);r=json.loads(resultRaw)
 assert r["schema"]=="NotebookP69ImportResult.v1" and r["mode"]==mode and r["signedSHA256"]==PLAN["signedSHA256"]
 assert r["controllerPID"]==REQ["workerPID"] and r["controllerPGID"]==REQ["workerPGID"]
 assert all(type(x) is int and x>1 for x in r["ownChildrenRecorded"])
 known={REQ["workerPID"]};groups={REQ["workerPGID"]}
 rows=[]
 for p in sorted(E.glob(mode+"-CHILD-*.json")):
  x=json.loads(read_raw(p,16384));assert type(x["pid"]) is int and x["pid"]==x["pgid"] and x["pid"]>1
  rows.append(x);known.add(x["pid"]);groups.add(x["pgid"])
 assert len(rows)<=PLAN["maximumChildRecords"] and sorted(x["pid"] for x in rows)==sorted(r["ownChildrenRecorded"])
 # The durable current-mode result and exact child record set are mandatory.
 # A missing result or child record never becomes an empty ownership inventory.
 for i in range(2):
  assert time.time()+.6<end
  raw=subprocess.run(["/bin/ps","-axo","pid=,pgid="],capture_output=True,text=True,timeout=min(3,end-time.time()-.3),check=True).stdout
  assert len(raw.encode())<=PLAN["metadataPSCapBytes"]
  current=[]
  for line in raw.splitlines():
   fields=line.split();assert len(fields)==2 and all(x.isdigit() for x in fields)
   pid,pg=map(int,fields)
   if pid in known or pg in groups:current.append({"pid":pid,"pgid":pg})
  record["checks"].append({"atUTC":now(),"remainingRecordedOwnedRows":current})
  if not i:time.sleep(.25)
 lock=Path(PLAN["ledgerLock"]);assert all(not p.is_symlink() for p in (lock,*lock.parents))
 fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  for name,expected in PLAN["protectedExistingCohort"]["protectedState"].items():
   assert hashlib.sha256(read_raw(lock.parent/name,1048576)).hexdigest()==expected
 finally:os.close(fd)
 root=Path(PLAN["inputRoot"])
 assert sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())==sorted(PLAN["originalInputFiles"])
 for name,x in PLAN["originalInputFiles"].items():
  b=read_raw(root/name,131072);assert len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"]
 journal=Path(PLAN["canonicalJournal"]);assert not journal.is_symlink() and sorted(p.name for p in journal.iterdir())==sorted(PLAN["priorJournalFiles"])
 for name,x in PLAN["priorJournalFiles"].items():
  b=read_raw(journal/name,131072);assert len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"]
 for x in PLAN["preservedOperationPlans"]:
  b=read_raw(x["path"],131072);assert hashlib.sha256(b).hexdigest()==x["sha256"]
 signed=read_raw(Q/PLAN["signedFilename"],PLAN["signedBytes"])
 assert len(signed)==PLAN["signedBytes"] and hashlib.sha256(signed).hexdigest()==PLAN["signedSHA256"]
 assert hashlib.sha256(read_raw(Q/"EXACT-FILE-SIGNING.json",16384)).hexdigest()==PLAN["signingManifestSHA256"]
 for name,want in PLAN["stagedFiles"].items():
  b=read_raw(Q/name,max(131072,want["bytes"]));assert len(b)==want["bytes"] and hashlib.sha256(b).hexdigest()==want["sha256"]
 full=len(record["checks"])==2 and all(not x["remainingRecordedOwnedRows"] for x in record["checks"]) and time.time()<end
 record.update(outcome="FULL_IMPORT_HELPER_RETURN" if full else "HANDOFF_REQUIRED",atUTC=now(),knownPIDs=sorted(known),knownPGIDs=sorted(groups),workerResultSHA256=hashlib.sha256(resultRaw).hexdigest(),workerOutcome=r["outcome"],workerNaturalExit=REQ["workerNaturalExit"],ledgerReadOnlyLockFree=True,originalInputsAndJournalUnchanged=True,preservedOperationPlansUnchanged=True,signedFileUnchanged=True,stagedControlHashesUnchanged=True,protectedRetentionVerifiedFromWorker=r.get("protectedPreservationVerified") is True,payloadQualified=REQ["workerNaturalExit"]==0 and r["outcome"] in ("PREVIEW_READY_FOR_REVIEW","IMPORTED_EXACT_NAME_AND_ACTION_COUNT") and r.get("protectedPreservationVerified") is True)
except BaseException as exc:
 record["error"]=type(exc).__name__+": "+str(exc)[:2000]
print(json.dumps(record,sort_keys=True),flush=True)
sys.exit(0 if record["outcome"]=="FULL_IMPORT_HELPER_RETURN" else 1)
