import pathlib,json,subprocess,hashlib,datetime,os,shutil,zipfile,time,signal
request={"base":"/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01","run":49170815895,"job":151260949094,"control":"6f9458b201fa4d3fe1bd1ec7bd381ad7781e1969","attempt":1}
base=pathlib.Path(request["base"]);runid=request["run"];jobid=request["job"];expected=request["control"]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def birth(pid):
 try:return int(pathlib.Path("/proc/"+str(pid)+"/stat").read_text().rpartition(") ")[2].split()[19])
 except FileNotFoundError:return None
def save(n,d):
 with (base/n).open("x") as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write("\n")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for x in iter(lambda:f.read(1024*1024),b""):h.update(x)
 return h.hexdigest()
mem=int(next(x.split()[1] for x in pathlib.Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
free=shutil.disk_usage(base).free
assert free>3*1024**3 and mem>2.5*1024**3,(free,mem)
entry={"at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"birthTicks":birth(os.getpid()),**request,"forecastRAMBytes":536870912,"forecastNewDiskBytes":1073741824,"deadlineSeconds":300,"freeBytes":free,"memAvailableBytes":mem}
save("CUSTODY-ENTRY-01.json",entry);children=[]
def command(args,out=None,timeout=45):
 f=out.open("xb") if out else subprocess.PIPE
 p=subprocess.Popen(args,stdout=f,stderr=subprocess.PIPE,start_new_session=True)
 b=birth(p.pid);started=now();timed=False
 try:stdout,stderr=p.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  timed=True
  if birth(p.pid)==b:os.killpg(p.pid,signal.SIGTERM)
  try:stdout,stderr=p.communicate(timeout=10)
  except subprocess.TimeoutExpired:
   if birth(p.pid)==b:os.killpg(p.pid,signal.SIGKILL)
   stdout,stderr=p.communicate(timeout=10)
 finally:
  if out:f.close()
 try:os.killpg(p.pid,0);present=True
 except ProcessLookupError:present=False
 children.append({"args":args,"pid":p.pid,"pgid":p.pid,"birthTicks":b,"startedAt":started,"endedAt":now(),"exit":p.returncode,"timedOut":timed,"groupPresentAfterReap":present,"stderr":stderr.decode(errors="replace")})
 assert p.returncode==0 and not timed and not present,children[-1]
 return stdout
def api(path):return json.loads(command(["/usr/bin/gh","api","repos/davidpovarsky/notebook-hebrew/"+path]))
result={"status":"FAILED"}
try:
 r=api("actions/runs/"+str(runid));assert r["status"]=="completed" and r["head_sha"]==expected and r["run_attempt"]==request["attempt"]
 save("RUN-TERMINAL.json",r)
 j=api("actions/runs/"+str(runid)+"/jobs?per_page=100");assert any(x["id"]==jobid and x["status"]=="completed" for x in j["jobs"]);save("JOBS-TERMINAL.json",j)
 a=api("actions/runs/"+str(runid)+"/artifacts?per_page=100");save("ARTIFACTS-TERMINAL.json",a)
 assert a["total_count"]==1 and len(a["artifacts"])==1
 artifact=a["artifacts"][0];assert not artifact["expired"] and artifact["size_in_bytes"]<256*1024**2
 aid=artifact["id"];archive=base/("artifact-"+str(aid)+".zip")
 command(["/usr/bin/gh","api","repos/davidpovarsky/notebook-hebrew/actions/artifacts/"+str(aid)+"/zip"],archive,100)
 assert archive.stat().st_size==artifact["size_in_bytes"];digest=sha(archive)
 if artifact.get("digest"):assert artifact["digest"]=="sha256:"+digest
 command(["/usr/bin/gh","api","--allow-escape-sequences","repos/davidpovarsky/notebook-hebrew/actions/jobs/"+str(jobid)+"/logs"],base/"FULL-JOB-RAW.log",60)
 dest=base/("artifact-"+str(aid));dest.mkdir()
 with zipfile.ZipFile(archive) as z:
  assert sum(x.file_size for x in z.infolist())<512*1024**2
  for x in z.infolist():
   pp=pathlib.PurePosixPath(x.filename);assert not pp.is_absolute() and ".." not in pp.parts
  assert z.testzip() is None;z.extractall(dest)
 result={"status":"DOWNLOAD_AND_SAFE_EXTRACTION_PASS","artifact":aid,"artifactBytes":archive.stat().st_size,"artifactSHA256":digest,"destination":str(dest),"fullLogBytes":(base/"FULL-JOB-RAW.log").stat().st_size,"fullLogSHA256":sha(base/"FULL-JOB-RAW.log"),"finishedAt":now(),"nativeQualified":False}
 save("DOWNLOAD-EXTRACTION-01.json",result)
finally:
 save("CUSTODY-EXIT-01.json",{"at":now(),"entry":entry,"children":children,"result":result,"independentWorkerExitCheckRequired":True})
 print(json.dumps(result))
