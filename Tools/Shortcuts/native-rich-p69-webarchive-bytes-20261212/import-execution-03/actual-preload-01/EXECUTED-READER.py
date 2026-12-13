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

CFG=json.loads("{\"path\":\"/Users/m1/sentinelx/uploads/notebook-p69-import03-3ffe18bd-e573bb4812121f95b6e798bcfdbad11b1a1b0d9400ef926c7f776cdb4503b2a6.expired.py\",\"plan\":{\"schema\":\"NotebookP69ImportPreloadedTransport.v1\",\"state\":\"SOURCE_ONLY_NOT_AUTHORIZED\",\"owner\":\"/root/apple_notes_sync\",\"originalSourceCommit\":\"54c01c45f6b91fdd0b5e212c866608239297444d\",\"originalBinderSHA256\":\"bc76a1d212c9959814e1750aa5fc6ad2c4c306a3bd22578395fa069ce41000bd\",\"originalSupervisorSHA256\":\"fc5f2945db57379b26e2298053fd40ba0589fccdb51b287a2e0b9a06f1c21e33\",\"originalPlanSHA256\":\"e4570cd00664cc00933a0c0c38cfa753092f617b9460ba04b7d532f635116f57\",\"failureCommit\":\"19f175e1ecbc60d301aa0b41548f3b3d17b2f579\",\"payloadPath\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-execution-03/OBSERVE-PREPARED.expired.py\",\"payloadSHA256\":\"e573bb4812121f95b6e798bcfdbad11b1a1b0d9400ef926c7f776cdb4503b2a6\",\"payloadBytes\":122905,\"payloadADLineSHA256\":\"0c715a97464c4f86debb05f589818b9a0632e1edcc49f1f67b87b7929bfb815f\",\"payloadADLineBytes\":1517,\"payloadExpiredAtUTC\":\"2026-12-12T20:11:59.239+00:00\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"targetRelativePath\":\"notebook-p69-import03-3ffe18bd-e573bb4812121f95b6e798bcfdbad11b1a1b0d9400ef926c7f776cdb4503b2a6.expired.py\",\"expectedExistingUploadBase\":\"/Users/m1/sentinelx/uploads\",\"uploadOverwrite\":false,\"actualUploadPath\":null,\"actualUploadReceipt\":null,\"actualStageVerification\":null,\"uploadRuntimeAuthority\":null,\"importRuntimeAuthority\":null,\"maximumReadBytes\":131072,\"maximumSourceBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"originalStartBySeconds\":10,\"originalWholeSeconds\":60,\"originalWorkSeconds\":40,\"originalClosureSeconds\":20,\"originalRAMBytes\":268435456,\"originalNEWBytes\":33554432,\"stageSemantics\":\"Upload one expired code-data file only; no execute, UI or Notes. Fresh import AD is not minted until actual stage custody is complete.\",\"uploadToolSemantics\":{\"tool\":\"sentinel_upload_file\",\"content\":\"content_base64\",\"target\":\"relative to configured upload base\",\"overwrite\":false,\"traversalRejected\":true,\"parentExclusivityClaim\":false,\"returnSchemaAssumed\":false,\"timeoutAssumed\":false},\"preservation\":{\"originalSupervisor\":true,\"originalOperator\":true,\"originalPhysical\":true,\"originalPlan\":false,\"originalBindP69Import\":false,\"QEPathsUnchanged\":false,\"originalInputs30\":true,\"priorJournal18\":true,\"originalFailurePreserved\":true,\"originalPlanOnlyPhaseAndQENamespaceChanged\":true,\"originalBindP69ImportOnlyPlanSHAChanged\":true,\"completed01NamespaceUnmodified\":true,\"completed02NamespaceUnmodified\":true},\"unknownUpload\":\"Read/reconcile only the exact target under separate authority; never replay an unknown upload or set overwrite true\",\"noAutomaticRetry\":true,\"noAutomaticSuccessor\":true,\"GCPFilesystemWrites\":false,\"sourceOnly\":true,\"readerSHA256\":\"961c32860533f93ac74bf78cd6f71655a8a536bad69225f9cd1b774f007ae624\",\"preparedBinderSHA256\":\"435ffdad83f1defa204bec69e3b256780abbb89a90e24feb6562f83a11d3af2c\",\"preparedPlanSHA256\":\"c2801df878912a6a2ec6231facacf8dc3558921729f4db2e9988d4c0d8fb9bd4\",\"completedObserveCommit\":\"f9052a34aff2bd222abe6d35a7baddbe4aa0a796\",\"payloadKind\":\"NEW_NAMESPACE03_EXPIRED_FALSE_AD_CODE_DATA\",\"completedCloseCommit\":\"b08a9cdc32f7c89141a050a210a7b7584c79afa2\",\"requiredReadbackSourceCommit\":\"e022d2f18217aa6b86bd7b44faac20dead186b7e\",\"actualPreviousPreviewAbsence\":null},\"uploadReceiptSHA256\":\"28d7e23f277838bf7d55c8929df87880fc2c28457681c3269f3dd7e7bcf2b533\",\"preloadPlanSHA256\":\"b62bf59ea938f7d351b43fb158b77180ca19104ccfa4ea29c61d4f804098fc72\"}")
raw,item=read_p69_preload(CFG['path'],CFG['plan'])
print(json.dumps({'phase':'P69_IMPORT_PRELOAD_VERIFIED','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':{'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp()},'preload':item,'preloadPlanSHA256':CFG['preloadPlanSHA256'],'readerSHA256':CFG['plan']['readerSHA256'],'uploadReceiptSHA256':CFG['uploadReceiptSHA256'],'newChildren':0,'filesystemWrites':False,'payloadExecuted':False,'UICalls':0,'NotesCalls':0},sort_keys=True,separators=(',',':')),flush=True)
