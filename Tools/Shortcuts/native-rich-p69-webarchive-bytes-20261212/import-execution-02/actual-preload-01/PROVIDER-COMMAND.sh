sudo -n /usr/bin/python3 -c 'import sys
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

CFG=json.loads("{\"path\":\"/Users/m1/sentinelx/uploads/notebook-p69-import02-3ffe18bd-8828447207fce267a2afa29237ff0b36120c09f26fa6a3e44664b41651fe1ef7.expired.py\",\"plan\":{\"schema\":\"NotebookP69ImportPreloadedTransport.v1\",\"state\":\"SOURCE_ONLY_NOT_AUTHORIZED\",\"owner\":\"/root/apple_notes_sync\",\"originalSourceCommit\":\"54c01c45f6b91fdd0b5e212c866608239297444d\",\"originalBinderSHA256\":\"bc76a1d212c9959814e1750aa5fc6ad2c4c306a3bd22578395fa069ce41000bd\",\"originalSupervisorSHA256\":\"fc5f2945db57379b26e2298053fd40ba0589fccdb51b287a2e0b9a06f1c21e33\",\"originalPlanSHA256\":\"e4570cd00664cc00933a0c0c38cfa753092f617b9460ba04b7d532f635116f57\",\"failureCommit\":\"19f175e1ecbc60d301aa0b41548f3b3d17b2f579\",\"payloadPath\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/import-execution-02/OBSERVE-PREPARED.expired.py\",\"payloadSHA256\":\"8828447207fce267a2afa29237ff0b36120c09f26fa6a3e44664b41651fe1ef7\",\"payloadBytes\":122873,\"payloadADLineSHA256\":\"28be9971014d12dc23171ca75f35c65ea89ff4c9f2299ed74e39c841d1c9174a\",\"payloadADLineBytes\":1485,\"payloadExpiredAtUTC\":\"2026-12-12T20:11:59.239+00:00\",\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"hostID\":\"host_4b47bdb65d00e49d\",\"linkID\":\"link_6b05f2866b80819186b74f8c85154eac\",\"targetRelativePath\":\"notebook-p69-import02-3ffe18bd-8828447207fce267a2afa29237ff0b36120c09f26fa6a3e44664b41651fe1ef7.expired.py\",\"expectedExistingUploadBase\":\"/Users/m1/sentinelx/uploads\",\"uploadOverwrite\":false,\"actualUploadPath\":null,\"actualUploadReceipt\":null,\"actualStageVerification\":null,\"uploadRuntimeAuthority\":null,\"importRuntimeAuthority\":null,\"maximumReadBytes\":131072,\"maximumSourceBytes\":131072,\"maximumIndividualArgumentBytes\":131072,\"originalStartBySeconds\":10,\"originalWholeSeconds\":60,\"originalWorkSeconds\":40,\"originalClosureSeconds\":20,\"originalRAMBytes\":268435456,\"originalNEWBytes\":33554432,\"stageSemantics\":\"Upload one expired code-data file only; no execute, UI or Notes. Fresh import AD is not minted until actual stage custody is complete.\",\"uploadToolSemantics\":{\"tool\":\"sentinel_upload_file\",\"content\":\"content_base64\",\"target\":\"relative to configured upload base\",\"overwrite\":false,\"traversalRejected\":true,\"parentExclusivityClaim\":false,\"returnSchemaAssumed\":false,\"timeoutAssumed\":false},\"preservation\":{\"originalSupervisor\":true,\"originalOperator\":true,\"originalPhysical\":true,\"originalPlan\":false,\"originalBindP69Import\":false,\"QEPathsUnchanged\":false,\"originalInputs30\":true,\"priorJournal18\":true,\"originalFailurePreserved\":true,\"originalPlanOnlyPhaseAndQENamespaceChanged\":true,\"originalBindP69ImportOnlyPlanSHAChanged\":true,\"completed01NamespaceUnmodified\":true},\"unknownUpload\":\"Read/reconcile only the exact target under separate authority; never replay an unknown upload or set overwrite true\",\"noAutomaticRetry\":true,\"noAutomaticSuccessor\":true,\"GCPFilesystemWrites\":false,\"sourceOnly\":true,\"readerSHA256\":\"961c32860533f93ac74bf78cd6f71655a8a536bad69225f9cd1b774f007ae624\",\"preparedBinderSHA256\":\"faa580aa4ac3cda0569c1adee40149cc3a5b4d92a3daba19d209e31f025c6a31\",\"preparedPlanSHA256\":\"1ac6b6b81be8257d44de1a7c734df2a230df4c3df4a30376ffc0c01cfe264c91\",\"completedObserveCommit\":\"dd81faba51a451dee90a6aff1d460e691f134e55\",\"payloadKind\":\"NEW_NAMESPACE02_EXPIRED_FALSE_AD_CODE_DATA\"},\"uploadReceiptSHA256\":\"3bc2e08adf480eadfc62ca32037fd363ad9d32b9eb7c4705f7598d94f780c53d\",\"preloadPlanSHA256\":\"2323b564ee21f92e8b8e82aa98454a22bc084d96e09e256367dda882ac9308e7\"}")
raw,item=read_p69_preload(CFG['"'"'path'"'"'],CFG['"'"'plan'"'"'])
print(json.dumps({'"'"'phase'"'"':'"'"'P69_IMPORT_PRELOAD_VERIFIED'"'"','"'"'atUTC'"'"':datetime.datetime.now(datetime.timezone.utc).isoformat(),'"'"'identity'"'"':{'"'"'pid'"'"':os.getpid(),'"'"'ppid'"'"':os.getppid(),'"'"'pgid'"'"':os.getpgrp()},'"'"'preload'"'"':item,'"'"'preloadPlanSHA256'"'"':CFG['"'"'preloadPlanSHA256'"'"'],'"'"'readerSHA256'"'"':CFG['"'"'plan'"'"']['"'"'readerSHA256'"'"'],'"'"'uploadReceiptSHA256'"'"':CFG['"'"'uploadReceiptSHA256'"'"'],'"'"'newChildren'"'"':0,'"'"'filesystemWrites'"'"':False,'"'"'payloadExecuted'"'"':False,'"'"'UICalls'"'"':0,'"'"'NotesCalls'"'"':0},sort_keys=True,separators=('"'"','"'"','"'"':'"'"')),flush=True)
'