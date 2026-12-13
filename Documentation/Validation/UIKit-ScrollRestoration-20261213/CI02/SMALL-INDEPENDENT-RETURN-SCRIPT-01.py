import pathlib,json,os,time,datetime,hashlib
base=pathlib.Path("/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01")
watch=pathlib.Path("/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01/watch01")
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def scan():
 result=[]
 for p in pathlib.Path("/proc").iterdir():
  if not p.name.isdigit():continue
  try:
   parts=(p/"stat").read_text().rpartition(") ")[2].split()
   result.append({"pid":int(p.name),"pgid":int(parts[2]),"birthTicks":int(parts[19])})
  except (FileNotFoundError,ProcessLookupError,PermissionError):pass
 return result
exit=read(base/"SMALL-CUSTODY-EXIT-01.json");entry=read(base/"SMALL-CUSTODY-ENTRY-01.json")
assert exit["entry"]==entry and exit["result"]["status"]=="EXACT_OUTER_ZIP_AND_INDEXED_RAW_RETAINED"
assert all(c["exit"]==0 and not c["timedOut"] and not c["groupPresentAfterReap"] for c in exit["children"])
wr=read(watch/"RESULT.json");we=read(watch/"ENTRY.json")
assert wr["entry"]==we and wr["status"]=="TERMINAL_METADATA_OBSERVED"
scopes=[(base,"SMALL-CUSTODY-INDEPENDENT-RETURN-01.json",[entry]+exit["children"],"SMALL-CUSTODY-EXIT-01.json",exit["result"]["status"]),(watch,"INDEPENDENT-RETURN-01.json",[we],"RESULT.json",wr["status"])]
for root,name,identities,receipt,status in scopes:
 samples=[]
 for no in (1,2):
  observed=scan();pids={v["pid"]:v["birthTicks"] for v in identities};pgids={v["pgid"] for v in identities}
  matched=[v for v in observed if pids.get(v["pid"])==v["birthTicks"] or v["pgid"] in pgids]
  samples.append({"sample":no,"at":now(),"matched":matched})
  assert not matched,matched
  if no==1:time.sleep(.3)
 result={"schema":1,"at":now(),"status":"OWN_WORKER_AND_KNOWN_GROUPS_ABSENT_TWICE","originalStatus":status,"receipt":receipt,"receiptSHA256":sha(root/receipt),"identities":identities,"samples":samples,"noSignalsSent":True,"futureRAMBytes":0,"futureNewDiskBytes":0,"retainedDataDeleted":False}
 p=root/name
 with p.open("x") as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
 print(json.dumps({"path":str(p),"sha256":sha(p),"workerPID":identities[0]["pid"],"knownChildren":len(identities)-1,"status":result["status"]}))
