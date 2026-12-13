import sys
sys.dont_write_bytecode=True
import os,stat,json,hashlib,datetime,socket
def read_p69_preload(path,plan):
 assert os.getuid()==0 and sys.platform=="darwin" and socket.gethostname()==plan["hostname"]
 assert type(path) is str and path==plan["expectedExistingUploadBase"]+"/"+plan["targetRelativePath"]
 assert os.path.isabs(path) and os.path.normpath(path)==path
 parts=path.split("/")[1:];assert parts and all(p not in ("",".","..") for p in parts)
 dirs=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 fd=None
 def identity(s):
  return {"device":str(s.st_dev),"inode":str(s.st_ino),"mode":int(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
 try:
  for part in parts[:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=dirs)
   os.close(dirs);dirs=child
  fd=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=dirs)
  before=os.fstat(fd)
  assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==plan["payloadBytes"]<plan["maximumReadBytes"]
  assert before.st_blocks*512<=plan["originalNEWBytes"]
  chunks=[];total=0
  while True:
   chunk=os.read(fd,min(65536,plan["maximumReadBytes"]+1-total))
   if not chunk:break
   chunks.append(chunk);total+=len(chunk);assert total<=plan["maximumReadBytes"]
  raw=b"".join(chunks)
  after=os.fstat(fd);leaf=os.stat(parts[-1],dir_fd=dirs,follow_symlinks=False)
  assert identity(before)==identity(after)==identity(leaf),"Preload identity changed during bounded read"
  assert len(raw)==plan["payloadBytes"] and hashlib.sha256(raw).hexdigest()==plan["payloadSHA256"]
  ad_lines=[line for line in raw.split(b"\n") if line.startswith(b"AD=json.loads(")]
  assert len(ad_lines)==1 and len(ad_lines[0])==plan["payloadADLineBytes"] and hashlib.sha256(ad_lines[0]).hexdigest()==plan["payloadADLineSHA256"]
  assert datetime.datetime.now(datetime.timezone.utc)>datetime.datetime.fromisoformat(plan["payloadExpiredAtUTC"]),"Prepared payload must remain expired"
  return raw,{"path":path,"identity":identity(after),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"adLineSHA256":plan["payloadADLineSHA256"],"parentWalkNoFollow":True,"regularFile":True,"singleLink":True,"expiredPayload":True}
 finally:
  if fd is not None:os.close(fd)
  os.close(dirs)

CFG=json.loads("{\"path\":\"/Users/m1/sentinelx/uploads/notebook-p69-existing-preview01-3ffe18bd-c9ed1586f6045a164e8ef5dbe552497478d957aca91db87de021820d02e42272.expired.py\",\"plan\":{\"schema\":\"NotebookP69ImportPreloadedTransport.v1\",\"state\":\"SOURCE_ONLY_NOT_AUTHORIZED\",\"owner\":\"/root/apple_notes_sync\",\"originalSourceCommit\":\"54c01c45f6b91fdd0b5e212c866608239297444d\",\"originalBinderSHA256\":\"bc76a1d212c9959814e1750aa5fc6ad2c4c306a3bd22578395fa069ce41000bd\",\"originalSupervisorSHA256\":\"fc5f2945db57379b26e2298053fd40ba0589fccdb51b287a2e0b9a06f1c21e33\",\"originalPlanSHA256\":\"e4570cd00664cc00933a0c0c38cfa753092f617b9460ba04b7d532f635116f57\",\"failureCommit\":\"19f175e1ecbc60d301aa0b41548f3b3d17b2f579\",\"payloadPath\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-existing-preview-continuation-01/OBSERVE-PREPARED.expired.py\",\"payloadSHA256\":\"c9ed1586f6045a164e8ef5dbe552497478d957aca91db87de021820d02e42272\",\"payloadBytes\":123987,\"payloadADLineSHA256\":\"22ec3225b69af924ed342b6d25eeca2654f35949308eb1d58598a8b400250a1d\",\"payloadADLineBytes\":1556,\"payloadExpiredAtUTC\":\"2026-12-12T20:11:59.239+00:00\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"targetRelativePath\":\"notebook-p69-existing-preview01-3ffe18bd-c9ed1586f6045a164e8ef5dbe552497478d957aca91db87de021820d02e42272.expired.py\",\"expectedExistingUploadBase\":\"/Users/m1/sentinelx/uploads\",\"uploadOverwrite\":false,\"actualUploadPath\":null,\"actualUploadReceipt\":null,\"actualStageVerification\":null,\"uploadRuntimeAuthority\":null,\"importRuntimeAuthority\":null,\"maximumReadBytes\":131072,\"maximumSourceBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"originalStartBySeconds\":10,\"originalWholeSeconds\":60,\"originalWorkSeconds\":40,\"originalClosureSeconds\":20,\"originalRAMBytes\":268435456,\"originalNEWBytes\":33554432,\"stageSemantics\":\"Upload one expired code-data file only; no execute, UI or Notes. Fresh import AD is not minted until actual stage custody is complete.\",\"uploadToolSemantics\":{\"tool\":\"sentinel_upload_file\",\"content\":\"content_base64\",\"target\":\"relative to configured upload base\",\"overwrite\":false,\"traversalRejected\":true,\"parentExclusivityClaim\":false,\"returnSchemaAssumed\":false,\"timeoutAssumed\":false},\"preservation\":{\"originalSupervisor\":true,\"originalOperator\":false,\"originalPhysical\":true,\"originalPlan\":false,\"originalBindP69Import\":false,\"QEPathsUnchanged\":false,\"originalInputs30\":true,\"priorJournal18\":true,\"originalFailurePreserved\":true,\"originalPlanOnlyPhaseAndQENamespaceChanged\":false,\"originalBindP69ImportOnlyPlanSHAChanged\":false,\"completed01NamespaceUnmodified\":true,\"completed02NamespaceUnmodified\":true,\"completed03NamespaceUnmodified\":true,\"originalOperatorOnlyOpenDiscoveryReplaced\":true,\"originalAddCaptureProtectionClosureUnchanged\":true},\"unknownUpload\":\"Read/reconcile only the exact target under separate authority; never replay an unknown upload or set overwrite true\",\"noAutomaticRetry\":true,\"noAutomaticSuccessor\":true,\"GCPFilesystemWrites\":false,\"sourceOnly\":true,\"readerSHA256\":\"961c32860533f93ac74bf78cd6f71655a8a536bad69225f9cd1b774f007ae624\",\"preparedBinderSHA256\":\"2f9c1a922edd2562193b273bbf216953e0dab23a67ee1aa1c91447375cf78f33\",\"preparedPlanSHA256\":\"3be98e81d31d011fe3343de399a7aa4e5c732823c635bb2e2ff713283c0be200\",\"completedObserveCommit\":\"efaf51b1c23fc29242b41bd63acd2f3df0ceffa5\",\"payloadKind\":\"EXISTING_PREVIEW_CONTINUATION01_EXPIRED_FALSE_AD_CODE_DATA\",\"completedCloseCommit\":\"b08a9cdc32f7c89141a050a210a7b7584c79afa2\",\"requiredCurrentPreviewObservationCommit\":\"0627bfa0df376b68288acf1ce4719fcfe66d280c\",\"actualCurrentPreviewAcceptance\":null},\"uploadReceiptSHA256\":\"b448bb06eda0e8f9ce221c4ffe5a72f6bb741d8dbed7555c61d0c7347362d11c\",\"preloadPlanSHA256\":\"ed9dd39d4301afbdd061e652bc1647db9748f29c948108b052ff2137d47ac67c\"}")
raw,item=read_p69_preload(CFG['path'],CFG['plan'])
print(json.dumps({'phase':'P69_IMPORT_PRELOAD_VERIFIED','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':{'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp()},'preload':item,'preloadPlanSHA256':CFG['preloadPlanSHA256'],'readerSHA256':CFG['plan']['readerSHA256'],'uploadReceiptSHA256':CFG['uploadReceiptSHA256'],'newChildren':0,'filesystemWrites':False,'payloadExecuted':False,'UICalls':0,'NotesCalls':0},sort_keys=True,separators=(',',':')),flush=True)
