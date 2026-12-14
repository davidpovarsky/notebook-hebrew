import pathlib,subprocess,os,json,datetime,time,signal,hashlib
root=pathlib.Path("/mnt/development/projects/notebook-sdk621-producer-gilad-3ebed39c/graph-successor40955-01")
cwd=pathlib.Path("/mnt/development/projects/notebook-hanlin245-terminal-daniel-3ebed39c/workflow-successor")
entryfile=root/"WATCHER-01-ENTRY.json";resultfile=root/"WATCHER-01-RESULT.json";log=root/"WATCHER-01.log"
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def ident(pid):
 try:
  raw=pathlib.Path("/proc/"+str(pid)+"/stat").read_text();v=raw[raw.rindex(")")+2:].split()
  return {"pid":pid,"ppid":int(v[1]),"pgid":int(v[2]),"birthTicks":int(v[19])}
 except FileNotFoundError:return None
def members(group):
 rows=[]
 for p in pathlib.Path("/proc").iterdir():
  if p.name.isdigit():
   r=ident(int(p.name))
   if r and r["pgid"]==group:rows.append(r)
 return rows
prior=pathlib.Path("/mnt/development/projects/notebook-sdk621-producer-gilad-3ebed39c/graph-successor245f01/WATCHER-03-INDEPENDENT-RETURN-2351.json")
assert hashlib.sha256(prior.read_bytes()).hexdigest()=="701e09bb182c4bae85887c7836cd7e8c24b425c9020b1fd86c95749de188aaa2"
proof=json.loads(prior.read_text())
assert proof["run"]==49166752302 and len(proof["observations"])==2
assert all(x["exact"]==[None,None] and x["groups"]==[] for x in proof["observations"])
assert ident(1393699) is None and ident(1393700) is None
assert not entryfile.exists() and not resultfile.exists(),"Existing watcher must be read, not duplicated"
wrapper=ident(os.getpid());started=time.monotonic();signals=[];timed_out=False
command=["gh","run","watch","49182316239","--repo","davidpovarsky/hanlin-ai","--exit-status","--interval","20"]
with log.open("xb") as output:
 child=subprocess.Popen(command,cwd=cwd,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
 owned=ident(child.pid);assert owned and owned["pgid"]==child.pid and owned["ppid"]==os.getpid()
 entry={"at":now(),"run":49182316239,"source":"40955f28bec16f8e06ec5442dd2428b4744a69c1","wrapper":wrapper,"child":owned,"command":command,"metadataOnly":True,"maxSeconds":1800,"forecastRAMBytes":134217728,"forecastNewBytes":16777216,"nativeOrMacActions":False}
 with entryfile.open("x") as f:f.write(json.dumps(entry,indent=2)+"\n")
 print(json.dumps({"status":"WATCHER_ACTUAL_ENTRY",**entry}),flush=True)
 try:
  code=child.wait(timeout=1800)
 except subprocess.TimeoutExpired:
  timed_out=True
  live=ident(child.pid);assert live and all(live[k]==owned[k] for k in ["pid","pgid","birthTicks"])
  os.killpg(child.pid,signal.SIGTERM);signals.append("TERM_OWN_LIFETIME_GROUP")
  try:code=child.wait(timeout=10)
  except subprocess.TimeoutExpired:
   live=ident(child.pid);assert live and all(live[k]==owned[k] for k in ["pid","pgid","birthTicks"])
   os.killpg(child.pid,signal.SIGKILL);signals.append("KILL_OWN_LIFETIME_GROUP");code=child.wait(timeout=10)
samples=[]
for n in [1,2]:
 rows=members(child.pid);samples.append({"sample":n,"at":now(),"childAbsent":ident(child.pid) is None,"members":rows})
 assert ident(child.pid) is None and not rows,"Owned watcher descendants not closed"
 if n==1:time.sleep(0.3)
result={"at":now(),"run":49182316239,"source":entry["source"],"returncode":code,"timedOut":timed_out,"seconds":time.monotonic()-started,"wrapper":wrapper,"child":owned,"log":str(log),"logBytes":log.stat().st_size,"closure":samples,"signals":signals,"futureOwnedRAMBytes":0,"futureOwnedNewBytes":0,"wrapperExitRequiresIndependentReadback":True}
resultfile.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result),flush=True)
