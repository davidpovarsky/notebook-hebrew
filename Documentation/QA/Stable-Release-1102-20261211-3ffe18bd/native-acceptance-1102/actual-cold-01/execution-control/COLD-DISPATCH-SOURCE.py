import datetime,hashlib,json,os,pathlib,re,socket,subprocess,sys
sys.dont_write_bytecode=True
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime(2026,12,11,23,5,tzinfo=datetime.timezone.utc)
assert h(E/"FILE-STAGE-RESULT.json")=="ad93eb699aea61837ca2aee92f98aaa2e1ad25a3bb7e4a210782da5b086eb9be"
assert h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json")=="8563d5193f9813cbf904bcda17d55f5c6adec5dc2a5ab62f7e3baf74517b6c77"
assert h(E/"RUNNER.py")=="284aa19de51a773a558441ba6426135f48b043d280d09bed366aab7197372505"
assert h(E/"UI-PLAN.json")=="9274d81124caa496a0430e2704fa09c2675466f014dae52867b209017f18fb2b"
p=pathlib.Path("/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/native-uikit4-diagnostic-test-01/PHYSICAL-CLOSURE.json")
assert h(p)=="b3ace790a913ca480e6750dac0f57b555c8f1e9072508239eaa8c110cbc4ec56"
plan=json.loads((E/"UI-PLAN.json").read_text())
for k in ["phaseResult","physicalClosure","lockedPreservation"]:
    proof=plan["actualWarmPhysicalBeforeCold"][k]
    assert h(pathlib.Path(proof["path"]))==proof["sha256"],"Actual warm predecessor changed"
assert plan["rootGUIAdmitted"] is False and plan["actualAdmission"] is None
for name in ["PHASE-ADMISSION.json","LAUNCH-INTENT.json","LAUNCH-PROCESS.json","PHASE-RESULT.json"]:
    assert not (E/name).exists(),name
def q(a):return subprocess.check_output(a,text=True,timeout=4)
rows=[]
for line in q(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
 s=line.strip().split(None,4)
 if len(s)==5 and any(k in s[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(s)
assert not rows,{"unexpectedActualProducerRows":rows}
pct=int(re.search(r"free percentage:\s*(\d+)%",q(["/usr/bin/memory_pressure","-Q"])).group(1));total=int(q(["/usr/sbin/sysctl","-n","hw.memsize"]))
free=int(q(["/bin/df","-k","/System/Volumes/Data"]).splitlines()[-1].split()[3])*1024;pressure=int(q(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
peerRAM=536870912;peerNEW=536870912
assert pressure==1 and free>=4294967296+peerNEW+134217728 and total*pct//100>=2684354560+peerRAM+1073741824
ad={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":E.name,"authorizedByRoot":True,"rootConversation":"conv-3ffe18bd91cf4ed6903e9176b701739a","exclusiveNativeGUI":True,"maxSeconds":300,"ownMaxRSSBytes":1073741824,"ownMaxNewDiskBytes":134217728,"osDiskReserveBytes":4294967296,"osRAMReserveBytes":2684354560,"peerFutureRAMBytes":peerRAM,"peerFutureNewDiskBytes":peerNEW,"peerScopes":[{"owner":"ordinary","RAMBytes":536870912,"NEWBytes":536870912}],"planSHA256":h(E/"UI-PLAN.json"),"runnerSHA256":h(E/"RUNNER.py"),"rootGrant":"Root SOURCE GO coldffad2897/9274d811 and conditional ONE cold native grant, after genuine stage FULL and UIKit FULL, native start-by23:05UTC; no automatic successor","stageResultSHA256":h(E/"FILE-STAGE-RESULT.json"),"stagePhysicalSHA256":h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json"),"UIKitFullSHA256":h(p),"productTransferMac1NeverSpawned":True,"productTransferActualScopeReturn":"Transfer02 provider exit1 at22:58:09.724936; Mac1 exporter never entered; Mac2 FULL32235d039d933cb093667e2f659cd80e663edee4580dc44c193b79b652c89623; root authentic handback","latestAppleLockedSHA256":"270bf11d59bebcea3c4fd6f280674714038f3fdd4939138723ff24106ea54524","latestAppleFullSHA256":"5bb632f1bcde68a6f0a67846a1516981356999ae53d81ef066850048704f03a4","freshOuterCapacity":{"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"freeDiskBytes":free,"estimatedFreeRAMBytes":total*pct//100,"pressure":pressure,"producerRows":rows},"warmResultSHA256":"a9f146752d726e6cf793bb4e92b09c92afa0ee677817c61399c85c25a25c0362","warmFullSHA256":"accc8885ebecaf7f728145a1fcd3394bc52b7e6801b4c09942d24476a4fb770f","warmLockedSHA256":"6b965b8e1e01de87b56b92e9fcb587df075471314aa1ae945c8657ea3259ccc0","entryControllerPID":os.getpid(),"entryControllerPGID":os.getpgrp(),"noColdSuccessor":True}
with (E/"PHASE-ADMISSION.json").open("x") as f:json.dump(ad,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(E/"PHASE-ADMISSION.json",501,20)
print(json.dumps({"actualColdEntry":ad["atUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"admissionSHA256":h(E/"PHASE-ADMISSION.json"),"plannedWholeSeconds":300}),flush=True)
p=E/"RUNNER.py"
exec(compile(p.read_text(),str(p),"exec"),{"__name__":"__main__","__file__":str(p)})
