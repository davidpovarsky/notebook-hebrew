import os,sys,pathlib,subprocess,json,hashlib,datetime,time,traceback
ROOT=pathlib.Path(__file__).resolve().parent
REPO=ROOT.parent/"source"
E=ROOT/"evidence"
E.mkdir(exist_ok=True)
REV="8b23f24f22ec27474c7acdbdc549b71e811284ec"
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,data): (E/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0")
env["PATH"]="/mnt/development/tools/swift-6.4.3-RELEASE-ubuntu24.04/usr/bin:"+env.get("PATH","")
for key,sub in (("TMPDIR","tmp"),("XDG_CACHE_HOME","cache"),("SWIFTPM_MODULECACHE_OVERRIDE","module-cache"),("CLANG_MODULE_CACHE_PATH","clang-module-cache")):
 p=ROOT/sub;p.mkdir(exist_ok=True);env[key]=str(p)
commands=[]
def run(label,args,ok=(0,),timeout=100):
 start=now()
 with (E/(label+".stdout")).open("wb") as out,(E/(label+".stderr")).open("wb") as err:
  p=subprocess.run(args,cwd=ROOT,env=env,stdout=out,stderr=err,timeout=timeout)
 row={"label":label,"command":args,"startedAt":start,"endedAt":now(),"exitCode":p.returncode}
 commands.append(row);write("commands.json",commands)
 if p.returncode not in ok: raise RuntimeError(label+" exited "+str(p.returncode))
 return p.returncode
def capture(args):
 return subprocess.check_output(args,cwd=ROOT,env=env,text=True,timeout=20)
try:
 assert REPO.is_dir(),"acquired original source missing"
 assert capture(["git","-C",str(REPO),"rev-parse","HEAD"]).strip()==REV
 assert not capture(["git","-C",str(REPO),"status","--porcelain"])
 run("materialize-original-module",["git","-C",str(REPO),"sparse-checkout","add","--no-cone","/Scripts/ProductSplit/extension_inventory.py"])
 module=REPO/"Scripts/ProductSplit/extension_inventory.py"
 b=module.read_bytes()
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()=="c9d999f03373778da87bf19f28df5ca5428f2426"
 selected=sorted(set(json.loads((ROOT.parent/"evidence/selected-paths.json").read_text()))|{"Scripts/ProductSplit/extension_inventory.py"})
 write("selected-paths.json",selected)
 assert capture(["git","-C",str(REPO),"rev-parse","HEAD"]).strip()==REV
 status=capture(["git","-C",str(REPO),"status","--porcelain"])
 assert not status,status
 tree=capture(["git","-C",str(REPO),"ls-tree","-r",REV])
 objects={line.split("\t",1)[1]:line.split("\t",1)[0].split() for line in tree.splitlines()}
 inventory={}
 for rel in selected:
  p=REPO/rel
  assert p.is_file() and not p.is_symlink(),rel
  b=p.read_bytes();mode,kind,oid=objects[rel]
  assert kind=="blob" and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==oid,rel
  inventory[rel]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"gitBlob":oid,"gitMode":mode}
 write("source-inventory-before.json",inventory)
 before=json.loads((REPO/"docs/agent-sdk/unified-package-manifest.json").read_text())
 assert len(before["inputs"])==27 and before["applicationSourceCount"]==759
 for rel,name in (("Package.swift","Package.before.swift"),("docs/agent-sdk/unified-package-manifest.json","graph.before.json")):
  (E/name).write_bytes((REPO/rel).read_bytes())
 joined=[{"path":p,"recordedSHA256":h,"actualSHA256":digest(REPO/p),"matches":h==digest(REPO/p)} for p,h in before["inputs"].items()]
 write("input-joins-before.json",joined)
 mismatches=[r["path"] for r in joined if not r["matches"]]
 assert mismatches==["Packages/HanlinPresentationSDK/Package.swift"],mismatches
 run("swift-version",["swift","--version"])
 generator=str(REPO/"Scripts/SDK/generate_manifest.py")
 beforecheck=run("original-check-before",[sys.executable,generator,"--check"],ok=(0,1),timeout=100)
 assert beforecheck!=0,"expected stale receipt guard did not reject"
 assert "Traceback" not in (E/"original-check-before.stderr").read_text(), "original check failed before stale provenance evaluation"
 run("original-generate",[sys.executable,generator],timeout=100)
 run("original-check-after",[sys.executable,generator,"--check"],timeout=100)
 after=json.loads((REPO/"docs/agent-sdk/unified-package-manifest.json").read_text())
 afterjoins=[{"path":p,"recordedSHA256":h,"actualSHA256":digest(REPO/p),"matches":h==digest(REPO/p)} for p,h in after["inputs"].items()]
 assert len(afterjoins)==27 and all(r["matches"] for r in afterjoins)
 assert set(before["inputs"])==set(after["inputs"])
 assert after["applicationSourceCount"]==759 and before["products"]==after["products"]
 write("input-joins-after.json",afterjoins)
 changed=[]
 for rel,meta in inventory.items():
  if digest(REPO/rel)!=meta["sha256"]: changed.append(rel)
 assert set(changed)<= {"Package.swift","docs/agent-sdk/unified-package-manifest.json"},changed
 for rel,name in (("Package.swift","Package.after.swift"),("docs/agent-sdk/unified-package-manifest.json","graph.after.json")):
  (E/name).write_bytes((REPO/rel).read_bytes())
 run("generated-diff",["git","-C",str(REPO),"diff","--","Package.swift","docs/agent-sdk/unified-package-manifest.json"])
 status=capture(["git","-C",str(REPO),"status","--porcelain"])
 write("RESULT.json",{"status":"SOURCE_GENERATION_AND_ORIGINAL_CHECK_PASS","startedRevision":REV,"endedAt":now(),"inputCount":27,"applicationSourceCount":759,"changedPaths":changed,"gitStatus":status,"generator":inventory["Scripts/SDK/generate_manifest.py"],"outputs":{p:{"bytes":(REPO/p).stat().st_size,"sha256":digest(REPO/p)} for p in changed},"native":"NOT_RUN","SDKInstall":"NOT_RUN","assetPublication":"NOT_RUN"})
 print("SOURCE_GENERATION_AND_ORIGINAL_CHECK_PASS",flush=True)
except BaseException as e:
 write("RESULT.json",{"status":"FAILED","endedAt":now(),"error":str(e),"traceback":traceback.format_exc(),"native":"NOT_RUN","SDKInstall":"NOT_RUN","assetPublication":"NOT_RUN"})
 print(traceback.format_exc(),flush=True)
 raise
