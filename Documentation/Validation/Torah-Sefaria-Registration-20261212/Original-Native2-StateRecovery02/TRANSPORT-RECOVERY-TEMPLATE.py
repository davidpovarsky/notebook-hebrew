from pathlib import Path
import datetime, hashlib, json, os, selectors, signal, subprocess, sys, time
C=Path("/mnt/development/projects/evidence/notebook-hanlin-appb318-5d1c1ec6/sefaria-original-search-01/original-session15-two-case-01-control")
O=C/"original-state-cache-recovery-02-control"
A=O/"actual-dispatch-01"
E="/Users/m1/builds/notebook-torah-final-010da439/sefaria2-original-state-cache-recovery-02"
EXPECTED='5b03e8c8fe802fc0453a1bf73441b48175c2df3ce20359af08c9a4a28905c145'
assert hashlib.sha256((O/"recover_original_state_and_checkouts.py").read_bytes()).hexdigest()==EXPECTED
A.mkdir(exist_ok=False)
started=time.time(); deadline=started+120
prefix=["sudo","-n","-u","d_povarsky","--"]
ssh=prefix+["ssh","-oBatchMode=yes","-oConnectTimeout=5","scaleway-mac"]
scp=prefix+["scp","-p","-oBatchMode=yes","-oConnectTimeout=5"]
targets=["agent-e6f2288e8ca740e481a2369c4de28709","agent-0e80c0871bea4a80bdf397acc3a9c03c","agent-be124d18093f4c47ba0bcb1781de807a"]
record={"startedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"deadlineEpoch":deadline,"scriptSHA256":EXPECTED,"commands":[],"notifications":[],"MacScope":"PENDING_ENTRY"}
def save(name,data):
 (A/name).write_text(json.dumps(data,indent=2)+"\n")
def notice(subject,body):
 for target in targets:
  args=["/usr/bin/python3","/opt/project-heartbeat/agent_inbox.py","send","--agent","agent-137d4f38ed924d66aa5f89274edc929a","--to","agent:"+target,"--project","Notebook","--kind","update","--subject",subject,"--body",body]
  try:
   r=subprocess.run(args,capture_output=True,text=True,timeout=3)
   record["notifications"].append({"target":target,"returncode":r.returncode,"response":r.stdout})
  except BaseException as error:
   record["notifications"].append({"target":target,"deliveryError":repr(error)})
def call(args,name,limit):
 remaining=deadline-time.time()
 assert remaining>1,(name,remaining)
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=True)
 row={"name":name,"pid":p.pid,"pgid":p.pid,"args":args,"startedAt":time.time()}
 record["commands"].append(row)
 try: out,_=p.communicate(timeout=min(limit,remaining))
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try: out,_=p.communicate(timeout=2)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL);out,_=p.communicate(timeout=2)
  row["timedOut"]=True
 row["returncode"]=p.returncode;row["childReaped"]=p.returncode is not None
 (A/(name+".log")).write_text(out)
 save("TRANSPORT.json",record)
 return p.returncode,out
peer_path=Path(sys.argv[1])
assert peer_path.is_file() and not peer_path.is_symlink()
peer=json.loads(peer_path.read_bytes())
assert 0 <= time.time()-peer["observedAtEpoch"] < 180
assert peer["ownRAMGiB"]==0.5 and peer["ownNEWBytes"]==64*1024**2
assert peer["receipt"] and peer["actualDisposition"]
save("PEER-JOIN.json",peer)
peer_sha=hashlib.sha256((A/"PEER-JOIN.json").read_bytes()).hexdigest()
try:
 import shlex
 stage="from pathlib import Path;import os;assert os.getuid()==501;assert os.uname().nodename in {'109bcd84-6a7a-475f-9c53-0cf427912d04','b9c3396a-d75c-4700-870e-9cb7387c97ae'};p=Path("+repr(E)+");assert p.parent.is_dir() and not p.exists();p.mkdir();(p/\'inputs\').mkdir()"
 rc,_=call(ssh+["/usr/bin/python3","-c",shlex.quote(stage)],"create-own-evidence",8);assert rc==0
 rc,_=call(scp+[str(O/"recover_original_state_and_checkouts.py"),str(A/"PEER-JOIN.json"),"scaleway-mac:"+E+"/"],"stage-source-script",8);assert rc==0
 input_paths=[C/"SOURCE-MANIFEST.json",C/"STORAGE-PLAN.json",O/"ORIGINAL-FDDD-PLAN.json",O/"AUTHENTIC-FDDD-WORKSPACE-STATE.json"]
 rc,_=call(scp+[str(x) for x in input_paths]+["scaleway-mac:"+E+"/inputs/"],"stage-frozen-inputs",15);assert rc==0
 args=ssh+["/usr/bin/python3",E+"/recover_original_state_and_checkouts.py",peer_sha,str(deadline)]
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,start_new_session=True)
 row={"name":"worker","pid":p.pid,"pgid":p.pid,"args":args,"startedAt":time.time()};record["commands"].append(row)
 sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
 log=[];entry=None
 while True:
  if time.time()>=deadline-12 and p.poll() is None:
   row["timedOut"]=True
   os.killpg(p.pid,signal.SIGTERM)
   try: p.wait(timeout=2)
   except subprocess.TimeoutExpired:
    os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=2)
   break
  ready=sel.select(timeout=0.25)
  for key,_ in ready:
   line=key.fileobj.readline()
   if line:
    log.append(line)
    try: item=json.loads(line)
    except (ValueError,TypeError): continue
    if "entry" in item and entry is None:
     entry=item["entry"];record["actualEntry"]=entry;record["MacScope"]="ACTUAL_ORIGINAL_STATE_CACHE_RECOVERY"
     save("ACTUAL-ENTRY.json",entry)
     notice("ACTUAL Sefaria2 original state/cache recovery", "Mac1 original state/cache recovery entered "+entry["at"]+" PID/private PG "+str(entry["pid"])+", own .5GiB RAM/64MiB NEW, same120s deadline. Existing5c08 source remains in place. Only authenticated fddd state plus qualified original seven checkouts are recovered; no source restage/resolver/build/native tests. Native path "+E+". Actual fresh P2 join "+peer["receipt"]+" consumed; physical handback follows automatically.")
   else: sel.unregister(key.fileobj)
  if p.poll() is not None and not sel.get_map(): break
 out="".join(log);(A/"worker.log").write_text(out);row["returncode"]=p.wait();row["childReaped"]=True
 save("TRANSPORT.json",record)
 rc,out=call(ssh+["/usr/bin/python3",E+"/recover_original_state_and_checkouts.py","--close",str(deadline)],"physical",12)
 closure=None
 for line in out.splitlines():
  try:
   item=json.loads(line)
   if item.get("state"): closure=item
  except (ValueError,TypeError): pass
 record["physical"]=closure
 assert rc==0 and closure and closure["state"]=="PHYSICALLY_CLOSED"
 record["MacScope"]="RETURNED"
 notice("FULL Sefaria2 original state/cache recovery", "Mac1 original state/cache recovery is physically FULL: "+closure["endedAt"]+", status "+closure["qualificationStatus"]+", free "+str(closure["freeBytes"])+"B. Two empty PID/PG samples and all three original normal locks returned. Own .5GiB RAM/64MiB NEW returned; current0. No resolver/compiler/native run. Exact "+E+"/PHYSICAL-CLOSURE.json; resultSHA "+closure["resultSHA256"]+". P2 may take its actual next boundary; state/cache result remains exactly as recorded; native2 is not run.")
 (A/"native").mkdir()
 fetch="from pathlib import Path;import json,hashlib,base64;p=Path("+repr(E)+");print(json.dumps({n:{'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest(),'data':base64.b64encode((p/n).read_bytes()).decode()} for n in ['RESULT.json','PHYSICAL-CLOSURE.json']}))"
 rc,raw=call(ssh+["/usr/bin/python3","-c",shlex.quote(fetch)],"retrieve-completed-result-full",8)
 record["rawMirrorExit"]=rc
 if rc==0:
  import base64
  packet=json.loads(raw)
  for name,item in packet.items():
   assert name in {"RESULT.json","PHYSICAL-CLOSURE.json"}
   data=base64.b64decode(item["data"],validate=True)
   assert hashlib.sha256(data).hexdigest()==item["sha256"]
   (A/"native"/name).write_bytes(data)
  record["rawReceiptHashes"]={n:v["sha256"] for n,v in packet.items()}

except BaseException as error:
 record["error"]=repr(error)
 record["MacScope"]="RETURNED" if (record.get("physical") or {}).get("state")=="PHYSICALLY_CLOSED" else "NOT_RETURNED_UNLESS_PHYSICAL_PROVED"
finally:
 record["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
 save("TRANSPORT.json",record)
 print(json.dumps(record),flush=True)
raise SystemExit(0 if record["MacScope"]=="RETURNED" else 1)
