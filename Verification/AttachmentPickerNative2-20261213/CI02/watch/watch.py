import json,pathlib,datetime,subprocess,os,time,urllib.parse
r={"name":"Notebook AttachmentPicker2 retained-build native attempt","base":"/mnt/development/projects/notebook-attachment-picker-daniel-3ebed39c/reuse01/watch01","branch":"test/notebook-uikit-attachment2-reuse01-ci-20261213-daniel","control":"085b49dd2b8200fcefbdddd0fcbe6bf9b14b2ee5","source":"41c47fdaecb66a513794702750836f3eda049fc3"}
base=pathlib.Path(r["base"]);base.mkdir()
branch=r["branch"];sha=r["control"];source=r["source"]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(n,d):
 temp=base/(n+".tmp");temp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n");temp.replace(base/n)
def api(p):
 x=subprocess.run(["/usr/bin/gh","api","repos/davidpovarsky/notebook-hebrew/"+p],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);assert x.returncode==0,x.stderr.decode();return json.loads(x.stdout)
birth=int(pathlib.Path("/proc/self/stat").read_text().rpartition(") ")[2].split()[19])
entry={"at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"birthTicks":birth,**r,"durationSeconds":2400,"intervalSeconds":20,"forecastRAMBytes":134217728,"forecastNewDiskBytes":16777216,"metadataOnly":True,"nativeActions":False}
save("ENTRY.json",entry);start=time.monotonic();old=None;runid=None;result={"status":"TIME_BOUNDED_WATCH_EXPIRED"}
while time.monotonic()-start<2400:
 try:
  if runid is None:
   runs=api("actions/runs?branch="+urllib.parse.quote(branch,safe="")+"&per_page=100");save("RUNS-DISCOVERY.json",runs)
   found=[x for x in runs["workflow_runs"] if x["head_sha"]==sha];assert len(found)<=1,("DUPLICATE_MATCHING_RUNS",len(found))
   if not found:time.sleep(20);continue
   runid=found[0]["id"]
  run=api("actions/runs/"+str(runid));assert run["head_sha"]==sha and run["run_attempt"]==1
  jobs=api("actions/runs/"+str(runid)+"/jobs?per_page=100");save("RUN.json",run);save("JOBS.json",jobs)
  state={"at":now(),"name":r["name"],"runID":runid,"attempt":1,"controlSHA":sha,"sourceSHA":source,"status":run["status"],"conclusion":run["conclusion"],"jobs":[{"id":x["id"],"status":x["status"],"conclusion":x["conclusion"],"runnerID":x.get("runner_id"),"steps":[{"name":s["name"],"status":s["status"],"conclusion":s["conclusion"]} for s in x.get("steps",[])]} for x in jobs["jobs"]]}
  save("LATEST.json",state)
  key=json.dumps({k:v for k,v in state.items() if k!="at"},sort_keys=True)
  if key!=old:
   with (base/"EVENTS.jsonl").open("a") as f:f.write(json.dumps(state,ensure_ascii=False)+"\n")
   old=key
  if run["status"]=="completed":result={"status":"TERMINAL_METADATA_OBSERVED","observed":state};break
 except Exception as error:
  with (base/"ERRORS.jsonl").open("a") as f:f.write(json.dumps({"at":now(),"error":repr(error)})+"\n")
 time.sleep(20)
result.update(at=now(),elapsedSeconds=time.monotonic()-start,entry=entry);save("RESULT.json",result);print(json.dumps(result,ensure_ascii=False))
