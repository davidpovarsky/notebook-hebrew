import pathlib,json,datetime,subprocess,os,time,urllib.parse,hashlib
r={"name":"Notebook carrier Rich12","base":"/mnt/development/projects/notebook-rich12-notebook-carrier-daniel-3ebed39c/watch01","branch":"test/notebook-rich-readonly12-carrier-daniel-20261213","control":"1d8207b5f107055afdf79a738c718875e34f402c","source":"74af11991e595e39188e835d03ab8c62fec77bf7","originalControl":"f988149c523168442acfe8d7ea389fd6be235814","originalBranch":"validate/notebook-rich-readonly12-daniel-20261213"}
base=pathlib.Path(r["base"]);base.mkdir(exist_ok=False)
(base/"watcher.py").write_bytes(pathlib.Path(__file__).read_bytes())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(n,d):
 temp=base/(n+".tmp");temp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n");temp.replace(base/n)
duration=2400;started=time.monotonic();deadline=started+duration
def api(repo,p):
 remaining=deadline-time.monotonic()
 if remaining<=0:raise TimeoutError("WATCH_DEADLINE")
 x=subprocess.run(["/usr/bin/gh","api","repos/"+repo+"/"+p],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=min(20,remaining))
 if x.returncode:raise RuntimeError({"api":p,"exit":x.returncode,"stderr":x.stderr.decode()})
 return json.loads(x.stdout)
def query(branch,sha):return "actions/runs?"+urllib.parse.urlencode({"branch":branch,"event":"push","head_sha":sha,"per_page":100})
birth=int(pathlib.Path("/proc/self/stat").read_text().rpartition(") ")[2].split()[19])
entry={"at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"birthTicks":birth,**r,"durationSeconds":duration,"outerProviderSeconds":2650,"intervalSeconds":20,"requestTimeoutSeconds":20,"forecastRAMBytes":134217728,"forecastNewDiskBytes":16777216,"metadataOnly":True,"nativeActions":False,"foreignCancellation":False}
save("ENTRY.json",entry);old=None;runid=None;result={"status":"TIME_BOUNDED_WATCH_EXPIRED"}
try:
 while time.monotonic()<deadline:
  try:
   upstream=api("davidpovarsky/anytype-swift",query(r["originalBranch"],r["originalControl"]));save("ORIGINAL-RUNS-LATEST.json",upstream)
   assert upstream["total_count"]==len(upstream["workflow_runs"]),"UPSTREAM_INCOMPLETE"
   original=[x for x in upstream["workflow_runs"] if x["head_sha"]==r["originalControl"] and x["head_branch"]==r["originalBranch"]]
   if runid is None:
    runs=api("davidpovarsky/notebook-hebrew",query(r["branch"],r["control"]));save("RUNS-DISCOVERY.json",runs)
    assert runs["total_count"]==len(runs["workflow_runs"]),"CARRIER_INCOMPLETE"
    found=[x for x in runs["workflow_runs"] if x["head_sha"]==r["control"] and x["head_branch"]==r["branch"]];assert len(found)<=1,("DUPLICATE_MATCHING_RUNS",len(found))
    if found:runid=found[0]["id"]
   if runid is not None:
    run=api("davidpovarsky/notebook-hebrew","actions/runs/"+str(runid));assert run["head_sha"]==r["control"] and run["head_branch"]==r["branch"] and run["run_attempt"]==1
    jobs=api("davidpovarsky/notebook-hebrew","actions/runs/"+str(runid)+"/jobs?per_page=100");save("RUN.json",run);save("JOBS.json",jobs)
    state={"at":now(),"name":r["name"],"runID":runid,"attempt":1,"controlSHA":r["control"],"sourceSHA":r["source"],"status":run["status"],"conclusion":run["conclusion"],"originalMatchingRuns":[{"id":x["id"],"status":x["status"],"conclusion":x["conclusion"]} for x in original],"jobs":[{"id":x["id"],"status":x["status"],"conclusion":x["conclusion"],"runnerID":x.get("runner_id"),"steps":[{"name":s["name"],"status":s["status"],"conclusion":s["conclusion"]} for s in x.get("steps",[])]} for x in jobs["jobs"]]}
   else:
    state={"at":now(),"name":r["name"],"runID":None,"status":"NO_REGISTERED_CARRIER_RUN","controlSHA":r["control"],"sourceSHA":r["source"],"originalMatchingRuns":[{"id":x["id"],"status":x["status"],"conclusion":x["conclusion"]} for x in original]}
   save("LATEST.json",state)
   key=json.dumps({k:v for k,v in state.items() if k!="at"},sort_keys=True)
   if key!=old:
    with (base/"EVENTS.jsonl").open("a") as f:f.write(json.dumps(state,ensure_ascii=False)+"\n")
    old=key
   if runid is not None and run["status"]=="completed":result={"status":"TERMINAL_METADATA_OBSERVED","observed":state};break
  except Exception as error:
   with (base/"ERRORS.jsonl").open("a") as f:f.write(json.dumps({"at":now(),"error":repr(error)})+"\n")
  remaining=deadline-time.monotonic()
  if remaining>0:time.sleep(min(20,remaining))
finally:
 result.update(at=now(),elapsedSeconds=time.monotonic()-started,entry=entry);save("RESULT.json",result);print(json.dumps(result,ensure_ascii=False))
