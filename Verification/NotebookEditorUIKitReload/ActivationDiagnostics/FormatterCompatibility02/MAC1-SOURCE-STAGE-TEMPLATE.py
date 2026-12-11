import os,sys,time,signal,json,hashlib,fcntl,pathlib,subprocess,datetime,base64,tarfile,io,importlib.util,re,traceback,stat
assert sys.platform=="darwin" and os.getuid()==501
if os.getsid(0)!=os.getpid(): os.setsid()
assert os.getpgrp()==os.getpid() and os.getsid(0)==os.getpid()
started=time.monotonic()
def alarm(signum,frame): raise TimeoutError("Original bounded UIKit source-stage exceeded105s work budget")
signal.signal(signal.SIGALRM,alarm);signal.alarm(105)
R=pathlib.Path("/Users/m1/builds/notebook-editor-uikit-5d1c1ec6")
D=pathlib.Path("/Users/m1/caches/managed/derived/40468b72adab42877bc28607")
E=R/"native-uikit4-diagnostic-format02-source-stage-01"
assert R.is_dir() and not R.is_symlink() and not E.exists()
E.mkdir()
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,j): (E/n).write_text(json.dumps(j,indent=2)+"\n")
def remaining(limit): return min(limit,max(.01,105-(time.monotonic()-started)))
def cmd(a,t=10): return subprocess.check_output(a,text=True,timeout=remaining(t)).strip()
result={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"phase":"original-uikit4-diagnostic-format02-source-stage","sourceSHA":"5e87016656bd9c9bd7e0825cd4ed1e0d576c3d1b","productionSourceSHA":"2a3ad789e022124a1b7ff75d588f42dbda95638d","oldSourceSHA":"b217c10a4acd15872ddae4498ef7e54b213fdf63","controllerPID":os.getpid(),"privatePG":os.getpgrp(),"ownRAMGiB":.25,"ownNEWBytes":16*1024**2,"wholeSeconds":120,"sourceMutated":False,"stagedPaths":[],"nativeExecuted":0,"status":"FAILED"}
locks=[]
try:
 mem=int(cmd(["/usr/sbin/sysctl","-n","hw.memsize"]));pressure=int(cmd(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
 report=cmd(["/usr/bin/memory_pressure","-Q"]);pct=int(re.search(r"System-wide memory free percentage:\s*(\d+)%",report).group(1))
 st=os.statvfs("/System/Volumes/Data");free=st.f_bavail*st.f_frsize
 census=cmd(["/bin/ps","-axo","pid=,ppid=,pgid=,comm="],8)
 heavy=[]
 for line in census.splitlines():
  f=line.split(None,3)
  if len(f)==4 and pathlib.Path(f[3]).name in ["xcodebuild","swift-test","swift-frontend","swiftc","clang","xctest"]:heavy.append(line)
 requiredDisk=(2+.5+16/1024+.125)*1024**3
 requiredRAM=(2.5+.5+.25+1)*1024**3
 admission={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"own":{"RAMGiB":.25,"NEWBytes":16*1024**2},"OS":{"RAMGiB":2.5,"diskGiB":2},"ordinary":{"RAMGiB":.5,"NEWGiB":.5},"compatibleMinorReadAllowance":[{"owner":"P2 next warm source/UI maximum conservatively joined for this short stage","RAMGiB":1,"NEWGiB":.125,"authority":"Latest authenticated P2 msg3800 at22:12 says next tiny stage then warm1102; actual entry not yet announced. Full1RAM/.125 upper bound joined only for this compatible <=120s source stage. Inspector03 FULLa7a920/current0."}],"returnedProducer20":{"physicalSHA256":"847a5c8ceebc93227267120c9e85e1939af1c5de291db1d011a7be59d22024aa","currentHold":0},"availableRAMBytes":mem*pct//100,"requiredRAMBytes":requiredRAM,"freeBytes":free,"requiredDiskBytes":requiredDisk,"pressure":pressure,"unjoinedHeavy":heavy,"GUIUsed":False,"smallMetadataAdmissionAuthority":"Root explicitly directs small source bind/read-only capacity separately from4GiB build floor; no compiler/test or heavy autochain."}
 save("ADMISSION.json",admission)
 assert not heavy,heavy
 assert pressure<4 and mem*pct//100>=requiredRAM and free>=requiredDisk,admission
 result["enteredAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save("ENTRY.json",result)
 for p in [R/"native-operation.lock",pathlib.Path("/Users/m1/.local/state/mac-storage/locks/f7bdb7b3b59d19a81d4d1cfe.workspace.lock"),pathlib.Path("/Users/m1/.local/state/mac-storage/locks/40468b72adab42877bc28607.lock"),pathlib.Path("/Users/m1/.local/state/mac-storage/locks/e4c21eb7ee12213e52f381db.packages.lock")]:
  assert p.is_file() and not p.is_symlink(),str(p)
  f=p.open("r+");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
 result["normalLocks"]=[f.name for f in locks]
 oldrunner=R/"native-uikit4-diagnostic/run_uikit4.py"
 assert sha(oldrunner)=="6fd1f74ed5a78111368e8f1d8d15ebb58bf5f98a951faf5f4e1142b55c8a85ff"
 spec=importlib.util.spec_from_file_location("original_uikit4",oldrunner);original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original);original.EV=E
 env=original.original_environment();env["GIT_OPTIONAL_LOCKS"]="0";env["GIT_NO_LAZY_FETCH"]="1"
 assert original.metadata(["/usr/bin/xcodebuild","-version"],env)=="Xcode 27.0\nBuild version 27A266a"
 oldmanifest=R/"SOURCE-MANIFEST-RELOAD4-DIAGNOSTIC.json"
 assert sha(oldmanifest)=="07966858ea5d2c44ccac7c6903e517d822b6ffe6a04cb70048c309d5df70fbf0"
 om=json.loads(oldmanifest.read_text());snap=original.source_snapshot(R,om)
 assert snap["entryCount"]==436 and not snap["mismatches"],snap["mismatches"];save("OLD-SOURCE-436.json",snap)
 baseline=R/"source/Packages/NotebookKit/Package.resolved"
 proj=R/"source/Packages/NotebookKit/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
 assert sha(baseline)==sha(proj)=="35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660"
 pins={r["identity"]:r for r in json.loads(baseline.read_text())["pins"]};assert len(pins)==4
 plan=json.loads((R/"native-uikit4-diagnostic/STORAGE-PLAN.json").read_text())
 assert plan["job_key"]=="40468b72adab42877bc28607" and plan["package_key"]=="e4c21eb7ee12213e52f381db"
 assert plan==json.loads(original.metadata([original.HELPER,"plan",*original.allocation()],env))
 cache=original.cache_snapshot(plan,pins,env);checkouts=original.checkout_snapshot(plan,pins,env,True)
 save("ORIGINAL-GRAPH.json",{"plan":plan,"pins":list(pins.values()),"bare":cache,"checkouts":checkouts})
 prior=R/"native-uikit4-diagnostic-build-01/PHYSICAL-CLOSURE.json"
 assert sha(prior)=="d86f8b36bc1e23ef2e72a9db998aa242c2b6b88c4cd9e9fb1192407ac23ec1e7" and json.loads(prior.read_text())["closed"] is True
 assert sha(R/"native-uikit4-diagnostic-build-01/RESULT.json")=="735481ca1bca527c1e6320827d9a4daa10d824ba5a0653fe1b5777172e1b10fd"
 assert sha(R/"native-uikit4-diagnostic-resolve-01/RESULT.json")=="4ebd4e903da297c436a527c06e7f85143094f081a48ce83bc27eebb61b32a61e"
 assert sha(R/"native-uikit4-diagnostic-resolve-01/PHYSICAL-CLOSURE.json")=="c7875d534db42dc619471d2780326179d2e681dd727037e9410ee238e6ee4216"
 inspector=pathlib.Path("/Users/m1/builds/notebook-inline-authoring14-5d1c1ec6/original-natural-resolve-03/PHYSICAL-CLOSURE.json")
 assert sha(inspector)=="a7a9206a6dd7d3a0400dccceace81405bd7119377411b6519666801b0aa6e835" and json.loads(inspector.read_text())["closed"] is True
 product_before=original.bundle_manifest(D/"Build/Products")
 save("PRESERVED-PARTIAL-PRODUCTS.json",{"files":product_before,"status":"Retained failed-build outputs; no acceptance claim","failedBFTResultSHA256":sha(R/"native-uikit4-diagnostic-build-01/RESULT.json"),"physicalSHA256":sha(prior)})
 histories=[]
 for dirname in ["historical-uikit3-accepted-49242","historical-uikit4-8a06-native01"]:
  historical=R/dirname;hm=json.loads((historical/"PRODUCTS-MANIFEST.json").read_text());bad=[]
  assert len(hm["files"])==301
  for row in hm["files"]:
   p=historical/"Products"/row["path"]
   if not p.is_file() or p.stat().st_size!=row["bytes"] or oct(stat.S_IMODE(p.stat().st_mode))!=row["mode"] or sha(p)!=row["sha256"]:bad.append(row["path"])
  assert not bad,bad
  histories.append({"path":str(historical),"members":301,"manifestSHA256":sha(historical/"PRODUCTS-MANIFEST.json")})
 assert sha(R/"native-uikit4-diagnostic-build-01/HISTORICAL-PRODUCT-RETENTION.json")=="0374fbcee52bf449bbb3589f3019cd581684bb0bfa4eacc4238d2cf1b79a90a1"
 save("HISTORICAL-PRODUCTS-VERIFIED.json",{"rows":histories,"noRecopy":True,"completedRetentionBytes":247042048})
 packed=base64.b64decode("__PACKET_BASE64__");assert hashlib.sha256(packed).hexdigest()=="3ba0239b959673e295676b7c571dd8c331317434bc6024a06df96f5088ece4eb"
 with tarfile.open(fileobj=io.BytesIO(packed),mode="r:gz")as tar:
  payload={}
  for item in tar.getmembers():
   q=pathlib.Path(item.name);assert item.isfile() and not q.is_absolute() and ".." not in q.parts and item.name not in payload
   payload[item.name]=(tar.extractfile(item).read(),item.mode)
 delta=json.loads(payload["native-uikit4-diagnostic-format02/SOURCE-DELTA.json"][0]);nm=json.loads(payload["SOURCE-MANIFEST-RELOAD4-FORMAT02.json"][0])
 assert len(delta["changes"])==1 and delta["removedPaths"]==[] and len(nm["files"])==436
 assert hashlib.sha256(payload["SOURCE-MANIFEST-RELOAD4-FORMAT02.json"][0]).hexdigest()=="c8878d8f40c8812b01d26ee02f9ded76f1f18b80a21724aae9af2be0165639ce"
 assert set(payload)=={x["path"] for x in delta["changes"]}|{"SOURCE-MANIFEST-RELOAD4-FORMAT02.json",*{"native-uikit4-diagnostic-format02/"+n for n in ["run_uikit4.py","EXPECTED-UIKIT4.json","CONTRACT.json","SOURCE-DELTA.json","RESOLVER-COMPATIBILITY.json","STORAGE-PLAN.json","submit_gui_job.py"]}}
 assert not (R/"native-uikit4-diagnostic-format02").exists() and not (R/"SOURCE-MANIFEST-RELOAD4-FORMAT02.json").exists()
 assert hashlib.sha256(payload["native-uikit4-diagnostic-format02/run_uikit4.py"][0]).hexdigest()=="e217794b91a5baca94f6f522b1f11329239d6647fd14b26cf21a74952576c60a"
 assert hashlib.sha256(payload["native-uikit4-diagnostic-format02/submit_gui_job.py"][0]).hexdigest()=="14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca"
 assert payload["native-uikit4-diagnostic-format02/STORAGE-PLAN.json"][0]==(R/"native-uikit4-diagnostic/STORAGE-PLAN.json").read_bytes()
 for item in delta["changes"]:
  target=R/item["path"];assert target.resolve().is_relative_to(R);before=item["before"]
  assert target.is_file() and not target.is_symlink() and sha(target)==before["sha256"] and (target.stat().st_mode&0o777)==int(before["gitMode"][-3:],8)
  backup=E/"old-preimages"/item["path"];backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(target.read_bytes());os.chmod(backup,int(before["gitMode"][-3:],8));assert sha(backup)==before["sha256"]
 (E/"OLD-SOURCE-MANIFEST-RELOAD4-DIAGNOSTIC.json").write_bytes(oldmanifest.read_bytes());save("SOURCE-DELTA.json",delta)
 save("OLD-ACCEPTANCE-RETENTION.json",{"sourceSHA":om["notebookSHA"],"oldSourceManifestSHA256":sha(oldmanifest),"failedBFTResultSHA256":sha(R/"native-uikit4-diagnostic-build-01/RESULT.json"),"failedBFTPhysicalSHA256":sha(prior),"bothHistoricalProductsMembersVerified":602,"partialCurrentProductMembersVerified":len(product_before),"oldChangedFilesPreserved":1,"oldProofDirectoriesUntouched":True})
 assert time.monotonic()-started<90
 for name,(body,mode) in payload.items():
  target=R/name;assert target.resolve().is_relative_to(R);target.parent.mkdir(parents=True,exist_ok=True)
  temp=target.with_name(target.name+".uikit4-diagnostic-part");assert not temp.exists();temp.write_bytes(body);os.chmod(temp,mode);os.replace(temp,target)
  result["stagedPaths"].append(name)
  if name.startswith("source/"):result["sourceMutated"]=True
 after=original.source_snapshot(R,nm);assert after["entryCount"]==436 and not after["mismatches"],after["mismatches"];save("CURRENT-SOURCE-436.json",after)
 assert original.bundle_manifest(D/"Build/Products")==product_before
 assert sha(baseline)==sha(proj)=="35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660"
 assert original.checkout_snapshot(plan,pins,env,True)==checkouts and original.cache_snapshot(plan,pins,env)==cache
 assert sha(oldmanifest)=="07966858ea5d2c44ccac7c6903e517d822b6ffe6a04cb70048c309d5df70fbf0"
 result.update(status="SOURCE_STAGE_PASS",oldSourceEntriesVerified=436,currentSourceEntriesVerified=436,changedEntries=1,addedEntries=0,removedEntries=0,partialProductMembersUnchanged=len(product_before),historicalProductMembersPreserved=602,originalFourPinsUnchanged=True,runnerSHA256=sha(R/"native-uikit4-diagnostic-format02/run_uikit4.py"),manifestSHA256=sha(R/"SOURCE-MANIFEST-RELOAD4-FORMAT02.json"),noResolveBuildTestAutochain=True)
except BaseException as ex:
 result["error"]=repr(ex);(E/"EXCEPTION.txt").write_text(traceback.format_exc())
finally:
 for f in reversed(locks):fcntl.flock(f,fcntl.LOCK_UN);f.close()
 result["endedAt"]=datetime.datetime.now(datetime.timezone.utc).isoformat();result["seconds"]=time.monotonic()-started
 save("RESULT.json",result);signal.alarm(0);print(json.dumps(result),flush=True)
sys.exit(0 if result["status"]=="SOURCE_STAGE_PASS" else 1)
