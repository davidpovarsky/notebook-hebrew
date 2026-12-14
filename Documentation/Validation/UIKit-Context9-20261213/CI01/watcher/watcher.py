from pathlib import Path
import subprocess,json,os,time,datetime,signal,traceback,hashlib
ROOT=Path("/mnt/development/projects/notebook-uikit-context9-ci-ilan-3ebed39c/build/CONTEXT9-WATCH01")
RUN=49180911788
HEAD="34fb6217c0360a6852c85a96295bd29de02f1072"
BRANCH="test/notebook-uikit-context9-ci-20261213-ilan"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def ident(pid):
 p=Path("/proc")/str(pid)/"stat"
 if not p.exists():return None
 raw=p.read_text();parts=raw[raw.rfind(")")+2:].split()
 return {"pid":pid,"ppid":int(parts[1]),"pgid":int(parts[2]),"session":int(parts[3]),"birth":int(parts[19])}
def group(pid):
 try:os.killpg(pid,0);return True
 except ProcessLookupError:return False
def save(path,data):
 with path.open("x") as f:json.dump(data,f,indent=2);f.write("\n")
ROOT.mkdir(mode=0o700)
(ROOT/".storage-pin").write_text("Ilan Context9 metadata observer and original provider receipts; preserve.\n")
(ROOT/"watcher.py").write_bytes(Path(__file__).read_bytes())
entry={"at":now(),"identity":ident(os.getpid()),"runID":RUN,"head":HEAD,"branch":BRANCH,"wholeSeconds":2400,"metadataOnly":True,"newNativeDispatch":False}
save(ROOT/"ENTRY.json",entry)
end=time.monotonic()+2400;serial=0;children=[];observations=[];terminal=None
def api(path):
 global serial
 serial+=1;phase="api-%03d"%serial;started=time.monotonic();p=None;identity=None
 out=b"";err=b"";failure=None
 try:
  remaining=end-time.monotonic();assert remaining>0
  p=subprocess.Popen(["/usr/bin/gh","api",path],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  identity=ident(p.pid)
  assert identity is not None and identity["ppid"]==os.getpid() and identity["pgid"]==p.pid
  out,err=p.communicate(timeout=min(20,remaining))
 except BaseException as e:
  failure=repr(e)
  if p is not None and p.returncode is None:
   p.kill();out,err=p.communicate(timeout=10)
 finally:
  (ROOT/(phase+".stdout")).write_bytes(out);(ROOT/(phase+".stderr")).write_bytes(err)
  receipt={"at":now(),"identity":identity,"pid":None if p is None else p.pid,"returncode":None if p is None else p.returncode,"reaped":p is not None and p.returncode is not None,"groupPresent":None if p is None else group(p.pid),"seconds":time.monotonic()-started,"error":failure}
  children.append(receipt);save(ROOT/(phase+".json"),receipt)
 if failure:raise RuntimeError(failure)
 assert p.returncode==0 and not receipt["groupPresent"],receipt
 return json.loads(out)
outcome="OBSERVER_DEADLINE"
try:
 while time.monotonic()<end:
  row=api("repos/davidpovarsky/notebook-hebrew/actions/runs/"+str(RUN))
  assert row["head_sha"]==HEAD and row["head_branch"]==BRANCH and row["run_attempt"]==1
  jobs=api("repos/davidpovarsky/notebook-hebrew/actions/runs/"+str(RUN)+"/jobs?per_page=100")
  observation={"at":now(),"run":row,"jobs":jobs}
  save(ROOT/("OBSERVATION-%03d.json"%len(observations)),observation)
  compact={"at":observation["at"],"status":row["status"],"conclusion":row["conclusion"],"jobs":[{k:j.get(k) for k in ["id","status","conclusion","runner_id","runner_name","started_at","completed_at"]} for j in jobs["jobs"]]}
  observations.append(compact)
  if row["status"]=="completed":
   terminal=compact;outcome="PROVIDER_TERMINAL";break
  time.sleep(min(30,max(0,end-time.monotonic())))
except BaseException as e:
 outcome="OBSERVER_FAILED";(ROOT/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 result={"at":now(),"runID":RUN,"head":HEAD,"outcome":outcome,"terminal":terminal,"observations":observations,"children":children,"metadataOnly":True,"nativeAcceptance":"NOT_INFERRED","watcherIdentity":entry["identity"],"independentWatcherReturnRequired":True}
 save(ROOT/"RESULT.json",result)
 print(json.dumps({"outcome":outcome,"runID":RUN,"head":HEAD,"terminal":terminal,"path":str(ROOT/"RESULT.json"),"sha256":hashlib.sha256((ROOT/"RESULT.json").read_bytes()).hexdigest(),"watcherIdentity":entry["identity"]}))
