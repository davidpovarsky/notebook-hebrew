import pathlib,json,hashlib,subprocess,os,datetime,time,signal,re
root=pathlib.Path("/Users/m1/builds/notebook-recovery-nextcloud-f19b6fc7")
source=root/"source";ev=root/"evidence";m=json.loads((root/"inputs/SOURCE.json").read_text())
assert not (ev/"RUN.json").exists() and not (ev/"RESULT.json").exists()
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
plan=json.loads((ev/"storage-plan.json").read_text())
command=["swift","test","--jobs","2","--package-path",str(source/"Packages/NotebookKit"),"--scratch-path","/Users/m1/caches/DerivedData/notebook-recovery-nextcloud-f19b6fc7","--cache-path",plan["packages"],"--disable-automatic-resolution","--skip-update","--filter","NextcloudSyncManagerTests"]
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
toolchain=subprocess.check_output(["swift","--version"],text=True)
xcode=subprocess.check_output(["xcodebuild","-version"],text=True)
(ev/"runner.py").write_text(pathlib.Path(__file__).read_text())
log=ev/"native.log"
with log.open("wb") as out:
 p=subprocess.Popen(command,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
 run={"sourceSHA":m["sourceSHA"],"sourceTree":m["sourceTree"],"command":command,"startedAt":start,"pid":p.pid,"toolchain":toolchain,"xcode":xcode,"freeBytesBefore":free,"estimatedIncrementalBytes":estimated,"OSMarginBytes":margin,"sourceFilesVerified":len(m["files"])}
 (ev/"RUN.json").write_text(json.dumps(run,indent=2)+"\n")
 timedout=False
 try:rc=p.wait(timeout=540)
 except subprocess.TimeoutExpired:
  timedout=True
  os.killpg(p.pid,signal.SIGTERM)
  try:rc=p.wait(timeout=10)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
text=log.read_text(errors="replace")
selectors=["testPauseRetainsOwnershipUntilCompletionAndResumesExplicitly","testParentCancellationReachesOwnedWorkAndCannotReleaseItEarly"]
casePass={s:bool(re.search(r"Test Case .*"+re.escape(s)+r".* passed",text)) for s in selectors}
mismatches=verify()
st=os.statvfs("/System/Volumes/Data")
result=dict(run,endedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),exitCode=rc,timedOut=timedout,casePass=casePass,sourceMismatches=mismatches,freeBytesAfter=st.f_bavail*st.f_frsize,logBytes=log.stat().st_size,logSHA256=hashlib.sha256(log.read_bytes()).hexdigest(),outcome="PASSED" if rc==0 and all(casePass.values()) and not mismatches and not timedout else "FAILED")
(ev/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
