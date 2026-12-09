# Exact frozen Notebook806 follow-up to the previously qualified B normal-signing runner.
# One owner / same managed profile / original27 pins. No resolver, runtime, distribution or upload.
import json, pathlib, time, traceback, sys
def run():
 from pathlib import Path
 import json,subprocess,os,time,hashlib,shutil,signal,traceback,plistlib,re
 w=Path("/Users/m1/builds/notebook-recovery-ios-f19b6fc7");src=w/"source";inp=w/"inputs/source-80630aa1";ev=w/"evidence/build-03-80630aa1";ev.mkdir(exist_ok=False)
 manifest=json.loads((inp/"FINAL-SOURCE.json").read_text());assert manifest["sourceSHA"]=="80630aa1c4f958004445bf492bfed22c3c5218a3" and manifest["tree"]=="bbe498e3198c3ada7fd153878fbb02ea885c62a6" and manifest["vendor"]["sourceSHA"]=="4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0"
 binding=json.loads((w/"evidence/SOURCE-BINDING-80630aa1.json").read_text());assert binding["status"]=="EXACT806_SOURCE_BOUND_NOT_YET_COMPILED"
 assert hashlib.sha256((inp/"FINAL-SOURCE.json").read_bytes()).hexdigest()==binding["newManifestSHA256"]
 admission=json.loads((w/"evidence/resolve-02-0aec7c4e/DEPENDENCY-ADMISSION.json").read_text());assert admission["state"]=="PASS_DEPENDENCY_ADMISSION" and not admission["errors"]
 lock=src/"Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved";assert hashlib.sha256(lock.read_bytes()).hexdigest()==admission["lock_after_sha256"]=="eaff266c5d9f37a388e8923c22011a2f990285eb0845957d2785f462e3c32a4c"
 def changed():
  result=[]
  for f in manifest["files"]:
   p=src/f["path"]
   try:
    if f["mode"]=="120000":
     if not p.is_symlink(): result.append(f["path"]);continue
     data=os.readlink(p).encode();mode="120000"
    else:
     if not p.is_file() or p.is_symlink(): result.append(f["path"]);continue
     data=p.read_bytes();mode="100755" if p.stat().st_mode&0o111 else "100644"
    if mode!=f["mode"] or hashlib.sha256(data).hexdigest()!=f["sha256"]:result.append(f["path"])
   except OSError:result.append(f["path"])
  return result
 assert not changed()
 plan=json.loads((w/"evidence/resolve-02-0aec7c4e/STORAGE-PLAN-AFTER.json").read_text())
 env={**os.environ,"DEVELOPER_DIR":"/Applications/Xcode_27.2.app/Contents/Developer","SWIFTPM_MIRROR_CONFIG":str(w/"inputs/mirrors.json"),"GIT_TERMINAL_PROMPT":"0"}
 assert not [k for k in env if k.startswith(("NOTEBOOK_HANLIN_","NOTEBOOK_UNIFIED_","PINKHA_","OTZARIA_","TORAH_INSPECTOR_"))]
 ps=subprocess.run(["/bin/ps","-axo","pid,ppid,uid,args"],capture_output=True,text=True,check=True).stdout
 peers=[s for s in ps.splitlines() if any(k in s for k in ["/usr/bin/xcodebuild","swift-frontend","/usr/bin/swiftc","xctest"]) and "/sentinelx/" not in s]
 assert not peers,peers
 free=shutil.disk_usage("/System/Volumes/Data").free;assert free>12*1024**3
 context=subprocess.run(["/bin/launchctl","managername"],capture_output=True,text=True,check=True).stdout.strip();assert context=="Aqua"
 toolchain=subprocess.run(["/usr/bin/xcrun","xcodebuild","-version"],capture_output=True,text=True,env=env,check=True).stdout.strip();assert toolchain=="Xcode 27.2\nBuild version 27B52"
 assert manifest["unifiedDocuments"]["sourceSHA"]=="b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599"
 assert len(manifest["files"])==3393 and sum(f["mode"]=="120000" for f in manifest["files"])==6
 assert hashlib.sha256((inp/"FINAL-SOURCE.json").read_bytes()).hexdigest()=="8becde13178e8ce728b637c143483effea851d35888b70a129bcfb878bb64b2a"
 literalPins={p["identity"]:p for p in json.loads(lock.read_text())["pins"]}
 assert len(literalPins)==27 and literalPins==admission["actual_records"]
 actualPlan=json.loads(subprocess.check_output(["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(src),"--project","Notebook","--profile","ios-simulator-debug-xcode27.2-f19b6fc7-b","--dependency-file",str(lock)],env=env,text=True,timeout=30))
 assert actualPlan==plan,(actualPlan,plan)
 (ev/"STORAGE-PLAN.json").write_text(json.dumps(actualPlan,indent=2)+"\n")
 actualManagedLock=Path("/Users/m1/.local/state/mac-storage/locks")/plan["workspace_lock_key"]
 assert actualManagedLock.is_file()
 import fcntl
 with actualManagedLock.open("r+") as managedLock:
  fcntl.flock(managedLock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  fcntl.flock(managedLock,fcntl.LOCK_UN)
 def exactCheckouts():
  workspace=json.loads((Path(plan["sources"])/"workspace-state.json").read_text())
  rows=[]
  for dependency in workspace["object"]["dependencies"]:
   if dependency["state"]["name"]!="sourceControlCheckout":continue
   identity=dependency["packageRef"]["identity"];checkout=Path(plan["sources"])/"checkouts"/dependency["subpath"]
   revision=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"rev-parse","HEAD"],text=True).strip()
   dirty=subprocess.check_output(["/usr/bin/git","-C",str(checkout),"status","--porcelain=v1"],text=True).splitlines()
   assert identity in literalPins and revision==literalPins[identity]["state"]["revision"] and not dirty,(identity,revision,dirty)
   rows.append({"identity":identity,"revision":revision,"clean":True})
  assert len(rows)==27 and {x["identity"] for x in rows}==set(literalPins)
  return rows
 checkoutsBefore=exactCheckouts()
 (ev/"CHECKOUTS-BEFORE.json").write_text(json.dumps({"lockSHA256":hashlib.sha256(lock.read_bytes()).hexdigest(),"records":checkoutsBefore},indent=2)+"\n")
 memory=subprocess.run(["/usr/bin/memory_pressure","-Q"],capture_output=True,text=True,check=True,timeout=15).stdout
 pre={"at":time.time(),"free_bytes":free,"incremental_budget_bytes":8*1024**3,"os_margin_bytes":4*1024**3,"native_peers":peers,"bootstrap":context,"source_files":len(manifest["files"]),"sourceSHA":manifest["sourceSHA"],"vendorSHA":manifest["vendor"]["sourceSHA"],"toolchain":toolchain,"source_unchanged":True,"derived":plan["derived"],"packages":plan["packages"],"unifiedDocumentsSHA":manifest["unifiedDocuments"]["sourceSHA"],"actualManagedLock":str(actualManagedLock),"memory":memory,"scope":"Normal simulator-signed compilation and generated scene-manifest proof; no app install/launch, distribution signing, upload or feature activation"}
 (ev/"PREFLIGHT.json").write_text(json.dumps(pre,indent=2)+"\n")
 receipt={"state":"RUNNING","phase":"Exact806 integrated Torah app normal simulator signing with original27 dependency graph","sourceSHA":manifest["sourceSHA"],"vendorSHA":manifest["vendor"]["sourceSHA"],"started":time.time(),"driver_pid":os.getpid(),"managed_plan":plan,"commands":[],"prior_resolver_sourceSHA":admission["sourceSHA"],"scope":pre["scope"]}
 def persist():(ev/"RUN.json").write_text(json.dumps(receipt,indent=2)+"\n")
 persist()
 result=ev/"Notebook-Signed-80630aa1.xcresult"
 args=["/Users/m1/.local/bin/mac-storage","build","--workspace",str(src),"--project","Notebook","--profile","ios-simulator-debug-xcode27.2-f19b6fc7-b","--dependency-file",str(lock),"--need-gib","8","--margin-gib","4","--","-project",str(src/"Notebook.xcodeproj"),"-scheme","Notebook","-configuration","Debug","-destination","generic/platform=iOS Simulator","-onlyUsePackageVersionsFromResolvedFile","-skipPackageUpdates","-jobs","2","-resultBundlePath",str(result),"-showBuildTimingSummary","build"]
 try:
  assert json.loads((w/"archive-732-01/RESULT.json").read_text())["status"]=="ENCRYPTED_ARCHIVE_AND_FRESH_RESTORE_VERIFIED"
  archivedPrevious=json.loads((w/"archive-732-01/RESULT.json").read_text())
  assert archivedPrevious["sourceSHA"]=="7328a6bbdf68f8aa1bfc27bf30994381cda4b1dd" and archivedPrevious["sha256"]=="d80c7eb1ee893fd8e6380cc2511968006b5d0a322cd79f112aa5f3fabe89b684"
  assert archivedPrevious["restoredStrictAppAndFourExtensions"]=="PASS" and archivedPrevious["restoredDeepSignature"]=="PASS"
  assert (w/"preserved-products/Notebook-7328a6bb.app").is_dir()
  native=Path("/Users/m1/builds/hanlin-notebook-media-policy-4c-f19b6fc7")
  original=json.loads((native/"evidence-native-01/original-a2ui-schemas/result.json").read_text())
  outputNames={"A2UIJSON":"GeneratedA2UIJSONSchemas.swift","BasicCatalog":"GeneratedBasicCatalogComponents.swift"}
  outputs={name:Path(plan["derived"])/"Build/Intermediates.noindex/BuildToolPluginIntermediates/a2ui.output"/name/"A2UISchemaGeneratorPlugin"/filename for name,filename in outputNames.items()}
  absent=[name for name,path in outputs.items() if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=original["outputs"][name]["sha256"]]
  if absent:
   helper=native/"source/Scripts/CI/stage_a2ui_schemas.py"
   helperManifest=json.loads((native/"inputs/SOURCE.json").read_text())
   entry=next(x for x in helperManifest["files"] if x["path"]=="Scripts/CI/stage_a2ui_schemas.py")
   assert hashlib.sha256(helper.read_bytes()).hexdigest()==entry["sha256"]
   with (ev/"original-a2ui.log").open("wb") as output:
    generated=subprocess.run(["/opt/homebrew/bin/python3.12",str(helper),"--source-packages-path",plan["sources"],"--derived-data-path",plan["derived"],"--evidence",str(ev/"original-a2ui-schemas")],env=env,stdout=output,stderr=subprocess.STDOUT,timeout=180)
   if generated.returncode:raise RuntimeError("Original A2UI generator failed:"+str(generated.returncode))
  for name,path in outputs.items():assert path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==original["outputs"][name]["sha256"],name
  (ev/"A2UI-OUTPUTS.json").write_text(json.dumps({"exactOriginalRevision":original["revision"],"originalReceipt":str(native/"evidence-native-01/original-a2ui-schemas/result.json"),"regeneratedMissing":absent,"outputs":[{"path":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()} for path in outputs.values()]},indent=2)+"\n")
  log=ev/"build.log";command={"argv":args,"started":time.time(),"deadline_seconds":1800,"log":str(log)};receipt["commands"].append(command);persist()
  with log.open("wb") as f:
   p=subprocess.Popen(args,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True);command.update(pid=p.pid,process_group=p.pid);persist()
   try:rc=p.wait(timeout=1800)
   except subprocess.TimeoutExpired:
    command["timed_out"]=True;os.killpg(p.pid,signal.SIGINT)
    try:rc=p.wait(timeout=20)
    except subprocess.TimeoutExpired:
     os.killpg(p.pid,signal.SIGTERM)
     try:rc=p.wait(timeout=10)
     except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);rc=p.wait(timeout=10)
  command.update(exit_code=rc,finished=time.time(),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest());receipt["raw_build_exit"]=rc
  text=log.read_text(errors="replace")
  receipt["compiler_errors"]=list(dict.fromkeys(line for line in text.splitlines() if re.search(r"\berror:",line) or "** BUILD FAILED **" in line))
  receipt["compiler_error_count"]=len(receipt["compiler_errors"])
  receipt["source_changes"]=changed()
  receipt["lock_sha256_after"]=hashlib.sha256(lock.read_bytes()).hexdigest()
  if receipt["lock_sha256_after"]!=admission["lock_after_sha256"]:raise RuntimeError("Compiler changed admitted exact package lock")
  if receipt["source_changes"]:raise RuntimeError("Frozen source changed during compiler")
  receipt["state"]="PASS_APP_COMPILATION" if rc==0 else "FAIL_APP_COMPILATION"
  if rc==0:
   app=Path(plan["derived"])/"Build/Products/Debug-iphonesimulator/Notebook.app"
   info=app/"Info.plist";binary=app/"Notebook";assert info.is_file() and binary.is_file()
   plist=plistlib.loads(info.read_bytes())
   assert plist["CFBundleIdentifier"]=="com.davidpovarsky.NotebookHebrew"
   assert plist.get("CFBundleSupportedPlatforms")==["iPhoneSimulator"]
   architectures=subprocess.run(["/usr/bin/lipo","-archs",str(binary)],capture_output=True,text=True,check=True).stdout.strip()
   receipt["product"]={"app":str(app),"executable_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),"info_plist_sha256":hashlib.sha256(info.read_bytes()).hexdigest(),"architectures":architectures,"bundle_id":plist["CFBundleIdentifier"],"version":plist.get("CFBundleShortVersionString"),"build":plist.get("CFBundleVersion"),"scene_manifest":plist.get("UIApplicationSceneManifest"),"root_supports_multiple_scenes":plist.get("UIApplicationSupportsMultipleScenes"),"minimum_os":plist.get("MinimumOSVersion")}
   (ev/"Generated-Notebook-Info.plist").write_bytes(info.read_bytes());(ev/"PRODUCT.json").write_text(json.dumps(receipt["product"],indent=2)+"\n")
   receipt["extensions"]=[]
   for extension in sorted((app/"PlugIns").glob("*.appex")) if (app/"PlugIns").is_dir() else []:
    p=extension/"Info.plist";d=plistlib.loads(p.read_bytes());receipt["extensions"].append({"path":str(extension),"bundle_id":d.get("CFBundleIdentifier"),"info_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"extension_point":d.get("NSExtension",{}).get("NSExtensionPointIdentifier")})
   assert plist["UIApplicationSceneManifest"]["UIApplicationSupportsMultipleScenes"] is False,"Generated nested scene policy must remain false"
   assert len(receipt["extensions"])==4
   expectedPoints={"com.apple.quicklook.preview","com.apple.share-services","com.apple.quicklook.thumbnail","com.apple.widgetkit-extension"}
   assert {x["extension_point"] for x in receipt["extensions"]}==expectedPoints
   framework=app/"Frameworks/NotebookKit.framework"
   assert framework.is_dir() and (framework/"NotebookKit").is_file()
   resourceProof=[]
   products=Path(plan["derived"])/"Build/Products/Debug-iphonesimulator"
   for name in ["extract.actionsdata","extract.packagedata"]:
    candidates=[products/"NotebookKit.appintents/Metadata.appintents"/name,Path(plan["derived"])/"Build/Intermediates.noindex/UninstalledProducts/iphonesimulator/NotebookKit.appintents/Metadata.appintents"/name]
    generated=next((p for p in candidates if p.is_file()),None)
    embedded=framework/"Metadata.appintents"/name
    assert generated is not None and generated.stat().st_size>0 and embedded.is_file(),name
    expectedHash=hashlib.sha256(generated.read_bytes()).hexdigest()
    assert hashlib.sha256(embedded.read_bytes()).hexdigest()==expectedHash,name
    resourceProof.append({"kind":"Original generated AppIntents","generated":str(generated),"embedded":str(embedded),"sha256":expectedHash,"bytes":embedded.stat().st_size})
   privacyEntries=[f for f in manifest["files"] if f["path"].startswith("Packages/NotebookKit/") and f["path"].endswith("/PrivacyInfo.xcprivacy")]
   assert len(privacyEntries)==1
   privacy=framework/"PrivacyInfo.xcprivacy";assert privacy.is_file()
   assert hashlib.sha256(privacy.read_bytes()).hexdigest()==privacyEntries[0]["sha256"]
   resourceProof.append({"kind":"Original NotebookKit privacy manifest","source":privacyEntries[0]["path"],"embedded":str(privacy),"sha256":privacyEntries[0]["sha256"]})
   for bundleName in ["NotebookKit_NotebookKit.bundle","SwiftMath_SwiftMath.bundle"]:
    bundle=framework/bundleName
    assert bundle.is_dir() and any(p.is_file() for p in bundle.rglob("*")),bundleName
    resourceProof.append({"kind":"Original resource bundle","embedded":str(bundle),"fileCount":sum(p.is_file() for p in bundle.rglob("*"))})
   (ev/"FRAMEWORK-RESOURCES.json").write_text(json.dumps(resourceProof,indent=2)+"\n")
   signatures=[]
   for signed in [app,framework]+[Path(x["path"]) for x in receipt["extensions"]]:
    for operation,flags in [("display",["-dvvv"]),("verify",["--verify","--strict","--verbose=3"])]:
     signedArgs=["/usr/bin/codesign"]+flags+[str(signed)]
     actual=subprocess.run(signedArgs,capture_output=True,text=True,timeout=30)
     signatures.append({"path":str(signed),"operation":operation,"argv":signedArgs,"exit":actual.returncode,"stdout":actual.stdout,"stderr":actual.stderr})
   deep=subprocess.run(["/usr/bin/codesign","--verify","--deep","--strict","--verbose=3",str(app)],capture_output=True,text=True,timeout=30)
   signatures.append({"path":str(app),"operation":"verify-deep","exit":deep.returncode,"stdout":deep.stdout,"stderr":deep.stderr})
   (ev/"SIGNATURES.json").write_text(json.dumps(signatures,indent=2)+"\n")
   assert all(x["exit"]==0 for x in signatures),"Actual app/all4extensions signature verification failed"
   assert all("Signature=adhoc" in x["stderr"] and "flags=0x2(adhoc)" in x["stderr"] for x in signatures if x["operation"]=="display"),"Standard simulator ad-hoc signing expected"
   literalPins={x["identity"]:x for x in json.loads(lock.read_text())["pins"]}
   deps=json.loads((Path(plan["sources"])/"workspace-state.json").read_text())["object"]["dependencies"]
   actualDeps=[]
   for dependency in deps:
    if dependency["state"]["name"]!="sourceControlCheckout":continue
    identity=dependency["packageRef"]["identity"];checkout=Path(plan["sources"])/"checkouts"/dependency["subpath"]
    actualHead=subprocess.check_output(["git","-C",str(checkout),"rev-parse","HEAD"],text=True).strip()
    dirty=subprocess.check_output(["git","-C",str(checkout),"status","--porcelain=v1"],text=True).splitlines()
    assert actualHead==literalPins[identity]["state"]["revision"] and not dirty,(identity,actualHead,dirty)
    actualDeps.append({"identity":identity,"revision":actualHead,"clean":True})
   assert len(actualDeps)==27 and {x["identity"] for x in actualDeps}==set(literalPins)
   assert exactCheckouts()==checkoutsBefore
   (ev/"CHECKOUTS-AFTER.json").write_text(json.dumps({"lockSHA256":hashlib.sha256(lock.read_bytes()).hexdigest(),"records":actualDeps},indent=2)+"\n")
   bundleFiles=[]
   for path in sorted(app.rglob("*")):
    assert not path.is_symlink(),str(path)
    if path.is_file():bundleFiles.append({"path":path.relative_to(app).as_posix(),"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
   (ev/"APP-BUNDLE-MANIFEST.json").write_text(json.dumps({"sourceSHA":manifest["sourceSHA"],"bundle":str(app),"files":bundleFiles,"status":"POST_BUILD_SIGNED_TREE_CAPTURE"},indent=2)+"\n")
   receipt.update(state="PASS_SIGNED_SIMULATOR_APP_TORAH_INTEGRATION",actualSceneSupportsMultiple=False,appAndFourExtensionsStrictSignatures="PASS",deepSignature="PASS",signedBundleFiles=len(bundleFiles),sourceChangesAfterSignatures=changed(),recordedDependencies=len(actualDeps),originalGeneratedAppIntents="PASS",embeddedNotebookKitStrictSignature="PASS")
   assert not receipt["sourceChangesAfterSignatures"]
 except BaseException as error:
  receipt["state"]="FAILED";receipt["failure"]=str(error);receipt["traceback"]=traceback.format_exc()
 finally:
  receipt["finished"]=time.time();receipt["free_after"]=shutil.disk_usage("/System/Volumes/Data").free;persist()
  print(json.dumps(receipt,indent=2),flush=True)
  if receipt["state"]!="PASS_SIGNED_SIMULATOR_APP_TORAH_INTEGRATION":raise SystemExit(1)
 
if __name__=="__main__":
 try:
  run()
 except BaseException as error:
  ev=pathlib.Path("/Users/m1/builds/notebook-recovery-ios-f19b6fc7/evidence/build-03-80630aa1")
  ev.mkdir(exist_ok=True)
  p=ev/"RUN.json"
  if not p.exists():
   p.write_text(json.dumps({"state":"PREFLIGHT_FAILED","sourceSHA":"80630aa1c4f958004445bf492bfed22c3c5218a3","driver_pid":__import__("os").getpid(),"failure":str(error),"traceback":traceback.format_exc(),"nativeStarted":False,"finished":time.time()},indent=2)+"\n")
  raise
