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


function carrierInputs(files) {
 const fixed={
  "PLAN.prepared.json": "a998e7aea0605631605fb7fd032e9a93555955808edd4365a7b90f49c11727d0",
  "CONTROL-BUNDLE.json": "000dad22b4a30aa3366b1c45e5038d77db6c14b84212fc8eee6058adf74d9e81",
  "PRELOAD-READER.py": "e3204c9d247ec9836012afe1ee864e65ab873172194425bfc72ff75f1f58b3d4",
  "DIRECT-SUPERVISOR.template.py": "498f00e46ffb499eb53d4ce2651f9f5791fc090cf5b8745a53dbe2ebe393cc73"
};
 for(const[name,want]of Object.entries(fixed))if(typeof files[name]!=="string"||hash256(files[name])!==want)throw Error("Exact reviewed carrier input "+name);
 const p=JSON.parse(files["PLAN.prepared.json"]);
 if(p.runtimeAdmission!==false||p.rootAuthority!==null||p.nativeUUID!==null||p.actualUploadPath!==null||p.actualStageVerification!==null)throw Error("Prepared unadmitted plan required");
 if(Object.values(p.actualImport).some(x=>x!==null))throw Error("Import actuals remain explicitly unbound");
 if(utf8Bytes(files["CONTROL-BUNDLE.json"]).length!==p.payloadBytes||p.payloadBytes>=p.maximumReadBytes)throw Error("Bounded exact control bundle");
 return p;
}
function carrierReaderConfig(p) {
 return Object.fromEntries(["hostname","expectedExistingUploadBase","targetRelativePath","payloadBytes","payloadSHA256","maximumReadBytes","ownMaxNewDiskBytes","stagedFiles","supervisorBytes","supervisorSHA256"].map(k=>[k,p[k]]));
}
function carrierCommand(source,p) {
 const command="sudo -n /usr/bin/python3 -c '"+source.replaceAll("'","'\\''")+"'";
 const byteCounts={rootPythonCodeBytes:utf8Bytes(source).length,shellCommandBytes:utf8Bytes(command).length};
 if(Object.values(byteCounts).some(n=>n>=p.maximumIndividualArgumentBytes))throw Error("Individual argument bound");
 return {command,bootstrap:source,bootstrapSHA256:hash256(source),byteCounts};
}
function prepareP69CarrierUpload(files) {
 const p=carrierInputs(files),raw=files["CONTROL-BUNDLE.json"];
 return {tool:"sentinel_upload_file",arguments:{host_id:p.hostID,link_id:p.linkID,target_path:p.targetRelativePath,content_base64:utf8Base64(raw),overwrite:false},bytes:p.payloadBytes,sha256:p.payloadSHA256,payloadExecuted:false,NotesCalls:0,workflowRuns:0,automaticRetry:false,GCPFilesystemWrites:false};
}
function bindP69CarrierPreloadVerification(files,actualUploadPath,uploadReceiptRaw) {
 const p=carrierInputs(files);
 if(actualUploadPath!==p.expectedExistingUploadBase+"/"+p.targetRelativePath)throw Error("Exact actual returned upload path");
 if(typeof uploadReceiptRaw!=="string"||!uploadReceiptRaw)throw Error("Preserve actual upload or unknown receipt");
 const cfg={path:actualUploadPath,plan:carrierReaderConfig(p),planSHA256:hash256(files["PLAN.prepared.json"]),readerSHA256:p.preloadReaderSHA256,uploadReceiptSHA256:hash256(uploadReceiptRaw)};
 const source=files["PRELOAD-READER.py"]+"\nCFG=json.loads("+JSON.stringify(JSON.stringify(cfg))+")\nraw,item=read_p69_carrier_bundle(CFG['path'],CFG['plan'])\nprint(json.dumps({'phase':'P69_CARRIER_CONTROL_BUNDLE_VERIFIED','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity':{'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp()},'preload':item,'preparedPlanSHA256':CFG['planSHA256'],'readerSHA256':CFG['readerSHA256'],'uploadReceiptSHA256':CFG['uploadReceiptSHA256'],'newChildren':0,'filesystemWrites':False,'payloadExecuted':False,'UICalls':0,'NotesCalls':0},sort_keys=True,separators=(',',':')),flush=True)\n";
 return {...carrierCommand(source,p),provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:60},purpose:"INERT_CONTROL_BUNDLE_READBACK_ONLY",automaticRetry:false,importOrCarrierAdmission:null,GCPFilesystemWrites:false};
}
function carrierActualInputs(files,actualImport,stageProviderRaw,rootAuthority) {
 const p=carrierInputs(files);
 if(typeof rootAuthority!=="string"||!rootAuthority.trim())throw Error("Specific Root native-run authority required");
 if(!actualImport||Object.keys(actualImport).sort().join("|")!==Object.keys(p.actualImport).sort().join("|"))throw Error("Exact import binding fields");
 const uuid=actualImport.assignedUUID;
 if(typeof uuid!=="string"||!/^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$/.test(uuid)||actualImport.uniqueNameAnd41Actions!==true||!String(actualImport.publicationCommit).match(/^[0-9a-f]{40}$/))throw Error("Genuine newly assigned UUID/41 publication");
 for(const k of ["operatorResultSHA256","physicalResultSHA256","aggregateResultSHA256","providerSHA256"])if(!/^[0-9a-f]{64}$/.test(actualImport[k]))throw Error("Actual import digest "+k);
 const importedQ=p.expectedImportControlRoot,importedE=p.expectedImportEvidenceRoot;
 const locations={operatorResultPath:importedE+"/ADD-RESULT.json",physicalResultPath:importedE+"/ADD-PHYSICAL.mac-raw.json",aggregateResultPath:importedE+"/ADD-PROVIDER-CLOSURE.json",signedArtifactPath:importedQ+"/"+p.signedFilename};
 for(const[k,want]of Object.entries(locations))if(actualImport[k]!==want)throw Error("Exact actual imported path "+k);
 if(typeof actualImport.providerRaw!=="string"||utf8Bytes(actualImport.providerRaw).length>131072||hash256(actualImport.providerRaw)!==actualImport.providerSHA256)throw Error("Exact actual Add provider raw");
 const ip=JSON.parse(actualImport.providerRaw),ij=ip.job;
 if(ip.ok!==true||!ij||ij.status!=="succeeded"||ij.exit_code!==0||ij.error!==null||ij.output_truncated!==false||typeof ij.output!=="string")throw Error("Natural successful Add provider");
 const ir=JSON.parse(ij.output.trimEnd().split("\n").at(-1));
 if(ir.phase!=="DIRECT_PROVIDER_TERMINAL"||ir.mode!=="add"||ir.status!=="PASS"||ir.resourceScopeClosed!==true||ir.physicalPersistedOnMac!==true||ir.physicalSHA256!==actualImport.aggregateResultSHA256||ir.macPhysicalSHA256!==actualImport.physicalResultSHA256||ir.workerResultSHA256!==actualImport.operatorResultSHA256||ir.nativeShortcut?.id!==uuid||ir.nativeShortcut?.name!==p.nativeName||ir.nativeShortcut?.actionCount!==41||ir.noWorkflowRun!==true)throw Error("Successful unique import and exact linked receipts");
 if(typeof stageProviderRaw!=="string"||utf8Bytes(stageProviderRaw).length>65536)throw Error("Exact bounded stage provider");
 const pv=JSON.parse(stageProviderRaw),job=pv.job;
 if(pv.ok!==true||!job||job.status!=="succeeded"||job.exit_code!==0||job.error!==null||job.output_truncated!==false||typeof job.output!=="string")throw Error("Natural completed control readback");
 const stage=JSON.parse(job.output.trimEnd().split("\n").at(-1));
 if(stage.phase!=="P69_CARRIER_CONTROL_BUNDLE_VERIFIED"||stage.payloadExecuted!==false||stage.filesystemWrites!==false||stage.newChildren!==0||stage.UICalls!==0||stage.NotesCalls!==0)throw Error("Actual inert control stage");
 if(stage.preparedPlanSHA256!==hash256(files["PLAN.prepared.json"])||stage.readerSHA256!==p.preloadReaderSHA256||stage.preload?.path!==p.expectedExistingUploadBase+"/"+p.targetRelativePath||stage.preload?.sha256!==p.payloadSHA256||stage.preload?.bytes!==p.payloadBytes||stage.preload.parentWalkNoFollow!==true||stage.preload.regularFile!==true||stage.preload.singleLink!==true||stage.preload.dataOnlyBundle!==true)throw Error("Exact stage data custody");
 const meta=stage.preload.identity;
 for(const k of ["device","inode","mtimeNS","ctimeNS"])if(typeof meta?.[k]!=="string"||!/^\d+$/.test(meta[k]))throw Error("Lossless stage metadata "+k);
 for(const k of ["mode","uid","gid","nlink","bytes","allocatedBytes"])if(!Number.isSafeInteger(meta?.[k])||meta[k]<0)throw Error("Stage metadata "+k);
 if(meta.nlink!==1||meta.bytes!==p.payloadBytes||meta.allocatedBytes>p.ownMaxNewDiskBytes)throw Error("Single bounded bundle");
 const plan=JSON.parse(JSON.stringify(p));plan.runtimeAdmission=true;plan.rootAuthority=rootAuthority;plan.sourceOnly=false;plan.nativeUUID=uuid;plan.actualImport=JSON.parse(JSON.stringify(actualImport));plan.actualUploadPath=stage.preload.path;plan.actualStageVerification={providerSHA256:hash256(stageProviderRaw),preload:stage.preload};
 return {prepared:p,plan,planSHA256:hash256(JSON.stringify(canonical(plan))),stage,stageProvider:pv,importProvider:ip,stageProviderSHA256:hash256(stageProviderRaw)};
}
function bindP69CarrierRun(files,freshAdmission,actualImport,stageProviderRaw) {
 if(!freshAdmission||freshAdmission.authorizedByRoot!==true)throw Error("Fresh explicit one-run authority required");
 const x=carrierActualInputs(files,actualImport,stageProviderRaw,freshAdmission.rootAuthority),p=x.prepared,plan=x.plan,ad=JSON.parse(JSON.stringify(freshAdmission));
 if(ad.owner!==p.owner||ad.phase!==p.phase||ad.rootConversation!=="conv-3ffe18bd91cf4ed6903e9176b701739a"||ad.directProvider!==true||ad.GCPWrites!==false||ad.exclusiveNativeRunCustody!==true)throw Error("Original sole operator/native scope");
 for(const k of ["sourceReviewReference","peerJoinReference"])if(typeof ad[k]!=="string"||!ad[k].trim())throw Error("Actual source/current peer join");
 if(!Array.isArray(ad.peerScopes)||ad.maximumDispatches!==1||ad.notesOrNotebookWrites!==0||ad.automaticRetry!==false||ad.automaticSuccessor!==false)throw Error("One read/export only");
 for(const[k,want]of Object.entries({maxSeconds:60,maxEnvelopeSeconds:110,ownMaxNewDiskBytes:8388608,ownMaxRSSBytes:268435456,osDiskReserveBytes:4294967296,osRAMReserveBytes:2684354560}))if(ad[k]!==want)throw Error("Original bound "+k);
 for(const k of ["peerFutureNewDiskBytes","peerFutureRAMBytes"])if(!Number.isSafeInteger(ad[k])||ad[k]<536870912)throw Error("Ordinary plus actual peers");
 if(ad.nativeUUID!==plan.nativeUUID||ad.signedSHA256!==p.signedSHA256||ad.planSHA256!==x.planSHA256||ad.runnerSHA256!==p.stagedFiles["RUNNER.py"].sha256)throw Error("Exact actual plan/native/source binding");
 if(ad.compilerCurrentlyAccepted!==true||ad.compilerSourceSHA!==p.compilerSourceSHA||ad.compilerBinarySHA256!==p.compilerBinarySHA256)throw Error("Retained accepted compiler route");
 for(const k of ["atUTC","absoluteDeadlineUTC"])if(typeof ad[k]!=="string"||!ad[k].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[k])))throw Error("Explicit UTC "+k);
 if(Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.atUTC)!==110000)throw Error("One original110s absolute window");
 for(const job of [x.stageProvider.job,x.importProvider.job])if(!Number.isFinite(Date.parse(job.finished_at))||Date.parse(job.finished_at)>Date.parse(ad.atUTC))throw Error("Fresh window follows complete prerequisites");
 const replacements={
  "PLAN=ROOT_FILL_P69_CARRIER_PLAN":"PLAN=json.loads("+JSON.stringify(JSON.stringify(plan))+")",
  "AD=ROOT_FILL_P69_CARRIER_ADMISSION":"AD=json.loads("+JSON.stringify(JSON.stringify(ad))+")"
 };
 let source=files["DIRECT-SUPERVISOR.template.py"];
 for(const[from,to]of Object.entries(replacements)){if(source.split("\n").filter(v=>v===from).length!==1)throw Error("Unique bound line");source=source.replace("\n"+from+"\n","\n"+to+"\n");}
 const executionBytes=utf8Bytes(source).length,executionSHA256=hash256(source);
 if(executionBytes>=p.maximumBoundSourceBytes)throw Error("Original source cap");
 const cfg={path:x.stage.preload.path,readerPlan:carrierReaderConfig(p),expectedPreload:x.stage.preload,replacements,executionBytes,executionSHA256,stageProviderSHA256:x.stageProviderSHA256};
 const bootstrap=files["PRELOAD-READER.py"]+"\nimport base64\nCFG=json.loads("+JSON.stringify(JSON.stringify(cfg))+")\nraw,item=read_p69_carrier_bundle(CFG['path'],CFG['readerPlan'])\nassert item==CFG['expectedPreload'],'Actual bundle identity changed'\nbundle=json.loads(raw)\nouter=base64.b64decode(bundle['supervisor']['base64'],validate=True)\nassert len(outer)==CFG['readerPlan']['supervisorBytes'] and hashlib.sha256(outer).hexdigest()==CFG['readerPlan']['supervisorSHA256']\nsource=outer.decode('utf-8')\nfor old,new in CFG['replacements'].items():\n assert source.split('\\n').count(old)==1\n source=source.replace('\\n'+old+'\\n','\\n'+new+'\\n')\nactual=source.encode('utf-8')\nassert len(actual)==CFG['executionBytes']<131072 and hashlib.sha256(actual).hexdigest()==CFG['executionSHA256']\nprint(json.dumps({'phase':'P69_CARRIER_SOURCE_BOUND','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'payloadSHA256':CFG['readerPlan']['payloadSHA256'],'sourceSHA256':CFG['executionSHA256'],'stageProviderSHA256':CFG['stageProviderSHA256'],'bundleChanged':False},sort_keys=True),flush=True)\nexec(compile(actual,'<Notebook p69 carrier direct provider>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':actual,'ROOT_BOUND_P69_CARRIER_PAYLOAD':bundle['files']})\n";
 const command=carrierCommand(bootstrap,p);
 return {...command,executionSource:source,executionSHA256,executionBytes,admission:ad,actualPlan:plan,provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:110},nativeDispatches:1,decoderInvoked:false,automaticRetry:false,automaticSuccessor:false,GCPFilesystemWrites:false};
}
