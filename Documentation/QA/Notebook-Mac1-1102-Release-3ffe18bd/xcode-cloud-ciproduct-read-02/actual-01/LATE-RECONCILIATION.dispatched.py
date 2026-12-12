import os,sys,json,time,datetime,hashlib,subprocess,pathlib,importlib.util,socket
sys.dont_write_bytecode=True
REQUEST=json.loads("{\"authority\":\"ROOT-LATE-ASC02-3ffe18bd\",\"createdAtUTC\":\"2026-12-12T19:04:18.420+00:00\",\"absoluteDeadlineUTC\":\"2026-12-12T19:04:38.420+00:00\",\"originalDeadlineUTC\":\"2026-12-12T19:01:52.968+00:00\",\"providerJobID\":\"job_b54244ecf862\",\"providerStatus\":\"timeout\",\"providerExitCode\":-1,\"providerFinishedAt\":\"2026-12-12T19:01:55.857194+00:00\",\"sourceCommit\":\"bbbe3bf48627ce49378118bbf58a5392a1182198\",\"executionSHA256\":\"ad5572531eafaeea15b1d84c225aaf771c298231bc2317b62b5b86b05970ec7b\",\"providerReceiptSHA256\":\"9c263059b75348d3b102de679ede2be9fd18f827a6f14c8a5120e3cea7b93420\",\"recordedPID\":18930,\"recordedPGID\":18930,\"birth\":[1797102056,117066],\"recordedParentPID\":18911,\"recordedPIDs\":[18930,18911,18974,19003,19400],\"recordedPGIDs\":[18930,18974,19003,19400],\"recordedOtherBirths\":{\"18974\":[1797102065,852068],\"19400\":[1797102112,523096]}}")
assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
end=datetime.datetime.fromisoformat(REQUEST["absoluteDeadlineUTC"]).timestamp()
assert 0<end-time.time()<=20
path="/Users/m1/builds/notebook-torah-final-010da439/native-workspace14-b0f404c/run_workspace14.py"
assert hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()=="cc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059"
spec=importlib.util.spec_from_file_location("original_asc_late_identity",path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
if os.getpgrp()!=os.getpid():os.setsid()
observer=m.process_identity(os.getpid());assert observer and observer["pid"]==observer["pgid"]==os.getpid()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
print(json.dumps({"phase":"LATE_RECONCILIATION_ENTRY","at":now(),"identity":observer,"request":REQUEST}),flush=True)
samples=[];probeIDs=[]
for i in range(2):
 left=end-time.time();assert left>0,"Late observation window exhausted"
 timeout=min(4,left)
 q=subprocess.Popen(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 probeIDs.append(q.pid)
 try:out,err=q.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  q.kill();out,err=q.communicate();raise
 assert q.returncode==0 and len(out)+len(err)<=1048576
 rows=[]
 for line in out.decode("utf-8","strict").splitlines():
  x=line.strip().split(None,4)
  assert len(x)==5
  rows.append({"pid":int(x[0]),"ppid":int(x[1]),"pgid":int(x[2]),"rssKiB":int(x[3]),"comm":x[4]})
 tracked=set(REQUEST["recordedPIDs"])
 for unused in range(len(rows)+1):
  more={r["pid"] for r in rows if r["ppid"] in tracked or r["pgid"] in REQUEST["recordedPGIDs"]}
  if more<=tracked:break
  tracked|=more
 selected=[r for r in rows if r["pid"] in tracked or r["pgid"] in REQUEST["recordedPGIDs"]]
 identity=m.process_identity(REQUEST["recordedPID"])
 samples.append({"atUTC":now(),"remaining":selected,"recordedPIDCurrentIdentity":identity,"originalBirthMatches":identity is not None and identity.get("birth")==REQUEST["birth"],"censusComplete":True,"stdoutBytes":len(out),"stderrBytes":len(err),"rowCount":len(rows),"stdoutSHA256":hashlib.sha256(out).hexdigest(),"stderrSHA256":hashlib.sha256(err).hexdigest(),"probePID":q.pid,"probeExitCode":q.returncode})
 print(json.dumps({"phase":"LATE_RECONCILIATION_OBSERVATION","observation":samples[-1]}),flush=True)
 if i==0:
  assert end-time.time()>5,"No reset or extension of late observation deadline"
  time.sleep(5)
assert time.time()<end
R="/Users/m1/builds/notebook-sync-quality-d2f85ca0/asc-xcode-cloud-ciproduct-read-02"
absent=not os.path.lexists(R)
knownClosed=all(not s["remaining"] and s["recordedPIDCurrentIdentity"] is None for s in samples)
result={"schema":"NotebookASCLateKnownScopeReconciliation.v1","atUTC":now(),"status":"LATE_KNOWN_SCOPE_RETURN" if knownClosed else "KNOWN_SCOPE_NOT_CLOSED","originalTimelyFULL":False,"originalDeadlineUTC":REQUEST["originalDeadlineUTC"],"newReadOnlyWindowDeadlineUTC":REQUEST["absoluteDeadlineUTC"],"request":REQUEST,"observer":observer,"probePIDs":probeIDs,"observations":samples,"knownTupleReturned":knownClosed,"runRootAbsentAtObservation":absent,"GETInvokedByObserver":False,"signalsToPriorOrForeignProcesses":False,"unrecordedDescendantIdentity":"UNKNOWN_NO_GLOBAL_OR_ESCAPED_DESCENDANT_CLOSURE_CLAIM","allHostIdleClaim":False,"scopeMeaning":"Only the recorded provider/parent/metadata/physical observer PIDs and groups, plus currently connected descendants in each complete census","originalProviderTerminalExitCode":REQUEST["providerExitCode"],"originalProviderNaturalSuccess":False,"noRetry":True}
print(json.dumps({"phase":"LATE_RECONCILIATION_TERMINAL","result":result}),flush=True)
