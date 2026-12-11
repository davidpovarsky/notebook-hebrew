from pathlib import Path
import json,hashlib,os,subprocess,time,datetime,fcntl,re
R=Path("/Users/m1/builds/notebook-editor-checkpoint-5d1c1ec6");E=R/"same-document-reload5-01";S=R/"source";D=Path("/Users/m1/caches/managed/derived/fadb149066d08aeb65eafe33")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
assert sha(E/"RESULT.json")=="9d7903b397c4d6898fc8344f69042c1ba2cb41b5fc033d1beab85bd603c7289e"
result=json.loads((E/"RESULT.json").read_text());dispatch=json.loads((E/"DISPATCH.json").read_text())
assert result["outcome"]=="PASSED" and result["nativeExitCode"]==0 and result["testCountPassed"]==5 and not result["missingOrFailed"] and not result["unexpectedCases"] and not result["sourceMismatches"]
assert all(x==["passed"]for x in result["caseResults"].values()) and len(result["caseResults"])==5
pids={dispatch["actualPID"]}|{x["pid"]for x in result["commands"]}
groups={x["processGroup"]for x in result["commands"]}
if dispatch["actualPGID"]>1:groups.add(dispatch["actualPGID"])
assert pids=={57688,57699,58240,58277} and groups==pids
samples=[]
for i in range(2):
 out=subprocess.check_output(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],text=True,timeout=8)
 rows=[x.split(None,3)for x in out.splitlines()if len(x.split(None,3))==4]
 alive=[x for x in rows if int(x[0])in pids or int(x[2])in groups]
 own=[x for x in rows if x[3].startswith(str(D)+"/")or x[3].startswith(str(S)+"/")]
 assert not alive and not own,(alive,own)
 samples.append({"at":utc(),"knownPIDs":{str(p):False for p in sorted(pids)},"knownPGs":{str(p):False for p in sorted(groups)},"ownDerivedExecutables":[]})
 if i==0:time.sleep(1)
locks=[]
for p in [R/".workspace.lock",E/".run.lock",D/".lock"]:
 f=p.open("a");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
manifest=json.loads((E/"SOURCE.json").read_text())
bad=[r["path"]for r in manifest["files"]if not(S/r["path"]).is_file()or sha(S/r["path"])!=r["sha256"]or((S/r["path"]).stat().st_mode&0o777)!=int(r["mode"],8)]
assert not bad and len(manifest["files"])==420
dependencies=json.loads((E/"DEPENDENCIES.json").read_text())
pins=json.loads((S/"Packages/NotebookKit/Package.resolved").read_text())["pins"]
assert {x["revision"]for x in dependencies}=={p["state"]["revision"]for p in pins}and all(not x["status"]for x in dependencies)
label=dispatch["label"];q=subprocess.run(["/bin/launchctl","print","gui/501/"+label],capture_output=True,text=True,timeout=8)
assert q.returncode==0 and not re.search(r"\bpid = \d+",q.stdout),q.stdout
assert re.search(r"last exit code = 0\b",q.stdout),q.stdout
b=subprocess.run(["/bin/launchctl","bootout","gui/501/"+label],capture_output=True,text=True,timeout=8);assert b.returncode==0,b.stderr
check=subprocess.run(["/bin/launchctl","print","gui/501/"+label],capture_output=True,text=True,timeout=5);assert check.returncode!=0
v=os.statvfs("/System/Volumes/Data")
r={"at":utc(),"outcome":"CLOSED","sourceSHA":manifest["sourceSHA"],"runnerResultSHA256":sha(E/"RESULT.json"),"nativeLogSHA256":sha(E/"native.log"),"actualNativePassed":5,"actualNativeFailed":0,"actualNativeSkipped":0,"knownPIDs":sorted(pids),"knownGroups":sorted(groups),"snapshots":samples,"ownedActiveProcesses":[],"locks":[{"path":str(f.name),"state":"FREE"}for f in locks],"aquaJob":{"label":label,"state":"removed after natural exit","lastExitCode":0,"bootoutExit":b.returncode},"sourceFileCount":420,"sourceMismatches":[],"dependenciesSHA256":sha(E/"DEPENDENCIES.json"),"nativeSimulatorBooted":False,"desktopInputHeld":False,"returnedForecast":{"newDiskGiB":1,"ramGiB":3},"noSignalsSent":True,"noAutomaticSuccessor":True,"freeBytesAfter":v.f_bavail*v.f_frsize,"scope":"Exactly five new AppKit reload cases on2a3; prior five and PDF4 were not rerun."}
p=E/"PHYSICAL-CLOSURE.json";assert not p.exists();p.write_text(json.dumps(r,indent=2)+"\n");(E/"PHYSICAL-CLOSURE-CONTROL.py").write_bytes(Path(__file__).read_bytes())
for f in reversed(locks):f.close()
print(json.dumps({"path":str(p),"sha256":sha(p),"at":r["at"],"actualNativePassed":5,"knownPIDs":r["knownPIDs"],"knownGroups":r["knownGroups"],"sourceFileCount":420,"sourceMismatches":[],"returnedForecast":r["returnedForecast"],"freeBytesAfter":r["freeBytesAfter"]}))
