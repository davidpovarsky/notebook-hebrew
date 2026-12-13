import pathlib,json,subprocess,hashlib,zipfile,plistlib,datetime,re,io
repo=pathlib.Path("/mnt/development/projects/notebook-uikit-scroll-restoration3-reuse-ci-ilan-3ebed39c")
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(v):return hashlib.sha256(v).hexdigest()
def sha(p):return digest(p.read_bytes())
def git(*args):return subprocess.check_output(["git",*args],cwd=repo,timeout=30)
def read(p):return json.loads(p.read_text())
target={"name":"scroll3","base":"/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01","source":"b533771df231b81d624708a005833854b558101c","control":"6f9458b201fa4d3fe1bd1ec7bd381ad7781e1969","folder":"Tools/Validation/editor-uikit-scroll-restoration3","manifest":"SOURCE-MANIFEST-SCROLL-RESTORATION3.json","run":49170815895,"job":151260949094}
target["artifact"]=read(pathlib.Path(target["base"])/"ARTIFACTS-TERMINAL.json")["artifacts"][0]["id"]
targets=[target]
for r in targets:
 b=pathlib.Path(r["base"]);a=b/("artifact-"+str(r["artifact"]));e=a/"evidence";index=read(a/"EVIDENCE-INDEX.json")
 assert index["sourceSHA"]==r["source"]
 files=index["files"];assert len(files)==len({x["path"] for x in files})
 assert {x["path"] for x in files}=={str(x.relative_to(e)) for x in e.rglob("*") if x.is_file()}
 for f in files:
  p=e/f["path"];assert p.stat().st_size==f["bytes"] and sha(p)==f["sha256"],f["path"]
 c=read(e/"CI-CONTEXT.json");assert c["sourceSHA"]==r["source"] and c["ciCommit"]==r["control"] and int(c["githubRunID"])==r["run"]
 for path,h in c["controlFiles"].items():assert digest(git("show",r["control"]+":"+path))==h,path
 m=read(e/r["manifest"]);assert m["notebookSHA"]==r["source"] and len(m["files"])==450
 assert m==json.loads(git("show",r["control"]+":"+r["folder"]+"/original-source-manifest.json"))
 public_manifest=json.loads(git("show",r["control"]+":"+r["folder"]+"/manifest.json"))
 assert [dict(x,path=x["path"].removeprefix("source/")) for x in m["files"]]==public_manifest["files"]
 refs=m["files"];blobout=git("cat-file","--batch") if False else subprocess.run(["git","cat-file","--batch"],cwd=repo,input=("".join(x["gitBlob"]+"\n" for x in refs)).encode(),capture_output=True,timeout=30)
 assert blobout.returncode==0
 data=blobout.stdout;off=0;total=0
 tree={}
 for line in git("ls-tree","-r",r["source"]).decode().splitlines():
  lead,path=line.split("\t",1);mode,typ,blob=lead.split();tree[path]=(mode,blob)
 for f in refs:
  end=data.index(b"\n",off);header=data[off:end].decode().split();assert header[:2]==[f["gitBlob"],"blob"]
  size=int(header[2]);body=data[end+1:end+1+size];off=end+1+size+1
  path=f["path"].removeprefix("source/")
  assert tree[path]==(f["gitMode"],f["gitBlob"])
  assert size==f["bytes"] and digest(body)==f["sha256"] and int(f["gitMode"],8)&0o777==int(f["mode"],8),path
  total+=size
 assert off==len(data)
 pc=read(e/"PHYSICAL-CLOSURE.json");co=read(e/"COORDINATOR-RESULT.json")
 assert pc["coordinatorResultSHA256"]==sha(e/"COORDINATOR-RESULT.json")
 assert pc["sourceUnchanged"] and pc["nativeStateClosure"]["sourceFiles"]==450 and not pc["nativeStateClosure"]["sourceMismatches"]
 assert sha(e/"NATIVE-STATE-CLOSURE.json")==pc["nativeStateClosure"]["receiptSHA256"]
 run=read(b/"RUN-TERMINAL.json");jobs=read(b/"JOBS-TERMINAL.json")
 assert run["id"]==r["run"] and run["head_sha"]==r["control"] and run["status"]=="completed"
 job=next(x for x in jobs["jobs"] if x["id"]==r["job"]);assert job["status"]=="completed"
 plists=[plistlib.loads(p.read_bytes()) for p in sorted((e/"GUI").glob("*.plist"))]
 q={"schema":1,"at":now(),"sourceSHA":r["source"],"controlSHA":r["control"],"runID":r["run"],"jobID":r["job"],"runnerID":job.get("runner_id"),"providerConclusion":run["conclusion"],"producerFileCount":len(files),"producerIndexSHA256":sha(a/"EVIDENCE-INDEX.json"),"everyProducerFileSHAAndSizeVerified":True,"controlsCheckedAgainstExactGitCommit":len(c["controlFiles"]),"sourceFilesVerified":len(refs),"sourceBytesVerified":total,"sourceGitModesBlobsBytesAndSHA256Verified":True,"physicalRawSHA256":sha(e/"PHYSICAL-CLOSURE.json"),"rawPhysicalStatus":pc["status"],"originalRawUnchanged":True,"fullJobRawSHA256":sha(b/"FULL-JOB-RAW.log"),"nativeStatus":"NOT_RUN"}

 assert len(files)==127 and len(plists)==2
 for p in plists:
  phase=p["Label"].rsplit("-",1)[1];assert phase in ("build","test")
  assert p["Label"]=="com.notebook.qa.editor-uikit-scroll-restoration3."+c["runKey"]+"-"+phase
  assert p["ProgramArguments"][2]==c["source"]+"/"+r["folder"]+"/"+phase+"_only.py"
  assert any(x["label"]==p["Label"] and x["absent"] for x in pc["guiClosure"])
 assert pc["status"]=="OWNED_SCOPE_PHYSICALLY_CLOSED" and pc["nativeStatus"]=="PASSED"
 assert pc["nativeStateClosure"]["ownedSimulatorReturn"]["state"]=="Shutdown" and pc["originalLocalLockAvailable"] and pc["nextPhaseAllocation"]==0
 assert all(not x["matched"] for key in ["samples","nativeReturnAbsenceSamples"] for x in pc[key])
 phases=[]
 for path in sorted(e.glob("uikit-*/OWNED-PHASE-EXIT-*.json")):
  row=read(path);process=read(path.parent/("PROCESS-"+row["phase"]+".json"))
  assert row["identity"]==process["identity"] and row["childReaped"] and row["ownedGroupClosed"] and not row["ownedGroupStillExists"] and row["leaderIdentityAfter"] is None
  if row["phase"] != "diagnostic-sample": assert row["returncode"]==0 and not row["timedOut"] and not row["cleanupActions"]
  phases.append({"path":str(path.relative_to(e)),"phase":row["phase"],"pid":row["pid"],"identity":row["identity"],"seconds":row["seconds"],"returncode":row["returncode"],"timedOut":row["timedOut"]})
 assert len([p for p in phases if p["phase"] != "diagnostic-sample"])==8
 for phase in ("build","test"):
  worker=read(e/(phase.upper()+"-WORKER.json"));captured=co[phase]
  assert captured["originalWorkerIdentity"]==worker["originalDarwinIdentity"] and captured["originalWorkerAbsent"]
  assert captured["guiTerminal"]["pid"] is None and captured["guiTerminal"]["target"].endswith("com.notebook.qa.editor-uikit-scroll-restoration3."+c["runKey"]+"-"+phase)
 bft=read(e/"BUILD-RESULT.json");native=read(e/"RESULT.json");pin=json.loads(git("show",r["control"]+":"+r["folder"]+"/REUSED-BUILD-INPUT.json"))
 admission=read(e/"REUSED-BUILD-ADMISSION.json")
 donor=pathlib.Path(pin["GCPArchiveCustody"]);assert donor==pathlib.Path("/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/ci01/artifact-16699367472")
 assert len(pin["pinnedReceipts"])==15 and pin["sourceSHA"]==r["source"] and pin["runID"]==49167631516
 assert sha(donor/"EVIDENCE-INDEX.json")==pin["evidenceIndexSHA256"]
 donor_index=read(donor/"EVIDENCE-INDEX.json");assert len(donor_index["files"])==pin["evidenceFileCount"]==94
 for path,h in pin["pinnedReceipts"].items():assert sha(donor/"evidence"/path)==h
 for row in donor_index["files"]:
  f=donor/"evidence"/row["path"];assert f.stat().st_size==row["bytes"] and sha(f)==row["sha256"]
 assert sha(donor.parent/(donor.name+".zip"))==pin["artifactSHA256"]

 assert bft["outcome"]=="RETAINED_BUILD_QUALIFIED_TESTS_NOT_RUN" and bft["status"]=="PASS_RETAINED_BFT_SIGNATURES_RESOURCES" and bft["resolveExitCode"]==0
 assert bft["compileInvoked"] is False and bft["retainedBuildRunID"]==49167631516
 assert admission["inputSHA256"]==digest(git("show",r["control"]+":"+r["folder"]+"/REUSED-BUILD-INPUT.json")) and admission["compileInvoked"] is False and admission["sameXcodeSDKRuntime"] and admission["generatedDescriptorUnchanged"]
 assert admission["priorRunID"]==pin["runID"] and admission["priorBuildReceiptSHA256"]==pin["pinnedReceipts"]["BUILD-RESULT.json"] and admission["priorPhysicalReceiptSHA256"]==pin["pinnedReceipts"]["PHYSICAL-CLOSURE.json"]
 assert native["outcome"]=="PASSED" and native["status"]=="NATIVE3_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE" and native["executedCases"]==native["testCountPassed"]==3
 ns={"__name__":"original_qualification_readback"}
 exec(compile(git("show",r["control"]+":"+r["folder"]+"/unit_acceptance.py"),"original_unit_acceptance.py","exec"),ns)
 summary=read(e/"uikit-test/XCRESULT-summary.json");tree=read(e/"uikit-test/XCRESULT-tests.json");expected=read(e/"uikit-test/EXPECTED-TESTS.json");log=(e/"uikit-test/test.log").read_text()
 assert expected==json.loads(git("show",r["control"]+":"+r["folder"]+"/EXPECTED-UIKIT-SCROLL-RESTORATION3.json"))
 qualified=ns["qualify_xcresult"](summary,tree,log,expected["caseIdentifiers"])
 assert expected["count"]==3 and total==9066379 and len(c["controlFiles"])==15
 assert qualified==native["qualification"]==read(e/"uikit-test/EXACT3-QUALIFICATION.json")
 assert native["testLogSHA256"]==sha(e/"uikit-test/test.log")
 sig=read(e/"uikit-build/SIGNATURES.json");assert len(sig)==bft["signatureCount"]==4 and all(x["exitCode"]==0 for x in sig) and bft["frameworkResourcesVerified"]
 graph=read(e/"uikit-build/RESOLVED-GRAPH.json");assert graph["lockSHA256"]=="35b29641565c16aaffddf1e853ae6ef3ac79b467fb17123c548b9f8498476660"
 assert len(graph["pins"])==4 and all(graph["checkouts"][p["identity"]]["head"]==p["state"]["revision"] and graph["checkouts"][p["identity"]]["status"]=="" for p in graph["pins"])
 ret=read(e/"PRODUCTS-RETENTION.json");pm=read(e/"CURRENT-PRODUCTS-MANIFEST.json")
 assert ret["sourceSHA"]==pm["sourceSHA"]==r["source"] and ret["status"]=="EXACT_PRODUCTS_ARCHIVED" and ret["members"]==len(pm["files"])==319
 assert ret["manifestSHA256"]==sha(e/"CURRENT-PRODUCTS-MANIFEST.json")==pin["pinnedReceipts"]["CURRENT-PRODUCTS-MANIFEST.json"]
 assert sum(x.get("bytes",0) for x in pm["files"])==pin["productsLogicalBytes"]==254323609
 outer_path=b/("artifact-"+str(r["artifact"])+".zip")
 assert outer_path.stat().st_size==83400225 and sha(outer_path)=="04184d1042a883ac7fdf9e3677c752c0c094eab9f54bd3607f6ddcb87820d728"
 assert not (a/"Products.zip").exists()
 with zipfile.ZipFile(outer_path) as outer:
  info=outer.getinfo("Products.zip");assert info.file_size==ret["archiveBytes"] and info.file_size<=96*1024**2
  nested_products=outer.read(info)
 assert len(nested_products)==ret["archiveBytes"] and digest(nested_products)==ret["archiveSHA256"]
 with zipfile.ZipFile(io.BytesIO(nested_products)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  expected_names=set()
  for f in pm["files"]:
   name="Products/"+f["path"];expected_names.add(name);zi=z.getinfo(name);assert zi.file_size<=96*1024**2;body=z.read(zi)
   if "symlink" in f:assert body.decode()==f["symlink"]
   else:assert len(body)==f["bytes"] and digest(body)==f["sha256"],f["path"]
   assert (zi.external_attr>>16)&0o777==int(f["mode"],8),f["path"]
  extra=[x.filename for x in z.infolist() if not x.is_dir() and x.filename not in expected_names]
  assert all(x.startswith("__MACOSX/") for x in extra) and len(extra)==2
 diag=read(e/"uikit-test/STARTUP-DIAGNOSTIC.json");assert not diag["nativeDeadlineChanged"] and not diag["signalsToNativeTarget"]
 q.update({"qualification":"NATIVE3_PASS_WITH_ORIGINAL_STRICT_QUALIFIER_AND_PHYSICAL_CLOSURE","nativeStatus":"PASSED","executedCases":3,"passedCases":3,"failedCases":0,"skippedCases":0,"originalQualifierReadback":qualified,"retainedBuildRequalified":True,"newCompileInvoked":False,"donorRunID":pin["runID"],"donorProductsManifestUnchanged":True,"signatureCount":4,"productMembers":319,"productsLogicalBytes":254323609,"productsArchiveBytes":ret["archiveBytes"],"productsSHA256":ret["archiveSHA256"],"productsManifestSHA256":ret["manifestSHA256"],"everyProductSizeModeSHA256CRCVerified":True,"outerArchiveSHA256":sha(outer_path),"nestedProductsPersistedSeparately":False,"boundedNestedZIPBytes":96*1024**2,"boundedProductMemberBytes":96*1024**2,"all15DonorPinnedReceiptsAnd94RawVerified":True,"AppleDoubleEntries":extra,"testLogBytes":(e/"uikit-test/test.log").stat().st_size,"testLogSHA256":sha(e/"uikit-test/test.log"),"nativeOriginalDeadlineSeconds":360,"phases":phases,"diagnosticStatus":diag["status"],"qualifiedFullPhysicalClosure":True,"allGUIPlistsJoinActualCheckedLabels":True,"allOriginalPhaseChildrenReapedAndGroupsClosed":True,"sourceUnchanged":True,"nextPhaseAllocation":0,"rawUIWarningsPreserved":[x for x in log.splitlines() if "Unbalanced calls" in x],"rawWarningCounts":{"appearance":log.count("Unbalanced calls"),"hapticMissingLibraryLines":sum("hapticpatternlibrary" in x for x in log.splitlines()),"CoreUICatalogLines":sum("CoreUI:" in x for x in log.splitlines())},"scope":"Original three UIKit scroll-restoration methods: new load retires pending placement, a later restore survives the first original0.8s timer and expires no earlier than its own0.8s, and unchanged reentrant UIKit load completion cannot restore a superseded mapping. Original inset/Place/load/timer paths and all15 earlier host methods are retained. No Workspace4 or accepted caret/selection cohort is replayed; no whole-app or device claim."})
 with (b/"QUALIFICATION-01.json").open("x") as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write("\n")
 print(json.dumps({"path":str(b/"QUALIFICATION-01.json"),"sha256":sha(b/"QUALIFICATION-01.json"),"result":q},ensure_ascii=False))
