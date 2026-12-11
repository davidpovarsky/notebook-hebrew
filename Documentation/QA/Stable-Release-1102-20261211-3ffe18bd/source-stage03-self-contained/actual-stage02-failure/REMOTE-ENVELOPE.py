import pathlib,json,hashlib,base64,datetime,time,subprocess,os,sys,socket,shutil,importlib.util
AD={'sourceSHA': '57f8ff693807700e6dc9f177a845c5f1ebc38a91', 'owner': '/root/native_quality', 'rootAllocationConfirmed': True, 'rootAdmissionReference': 'msg-b00ffb494d1e4c39b3d3d7c42fba55e2', 'planSHA256': 'daaa79832694cd45de2bd9f92bcd44870a624153e28f47d5e2f388133ed1c313', 'at': '2026-12-11T17:05:14.749739+00:00', 'absoluteDeadlineUTC': '2026-12-11T17:07:14.749739+00:00', 'peerAdditionalBudgetBytes': 1677721600, 'peerAdditionalRAMBytes': 1744830464, 'additionalRAMBreakdown': {'ordinary': 536870912, 'extraOperatingReserveBeyondOriginal2GiB': 536870912, 'GaugeClassifierConservative': 134217728, 'mountedArchiveConservativeReservationNotClaimedEntered': 536870912, 'GaugeBuildAfterAuthenticPhysicalReturn': 0, 'AppleQueue03StageAfterFullReturn': 0}, 'additionalDiskBreakdown': {'ordinary': 536870912, 'GaugeClassifierConservative': 67108864, 'mountedArchiveConservativeReservationNotClaimedEntered': 1073741824}, 'ownedFivePinCacheReadOnlyConfirmed': True, 'ownedFivePinCacheReceiptReference': '/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-cache-source-restore-1102-01/IMPORT-RESULT.json SHA875463909d932bc1df7e15c279f15d3aa208e498a599fe82a473a722b3e96ac9; full external closure3138b57c8637be532a08d8e7075d9dcde92dc9ed10abfba80ec3d3c732db316e', 'restoredDonorResultSHA256': '875463909d932bc1df7e15c279f15d3aa208e498a599fe82a473a722b3e96ac9', 'restoredDonorExternalClosureSHA256': '3138b57c8637be532a08d8e7075d9dcde92dc9ed10abfba80ec3d3c732db316e', 'appleStagePhysicalSHA256': '33a9d62b7c67e05333b7c0b3170412d8eefe14ed96f7acae378592465a9b4184', 'gaugePhysicalClosureSHA256': '31c6141ddc914a3539a06ccca375e6b2c97235914b008683b7b7ba8de41b6587', 'ownNewDiskBytes': 268435456, 'ownRAMBytes': 536870912, 'wholeSeconds': 120, 'closureSeconds': 20, 'automaticSuccessor': False}
BASE=pathlib.Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd")
DONOR=pathlib.Path("/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd/source")
CACHE=pathlib.Path("/Users/m1/caches/managed/sources/8e53126f8ff60a0ba4da64cf")
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert os.getuid()==0 and socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04"
deadline=datetime.datetime.fromisoformat(AD["absoluteDeadlineUTC"]).timestamp()
def run(args,limit=5,allowed=(0,)):
 remain=deadline-time.time()-20
 assert remain>0
 p=subprocess.run(args,text=True,capture_output=True,timeout=min(limit,remain))
 assert p.returncode in allowed,(args[0],p.returncode,p.stderr[-300:])
 return p.stdout.strip()
assert not os.path.lexists(BASE)
for p in [BASE.parent,DONOR,DONOR/".git",CACHE]:
 assert p.is_dir() and not p.is_symlink() and p.stat().st_uid==501,str(p)
for p in BASE.parent.parents:
 assert not p.is_symlink(),str(p)
assert not (DONOR/".git/objects/info/alternates").exists()
for p in [DONOR/".git/index.lock",DONOR/".git/config.lock",DONOR/".git/packed-refs.lock"]:
 assert not os.path.lexists(p),str(p)
G=["/usr/bin/sudo","-n","-H","-u","m1","/usr/bin/env","GIT_OPTIONAL_LOCKS=0","/usr/bin/git"]
assert run(G+["-C",str(DONOR),"rev-parse","HEAD"])=="6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9"
assert not run(G+["-C",str(DONOR),"status","--porcelain","--untracked-files=no"])
lease_matches=[]
lease_root=pathlib.Path("/Users/m1/.local/state/mac-storage/leases")
lease_paths=list(lease_root.glob("*.json"));assert len(lease_paths)<2048
for p in lease_paths:
 assert p.stat().st_size<1048576
 j=json.loads(p.read_bytes())
 if j.get("workspace")==str(DONOR) or j.get("sources")==str(CACHE):
  lease_matches.append({"path":str(p),"state":j.get("state"),"finished":j.get("finished"),"pid":j.get("pid"),"workspace":j.get("workspace"),"sources":j.get("sources")})
  assert j.get("state")=="finished" and j.get("finished"),"A donor managed writer is not terminal"
for p in (CACHE/"checkouts").glob("*/.git/index.lock"):
 assert not os.path.lexists(p),"Donor checkout is locked"
live={}
for name in ["xcodebuild","swift-frontend","clang"]:
 out=run(["/usr/bin/pgrep","-x",name],3,(0,1))
 if out:live[name]=out.splitlines()
assert not live,("New compiler producer requires root join",live)
closure=pathlib.Path("/Users/m1/builds/hanlin-ipad-window-mode-f0c3921f/local-gauge-default-label-phased-2294-20261211-f0c3921f-attempt02/proof/attempt02/PHYSICAL-CLOSURE-B01.json")
assert sha(closure)==AD["gaugePhysicalClosureSHA256"]
helper=pathlib.Path("/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd/archive-source-01/finite_observer.py")
assert sha(helper)=="6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
spec=importlib.util.spec_from_file_location("finite_observer_existing",helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
memory=mod.memory_observation(time.monotonic()+6)
total=int(run(["/usr/sbin/sysctl","-n","hw.memsize"],3))
free=shutil.disk_usage(BASE.parent).free
required_disk=268435456+4294967296+AD["peerAdditionalBudgetBytes"]
required_ram=536870912+2147483648+AD["peerAdditionalRAMBytes"]
assert memory["available"] and memory["pressure"]<4
assert free>=required_disk and total*memory["freePercent"]/100>=required_ram,("Current allocation does not fit",free,required_disk,memory,required_ram)
ready={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"receiverPID":os.getpid(),"receiverPGID":os.getpgrp(),"host":socket.gethostname(),"uid":os.getuid(),"freeBytes":free,"requiredDiskBytes":required_disk,"memory":memory,"requiredRAMBytes":required_ram,"donorManagedLeases":lease_matches,"newCompilers":live,"gaugePhysicalSHA256":sha(closure),"phase":"FRESH_FIT_READY_FOR_EXACT_TRANSFER","filesWritten":0}
print(json.dumps(ready),flush=True)
raw=sys.stdin.buffer.read(14000001);assert len(raw)<=14000000
packet=json.loads(raw);assert packet["admission"]==AD
expected={'control-source-01/source_stage_1102.py': 'bb4c96644051c3ba0d6f9e3e4921291ff2909018ee5ee56014d4175d1b9453a6', 'control-source-01/small_phase_launcher.py': '6c01e3a3fc277f2fe84338eed6dc14617287f21ad7daf34845cec0ac8e0ee4e4', 'control-source-01/finite_observer.py': '6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0', 'control-source-01/PLAN.source-stage.prepared.json': 'daaa79832694cd45de2bd9f92bcd44870a624153e28f47d5e2f388133ed1c313', 'inputs/SOURCE-57f8ff69.json': '731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007', 'inputs/objects-57f8ff69-after-6f7646b1.bundle': 'ae5a5254c101ff7ef05d1828ac05f3e08e704265011a30e4d56bae8392c0948a'}
assert set(packet["files"])==set(expected)
decoded={}
for rel,row in packet["files"].items():
 assert row["sha256"]==expected[rel]
 b=base64.b64decode(row["data"],validate=True)
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 decoded[rel]=b
assert sum(map(len,decoded.values()))==9118397
assert deadline-time.time()>35
BASE.mkdir(mode=0o755);os.chown(BASE,501,20)
for name in ["control-source-01","inputs","transport-source-01"]:
 p=BASE/name;p.mkdir(mode=0o755);os.chown(p,501,20)
for rel,b in decoded.items():
 p=BASE/rel
 with p.open("xb") as f:f.write(b)
 os.chmod(p,0o644);os.chown(p,501,20)
 assert sha(p)==expected[rel]
a=BASE/"control-source-01/ADMISSION.source-stage.actual.json"
a.write_text(json.dumps(AD,indent=2)+"\n");os.chown(a,501,20);os.chmod(a,0o644)
entry=BASE/"transport-source-01/ENTRY.json"
entry.write_text(json.dumps({**ready,"transportCompletedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"members":{r:{"bytes":len(b),"sha256":expected[r]} for r,b in decoded.items()},"admissionSHA256":sha(a)},indent=2)+"\n")
os.chown(entry,501,20)
launcher=BASE/"control-source-01/small_phase_launcher.py"
print(json.dumps({"transport":"PASS_BYTES_AND_UID","entryPath":str(entry),"entrySHA256":sha(entry),"launcherPID":os.getpid(),"deadlineUTC":AD["absoluteDeadlineUTC"]}),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3",str(launcher),str(BASE/"control-source-01/PLAN.source-stage.prepared.json"),str(a)])
