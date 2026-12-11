# Original fresh Mac admission/normal-Aqua launcher, adapted to a binary stream.
import pathlib,json,hashlib,base64,datetime,time,subprocess,os,sys,socket,shutil,importlib.util,fcntl
AD=ROOT_FILL_FRESH_ADMISSION
FILES=ROOT_FILL_SMALL_CONTROL_FILES
BASE=pathlib.Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/candidate-source-03")
SRC=BASE/"source";CTRL=BASE/"control-source-completion-01";TRANSPORT=BASE/"transport-source-completion-01"
DONOR=pathlib.Path("/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd/source")
CACHE=pathlib.Path("/Users/m1/caches/managed/sources/8e53126f8ff60a0ba4da64cf")
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
assert AD["rootAllocationConfirmed"] is True and AD["existingSource03OwnershipConfirmed"] is True
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
assert 20<deadline-time.time()<=120
def run(args,limit=5,allowed=(0,)):
 remain=deadline-time.time()-20
 assert remain>0
 p=subprocess.run(args,text=True,capture_output=True,timeout=min(limit,remain))
 assert p.returncode in allowed,(args[0],p.returncode,p.stderr[-300:])
 return p.stdout.strip()
for p in [BASE,SRC,SRC/".git",SRC/".git/objects",SRC/".git/objects/pack",DONOR,DONOR/".git",CACHE]:
 assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501,str(p)
for p in BASE.parents:assert not p.is_symlink(),str(p)
for p in [CTRL,TRANSPORT,BASE/"evidence/source-completion-01",SRC/".git/objects/notebook-source-completion-01"]:
 assert not os.path.lexists(p),str(p)
for repo in [SRC,DONOR]:
 for relative in ["objects/info/alternates","index.lock","config.lock","packed-refs.lock","shallow.lock"]:
  assert not os.path.lexists(repo/".git"/relative),str(repo/".git"/relative)
assert sha(BASE/"evidence/source-stage-01/RESULT.json")=="9b5066d566ffb4298e7f922ecd2fa4f463f479aaae9aeadcbfb30305737cc455"
G=["/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env","GIT_OPTIONAL_LOCKS=0","GIT_NO_LAZY_FETCH=1","/usr/bin/git"]
for repo,head in [(SRC,"57f8ff693807700e6dc9f177a845c5f1ebc38a91"),(DONOR,"6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9")]:
 assert run(G+["-C",str(repo),"rev-parse","HEAD"])==head
 assert not run(G+["-C",str(repo),"status","--porcelain","--untracked-files=no"])
lease_matches=[]
lease_paths=list(pathlib.Path("/Users/m1/.local/state/mac-storage/leases").glob("*.json"))
assert len(lease_paths)<2048
for p in lease_paths:
 assert p.stat().st_size<1048576
 j=json.loads(p.read_bytes())
 if j.get("workspace") in [str(SRC),str(DONOR)] or j.get("sources")==str(CACHE):
  lease_matches.append({"path":str(p),"state":j.get("state"),"finished":j.get("finished"),"pid":j.get("pid"),"workspace":j.get("workspace"),"sources":j.get("sources")})
  assert j.get("state")=="finished" and j.get("finished"),"An owned source/cache writer is not terminal"
for p in (CACHE/"checkouts").glob("*/.git/index.lock"):assert not os.path.lexists(p),"Donor checkout is locked"
live={}
for name in ["xcodebuild","swift-frontend","clang"]:
 out=run(["/usr/bin/pgrep","-x",name],3,(0,1))
 if out:live[name]=out.splitlines()
assert not live,("New compiler producer requires root join",live)
helper=BASE/"control-source-01/finite_observer.py"
assert sha(helper)=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("finite_observer_existing",helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
memory=mod.memory_observation(time.monotonic()+6)
total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3));free=shutil.disk_usage(BASE).free
required_disk=335544320+4294967296+AD["peerAdditionalBudgetBytes"]
required_ram=536870912+2147483648+AD["peerAdditionalRAMBytes"]
assert memory["available"] and memory["pressure"]<4
assert free>=required_disk and total*memory["freePercent"]/100>=required_ram,("Current allocation does not fit",free,required_disk,memory,required_ram)
expected={"complete_source03_objects.py":'ddedc2e5eb702096a6cf70ea89717b1c6ce27498c3488a64472230032ed8992c',"small_phase_launcher.py":"6c01e3a3fc277f2fe84338eed6dc14617287f21ad7daf34845cec0ac8e0ee4e4","finite_observer.py":"6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0","PLAN.source-completion.prepared.json":'9b84d839b4618b6d9fc662d9e4750e772f1f8fc5767b8365df27ece28a4b0d45',"prior-source03-PHYSICAL-CLOSURE.json":"d3cf91b5b05db48a70e80babbe9fd3e42db88577e25d25522249ebad4e6a8f13"}
assert set(FILES)==set(expected)
decoded={}
for name,row in FILES.items():
 b=base64.b64decode(row["base64"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==expected[name]
 decoded[name]=b
assert sum(map(len,decoded.values()))<131072
assert hashlib.sha256(decoded["PLAN.source-completion.prepared.json"]).hexdigest()==AD["planSHA256"]
assert deadline-time.time()>35
for d in [CTRL,TRANSPORT]:d.mkdir(mode=0o755);os.chown(d,501,20)
lock=(TRANSPORT/"operation.lock").open("xb");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
for name,b in decoded.items():
 p=CTRL/name
 with p.open("xb") as f:f.write(b)
 os.chmod(p,0o644);os.chown(p,501,20);assert sha(p)==expected[name]
a=CTRL/"ADMISSION.source-completion.actual.json"
with a.open("x") as f:f.write(json.dumps(AD,indent=2)+"\n")
os.chown(a,501,20)
ready={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"receiverPID":os.getpid(),"receiverPGID":os.getpgrp(),"hostname":socket.gethostname(),"freeBytes":free,"requiredDiskBytes":required_disk,"memory":memory,"requiredRAMBytes":required_ram,"leases":lease_matches,"phase":"FRESH_FIT_READY_FOR_EXACT_BINARY_TRANSFER","exactBinaryBytes":235218620,"controlHashes":expected,"admissionSHA256":sha(a),"absoluteDeadlineUTC":AD["absoluteDeadlineUTC"]}
(TRANSPORT/"ENTRY.json").write_text(json.dumps(ready,indent=2)+"\n");os.chown(TRANSPORT/"ENTRY.json",501,20)
print(json.dumps(ready),flush=True)
os.set_inheritable(lock.fileno(),True)
os.execv("/usr/bin/python3",["/usr/bin/python3",str(CTRL/"small_phase_launcher.py"),str(CTRL/"PLAN.source-completion.prepared.json"),str(a)])
