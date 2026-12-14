import pathlib,json,zipfile,io,hashlib,stat,subprocess,datetime,os
root=pathlib.Path("/mnt/development/projects/notebook-uikit-context9-ci-ilan-3ebed39c/build/CONTEXT9-CUSTODY01")
raw=root/"raw";source="b7d5a7fa98dda27c34873b32fb8e011323bdb8d2";repo=root.parent.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads((raw/name).read_text())
index=read("EVIDENCE-INDEX.json");assert index["sourceSHA"]==source and len(index["files"])==94
for row in index["files"]:
 p=raw/"evidence"/row["path"];b=p.read_bytes();assert len(b)==row["bytes"] and sha(b)==row["sha256"],row["path"]
manifest=read("evidence/SOURCE-MANIFEST-CONTEXT9.json");assert manifest["notebookSHA"]==source and len(manifest["files"])==450
tree=subprocess.check_output(["git","ls-tree","-rz",source,"--","Config","Packages/NotebookKit","Packages/NotesSyncKit"],cwd=repo,timeout=20)
tree_map={}
for item in tree.split(b"\0"):
 if not item:continue
 head,path=item.split(b"\t",1);mode,kind,obj=head.decode().split()
 tree_map[path.decode()]={"mode":mode,"blob":obj}
objects=subprocess.run(["git","cat-file","--batch"],input=("\n".join(x["gitBlob"] for x in manifest["files"])+"\n").encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=repo,check=True,timeout=30).stdout
at=0
for row in manifest["files"]:
 end=objects.index(b"\n",at);header=objects[at:end].decode().split();size=int(header[2]);data=objects[end+1:end+1+size];at=end+2+size
 p=row["path"].removeprefix("source/");assert tree_map[p]=={"mode":row["gitMode"],"blob":row["gitBlob"]}
 assert header[:2]==[row["gitBlob"],"blob"] and len(data)==row["bytes"] and sha(data)==row["sha256"],p
assert at==len(objects)
pm=read("evidence/CURRENT-PRODUCTS-MANIFEST.json");assert pm["sourceSHA"]==source and len(pm["files"])==319
ret=read("evidence/PRODUCTS-RETENTION.json")
with zipfile.ZipFile(root/"artifact.zip") as outer:
 data=outer.read("Products.zip")
 product_sha=sha(data)
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  items=z.infolist();assert len({i.filename for i in items})==len(items)
  regular={i.filename:i for i in items if not i.is_dir() and not i.filename.startswith("__MACOSX/")}
  extra=[i for i in items if not i.is_dir() and i.filename.startswith("__MACOSX/")]
  assert len(regular)==319 and len(extra)==2
  total=0
  for row in pm["files"]:
   i=regular["Products/"+row["path"]]
   assert i.file_size==row["bytes"] and stat.S_IMODE(i.external_attr>>16)==int(row["mode"],8),row["path"]
   assert not stat.S_ISLNK(i.external_attr>>16)
   h=hashlib.sha256()
   with z.open(i) as f:
    for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
   assert h.hexdigest()==row["sha256"],row["path"];total+=i.file_size
  assert z.testzip() is None
assert product_sha == ret["archiveSHA256"] and len(data) == ret["archiveBytes"] and ret["members"] == 319
assert sha((raw/"evidence/CURRENT-PRODUCTS-MANIFEST.json").read_bytes()) == ret["manifestSHA256"]
b=read("evidence/BUILD-RESULT.json");n=read("evidence/RESULT.json");c=read("evidence/PHYSICAL-CLOSURE.json");native=read("evidence/NATIVE-STATE-CLOSURE.json")
assert b["sourceSHA"]==n["sourceSHA"]==native["sourceSHA"]==source
assert b["status"]=="PASS_BFT_SIGNATURES_RESOURCES" and b["exitCode"]==b["resolveExitCode"]==0 and b["signatureCount"]==4
assert n["nativeObservation"]["status"]=="NOT_RUN" and n["nativeObservation"]["executedCases"]==0
assert (raw/"evidence/uikit-test/test.log").stat().st_size==0
assert not (raw/"evidence/uikit-test/Tests.xcresult").exists()
assert c["status"]=="OWNED_SCOPE_PHYSICALLY_CLOSED" and c["nativeStatus"]=="NOT_RUN"
assert c["nativeStateClosure"]["receiptSHA256"]==sha((raw/"evidence/NATIVE-STATE-CLOSURE.json").read_bytes())
assert native["source"]["entryCount"]==450 and not native["source"]["mismatches"]
assert native["ownedSimulatorReturn"]["state"]=="Shutdown"
exits=[]
for p in sorted((raw/"evidence").rglob("OWNED-PHASE-EXIT-*.json")):
 r=json.loads(p.read_text());assert r["childReaped"] and r["ownedGroupClosed"] and r["ownedGroupStillExists"] is False
 exits.append({"path":str(p.relative_to(raw)),"phase":r["phase"],"identity":r["identity"],"seconds":r["seconds"],"returncode":r["returncode"],"timedOut":r["timedOut"]})
assert len(exits)==7
for key in ["samples","nativeReturnAbsenceSamples"]:
 assert len(c[key])==2 and all(x["matched"]==[] for x in c[key])
assert len(c["guiClosure"])==2 and all(x["absent"] for x in c["guiClosure"])
result={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"BUILD_PRODUCTS_SOURCE_AND_RECORDED_CLOSURE_QUALIFIED","runID":49180911788,"jobID":151293284459,"runnerID":1000034080,"sourceSHA":source,"controlSHA":"34fb6217c0360a6852c85a96295bd29de02f1072","rawIndexedFiles":94,"sourceFiles":450,"sourceBytes":sum(x["bytes"] for x in manifest["files"]),"productsFiles":319,"productsBytes":total,"productsZipBytes":len(data),"productsZipSHA256":product_sha,"productsCRC":"PASS","appleDoubleFiles":[x.filename for x in extra],"nativeStatus":"NOT_RUN","actualStarts":0,"testLogBytes":0,"testXcresultPresent":False,"BFTSeconds":b["ownedPhaseClosure"]["seconds"],"originalPhaseExits":exits,"closureSHA256":sha((raw/"evidence/PHYSICAL-CLOSURE.json").read_bytes()),"artifactSHA256":sha((root/"artifact.zip").read_bytes()),"priorAttemptsRewritten":False,"newNativeRun":False,"expandedProducts":False}
p=root/"QUALIFICATION.json";assert not p.exists();p.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"path":str(p),"sha256":sha(p.read_bytes()),"result":result},ensure_ascii=False))
