"""New independent p69 carrier return binding of original run02 PID/PG and native-run absence checks."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import os,json,time,datetime,hashlib,subprocess,stat
Q=Path(__file__).parent
PLAN=json.loads((Q/"PLAN.actual.json").read_text())
E=Path(PLAN["evidenceRoot"])
REQ=json.loads(sys.argv[1]);end=REQ["deadlineEpoch"]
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
record={"schema":"NotebookP69CarrierPhysical.v1","outcome":"HANDOFF_REQUIRED","atUTC":now(),
        "knownPIDs":[],"knownPGIDs":[],"snapshots":[],"signalsToForeignOrLaunchdOwnedProcesses":[],
        "NotesCalls":0,"workflowDispatches":0,"providerNaturalTerminalRequired":True,
        "rawWebArchiveAcceptance":False,"richFidelityAccepted":False,"NotebookAcceptance":False}
try:
 assert os.getuid()==0 and time.time()+1<end
 assert str(Q)==PLAN["controlRoot"] and Q.is_dir() and E.is_dir() and not Q.is_symlink() and not E.is_symlink()
 assert REQ["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
 terminalRaw=read_raw(E/"RUNNER-TERMINAL.json",262144);terminal=json.loads(terminalRaw)
 assert terminal["schema"]=="NotebookP69CarrierWorkerTerminal.v1"
 assert terminal["controllerPID"]==REQ["workerPID"] and terminal["controllerPGID"]==REQ["workerPGID"]
 assert terminal["completeRecordedInventory"] is True and len(terminal["ownedMetadataCalls"])<=512
 known={REQ["workerPID"]};groups={REQ["workerPGID"]}
 assert all(type(x) is int and x>1 for x in known|groups)
 expected=[]
 for row in terminal["ownedMetadataCalls"]:
  assert type(row["pid"]) is int and row["pid"]==row["pgid"] and row["pid"]>1
  expected.append("CALL-PROCESS-%03d.json"%row["sequence"])
  assert json.loads(read_raw(E/expected[-1],16384))==row
  known.add(row["pid"]);groups.add(row["pgid"])
 assert len(set(expected))==len(expected)
 assert sorted(p.name for p in E.glob("CALL-PROCESS-*.json"))==sorted(expected)
 native=terminal["nativeProcess"]
 if native is not None:
  assert type(native["pid"]) is int and native["pid"]==native["pgid"] and native["pid"]>1
  known.add(native["pid"]);groups.add(native["pgid"])
  nativeRow=json.loads(read_raw(E/"RUN-PROCESS.json",16384))
  assert nativeRow["cliPID"]==native["pid"] and nativeRow["cliPGID"]==native["pgid"]
 result=None;resultRaw=None
 if (E/"RUN-RESULT.json").exists():
  resultRaw=read_raw(E/"RUN-RESULT.json",2097152);result=json.loads(resultRaw)
  assert result["nativeUUID"]==PLAN["nativeUUID"] and result["ownedMetadataCalls"]==terminal["ownedMetadataCalls"]
  for row in result["observedProcessIdentities"]:
   assert all(type(row[k]) is int and row[k]>1 for k in ("pid","pgid"))
   known.add(row["pid"]);groups.add(row["pgid"])
 for i in range(2):
  assert end-time.time()>.6
  p=subprocess.run(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,lstart=,args="],
                   capture_output=True,text=True,timeout=min(3,end-time.time()-.3))
  assert p.returncode==0 and len(p.stdout.encode())+len(p.stderr.encode())<=2097152
  matches=[]
  for line in p.stdout.splitlines():
   fields=line.strip().split(None,9);assert len(fields)==10 and all(x.isdigit() for x in fields[:4])
   pid,ppid,pgid,rss=map(int,fields[:4]);args=fields[9]
   if pid in known or pgid in groups or "/usr/bin/shortcuts run " in args or "BackgroundShortcutRunner" in args:
    matches.append({"pid":pid,"ppid":ppid,"pgid":pgid,"started":" ".join(fields[4:9]),
                    "nativeRunner":"/usr/bin/shortcuts run " in args or "BackgroundShortcutRunner" in args})
  record["snapshots"].append({"atUTC":now(),"completePS":True,"ownedPIDOrGroupOrNativeRunMatches":matches,
                              "observerCommand":p.args[0],"observerCommandReturncode":p.returncode})
  if not i:time.sleep(.5)
 root=Path(PLAN["inputRoot"])
 assert sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())==sorted(PLAN["originalInputFiles"])
 for name,row in PLAN["originalInputFiles"].items():
  raw=read_raw(root/name,131072);assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 journal=Path(PLAN["journal"])
 assert not journal.is_symlink() and sorted(p.name for p in journal.iterdir())==sorted(PLAN["priorJournalFiles"])
 for name,row in PLAN["priorJournalFiles"].items():
  raw=read_raw(journal/name,131072);assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 for row in PLAN["preservedOperationPlans"]:
  raw=read_raw(row["path"],131072);assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 source=read_raw(Q/PLAN["sourceFilename"],PLAN["sourceBytes"])
 signed=read_raw(PLAN["actualImport"]["signedArtifactPath"],PLAN["signedBytes"])
 assert len(source)==PLAN["sourceBytes"] and hashlib.sha256(source).hexdigest()==PLAN["sourceSHA256"]
 assert len(signed)==PLAN["signedBytes"] and hashlib.sha256(signed).hexdigest()==PLAN["signedSHA256"]
 for name,row in PLAN["stagedFiles"].items():
  raw=read_raw(Q/name,131072);assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 full=len(record["snapshots"])==2 and all(not x["ownedPIDOrGroupOrNativeRunMatches"] for x in record["snapshots"]) and time.time()<end
 qualified=False
 try:
  if result is not None and terminal["scriptCompleted"] is True and REQ["workerNaturalExit"]==0 and result["exitCode"]==0 and result["terminationReason"] is None and result["sourceMetadataUnchanged"] is True and result["sourceBodyUnchanged"] is True:
   before=json.loads(read_raw(E/"FRESH-ADMISSION-SCOPE.json",131072))["sourceScope"]
   after=json.loads(read_raw(E/"SOURCE-SCOPE-AFTER.json",131072))["scope"]
   bodyBefore=json.loads(read_raw(E/"SOURCE-BODY-BEFORE.json",16384))
   bodyAfter=json.loads(read_raw(E/"SOURCE-BODY-AFTER.json",16384))
   assert before==after and bodyBefore==bodyAfter==PLAN["expectedBody"]
   original=read_raw(E/"CLI-OUTPUT.txt",2097152);retained=read_raw(E/"CLI-OUTPUT-RETAINED.txt",2097152)
   assert len(original)>0 and original==retained
   qualified=REQ["workerNaturalExit"]==0 and result["exitCode"]==0 and result["dispatchCount"]==1 and result["terminationReason"] is None and result["nativeProcessClosureObserved"] is True and result["sourceMetadataUnchanged"] is True and result["sourceBodyUnchanged"] is True and result["originalInputsAndJournalUnchanged"] is True
   record.update(carrierBytes=len(original),carrierSHA256=hashlib.sha256(original).hexdigest(),
                 sourceMetadataAndBodyUnchangedFromWorker=True,strictDecoderStillRequired=True)
 except BaseException as exc:
  qualified=False
  record["payloadValidationError"]=type(exc).__name__+": "+str(exc)[:1000]

 record.update(outcome="FULL_RECORDED_CARRIER_RETURN" if full else "HANDOFF_REQUIRED",atUTC=now(),
               knownPIDs=sorted(known),knownPGIDs=sorted(groups),workerTerminalSHA256=hashlib.sha256(terminalRaw).hexdigest(),
               workerResultSHA256=hashlib.sha256(resultRaw).hexdigest() if resultRaw is not None else None,
               workerNaturalExit=REQ["workerNaturalExit"],originalInputsAndJournalUnchanged=True,
               preservedOperationPlansUnchanged=True,sourceAndSignedArtifactUnchanged=True,
               nativeRunQualified=full and qualified)
except BaseException as exc:
 record["error"]=type(exc).__name__+": "+str(exc)[:2000]
print(json.dumps(record,ensure_ascii=False,sort_keys=True),flush=True)
sys.exit(0 if record["outcome"]=="FULL_RECORDED_CARRIER_RETURN" else 1)
