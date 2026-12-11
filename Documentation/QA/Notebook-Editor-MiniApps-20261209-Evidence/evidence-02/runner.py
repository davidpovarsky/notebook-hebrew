import pathlib,json,hashlib,subprocess,os,datetime,time,signal,re,tarfile
root=pathlib.Path("/Users/m1/builds/notebook-recovery-editor-f19b6fc7")
source=root/"source";ev=root/"evidence-02";m=json.loads((root/"inputs/SOURCE-02.json").read_text())
assert not ev.exists()
ev.mkdir()
prior=json.loads((root/"inputs/SOURCE.json").read_text())
for f in prior["files"]:
 p=source/f["path"]
 assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==f["sha256"],f["path"]
archive=root/"inputs/source-02.tar.gz"
assert hashlib.sha256(archive.read_bytes()).hexdigest()==m["archiveSHA256"]
changed=[]
with tarfile.open(archive,"r:gz") as t:
 for member in t.getmembers():
  assert not member.name.startswith("/") and ".." not in pathlib.PurePosixPath(member.name).parts
  assert member.isfile() or member.isdir()
  if member.isfile():
   data=t.extractfile(member).read();p=source/member.name
   if not p.exists() or p.read_bytes()!=data:
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);p.chmod(member.mode);changed.append(member.name)
assert changed==["Packages/NotebookKit/Tests/NotebookKitTests/NotebookEmbeddedContentTests.swift"],changed
(ev/"SOURCE.json").write_text(json.dumps(m,indent=2)+"\n")
def verify():
 mismatch=[]
 for f in m["files"]:
  p=source/f["path"]
  if not p.is_file() or p.stat().st_size!=f["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=f["sha256"] or (p.stat().st_mode&0o777)!=(int(f["mode"],8)&0o777): mismatch.append(f["path"])
 return mismatch
assert not verify()
st=os.statvfs("/System/Volumes/Data");free=st.f_bavail*st.f_frsize
estimated=3*1024**3;margin=2*1024**3
assert free>estimated+margin,{"free":free,"estimatedIncremental":estimated,"margin":margin}
plan_command=["/Users/m1/.local/bin/mac-storage","plan","--workspace",str(source),"--project","Notebook","--profile","macOS-EditorSDK-Inline-MiniApps-Debug","--dependency-file",str(source/"Packages/NotebookKit/Package.resolved")]
plan_raw=subprocess.check_output(plan_command,text=True);(ev/"storage-plan.json").write_text(plan_raw);plan=json.loads(plan_raw)
scratch="/Users/m1/caches/DerivedData/notebook-recovery-nextcloud-f19b6fc7"
command=["swift","test","--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path",scratch,"--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update","--filter","EditorSDKTests|EditorSDKDraftLifecycleTests|NotebookEmbeddedContentTests"]
selectors=[]
for name in ["EditorSDKTests","EditorSDKDraftLifecycleTests","NotebookEmbeddedContentTests"]:
 text=(source/"Packages/NotebookKit/Tests/NotebookKitTests"/(name+".swift")).read_text()
 selectors += [(name,n) for n in re.findall(r"func (test\w+)\s*\(",text)]
assert len(selectors)==36,len(selectors)
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
toolchain=subprocess.check_output(["swift","--version"],text=True)
xcode=subprocess.check_output(["xcodebuild","-version"],text=True)
(ev/"runner.py").write_text(pathlib.Path(__file__).read_text())
impact={"sourceSHA":m["sourceSHA"],"executedReason":"Restored original EditorSDK and first inline original TextKit/NoteDocument CAS composition; original23 and new13 require actual native compilation and execution.","scope":"EditorSDKTests, EditorSDKDraftLifecycleTests, NotebookEmbeddedContentTests","notClaimed":["actual Hanlin interpreter","full app UI","physical device","release"],"reused":"Nextcloud original2 exact d72940a result unchanged code; no repeat in this job","cacheOwnershipTransfer":"E ACK 2026-12-08T22:32; terminal job_f4d70d651c29 and verified archived evidence retained; root sole next writer"}
(ev/"IMPACT.json").write_text(json.dumps(impact,indent=2)+"\n")
log=ev/"native.log"
with log.open("wb") as out:
 p=subprocess.Popen(command,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
 run={"sourceSHA":m["sourceSHA"],"sourceTree":m["sourceTree"],"command":command,"startedAt":start,"pid":p.pid,"toolchain":toolchain,"xcode":xcode,"freeBytesBefore":free,"estimatedIncrementalBytes":estimated,"OSMarginBytes":margin,"sourceFilesVerified":len(m["files"]),"selectors":selectors}
 (ev/"RUN.json").write_text(json.dumps(run,indent=2)+"\n")
 timedout=False
 try:rc=p.wait(timeout=600)
 except subprocess.TimeoutExpired:
  timedout=True
  os.killpg(p.pid,signal.SIGTERM)
  try:rc=p.wait(timeout=10)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
text=log.read_text(errors="replace")
casePass={c+"."+n:bool(re.search(r"Test Case .*"+re.escape(c)+r".*"+re.escape(n)+r".* passed",text)) for c,n in selectors}
mismatches=verify();st=os.statvfs("/System/Volumes/Data")
result=dict(run,endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),exitCode=rc,timedOut=timedout,casePass=casePass,sourceMismatches=mismatches,freeBytesAfter=st.f_bavail*st.f_frsize,logBytes=log.stat().st_size,logSHA256=hashlib.sha256(log.read_bytes()).hexdigest(),outcome="PASSED" if rc==0 and all(casePass.values()) and not mismatches and not timedout else "FAILED")
(ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"outcome":result["outcome"],"exitCode":rc,"passed":sum(casePass.values()),"expected":len(selectors),"sourceSHA":m["sourceSHA"],"logSHA256":result["logSHA256"],"evidence":str(ev),"diagnostics":"\n".join(x for x in text.splitlines() if ": error:" in x or " failed" in x or "Executed " in x)[-5000:]}))

raise SystemExit(0 if result["outcome"]=="PASSED" else 1)
