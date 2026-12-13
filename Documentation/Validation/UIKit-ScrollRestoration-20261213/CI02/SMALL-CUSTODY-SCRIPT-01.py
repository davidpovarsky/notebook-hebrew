import pathlib,json,subprocess,hashlib,datetime,os,shutil,zipfile,time,signal,resource,stat
request={"base":"/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01","run":49170815895,"job":151260949094,"control":"6f9458b201fa4d3fe1bd1ec7bd381ad7781e1969","attempt":1,"artifact":16700572452,"artifactBytes":83400225,"artifactSHA256":"04184d1042a883ac7fdf9e3677c752c0c094eab9f54bd3607f6ddcb87820d728"}
base=pathlib.Path(request["base"])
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
assert (base/"CUSTODY-PREENTRY-REFUSAL-01.json").is_file()
assert not (base/"CUSTODY-ENTRY-01.json").exists()
assert not (base/"artifact-16700572452.zip").exists()
mem=int(next(x.split()[1] for x in pathlib.Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
free=shutil.disk_usage(base).free
forecast=256*1024**2;reserve=2*1024**3
assert free>forecast+reserve and mem>2.5*1024**3,(free,mem)
entry={"at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"birthTicks":birth(os.getpid()),**request,
 "profile":"EXACT_OUTER_ZIP_PLUS_BOUNDED_INDEXED_RAW_ONLY","forecastRAMBytes":536870912,"forecastNewDiskBytes":forecast,"separateDiskReserveBytes":reserve,"deadlineSeconds":300,
 "outerZIPBytes":request["artifactBytes"],"rawMetadataCapBytes":16*1024**2,"rawPerEntryCapBytes":8*1024**2,"jobLogCapBytes":64*1024**2,"APIAndReceiptReserveBytes":4*1024**2,
 "nestedProductsArchiveRetainedInsideOuterZIP":True,"nestedProductsArchiveExpandedToDisk":False,"freeBytes":free,"memAvailableBytes":mem,
 "original1GiBCustodyRefusalPreserved":True,"originalGuardUnchanged":True}
save("SMALL-CUSTODY-ENTRY-01.json",entry);children=[]
def command(args,out=None,timeout=45,limit=None):
 f=out.open("xb") if out else subprocess.PIPE
 def set_output_limit():
  resource.setrlimit(resource.RLIMIT_FSIZE,(limit,limit))
 p=subprocess.Popen(args,stdout=f,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=set_output_limit if limit else None)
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
 children.append({"args":args,"pid":p.pid,"pgid":p.pid,"birthTicks":b,"startedAt":started,"endedAt":now(),"exit":p.returncode,"timedOut":timed,"groupPresentAfterReap":present,"outputLimitBytes":limit,"stderr":stderr.decode(errors="replace")})
 assert p.returncode==0 and not timed and not present,children[-1]
 if stdout is not None:assert len(stdout)<1024**2
 return stdout
def api(path):return json.loads(command(["/usr/bin/gh","api","repos/davidpovarsky/notebook-hebrew/"+path]))
result={"status":"FAILED"};start=time.monotonic()
try:
 r=api("actions/runs/"+str(request["run"]));assert r["status"]=="completed" and r["head_sha"]==request["control"] and r["run_attempt"]==request["attempt"];save("RUN-TERMINAL.json",r)
 j=api("actions/runs/"+str(request["run"])+"/jobs?per_page=100");assert any(x["id"]==request["job"] and x["status"]=="completed" for x in j["jobs"]);save("JOBS-TERMINAL.json",j)
 a=api("actions/runs/"+str(request["run"])+"/artifacts?per_page=100");save("ARTIFACTS-TERMINAL.json",a)
 assert a["total_count"]==len(a["artifacts"])==1
 art=a["artifacts"][0];assert art["id"]==request["artifact"] and not art["expired"]
 assert art["size_in_bytes"]==request["artifactBytes"] and art["digest"]=="sha256:"+request["artifactSHA256"]
 archive=base/("artifact-"+str(art["id"])+".zip")
 command(["/usr/bin/gh","api","repos/davidpovarsky/notebook-hebrew/actions/artifacts/"+str(art["id"])+"/zip"],archive,100,request["artifactBytes"]+4096)
 assert archive.stat().st_size==request["artifactBytes"] and sha(archive)==request["artifactSHA256"]
 dest=base/("artifact-"+str(art["id"]));dest.mkdir()
 with zipfile.ZipFile(archive) as z:
  infos=z.infolist();assert len(infos)==len({x.filename for x in infos})
  for x in infos:
   p=pathlib.PurePosixPath(x.filename);assert not p.is_absolute() and ".." not in p.parts
   assert not stat.S_ISLNK(x.external_attr>>16)
  assert z.testzip() is None
  ii=z.getinfo("EVIDENCE-INDEX.json");assert ii.file_size<1024**2
  ib=z.read(ii);index=json.loads(ib);assert index["sourceSHA"]=="b533771df231b81d624708a005833854b558101c"
  files=index["files"];assert len(files)==len({x["path"] for x in files})
  assert sum(x["bytes"] for x in files)<=entry["rawMetadataCapBytes"]
  assert all(x["bytes"]<=entry["rawPerEntryCapBytes"] for x in files)
  expected={"Products.zip","EVIDENCE-INDEX.json"}|{"evidence/"+x["path"] for x in files}
  assert {x.filename for x in infos if not x.is_dir()}==expected
  nested=z.getinfo("Products.zip");assert nested.file_size<=96*1024**2
  (dest/"EVIDENCE-INDEX.json").write_bytes(ib)
  for row in files:
   name="evidence/"+row["path"];info=z.getinfo(name);assert info.file_size==row["bytes"]
   body=z.read(info);assert len(body)==row["bytes"] and hashlib.sha256(body).hexdigest()==row["sha256"]
   p=dest/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
  nested_info={"bytes":nested.file_size,"CRC":nested.CRC,"outerMember":"Products.zip","persistedSeparately":False,"fullQualificationPending":True}
 command(["/usr/bin/gh","api","--allow-escape-sequences","repos/davidpovarsky/notebook-hebrew/actions/jobs/"+str(request["job"])+"/logs"],base/"FULL-JOB-RAW.log",60,entry["jobLogCapBytes"])
 assert time.monotonic()-start<300
 result={"status":"EXACT_OUTER_ZIP_AND_INDEXED_RAW_RETAINED","artifact":art["id"],"artifactBytes":archive.stat().st_size,"artifactSHA256":sha(archive),"destination":str(dest),
 "producerFileCount":len(files),"producerIndexedBytes":sum(x["bytes"] for x in files),"allIndexedRawSizeAndSHA256Verified":True,"archiveCRCVerified":True,
 "nestedProducts":nested_info,"fullLogBytes":(base/"FULL-JOB-RAW.log").stat().st_size,"fullLogSHA256":sha(base/"FULL-JOB-RAW.log"),"finishedAt":now(),"nativeQualified":False,
 "actualRetainedPayloadBytes":archive.stat().st_size+sum(x["bytes"] for x in files)+len(ib)+(base/"FULL-JOB-RAW.log").stat().st_size}
 assert result["actualRetainedPayloadBytes"]<forecast
 save("DOWNLOAD-SMALL-CUSTODY-01.json",result)
finally:
 save("SMALL-CUSTODY-EXIT-01.json",{"at":now(),"entry":entry,"children":children,"result":result,"independentWorkerExitCheckRequired":True})
 print(json.dumps(result))
