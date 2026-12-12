import datetime,hashlib,json,os,pathlib,subprocess,time
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/pdf02-desktop-visibility-02")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert h(E/"RESULT.json")=="ff5d3890b4d5bbe407b696a221891e6b3054e62616583889d092305759e33d0c"
assert h(E/"CLOSURE.json")=="c4364864a9f0b88e75226eec261d0575d6e580893b8058cfa69dbbda562740bc"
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
out={"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"FULL_RETURN","priorClosureSHA256":h(E/"CLOSURE.json"),"resultSHA256":h(E/"RESULT.json"),"providerNaturalExit":0,"recordedPIDs":sorted(pids),"recordedPGIDs":sorted(groups),"samples":samples,"observerPID":os.getpid(),"observerPGID":os.getpgrp(),"observerHelpers":children,"captureCount":1,"inputCount":0,"noAppLaunch":True,"noTCCRequest":True,"remainingScopeAfterProviderReturn":0,"observerNaturalExitRequired":True}
p=E/"PHYSICAL-CLOSURE.json"
with p.open("x")as f:json.dump(out,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
print(json.dumps({"physical":out,"path":str(p),"sha256":h(p)}))
