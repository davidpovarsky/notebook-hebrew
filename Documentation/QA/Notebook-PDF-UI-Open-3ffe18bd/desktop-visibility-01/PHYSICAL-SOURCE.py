import datetime,hashlib,json,os,pathlib,subprocess,time
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/pdf02-desktop-visibility-01")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert h(E/"RESULT.json")=="f1c2e9c56105006cccc1282f38c03cc996a644557c2cd27e0b38a07f370d2a36"
assert h(E/"CLOSURE.json")=="dd916247a4cd2eb29f5e86372b04375979f160f57e157bc5ea7468317081dd71"
c=json.loads((E/"CLOSURE.json").read_text())
pids=set(c["recordedChildPIDs"]+[c["controllerPID"]]);groups=set(c["recordedChildPGIDs"]+[c["controllerPGID"]])
for r in c["children"]:pids.add(r["pid"]);groups.add(r["pgid"])
samples=[];children=[]
for i in range(2):
 p=subprocess.Popen(["/bin/ps","-axo","pid=,pgid="],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);pg=os.getpgid(p.pid);o,e=p.communicate(timeout=2);assert p.returncode==0
 children.append({"pid":p.pid,"pgid":pg,"exit":p.returncode})
 rows=[tuple(map(int,s.split()))for s in o.decode().splitlines()if len(s.split())==2]
 x={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"remainingPIDs":sorted(set(p for p,g in rows)&pids),"remainingPGIDs":sorted(set(g for p,g in rows)&groups)}
 samples.append(x);assert not x["remainingPIDs"]and not x["remainingPGIDs"]
 if i==0:time.sleep(.6)
out={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"FULL_RETURN","priorClosureSHA256":h(E/"CLOSURE.json"),"resultSHA256":h(E/"RESULT.json"),"providerNaturalExit":0,"recordedPIDs":sorted(pids),"recordedPGIDs":sorted(groups),"samples":samples,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerHelpers":children,"captureCount":0,"inputCount":0,"noAppLaunch":True,"noTCCRequest":True,"remainingScopeAfterProviderReturn":0,"observerNaturalExitRequired":True}
p=E/"PHYSICAL-CLOSURE.json"
with p.open("x")as f:json.dump(out,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"physical":out,"path":str(p),"sha256":h(p)}))
