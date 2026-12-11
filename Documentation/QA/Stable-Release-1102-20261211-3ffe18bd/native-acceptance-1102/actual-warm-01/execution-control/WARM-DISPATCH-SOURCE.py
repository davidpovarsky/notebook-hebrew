import datetime,hashlib,json,os,pathlib,re,socket,subprocess,sys
sys.dont_write_bytecode=True
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-warm-01")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime(2026,12,11,22,25,tzinfo=datetime.timezone.utc)
assert h(E/"FILE-STAGE-RESULT.json")=="b6338e3e4bb7bb78be5aac9a9d573a6b7d731009a793b0f6b16e1e72948170f0"
assert h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json")=="859e4367efd6c4b871f907b4c0ee089036857965d94f0dbb9cc4ae06f8d5d919"
assert h(E/"RUNNER.py")=="eca36556a9a9c38029aa6f04114d4448723266782d967618c3499dac85c4ca11"
assert h(E/"UI-PLAN.json")=="aefdb69e0ddb5566af5f2c44e509f9603f56d7e375f88d95e8ac1519ec5de76f"
p=pathlib.Path("/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/native-uikit4-diagnostic-build-01/PHYSICAL-CLOSURE.json")
assert h(p)=="d86f8b36bc1e23ef2e72a9db998aa242c2b6b88c4cd9e9fb1192407ac23ec1e7"
def q(a):return subprocess.check_output(a,text=True,timeout=4)
rows=[]
for line in q(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
 s=line.strip().split(None,4)
 if len(s)==5 and any(k in s[4].lower() for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(s)
assert not rows,{"unexpectedActualProducerRows":rows}
pct=int(re.search(r"free percentage:\s*(\d+)%",q(["/usr/bin/memory_pressure","-Q"])).group(1));total=int(q(["/usr/sbin/sysctl","-n","hw.memsize"]))
free=int(q(["/bin/df","-k","/System/Volumes/Data"]).splitlines()[-1].split()[3])*1024;pressure=int(q(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
peerRAM=536870912+2147483648+268435456;peerNEW=536870912+268435456+16777216
assert pressure==1 and free>=4294967296+peerNEW+134217728 and total*pct//100>=2684354560+peerRAM+1073741824
ad={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":E.name,"authorizedByRoot":True,"rootConversation":"conv-3ffe18bd91cf4ed6903e9176b701739a","exclusiveNativeGUI":True,"maxSeconds":300,"ownMaxRSSBytes":1073741824,"ownMaxNewDiskBytes":134217728,"osDiskReserveBytes":4294967296,"osRAMReserveBytes":2684354560,"peerFutureRAMBytes":peerRAM,"peerFutureNewDiskBytes":peerNEW,"peerScopes":[{"owner":"ordinary","RAMBytes":536870912,"NEWBytes":536870912},{"owner":"announced Inspector consumerresolve03","RAMBytes":2147483648,"NEWBytes":268435456,"classification":"conservative announced forecast; no actual entry claimed"},{"owner":"announced editor source stage","RAMBytes":268435456,"NEWBytes":16777216,"classification":"conservative announced forecast; no actual entry claimed"}],"planSHA256":h(E/"UI-PLAN.json"),"runnerSHA256":h(E/"RUNNER.py"),"rootGrant":"Root separate stage and ONE warm authorization; stage by22:20UTC, warm by22:25UTC; no cold","stageResultSHA256":h(E/"FILE-STAGE-RESULT.json"),"stagePhysicalSHA256":h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json"),"UIKitFullSHA256":h(p),"productTransferMac1NeverSpawned":True,"productTransferActualScopeReturn":"e1f89ae3 owner-attested22:14:37; exporter0","latestAppleLockedSHA256":"270bf11d59bebcea3c4fd6f280674714038f3fdd4939138723ff24106ea54524","latestAppleFullSHA256":"5bb632f1bcde68a6f0a67846a1516981356999ae53d81ef066850048704f03a4","freshOuterCapacity":{"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"freeDiskBytes":free,"estimatedFreeRAMBytes":total*pct//100,"pressure":pressure,"producerRows":rows},"entryControllerPID":os.getpid(),"entryControllerPGID":os.getpgrp(),"noColdSuccessor":True}
with (E/"PHASE-ADMISSION.json").open("x") as f:json.dump(ad,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(E/"PHASE-ADMISSION.json",501,20)
print(json.dumps({"actualWarmEntry":ad["atUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"admissionSHA256":h(E/"PHASE-ADMISSION.json"),"plannedWholeSeconds":300}),flush=True)
p=E/"RUNNER.py"
exec(compile(p.read_text(),str(p),"exec"),{"__name__":"__main__","__file__":str(p)})
