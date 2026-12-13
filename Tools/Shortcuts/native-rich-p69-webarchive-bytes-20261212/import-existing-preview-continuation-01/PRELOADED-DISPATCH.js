function hash256(str) {
 const u=[];
 for(const ch of str){const c=ch.codePointAt(0);if(c<128)u.push(c);else if(c<2048)u.push(192|(c>>6),128|(c&63));else if(c<65536)u.push(224|(c>>12),128|((c>>6)&63),128|(c&63));else u.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}
 const n=u.length,bit=n*8;u.push(128);while(u.length%64!==56)u.push(0);for(let i=7;i>=0;i--)u.push(i<4?(bit>>>((i%4)*8))&255:0);
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],r=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let o=0;o<u.length;o+=64){const w=[];for(let i=0;i<16;i++)w[i]=((u[o+i*4]<<24)|(u[o+i*4+1]<<16)|(u[o+i*4+2]<<8)|u[o+i*4+3])>>>0;for(let i=16;i<64;i++){const s0=r(w[i-15],7)^r(w[i-15],18)^(w[i-15]>>>3),s1=r(w[i-2],17)^r(w[i-2],19)^(w[i-2]>>>10);w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const S1=r(e,6)^r(e,11)^r(e,25),ch=(e&f)^((~e)&g),t1=(h+S1+ch+K[i]+w[i])>>>0,S0=r(a,2)^r(a,13)^r(a,22),maj=(a&b)^(a&c)^(b&c),t2=(S0+maj)>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}[a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)>>>0);}
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
function utf8Bytes(s) {
 const u=[];
 for(const ch of s){const c=ch.codePointAt(0);if(c<128)u.push(c);else if(c<2048)u.push(192|(c>>6),128|(c&63));else if(c<65536)u.push(224|(c>>12),128|((c>>6)&63),128|(c&63));else u.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}
 return u;
}
function utf8Base64(s) {
 const bytes=utf8Bytes(s),t="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="";
 for(let i=0;i<bytes.length;i+=3){const a=bytes[i],b=i+1<bytes.length?bytes[i+1]:0,c=i+2<bytes.length?bytes[i+2]:0,n=(a<<16)|(b<<8)|c;out+=t[(n>>>18)&63]+t[(n>>>12)&63]+(i+1<bytes.length?t[(n>>>6)&63]:"=")+(i+2<bytes.length?t[n&63]:"=");}
 return out;
}
function canonical(x) {
 if(Array.isArray(x))return x.map(canonical);
 if(x!==null&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));
 return x;
}

function bindP69Import(files,freshAdmission,mode,review=null) {
 const fixed={
  "IMPORT.template.py": "efaf32a1c467f9d2265a681c24bc4f775f769b51aeb925a3b498a4fe54fdc6df",
  "PHYSICAL.template.py": "da1dd57f222f40d7ca73b462f46caad6c6853a7a27143c51a5581e2473067ef1",
  "NATIVE-AX-ORIGINAL.py": "291745fe18050ab5b00b12f39c467448e09077e8c129246c08a8a8f86b970e89",
  "EXACT-FILE-SIGNING.json": "b5c14ea6353a9bb1cb9dc4e7b2c403863756899d6ffeca2ff03937e3e42457df",
  "SIGNED.base64.json": "c5871613144a4c0742c2b4be2d3955fd16206511954d6847fb80bf0d0c58987e",
  "DIRECT-SUPERVISOR.template.py": "fc5f2945db57379b26e2298053fd40ba0589fccdb51b287a2e0b9a06f1c21e33",
  "PLAN.import.json": "3be98e81d31d011fe3343de399a7aa4e5c732823c635bb2e2ff713283c0be200"
};
 for(const [name,want] of Object.entries(fixed))if(typeof files[name]!=="string"||hash256(files[name])!==want)throw Error("Reviewed source/input mismatch "+name);
 const plan=JSON.parse(files["PLAN.import.json"]);
 if(plan.runtimeAdmission!==false||plan.runtimeAuthority!==null||!["observe","add"].includes(mode))throw Error("Source-only plan and exact import mode required");
 const ad=JSON.parse(JSON.stringify(freshAdmission));
 if(ad.rootAllocationConfirmed!==true||ad.owner!==plan.owner||ad.phase!==plan.phase||ad.exclusiveNativeGUI!==true||ad.directProvider!==true||ad.GCPWrites!==false)throw Error("Fresh Root import authority required");
 for(const key of ["rootAdmissionReference","sourceReviewReference","peerJoinReference"])if(typeof ad[key]!=="string"||!ad[key].trim())throw Error("Missing "+key);
 if(ad.automaticRetry!==false||ad.automaticSuccessor!==false||ad.maximumOpen!==1||ad.maximumAddShortcut!==1)throw Error("One Open and one reviewed Add only");
 for(const key of ["maximumWorkflowRun","NotesCalls","NotebookActions","maximumCopy","maximumView"])if(ad[key]!==0)throw Error("Forbidden action "+key);
 if(ad.planSHA256!==hash256(JSON.stringify(canonical(plan)))||ad.signedSHA256!==plan.signedSHA256||ad.name!==plan.name||ad.actionCount!==41)throw Error("Exact plan/signed/name/41 binding");
 if(JSON.stringify(canonical(ad.callerContract))!==JSON.stringify(canonical(plan.callerContract)))throw Error("Original caller contract");
 if(!Array.isArray(ad.peerScopes))throw Error("Actual peer declaration required");
 for(const key of ["peerFutureNewDiskBytes","peerFutureRAMBytes"])if(!Number.isSafeInteger(ad[key])||ad[key]<536870912)throw Error("Original ordinary plus actual peer budgets required");
 for(const key of ["createdAtUTC","startByUTC","operationDeadlineUTC","absoluteDeadlineUTC"])if(typeof ad[key]!=="string"||!ad[key].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[key])))throw Error("Explicit UTC required");
 if(Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.createdAtUTC)!==60000||Date.parse(ad.operationDeadlineUTC)-Date.parse(ad.createdAtUTC)!==40000||Date.parse(ad.startByUTC)-Date.parse(ad.createdAtUTC)!==10000)throw Error("One shared original60s with40/20, no reset");
 if(mode==="observe"&&review!==null)throw Error("No pre-authorized image");
 if(mode==="add"){
  if(!review||review.visualReviewCompleted!==true||review.reviewedBy!==plan.owner||review.securityDialogObserved!==false)throw Error("Actual Apple visual review required");
  for(const key of ["observationSHA256","reviewedImageSHA256","observeClosureSHA256","observeProviderSHA256"])if(!/^[0-9a-f]{64}$/.test(review[key]))throw Error("Actual observation custody "+key);
  if(typeof review.observeProviderRaw!=="string"||utf8Bytes(review.observeProviderRaw).length>65536||hash256(review.observeProviderRaw)!==review.observeProviderSHA256)throw Error("Exact natural observe provider required");
  if(!review.window||!Number.isInteger(review.window.pid)||!Number.isInteger(review.window.number)||!review.window.bounds)throw Error("Actual preview window required");
  if(typeof review.reviewedAtUTC!=="string"||!review.reviewedAtUTC.endsWith("+00:00")||!(Date.parse(review.reviewedAtUTC)>=Date.parse(ad.createdAtUTC)&&Date.parse(review.reviewedAtUTC)<Date.parse(ad.operationDeadlineUTC)))throw Error("Review inside shared window");
  const pv=JSON.parse(review.observeProviderRaw),job=pv.job;
  if(pv.ok!==true||!job||job.id!==review.observeProviderJobID||job.status!=="succeeded"||job.exit_code!==0||job.error!==null||job.output_truncated!==false)throw Error("Natural successful observe provider required");
  const lines=job.output.trimEnd().split("\n"),terminal=JSON.parse(lines[lines.length-1]);
  if(terminal.phase!=="DIRECT_PROVIDER_TERMINAL"||terminal.mode!=="observe"||terminal.status!=="PASS"||terminal.physicalSHA256!==review.observeClosureSHA256||terminal.preview.screenshot.sha256!==review.reviewedImageSHA256||terminal.preview.observationSHA256!==review.observationSHA256||terminal.absoluteDeadlineUTC!==ad.absoluteDeadlineUTC||terminal.operationDeadlineUTC!==ad.operationDeadlineUTC)throw Error("Actual completed preview must match this same admission");
 }
 const payload={};
 if(mode==="observe"){
  for(const name of ["IMPORT.template.py","PHYSICAL.template.py","NATIVE-AX-ORIGINAL.py","EXACT-FILE-SIGNING.json"]){
   const raw=files[name],want=plan.stagedFiles[name];
   if(utf8Bytes(raw).length!==want.bytes||hash256(raw)!==want.sha256)throw Error("Native staged text "+name);
   payload[name]={bytes:want.bytes,base64:utf8Base64(raw)};
  }
  const signed=JSON.parse(files["SIGNED.base64.json"]);
  if(signed.bytes!==plan.signedBytes||signed.sha256!==plan.signedSHA256||typeof signed.base64!=="string")throw Error("Accepted signed binary custody");
  payload[plan.signedFilename]={bytes:signed.bytes,base64:signed.base64};
 }
 const slots={
  "PLAN=ROOT_FILL_P69_IMPORT_PLAN":"PLAN=json.loads("+JSON.stringify(JSON.stringify(plan))+")",
  "AD=ROOT_FILL_P69_IMPORT_ADMISSION":"AD=json.loads("+JSON.stringify(JSON.stringify(ad))+")",
  "PAYLOAD=ROOT_FILL_P69_IMPORT_PAYLOAD":"PAYLOAD=json.loads("+JSON.stringify(JSON.stringify(payload))+")",
  "MODE=ROOT_FILL_P69_IMPORT_MODE":"MODE="+JSON.stringify(mode),
  "REVIEW=ROOT_FILL_P69_IMPORT_REVIEW":"REVIEW=json.loads("+JSON.stringify(JSON.stringify(review))+")"
 };
 let source=files["DIRECT-SUPERVISOR.template.py"];
 for(const [from,to]of Object.entries(slots)){
  if(source.split("\n").filter(line=>line===from).length!==1)throw Error("Unique full-line binding required");
  source=source.replace("\n"+from+"\n","\n"+to+"\n");
 }
 const bytes=utf8Bytes(source).length,digest=hash256(source);
 if(bytes>=plan.maximumBoundSourceBytes||source.split("\n").some(line=>/^(PLAN|AD|PAYLOAD|MODE|REVIEW)=ROOT_FILL_/.test(line)))throw Error("Unbound or oversized source");
 // Literal UTF-8 source avoids a second base64 copy while preserving exact ACTUAL_SOURCE custody.
 const bootstrap="import hashlib\nb="+JSON.stringify(source)+".encode('utf-8')\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook p69 import direct provider>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const command="sudo -n /usr/bin/python3 -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 const counts={sourceBytes:bytes,rootPythonCodeBytes:utf8Bytes(bootstrap).length,shellCommandBytes:utf8Bytes(command).length};
 if(counts.rootPythonCodeBytes>=plan.maximumIndividualArgumentBytes||counts.shellCommandBytes>=plan.maximumIndividualArgumentBytes)throw Error("Bounded individual Python/shell argument exceeded");
 const seconds=Math.max(1,Math.min(60,Math.floor((Date.parse(ad.absoluteDeadlineUTC)-Date.now())/1000)));
 return {command,bootstrap,executionSource:source,executionSHA256:digest,executionBytes:bytes,byteCounts:counts,admission:ad,mode,filesSHA256:fixed,provider:{host_id:plan.hostID,link_id:plan.linkID,background:true,timeout:seconds},GCPFilesystemWrites:false,automaticRetry:false,automaticSuccessor:false};
}

function p69PreloadInputs(files) {
 const fixed={"PRELOAD-PLAN.json":"ed9dd39d4301afbdd061e652bc1647db9748f29c948108b052ff2137d47ac67c","PRELOAD-READER.py":"961c32860533f93ac74bf78cd6f71655a8a536bad69225f9cd1b774f007ae624","OBSERVE-PREPARED.expired.py":"c9ed1586f6045a164e8ef5dbe552497478d957aca91db87de021820d02e42272"};
 for(const [name,want] of Object.entries(fixed))if(typeof files[name]!=="string"||hash256(files[name])!==want)throw Error("Exact preload input required "+name);
 const p=JSON.parse(files["PRELOAD-PLAN.json"]);
 if(p.sourceOnly!==true||p.actualUploadPath!==null||p.actualStageVerification!==null||p.uploadRuntimeAuthority!==null||p.importRuntimeAuthority!==null)throw Error("Prepared transport only");
 return p;
}
function p69PreloadCommand(source,p) {
 const command="sudo -n /usr/bin/python3 -c '"+source.replaceAll("'","'\"'\"'")+"'";
 const counts={rootPythonCodeBytes:utf8Bytes(source).length,shellCommandBytes:utf8Bytes(command).length};
 if(counts.rootPythonCodeBytes>=p.maximumIndividualArgumentBytes||counts.shellCommandBytes>=p.maximumIndividualArgumentBytes)throw Error("Original argument bound");
 return {command,executionSource:source,executionSHA256:hash256(source),byteCounts:counts};
}
function prepareP69ImportUpload(files) {
 const p=p69PreloadInputs(files),source=files["OBSERVE-PREPARED.expired.py"];
 if(utf8Bytes(source).length!==p.payloadBytes)throw Error("Exact expired payload bytes");
 return {tool:"sentinel_upload_file",arguments:{host_id:p.hostID,link_id:p.linkID,target_path:p.targetRelativePath,content_base64:utf8Base64(source),overwrite:false},bytes:p.payloadBytes,sha256:p.payloadSHA256,expiresAtUTC:p.payloadExpiredAtUTC,executesPayload:false,importAdmission:null,automaticRetry:false,GCPFilesystemWrites:false};
}
function bindP69PreloadVerification(files,actualUploadPath,uploadReceiptRaw) {
 const p=p69PreloadInputs(files);
 if(actualUploadPath!==p.expectedExistingUploadBase+"/"+p.targetRelativePath)throw Error("Actual returned exact upload path required");
 if(typeof uploadReceiptRaw!=="string"||!uploadReceiptRaw)throw Error("Preserve actual upload/unknown receipt");
 const cfg={path:actualUploadPath,plan:p,uploadReceiptSHA256:hash256(uploadReceiptRaw),preloadPlanSHA256:hash256(files["PRELOAD-PLAN.json"])};
 const source=files["PRELOAD-READER.py"]+"\nCFG=json.loads("+JSON.stringify(JSON.stringify(cfg))+")\nraw,item=read_p69_preload(CFG['path'],CFG['plan'])\nprint(json.dumps({'phase':'P69_IMPORT_PRELOAD_VERIFIED','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':{'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp()},'preload':item,'preloadPlanSHA256':CFG['preloadPlanSHA256'],'readerSHA256':CFG['plan']['readerSHA256'],'uploadReceiptSHA256':CFG['uploadReceiptSHA256'],'newChildren':0,'filesystemWrites':False,'payloadExecuted':False,'UICalls':0,'NotesCalls':0},sort_keys=True,separators=(',',':')),flush=True)\n";
 const out=p69PreloadCommand(source,p);
 return {...out,provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:60},purpose:"INERT_STAGE_READBACK_ONLY",importAdmission:null,automaticRetry:false,GCPFilesystemWrites:false};
}
function bindPreloadedP69Import(files,freshAdmission,stageVerificationProviderRaw) {
 const p=p69PreloadInputs(files);
 if(typeof stageVerificationProviderRaw!=="string"||utf8Bytes(stageVerificationProviderRaw).length>65536)throw Error("Exact bounded stage provider receipt");
 const pv=JSON.parse(stageVerificationProviderRaw),job=pv.job;
 if(pv.ok!==true||!job||typeof job.id!=="string"||job.status!=="succeeded"||job.exit_code!==0||job.error!==null||job.output_truncated!==false||typeof job.output!=="string")throw Error("Stage readback must return naturally");
 const out=bindP69Import(files,freshAdmission,"observe"),ad=out.admission;
 if(!Number.isFinite(Date.parse(job.finished_at))||Date.parse(job.finished_at)>Date.parse(ad.createdAtUTC))throw Error("Fresh AD must follow completed stage custody");
 const rows=job.output.trimEnd().split("\n"),stage=JSON.parse(rows[rows.length-1]);
 if(stage.phase!=="P69_IMPORT_PRELOAD_VERIFIED"||stage.payloadExecuted!==false||stage.filesystemWrites!==false||stage.newChildren!==0||stage.UICalls!==0||stage.NotesCalls!==0)throw Error("Actual inert stage record required");
 if(stage.preloadPlanSHA256!==hash256(files["PRELOAD-PLAN.json"])||stage.readerSHA256!==p.readerSHA256||!stage.preload||stage.preload.path!==p.expectedExistingUploadBase+"/"+p.targetRelativePath||stage.preload.sha256!==p.payloadSHA256||stage.preload.bytes!==p.payloadBytes||stage.preload.adLineSHA256!==p.payloadADLineSHA256||stage.preload.parentWalkNoFollow!==true||stage.preload.regularFile!==true||stage.preload.singleLink!==true||stage.preload.expiredPayload!==true)throw Error("Exact preload custody");
 const meta=stage.preload.identity;
 for(const key of ["device","inode","mtimeNS","ctimeNS"])if(typeof meta?.[key]!=="string"||!/^\d+$/.test(meta[key]))throw Error("Lossless actual metadata "+key);
 for(const key of ["mode","uid","gid","nlink","bytes","allocatedBytes"])if(!Number.isSafeInteger(meta?.[key])||meta[key]<0)throw Error("Actual metadata "+key);
 if(meta.nlink!==1||meta.bytes!==p.payloadBytes||meta.allocatedBytes>p.originalNEWBytes)throw Error("Single exact payload footprint");
 const oldSource=files["OBSERVE-PREPARED.expired.py"],oldLines=oldSource.split("\n"),newLines=out.executionSource.split("\n");
 const oldAD=oldLines.filter(x=>x.startsWith("AD=json.loads(")),newAD=newLines.filter(x=>x.startsWith("AD=json.loads("));
 if(oldAD.length!==1||newAD.length!==1||hash256(oldAD[0])!==p.payloadADLineSHA256||utf8Bytes(oldAD[0]).length!==p.payloadADLineBytes)throw Error("Unique old/new AD line required");
 if(oldSource.replace("\n"+oldAD[0]+"\n","\n"+newAD[0]+"\n")!==out.executionSource)throw Error("Only the AD line may differ from the prepared existing-preview payload");
 const cfg={path:stage.preload.path,plan:p,expectedPreload:stage.preload,newADLineBase64:utf8Base64(newAD[0]),expectedExecutionSHA256:out.executionSHA256,expectedExecutionBytes:out.executionBytes,stageProviderSHA256:hash256(stageVerificationProviderRaw)};
 const source="import sys\nsys.dont_write_bytecode=True\nimport time\nprint('{\"phase\":\"P69_PRELOAD_PYTHON_ENTRY\",\"wallTimeNS\":\"'+str(time.time_ns())+'\",\"monotonicTimeNS\":\"'+str(time.monotonic_ns())+'\",\"admissionQualified\":false}',flush=True)\n"+files["PRELOAD-READER.py"]+"\nimport base64\nCFG=json.loads("+JSON.stringify(JSON.stringify(cfg))+")\nprint(json.dumps({'phase':'P69_PRELOAD_READ_BEGIN','wallTimeNS':str(time.time_ns()),'monotonicTimeNS':str(time.monotonic_ns()),'admissionQualified':False},sort_keys=True,separators=(',',':')),flush=True)\nb,item=read_p69_preload(CFG['path'],CFG['plan'])\nprint(json.dumps({'phase':'P69_PRELOAD_READ_RETURN','wallTimeNS':str(time.time_ns()),'monotonicTimeNS':str(time.monotonic_ns()),'admissionQualified':False},sort_keys=True,separators=(',',':')),flush=True)\nassert item==CFG['expectedPreload'],'Preloaded identity differs from actual completed stage'\nlines=b.split(b'\\n');indexes=[i for i,line in enumerate(lines) if line.startswith(b'AD=json.loads(')]\nassert len(indexes)==1\nlines[indexes[0]]=base64.b64decode(CFG['newADLineBase64'],validate=True)\nactual=b'\\n'.join(lines)\nassert len(actual)==CFG['expectedExecutionBytes']<CFG['plan']['maximumSourceBytes'] and hashlib.sha256(actual).hexdigest()==CFG['expectedExecutionSHA256']\nprint(json.dumps({'phase':'P69_PRELOADED_SOURCE_BOUND','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'preloadSHA256':CFG['plan']['payloadSHA256'],'actualSourceSHA256':CFG['expectedExecutionSHA256'],'stageProviderSHA256':CFG['stageProviderSHA256'],'payloadFileChanged':False},sort_keys=True,separators=(',',':')),flush=True)\nexec(compile(actual,'<Notebook p69 import direct provider>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':actual})\n";
 const short=p69PreloadCommand(source,p);
 return {...out,command:short.command,bootstrap:short.executionSource,bootstrapSHA256:short.executionSHA256,byteCounts:{sourceBytes:out.executionBytes,...short.byteCounts},originalInlineCommandNotDispatched:true,preloadedPath:stage.preload.path,stageProviderSHA256:hash256(stageVerificationProviderRaw)};
}
