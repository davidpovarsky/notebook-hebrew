import os,pathlib,subprocess,json,time,datetime,shutil,hashlib,signal
ROOT=pathlib.Path(__file__).resolve().parent
UNIT="notebook-sdk8b-graph-daniel-3ebed39c-02.service"
CG=pathlib.Path("/sys/fs/cgroup/system.slice")/UNIT
GiB=1024**3
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,data):(ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
def identity(pid):
 try:
  raw=pathlib.Path("/proc")/str(pid)/"stat"
  s=raw.read_text(); tail=s[s.rfind(")")+2:].split()
  return {"pid":pid,"birth":tail[19],"pgrp":int(tail[2]),"session":int(tail[3]),"state":tail[0]}
 except (FileNotFoundError,ProcessLookupError):return None
def owned_pids():
 try:
  return sorted({int(p) for f in CG.rglob("cgroup.procs") for p in f.read_text().split()})
 except FileNotFoundError:return []
def allocated():
 total=0
 for base,dirs,files in os.walk(ROOT.parent):
  for name in files:
   try:total+=(pathlib.Path(base)/name).lstat().st_blocks*512
   except FileNotFoundError:pass
 return total
mem={}
for l in pathlib.Path("/proc/meminfo").read_text().splitlines():
 k,v=l.split(":",1)
 if k in ("MemTotal","MemAvailable"):mem[k]=int(v.split()[0])*1024
disk=shutil.disk_usage(ROOT).free
requirements={"ownRAM":int(1.5*GiB),"ownNEW":GiB,"OSRAM":2*GiB,"OSDisk":2*GiB,"peerTransitionRAM":int(.5*GiB),"peerTransitionNEW":128*1024**2}
entry={"utc":now(),"memory":mem,"diskFree":disk,"requirements":requirements,"controllerIdentity":identity(os.getpid()),"scope":"source-only exact8b fetch and unchanged generator/check; no native build/install"}
assert not (ROOT/"ENTRY.json").exists(),"phase already entered"
if mem["MemAvailable"]<4*GiB or disk<3*GiB+128*1024**2:
 save("NOT-ENTERED.json",{**entry,"reason":"fresh capacity below explicit finite plan"})
 print("NOT_ENTERED_CAPACITY");raise SystemExit(2)
assert not CG.exists(),"own unique unit already exists"
save("ENTRY.json",entry)
baseline=allocated()
cmd=["systemd-run","--quiet","--wait","--collect","--unit="+UNIT,"--property=User=999","--property=Group=999","--property=MemoryMax=1342177280","--property=MemorySwapMax=0","--property=TasksMax=96","--property=RuntimeMaxSec=300","--property=KillMode=control-group","--property=TimeoutStopSec=10","--property=WorkingDirectory="+str(ROOT),"--property=StandardOutput=append:"+str(ROOT/"unit-console.log"),"--property=StandardError=append:"+str(ROOT/"unit-console.log"),"/usr/bin/python3",str(ROOT/"worker.py")]
known={};maxdisk=0;maxmem=0;start=time.monotonic();reason=None
with (ROOT/"systemd.stdout").open("wb") as out,(ROOT/"systemd.stderr").open("wb") as err:
 p=subprocess.Popen(cmd,stdout=out,stderr=err)
 known[p.pid]=identity(p.pid)
 while p.poll() is None:
  for pid in owned_pids():
   v=identity(pid)
   if v:known[pid]=v
  growth=max(0,allocated()-baseline);maxdisk=max(maxdisk,growth)
  try:maxmem=max(maxmem,int((CG/"memory.current").read_text()))
  except FileNotFoundError:pass
  if growth>GiB or time.monotonic()-start>320:
   reason="OWNED_DISK_GROWTH_LIMIT" if growth>GiB else "OWNED_CONTROLLER_DEADLINE"
   subprocess.run(["systemctl","stop",UNIT],capture_output=True,timeout=20)
   break
  time.sleep(1)
 try:rc=p.wait(timeout=25)
 except subprocess.TimeoutExpired:
  reason=reason or "SYSTEMD_CLIENT_WAIT_TIMEOUT"
  rc=None
snapshots=[]
for n in range(2):
 unresolved=[]
 for pid,expected in known.items():
  if not expected:continue
  actual=identity(pid)
  if actual and actual["birth"]==expected["birth"]:unresolved.append(actual)
 remaining=owned_pids()
 snapshots.append({"utc":now(),"knownIdentitiesRemaining":unresolved,"cgroupExists":CG.exists(),"cgroupPIDs":remaining})
 if n==0:time.sleep(.3)
show=subprocess.run(["systemctl","show",UNIT,"--property=LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus"],capture_output=True,text=True,timeout=5)
closed=all(not s["knownIdentitiesRemaining"] and not s["cgroupPIDs"] and not s["cgroupExists"] for s in snapshots)
resultfile=ROOT/"evidence/RESULT.json"
result=json.loads(resultfile.read_text()) if resultfile.exists() else None
record={"endedAt":now(),"command":cmd,"systemdClientExit":rc,"stopReason":reason,"durationSeconds":time.monotonic()-start,"maxOwnedAllocatedGrowth":maxdisk,"maxUnitMemoryCurrent":maxmem,"knownIdentities":list(known.values()),"snapshots":snapshots,"unitShow":{"code":show.returncode,"stdout":show.stdout,"stderr":show.stderr},"physicallyClosed":closed,"futureOwnRAM":0 if closed else requirements["ownRAM"],"futureOwnNEW":0 if closed else requirements["ownNEW"],"originalResult":result,"retainedDataNotFreed":True}
save("PHYSICAL-CLOSURE.json",record)
print(json.dumps({k:v for k,v in record.items() if k not in ("knownIdentities","command")},ensure_ascii=False))
raise SystemExit(0 if rc==0 and reason is None and closed and result and result["status"]=="SOURCE_GENERATION_AND_ORIGINAL_CHECK_PASS" else 1)
