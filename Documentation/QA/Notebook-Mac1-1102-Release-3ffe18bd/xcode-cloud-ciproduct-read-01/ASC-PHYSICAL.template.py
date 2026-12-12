"""Single ASC GET independent physical return; no network or credential read."""
import base64,datetime,hashlib,json,os,pathlib,socket,stat,subprocess,time
REQUEST=ROOT_FILL_ASC_PHYSICAL_REQUEST
PLAN=ROOT_FILL_ASC_PLAN
P=pathlib.Path
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
h=lambda b:hashlib.sha256(b).hexdigest()
def read_raw(path,limit):
    p=P(path)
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

assert os.getuid()==0 and socket.gethostname()==PLAN["hostname"]
assert REQUEST["entryTerminalObserved"] is True
R=P(PLAN["runRoot"]);Q=R/"control";E=R/"response"
adraw=read_raw(Q/"ADMISSION.actual.json",32768);assert h(adraw)==REQUEST["admissionSHA256"]
ad=json.loads(adraw);assert ad["rootAllocationConfirmed"] is True and ad["phase"]=="asc-xcode-cloud-ciproduct-read-01"
assert ad["getAttemptsMax"]==1 and ad["writesMax"]==0
entry=json.loads(read_raw(E/"ENTRY.json",65536));rawr=read_raw(E/"RESULT.json",65536);r=json.loads(rawr)
assert h(rawr)==REQUEST["resultSHA256"]
assert entry["schema"]=="NotebookASCCiProductEntry.v1" and r["schema"]=="NotebookASCCiProductResult.v1"
assert entry["admissionSHA256"]==REQUEST["admissionSHA256"] and entry["uid"]==501
assert entry["pid"]==r["pid"] and entry["pgid"]==r["pgid"] and entry["method"]=="GET" and entry["endpoint"]==PLAN["endpoint"]
assert r["getAttempts"] in (0,1) and r["writes"]==0 and r["credentialsPrinted"] is False and r["tokenPersisted"] is False and r["automaticRetry"] is False and r["automaticSuccessor"] is False
if r["getAttempts"]:
 intent=json.loads(read_raw(E/"GET-INTENT.json",8192));assert intent["method"]=="GET" and intent["endpoint"]==PLAN["endpoint"] and intent["attempt"]==1 and intent["requestHeadersPrinted"] is False
if r["responseComplete"]:
 body=read_raw(E/"HTTP-RESPONSE.raw.json",PLAN["responseCapBytes"]);assert len(body)==r["responseBytes"] and h(body)==r["responseSHA256"]
 if r["productAccessible"]:
  doc=json.loads(body);assert doc["data"]["type"]=="ciProducts" and doc["data"]["id"]==r["productID"] and 200<=r["httpStatus"]<300
assert not r["productAccessible"] or (r["completedRead"] is True and r["getAttempts"]==1 and r["responseComplete"] is True and REQUEST["entryDirectChildExitCode"]==0 and REQUEST["entryWasStopped"] is False)
pids={REQUEST["entryPID"],entry["pid"]};pgs={REQUEST["entryPGID"],entry["pgid"]}
samples=[]
for i in range(2):
 left=REQUEST["deadlineEpoch"]-time.time();assert left>0
 q=subprocess.run(["/bin/ps","-axo","pid=,pgid="],capture_output=True,text=True,timeout=min(4,left))
 assert q.returncode==0 and len(q.stdout.encode())+len(q.stderr.encode())<=PLAN["metadataPSCapBytes"]
 rows=[]
 for line in q.stdout.splitlines():
  s=line.split();assert len(s)==2
  if int(s[0]) in pids or int(s[1]) in pgs:rows.append([int(s[0]),int(s[1])])
 samples.append({"atUTC":now(),"remaining":rows});assert not rows
 if i==0:
  assert REQUEST["deadlineEpoch"]-time.time()>5
  time.sleep(5)
for name,want in PLAN["controls"].items():assert h(read_raw(Q/name,65536))==want
assert h(read_raw(PLAN["originalObserverPath"],65536))==PLAN["originalObserverSHA256"]
loader=P(PLAN["environmentLoader"])
for p in (loader,*loader.parents):assert not p.is_symlink()
s=loader.lstat()
current={"device":s.st_dev,"inode":s.st_ino,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"mtimeNS":s.st_mtime_ns,"ctimeNS":s.st_ctime_ns}
initial=json.loads(read_raw(Q/"DIRECT-ADMISSION.json",32768))["environmentLoaderMetadataBefore"]
assert current==initial
assert time.time()<REQUEST["deadlineEpoch"]
out={"schema":"NotebookASCCiProductPhysicalClosure.v1","atUTC":now(),"outcome":"FULL_PHYSICAL_RETURN","resultSHA256":h(rawr),"callerOutcome":r["outcome"],"httpStatus":r["httpStatus"],"productAccessibleFromCaller":r["productAccessible"],"pids":sorted(pids),"pgids":sorted(pgs),"samples":samples,"entryDirectChildExitCode":REQUEST["entryDirectChildExitCode"],"entryWasStopped":REQUEST["entryWasStopped"],"originalObserverAndControlsUnchanged":True,"environmentLoaderMetadataUnchanged":True,"credentialContentsReadByObserver":False,"writes":0,"automaticSuccessor":False,"absoluteDeadlineUTC":ad["absoluteDeadlineUTC"]}
rawp=(json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode();assert len(rawp)<=32768
path=E/"PHYSICAL-CLOSURE.json"
with path.open("xb") as f:f.write(rawp);f.flush();os.fsync(f.fileno())
os.chown(path,501,20);os.chmod(path,0o600)
print(json.dumps({"phase":"PHYSICAL_TERMINAL","path":str(path),"outcome":out["outcome"],"sha256":h(rawp),"resultSHA256":h(rawr),"bytes":len(rawp),"rawPhysicalBase64":base64.b64encode(rawp).decode(),"rawResultBase64":base64.b64encode(rawr).decode(),"atUTC":out["atUTC"],"metadataObserverPID":os.getpid(),"metadataObserverPGID":os.getpgrp()}),flush=True)
