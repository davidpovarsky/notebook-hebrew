import datetime,hashlib,json,os,pathlib,re,socket,subprocess,sys
sys.dont_write_bytecode=True
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-01")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-12T01:01:18.055669+00:00')
assert h(E/"FILE-STAGE-RESULT.json")=="9498c21e639c9c3c4e77e4b341f6cbea3406dca95ccb8b7374e3a8102778bee8"
assert h(E/"FILE-STAGE-PHYSICAL-CLOSURE.json")=="7431df3efa02ee098682a5dc75601a8d3716edfd05cc2b8f2ac901ed41fe4b93"
assert h(E/"RUNNER.py")=="9c8c36f70bec9821508adae2f7ea4a3169046d7a9b72a999d63b8927ebe769b1"
assert h(E/"UI-PLAN.json")=="21c4eb8da0635521707841788ad54f43ceaa8dc0ad7389222d95da633b61aae1"
plan=json.loads((E/"UI-PLAN.json").read_text())
prior=E.parent/"qa-s07-outbound-claim-recovery-04b"
for n,hsh in [("PHYSICAL-EXTERNAL-SUPPLEMENT.json","1adef141999276d49396ed9a7a8de785c71c7164b6d68b033f0d0648bd47136c"),("LOCKED-OUTGOING-RECOVERY.json","3b730068513772b18332352c9766b23fac74953ef369c84b70deb36e302db8ee")]:assert h(prior/n)==hsh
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
peerRAM=1073741824;peerNEW=805306368
assert pressure==1 and free>=4294967296+peerNEW+134217728 and total*pct//100>=2684354560+peerRAM+1073741824
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-12T01:01:18.055669+00:00')
ad=json.loads("{\"phase\":\"qa-managed-notes-pdf-open-1102-01\",\"authorizedByRoot\":true,\"atUTC\":null,\"rootConversation\":\"conv-3ffe18bd91cf4ed6903e9176b701739a\",\"exclusiveNativeGUI\":true,\"maxSeconds\":300,\"ownMaxRSSBytes\":1073741824,\"ownMaxNewDiskBytes\":134217728,\"osDiskReserveBytes\":4294967296,\"osRAMReserveBytes\":2684354560,\"peerFutureRAMBytes\":1073741824,\"peerFutureNewDiskBytes\":805306368,\"peerScopes\":[{\"owner\":\"ordinary\",\"RAMBytes\":536870912,\"NEWBytes\":536870912},{\"owner\":\"conservative InspectorC19 source\",\"RAMBytes\":536870912,\"NEWBytes\":268435456}],\"planSHA256\":\"21c4eb8da0635521707841788ad54f43ceaa8dc0ad7389222d95da633b61aae1\",\"runnerSHA256\":\"9c8c36f70bec9821508adae2f7ea4a3169046d7a9b72a999d63b8927ebe769b1\",\"latestAppleLockedSHA256\":\"3b730068513772b18332352c9766b23fac74953ef369c84b70deb36e302db8ee\",\"latestAppleFullSHA256\":\"1adef141999276d49396ed9a7a8de785c71c7164b6d68b033f0d0648bd47136c\",\"rootGrant\":\"b02c18b65da98c38da3dc1a70bca4d6bfbedc1ee09687605072ee7a320cada49 issued2026-12-12T00:58:18.055669Z, startBy01:01:18.055669Z, outerlatest01:06:18.055669Z\",\"freshOuterCapacity\":null,\"stageResultSHA256\":\"9498c21e639c9c3c4e77e4b341f6cbea3406dca95ccb8b7374e3a8102778bee8\",\"stagePhysicalSHA256\":\"7431df3efa02ee098682a5dc75601a8d3716edfd05cc2b8f2ac901ed41fe4b93\",\"noAutomaticSuccessor\":true}")
ad.update(atUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),entryControllerPID=os.getpid(),entryControllerPGID=os.getpgrp(),freshOuterCapacity={'freeDiskBytes':free,'estimatedFreeRAMBytes':total*pct//100,'pressure':pressure,'producerRows':rows})
with (E/"PHASE-ADMISSION.json").open("x") as f:json.dump(ad,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(E/"PHASE-ADMISSION.json",501,20)
print(json.dumps({"actualPDFEntry":ad["atUTC"],"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"admissionSHA256":h(E/"PHASE-ADMISSION.json"),"plannedWholeSeconds":300}),flush=True)
p=E/"RUNNER.py"
exec(compile(p.read_text(),str(p),"exec"),{"__name__":"__main__","__file__":str(p)})
