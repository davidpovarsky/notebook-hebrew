import datetime,hashlib,json,os,pathlib,re,socket,subprocess,sys
sys.dont_write_bytecode=True
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-12T01:29:27.316886+00:00')
assert h(E/"FILE-STAGE-RESULT.json")=="2e492e83b8b0ab9601b3a064d919a9e7870b7f9b53a6540bdad1b67288018cc1"
assert h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json")=="38c0dc013faf443d6ae2b39fbd929b27be63d972b45ee457c46467f2d6b58b8f"
assert h(E/"RUNNER.py")=="2571065f795dd18c757dff4ff67373b4816d329c588f48cafa0032161a00416f"
assert h(E/"UI-PLAN.json")=="100593a660a95cbc01ec9bb4840fe2cc099564c2ad67f70db1bb77638d09da0b"
plan=json.loads((E/"UI-PLAN.json").read_text())
prior=E.parent/"qa-managed-notes-pdf-open-1102-01"
for n,hsh in [["PHYSICAL-CLOSURE.json","7b18e426f0bcb66dc47cc7716d7a393e7670b92d64c861463e3dddd2a8d8e548"],["LOCKED-AFTER-PHYSICAL.json","99e6e2ed5a8c48836467056fec2b91ee14b1b83447b3b8049041e1f50239fca6"]]:assert h(prior/n)==hsh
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
peerRAM=1342177280;peerNEW=873463808
assert pressure==1 and free>=4294967296+peerNEW+134217728 and total*pct//100>=2684354560+peerRAM+1073741824
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-12T01:29:27.316886+00:00')
ad=json.loads("{\"phase\":\"qa-managed-notes-pdf-open-1102-02\",\"authorizedByRoot\":true,\"atUTC\":null,\"rootConversation\":\"conv-3ffe18bd91cf4ed6903e9176b701739a\",\"exclusiveNativeGUI\":true,\"maxSeconds\":300,\"ownMaxRSSBytes\":1073741824,\"ownMaxNewDiskBytes\":134217728,\"osDiskReserveBytes\":4294967296,\"osRAMReserveBytes\":2684354560,\"peerFutureRAMBytes\":1342177280,\"peerFutureNewDiskBytes\":873463808,\"peerScopes\":[{\"owner\":\"ordinary\",\"RAMBytes\":536870912,\"NEWBytes\":536870912},{\"owner\":\"UIKit original PUT/freshGET after PACKFULL5e5f\",\"RAMBytes\":536870912,\"NEWBytes\":335544320},{\"owner\":\"native exact Intermediates metadata conservative\",\"RAMBytes\":268435456,\"NEWBytes\":1048576}],\"planSHA256\":\"100593a660a95cbc01ec9bb4840fe2cc099564c2ad67f70db1bb77638d09da0b\",\"runnerSHA256\":\"2571065f795dd18c757dff4ff67373b4816d329c588f48cafa0032161a00416f\",\"latestAppleLockedSHA256\":\"99e6e2ed5a8c48836467056fec2b91ee14b1b83447b3b8049041e1f50239fca6\",\"latestAppleFullSHA256\":\"7b18e426f0bcb66dc47cc7716d7a393e7670b92d64c861463e3dddd2a8d8e548\",\"rootGrant\":\"a613caa66bfe4e02efe6757f0f17348175e21ea9f9b137f5de3c7120f7d0e4de issued2026-12-12T01:25:27.316886+00:00, startBy2026-12-12T01:29:27.316886+00:00, outerlatest2026-12-12T01:34:27.316886+00:00\",\"freshOuterCapacity\":null,\"stageResultSHA256\":\"2e492e83b8b0ab9601b3a064d919a9e7870b7f9b53a6540bdad1b67288018cc1\",\"stagePhysicalSHA256\":\"38c0dc013faf443d6ae2b39fbd929b27be63d972b45ee457c46467f2d6b58b8f\",\"noAutomaticSuccessor\":true}")
ad.update(atUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),entryControllerPID=os.getpid(),entryControllerPGID=os.getpgrp(),freshOuterCapacity={'freeDiskBytes':free,'estimatedFreeRAMBytes':total*pct//100,'pressure':pressure,'producerRows':rows})
with (E/"PHASE-ADMISSION.json").open("x") as f:json.dump(ad,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(E/"PHASE-ADMISSION.json",501,20)
print(json.dumps({"actualPDFEntry":ad["atUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"admissionSHA256":h(E/"PHASE-ADMISSION.json"),"plannedWholeSeconds":300}),flush=True)
p=E/"RUNNER.py"
exec(compile(p.read_text(),str(p),"exec"),{"__name__":"__main__","__file__":str(p)})
