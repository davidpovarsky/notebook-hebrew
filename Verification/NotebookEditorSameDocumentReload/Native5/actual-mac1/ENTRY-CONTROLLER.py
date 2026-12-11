from pathlib import Path
import os,json,hashlib,fcntl,subprocess,time,datetime,re
R=Path("/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6");E=R/"same-document-reload5-01";S=R/"source";D=Path("/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def command(c,t=8):
 p=subprocess.run(c,capture_output=True,text=True,timeout=t)
 if p.returncode:raise RuntimeError((c,p.returncode,p.stderr[-500:]))
 return p.stdout
assert os.getuid()==501 and not(E/"DISPATCH.json").exists()and not(E/"RESULT.json").exists()
assert sha(E/"runner.py")=="99e7bab4efe31bdc2f1ee928a2778b1f16551a0ed68214d193b4d5d04d5a982f"
assert sha(E/"SOURCE.json")=="c533b1c523cf8e2ec1e927dd20012e2936bc7bdb6042016a3f05c3847822d297"
assert sha(E/"storage-plan.json")=="3e43c2a7a0f30ee204c458e658528213fb420bee5aca48651922e23b852c181b"
assert sha(E/"submit_gui_job.py")=="14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca"
assert sha(E/"STAGING-PHYSICAL-CLOSURE.json")=="fd5becb050ede726ebfe4e470c278f9bc55d55a7f5845be57d5daa330458c331"
locks=[]
for p in [R/".workspace.lock",E/".run.lock",D/".lock"]:
 f=p.open("a");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
manifest=json.loads((E/"SOURCE.json").read_text());assert manifest["sourceSHA"]=="2a3ad789e022124a1b7ff75d588f42dbda95638d" and len(manifest["files"])==420 and len(manifest["testNames"])==5
bad=[x["path"] for x in manifest["files"] if not(S/x["path"]).is_file()or sha(S/x["path"])!=x["sha256"]or((S/x["path"]).stat().st_mode&0o777)!=int(x["mode"],8)]
assert not bad,bad
census=command(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="])
rows=[line.split(None,3)for line in census.splitlines()if len(line.split(None,3))==4]
heavy=[x for x in rows if Path(x[3]).name in {"xcodebuild","swift-test","swift-frontend","swiftc","clang","xctest","osascript"}]
owned=[x for x in rows if x[3].startswith(str(D)+"/")or x[3].startswith(str(S)+"/")]
assert not heavy and not owned,{"actualUnjoinedCompilerOrAutomation":heavy,"ownedSourceExecutables":owned}
v=os.statvfs("/System/Volumes/Data");free=v.f_bavail*v.f_frsize
pressure=int(command(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]).strip())
ram=int(command(["/usr/sbin/sysctl","-n","hw.memsize"]).strip())
report=command(["/usr/bin/memory_pressure"])
pct=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",report).group(1));available=ram*pct//100
GIB=1024**3
ownNew=GIB;peerNew=int((.5+.03125+.015625)*GIB);osDisk=4*GIB
ownRAM=3*GIB;peerRAM=int((.5+.25+.125)*GIB);osRAM=int(2.5*GIB)
assert free>ownNew+peerNew+osDisk and available>ownRAM+peerRAM+osRAM and pressure<4,{"free":free,"available":available,"pressure":pressure,"diskNeed":ownNew+peerNew+osDisk,"RAMNeed":ownRAM+peerRAM+osRAM}
now=datetime.datetime.now(datetime.timezone.utc);deadline=now+datetime.timedelta(seconds=1440)
allocation={"schema":1,"at":now.isoformat(),"coordinatedAtEpoch":time.time(),"ownerAgentID":"agent-be124d18093f4c47ba0bcb1781de807a","conversationID":"conv-5d1c1ec613fe40c59493eafc1452cfdb","sourceSHA":manifest["sourceSHA"],"operationalSourceCommit":"16ac7533998f0ed223e021ea21adbcbc97ab332f","ownIncrementalBytes":858993459,"ownTransientBytes":214748365,"peerRemainingBytes":peerNew,"operatingSystemMarginBytes":osDisk,"estimatedOwnRAMBytes":ownRAM,"peerRemainingRAMBytes":peerRAM,"operatingSystemRAMMarginBytes":osRAM,"parallelism":2,"freeBytesAtAdmission":free,"availableBytesAtAdmission":available,"availablePercentAtAdmission":pct,"memoryPressureAtAdmission":pressure,"maximumWholeSeconds":1440,"wholeDeadline":deadline.isoformat(),"peerJoin":"Root explicitly assigns original warm AppKit5 next compiler/test; Inspector source02 full0912169c and source-stage fd5 returned, cold resolver unentered/yields. UI/root Mac0. P2 latest467e has no actual stable compiler or GUI entry report; .25RAM/32MiB potential GUI metadata and .125RAM/16MiB diagnostic conservatively included, plus ordinary.5/.5. Finite foreground notice14788 sent; genuine already-entered automation refused by same-script process guard. No claimed P2 ACK or shared write.","foregroundCoordination":{"latestOwnerMessage":"msg-467e29447ce84e049ae812ccee118b39","entryNotice":"msg-14788e8b77c648be95c9fbc9bc3b567d","rootAssignedPriority":True,"noUnjoinedActualCompilerOrOsascript":True,"noConcurrentShortcutsInputRequested":True},"stageClosureSHA256":"fd5becb050ede726ebfe4e470c278f9bc55d55a7f5845be57d5daa330458c331","independentSourceReviewSHA256":"8a0615fedd0dc09121225805d1b0b14638607d2abe891751bbdd95812f7b7d31","currentWarmDerivedAllocatedBytes":1205272576,"warmIncrementalForecastGiB":1,"forecastIsNotMeasuredPeak":True,"scope":"Original AppKit presentation-retirement fixture, five new reload cases only; no simulator/resolver, oldfive/PDF4 excluded."}
(E/"EXECUTION-ALLOCATION.json").write_text(json.dumps(allocation,indent=2)+"\n")
(E/"ENTRY-CONTROLLER.py").write_bytes(Path(__file__).read_bytes())
name="editor-same-document-reload5-2a3-20261211-1752"
label="com.notebook.qa.1e6."+name
probe=subprocess.run(["/bin/launchctl","print","gui/501/"+label],capture_output=True,text=True,timeout=5);assert probe.returncode!=0
for f in reversed(locks):f.close()
cmd=["/usr/bin/python3",str(E/"submit_gui_job.py"),name,"/usr/bin/env","NOTEBOOK_SNAPSHOTS="+str(E/"snapshots"),"/usr/bin/python3",str(E/"runner.py")]
assert time.time()-allocation["coordinatedAtEpoch"]<120
p=subprocess.run(cmd,capture_output=True,text=True,timeout=15);assert p.returncode==0,(p.stdout,p.stderr)
actualLabel=p.stdout.strip();assert actualLabel==label
detail=command(["/bin/launchctl","print","gui/501/"+label])
match=re.search(r"\bpid = (\d+)",detail);pid=int(match.group(1))if match else None
pg=os.getpgid(pid)if pid else None
record={"at":utc(),"state":"DISPATCHED_ORIGINAL_APPKIT5","command":cmd,"returncode":p.returncode,"stdout":p.stdout,"stderr":p.stderr,"label":label,"actualPID":pid,"actualPGID":pg,"allocationSHA256":sha(E/"EXECUTION-ALLOCATION.json"),"expectedSourceSHA":manifest["sourceSHA"],"expectedRunnerSHA256":sha(E/"runner.py"),"wholeDeadline":deadline.isoformat(),"ownRAMGiB":3,"ownNEWGiB":1,"nativeTests":"PENDING","freeBytesAtAdmission":free,"availableRAMAtAdmission":available,"pressure":pressure}
(E/"DISPATCH.json").write_text(json.dumps(record,indent=2)+"\n");print(json.dumps(record))
