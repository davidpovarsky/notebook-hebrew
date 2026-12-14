import pathlib,subprocess,json,os,re,fcntl,importlib.util,traceback
root=pathlib.Path("/Users/m1/builds/notebook-gilad-v5-56df3cb9-webarchive")
ev=root/"candidate/evidence";ev.mkdir(parents=True,exist_ok=False)
spec=importlib.util.spec_from_file_location("original_uikit",root/"original_uikit.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.EV=ev;m.PHASE="test"
stage=json.loads((root/"STAGE.json").read_text());source="873bd530f9f11491640147bac25d73e203d8df55"
assert stage["source"]==source
env=os.environ.copy();env["DEVELOPER_DIR"]="/Applications/Xcode.app/Contents/Developer"
assert "GIT_CONFIG_COUNT" not in env and "NOTEBOOK_UNIFIED_DOCUMENTS_ROOT" not in env
def source_check():
 return [r["path"] for r in stage["files"] if not(root/r["path"]).is_file() or (root/r["path"]).is_symlink() or m.sha(root/r["path"])!=r["sha256"] or ((root/r["path"]).stat().st_mode&0o777)!=r["mode"]]
def capacity(phase):
 vm=subprocess.check_output(["/usr/bin/vm_stat"],text=True);page=int(re.search(r"page size of (\d+) bytes",vm).group(1))
 available=sum(int(re.search(r"Pages "+n+r":\s+(\d+)",vm).group(1)) for n in ["free","inactive","speculative"])*page
 pressure=int(subprocess.check_output(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"],text=True))
 s=os.statvfs("/System/Volumes/Data");disk=s.f_bavail*s.f_frsize
 row={"at":m.utc(),"phase":phase,"availableRAMBytes":available,"pressure":pressure,"freeDiskBytes":disk,"ownRAMForecastBytes":2*1024**3,"ownNewDiskForecastBytes":2*1024**3,"peerRAMMarginBytes":int(6.5*1024**3),"hostRAMReserveBytes":int(2.5*1024**3),"forecastNotMeasuredPeak":True,"vmStat":vm}
 m.save("CAPACITY-"+phase+".json",row)
 assert pressure==1 and available>11*1024**3 and disk>10*1024**3,row
 return row
result={"sourceSHA":source,"startedUTC":m.utc(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"status":"NOT_RUN","candidateProductionFix":True}
plan=json.loads((root/"STORAGE-PLAN.json").read_text())
lockpath=pathlib.Path("/Users/m1/.local/state/mac-storage/locks")/plan["workspace_lock_key"]
with lockpath.open("a") as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 try:
  assert not source_check()
  assert subprocess.check_output(["/usr/bin/xcodebuild","-version"],env=env,text=True).strip()=="Xcode 27.0\nBuild version 27A266a"
  pins=json.loads((root/"Packages/NotesSyncKit/Package.resolved").read_text())["pins"]
  assert len(pins)==1 and pins[0]["state"]=={"revision":"8397a860c6955924b584c50c5265c6aac0970015","version":"2.14.4"}
  common=["--package-path",str(root/"Packages/NotesSyncKit"),"--scratch-path",str(root/".build"),"--cache-path",str(root/"private-cache"),"--config-path",str(root/"config"),"--security-path",str(root/"security"),"--force-resolved-versions","--skip-update"]
  gate=capacity("resolve")
  m.save("ENTRY.json",{**result,"host":"Mac1-M4","capacity":gate,"lockPath":str(lockpath),"originalDriverSHA256":m.sha(root/"original_uikit.py"),"packagePins":pins})
  print(json.dumps({"entry":m.utc(),"controllerPID":os.getpid(),"source":source,"capacity":gate}),flush=True)
  code,closure=m.run_owned(["/usr/bin/xcrun","swift","package",*common,"resolve"],root,env,timeout=180,phase="resolve")
  result["resolveExit"]=code
  assert code==0
  checkouts=list((root/".build/checkouts").iterdir());assert len(checkouts)==1
  dep=checkouts[0]
  revision=subprocess.check_output(["/usr/bin/git","--no-optional-locks","-C",str(dep),"rev-parse","HEAD"],text=True).strip()
  dirty=subprocess.check_output(["/usr/bin/git","--no-optional-locks","-C",str(dep),"status","--porcelain"],text=True)
  assert revision==pins[0]["state"]["revision"] and not dirty
  m.save("DEPENDENCY-VERIFIED.json",{"path":str(dep),"revision":revision,"status":dirty,"packageResolvedSHA256":m.sha(root/"Packages/NotesSyncKit/Package.resolved")})
  capacity("test")
  code,closure=m.run_owned(["/usr/bin/xcrun","swift","test",*common,"--jobs","2","--filter",'NotesRichArchiveRelativeResourceTests|NotesRichArchiveTests/(testWholeArchivePreservesRichRunsAndEmbeddedBytes|testUnsafeHTMLAndResourceURLsNeverBecomeActive|testRejectsCorruptAndConflictingResources)|NotesRichArchiveTableTests/testRTLParagraphsAndCellAttachmentKeepTheirOriginalBytes'],root,env,timeout=360,phase="test")
  result["testExit"]=code;result["testClosure"]=closure
  log=(ev/"test.log").read_text()
  events=re.findall(r"Test Case '-\[(?:\w+\.)?(\w+) (\w+)\]' (started|passed|failed)",log)
  cases=[(cls+"/"+name,status) for cls,name,status in events]
  result["caseEvents"]=cases;result["testLogSHA256"]=m.sha(ev/"test.log")
  expected=set(['NotesRichArchiveRelativeResourceTests/testRelativePercentEncodedResourceKeepsItsPositionAndBytes', 'NotesRichArchiveRelativeResourceTests/testRelativeExactURLWinsOverDecodedAlias', 'NotesRichArchiveRelativeResourceTests/testAmbiguousRelativeDecodedAliasesAreRetainedWithoutGuessing', 'NotesRichArchiveRelativeResourceTests/testRelativeResourceDoesNotUseAnotherDirectorysMatchingBasename', 'NotesRichArchiveTests/testWholeArchivePreservesRichRunsAndEmbeddedBytes', 'NotesRichArchiveTests/testUnsafeHTMLAndResourceURLsNeverBecomeActive', 'NotesRichArchiveTests/testRejectsCorruptAndConflictingResources', 'NotesRichArchiveTableTests/testRTLParagraphsAndCellAttachmentKeepTheirOriginalBytes'])
  starts=[n for n,s in cases if s=="started"];failed=[n for n,s in cases if s=="failed"];passed=[n for n,s in cases if s=="passed"]
  result.update({"testsStarted":len(starts),"passed":passed,"failed":failed})
  assert len(starts)==8 and set(starts)==expected
  assert code==0 and not failed and len(passed)==8 and set(passed)==expected
  result["status"]="CANDIDATE_ORIGINAL4_PLUS_REGRESSION4_PASS"
 except BaseException as e:
  result["failure"]=repr(e);result["traceback"]=traceback.format_exc()
 finally:
  result["sourceChanges"]=source_check()
  result["finishedUTC"]=m.utc();m.save("RESULT.json",result);print(json.dumps(result),flush=True)
 assert not result.get("failure") and not result["sourceChanges"],result
