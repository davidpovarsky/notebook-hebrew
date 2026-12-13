import sys
sys.dont_write_bytecode=True
import os,stat,json,hashlib,datetime,socket
def read_p69_carrier_bundle(path,plan):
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
  assert before.st_blocks*512<=plan["ownMaxNewDiskBytes"]
  chunks=[];total=0
  while True:
   chunk=os.read(fd,min(65536,plan["maximumReadBytes"]+1-total))
   if not chunk:break
   chunks.append(chunk);total+=len(chunk);assert total<=plan["maximumReadBytes"]
  raw=b"".join(chunks)
  after=os.fstat(fd);leaf=os.stat(parts[-1],dir_fd=dirs,follow_symlinks=False)
  assert identity(before)==identity(after)==identity(leaf),"Preload identity changed during bounded read"
  assert len(raw)==plan["payloadBytes"] and hashlib.sha256(raw).hexdigest()==plan["payloadSHA256"]
  bundle=json.loads(raw)
  assert bundle["schema"]=="NotebookP69CarrierControlBundle.v1" and set(bundle)=={"schema","files","supervisor"}
  assert set(bundle["files"])==set(plan["stagedFiles"])
  assert bundle["supervisor"]["bytes"]==plan["supervisorBytes"] and bundle["supervisor"]["sha256"]==plan["supervisorSHA256"]
  return raw,{"path":path,"identity":identity(after),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"parentWalkNoFollow":True,"regularFile":True,"singleLink":True,"dataOnlyBundle":True}

 finally:
  if fd is not None:os.close(fd)
  os.close(dirs)

CFG=json.loads("{\"path\":\"/Users/m1/sentinelx/uploads/notebook-p69-carrier-3ffe18bd-000dad22b4a30aa3366b1c45e5038d77db6c14b84212fc8eee6058adf74d9e81.controls.json\",\"plan\":{\"hostname\":\"109bcd84-6a7a-475f-9c53-0cf427912d04\",\"expectedExistingUploadBase\":\"/Users/m1/sentinelx/uploads\",\"targetRelativePath\":\"notebook-p69-carrier-3ffe18bd-000dad22b4a30aa3366b1c45e5038d77db6c14b84212fc8eee6058adf74d9e81.controls.json\",\"payloadBytes\":117761,\"payloadSHA256\":\"000dad22b4a30aa3366b1c45e5038d77db6c14b84212fc8eee6058adf74d9e81\",\"maximumReadBytes\":131072,\"ownMaxNewDiskBytes\":8388608,\"stagedFiles\":{\"RUNNER.py\":{\"bytes\":27930,\"sha256\":\"859165f05568a5f0967ddb3b36808d320ee324117dfd43fb81b0f35e238caa90\"},\"PHYSICAL.py\":{\"bytes\":8092,\"sha256\":\"6b30ed17bfee6da605d13d35c5313ac8b9a87239fc641fae84d54e9e40ec9c3d\"},\"Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri\":{\"bytes\":35865,\"sha256\":\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\"}},\"supervisorBytes\":16004,\"supervisorSHA256\":\"498f00e46ffb499eb53d4ce2651f9f5791fc090cf5b8745a53dbe2ebe393cc73\"},\"planSHA256\":\"bbb09b8d850ef41821e19fcd382245c7e451c137111e2ff69c99cdf76cde4594\",\"readerSHA256\":\"e3204c9d247ec9836012afe1ee864e65ab873172194425bfc72ff75f1f58b3d4\",\"uploadReceiptSHA256\":\"f3bd538812e994dbc0927b1a79090cb864a5a900dff8313bbd9cdc1e7db7febf\"}")
raw,item=read_p69_carrier_bundle(CFG['path'],CFG['plan'])
print(json.dumps({'phase':'P69_CARRIER_CONTROL_BUNDLE_VERIFIED','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':{'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp()},'preload':item,'preparedPlanSHA256':CFG['planSHA256'],'readerSHA256':CFG['readerSHA256'],'uploadReceiptSHA256':CFG['uploadReceiptSHA256'],'newChildren':0,'filesystemWrites':False,'payloadExecuted':False,'UICalls':0,'NotesCalls':0},sort_keys=True,separators=(',',':')),flush=True)
