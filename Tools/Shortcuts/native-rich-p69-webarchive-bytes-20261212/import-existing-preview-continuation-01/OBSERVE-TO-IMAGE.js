// Source-only code-mode orchestration. It never presses Add or performs visual review.
// Load after the exact PRELOADED-DISPATCH.js; pass code-mode tools/store/load/image/text/setTimeout.
function p69ProviderEnvelope(response) {
 const first=(response.content||[]).find(x=>x.type==="text");
 if(!first||typeof first.text!=="string")throw Error("Missing exact provider text block");
 const value=JSON.parse(first.text);
 if(!response.structuredContent||JSON.stringify(canonical(value))!==JSON.stringify(canonical(response.structuredContent)))throw Error("Provider text/structured disagreement");
 return {raw:first.text,value};
}
function p69DecodeImageBase64(s) {
 if(typeof s!=="string"||! /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("Invalid image base64");
 const t="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];
 for(let i=0;i<s.length;i+=4){const n=(t.indexOf(s[i])<<18)|(t.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:t.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:t.indexOf(s[i+3]));out.push((n>>>16)&255);if(s[i+2]!=="=")out.push((n>>>8)&255);if(s[i+3]!=="=")out.push(n&255);}
 return out;
}
function p69BytesSHA256(input){const bytes=Array.from(input);const bits=bytes.length*8;bytes.push(128);while(bytes.length%64!==56)bytes.push(0);for(let i=7;i>=0;i--)bytes.push(i>=4?Math.floor(bits/2**(i*8))&255:(bits>>>i*8)&255);const k=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];const h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];const r=(x,n)=>(x>>>n)|(x<<(32-n));for(let z=0;z<bytes.length;z+=64){const w=[];for(let i=0;i<16;i++)w[i]=(bytes[z+4*i]<<24)|(bytes[z+4*i+1]<<16)|(bytes[z+4*i+2]<<8)|bytes[z+4*i+3];for(let i=16;i<64;i++){let a=w[i-15],b=w[i-2];w[i]=((r(a,7)^r(a,18)^(a>>>3))+w[i-16]+(r(b,17)^r(b,19)^(b>>>10))+w[i-7])|0;}let [a,b,c,d,e,f,g,hh]=h;for(let i=0;i<64;i++){let t1=(hh+(r(e,6)^r(e,11)^r(e,25))+((e&f)^(~e&g))+k[i]+w[i])|0;let t2=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))|0;hh=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,d,e,f,g,hh].forEach((x,i)=>h[i]=(h[i]+x)|0);}return h.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");}

function p69AcceptedExistingPreview(raw,facts,plan) {
 const p=plan.existingPreview,reference=facts.existingPreviewRootAcceptanceReference;
 if(!p||p.observationCommit!=="0627bfa0df376b68288acf1ce4719fcfe66d280c"||typeof reference!=="string"||!reference.trim())throw Error("Actual Root-accepted6092 read02 required");
 if(typeof raw!=="string"||utf8Bytes(raw).length>65536||hash256(raw)!==p.providerSHA256)throw Error("Exact accepted read02 provider custody required");
 const pv=JSON.parse(raw),job=pv.job;
 if(pv.ok!==true||!job||job.id!=="job_7cd7d30e27f2"||job.host!==plan.hostID||job.status!=="succeeded"||job.exit_code!==0||job.error!==null||job.output_truncated!==false||typeof job.output!=="string")throw Error("Read02 provider did not return naturally");
 const lines=job.output.trimEnd().split("\n"),records=[];
 for(const line of lines){try{records.push(JSON.parse(line));}catch{}}
 const matches=records.filter(x=>x&&x.phase==="EXISTING_PREVIEW_DIAGNOSTIC_TERMINAL");
 if(matches.length!==1||JSON.stringify(JSON.parse(lines[lines.length-1]))!==JSON.stringify(matches[0]))throw Error("Unique final read02 terminal required");
 const r=matches[0].result;
 if(r?.status!=="CURRENT_PREVIEW_OBSERVED"||r.readOnlyDiagnosticCompleted!==true||r.executedSourceSHA256!==p.executedSourceSHA256||r.sourceGuardPassedBeforeUI!==true)throw Error("Current preview read02 is not qualified");
 for(const k of ["targetBefore","targetAfter"]){
  const t=r[k];if(!t||t.status!=="PRESENT"||t.pid!==p.pid||t.pgid!==p.pgid||t.uid!==501||t.gid!==20||t.path!=="/System/Applications/Shortcuts.app/Contents/MacOS/Shortcuts"||JSON.stringify(t.birth)!==JSON.stringify(p.birth))throw Error("Read02 exact target identity differs");
 }
 for(const k of ["CGBefore","CGAfter"]){
  const c=r[k],w=c?.targetWindow;
  if(c?.originalCombinedCGPredicate!==true||c.overlapPredicate!==true||c.exactCGMatchCount!==1||!w||w.number!==p.number||w.pid!==p.pid||w.owner!=="Shortcuts"||w.onScreen!==true||w.layer!==0||JSON.stringify(canonical(w.bounds))!==JSON.stringify(canonical(p.bounds)))throw Error("Read02 exact addressed window differs");
 }
 const ax=r.AXOperands;
 if(ax?.exactHeadingCount!==1||ax.exactCarrierPresent!==true||ax.addButtonCount!==1||JSON.stringify(ax.addEnabled)!=="[true]"||ax.replaceAbsent!==true||ax.securityRolesPresent?.length!==0)throw Error("Read02 carrier/Add shape differs");
 if(JSON.stringify(canonical(r.sourceBefore))!==JSON.stringify(canonical(r.sourceAfter))||r.sourceBefore?.signed?.signedSHA256!==plan.signedSHA256)throw Error("Read02 source custody differs");
 const closed=r.metadataChildReturn;
 if(closed?.status!=="RECORDED_METADATA_CHILDREN_RETURNED"||closed.checks?.length!==2||closed.checks.some(x=>x.kernel?.complete!==true||x.remainingRecordedOwnedRows?.length!==0))throw Error("Read02 recorded child return differs");
 for(const k of ["Open","Add","Run","NotesCalls","NotebookActions","AXActions","closeActions","keyboardEvents","captureCalls","TCCChanges"])if(r[k]!==0)throw Error("Read02 exceeded zero-action scope");
 if(r.controllerFilesystemWrites!==0||r.foreignSignals!==0||r.GUIAdmissionForImport!==false||r.payloadAcceptance!==false||r.originalProtectedPostflight!==false||r.originalImportConsumed!==true||r.originalImportOutcome!=="FAILED_DO_NOT_RETRY_OPEN")throw Error("Read02 must retain its exact limited scope and old import failure");
 if(!Number.isFinite(Date.parse(job.finished_at))||!Number.isFinite(Date.parse(r.admission?.absoluteDeadlineUTC))||Date.parse(job.finished_at)>Date.parse(r.admission.absoluteDeadlineUTC)||Date.parse(job.finished_at)>Date.now())throw Error("Read02 completion/deadline unqualified");
 return {sourceCommit:p.observationCommit,jobID:job.id,providerSHA256:p.providerSHA256,resultSHA256:p.resultSHA256,executedSourceSHA256:p.executedSourceSHA256,rootAcceptanceReference:reference,status:r.status,GUIAdmissionForImport:false,oldImport03OutcomeUnchanged:true};
}

async function observeP69UntilImage(files,admissionFacts,stageProviderRaw,previousPreviewObservationProviderRaw=null) {
 const stateKey="notebook-p69-existing-preview-continuation01-observe-01";
 if(load(stateKey)!==undefined)throw Error("Observe orchestration already attempted; never replay");
 if(hash256(files["PRELOADED-DISPATCH.js"])!=="6be54415329a46f503f6433cebc1530817f20af2a2a462b06b94004acea07046")throw Error("Reviewed preload binder required");
 const plan=JSON.parse(files["PLAN.import.json"]);
 if(plan.phase!=="p69-carrier-existing-preview-continuation-01"||plan.controlRoot!==plan.cohortRoot+"/carrier-import-existing-control-01"||plan.evidenceRoot!==plan.cohortRoot+"/carrier-import-existing-01")throw Error("Exclusive existing-preview continuation namespace required");
 for(const k of ["createdAtUTC","startByUTC","operationDeadlineUTC","absoluteDeadlineUTC"])if(admissionFacts[k]!==null)throw Error("Do not reset an existing admission");
 p69PreloadInputs(files);
 const priorPreviewObservation=p69AcceptedExistingPreview(previousPreviewObservationProviderRaw,admissionFacts,plan);
 const ad=JSON.parse(JSON.stringify(admissionFacts)),issued=Date.now();
 const utc=n=>new Date(n).toISOString().replace("Z","+00:00");
 Object.assign(ad,{createdAtUTC:utc(issued),startByUTC:utc(issued+10000),operationDeadlineUTC:utc(issued+40000),absoluteDeadlineUTC:utc(issued+60000)});
 // Original binder checks authority, exact source, actual completed preload, and every native guard.
 const bound=bindPreloadedP69Import(files,ad,stageProviderRaw);
 const addCutoff=Date.parse(ad.operationDeadlineUTC)-18000;
 const state={schema:"NotebookP69ObserveToImageOrchestration.v1",phase:plan.phase,admission:ad,
  maximumObserveDispatches:1,observeDispatchAttempts:0,maximumProviderGets:12,providerPollIntervalMs:1000,
  providerGets:[],rootAuthority:ad.rootAdmissionReference,executionSource:bound.executionSource,
  executionSHA256:bound.executionSHA256,bootstrap:bound.bootstrap,bootstrapSHA256:bound.bootstrapSHA256,
  command:bound.command,byteCounts:bound.byteCounts,stageProviderRaw,priorPreviewObservation,previousPreviewObservationProviderRaw,
  addAutomaticallyDispatched:false,visualReviewCompleted:false,deadlineReset:false};
 const persist=()=>store(stateKey,state);
 const finish=(outcome,details={})=>{Object.assign(state,{outcome,finishedAtUTC:utc(Date.now())},details);persist();text({phase:plan.phase,outcome,jobID:state.jobID||null,operationDeadlineUTC:ad.operationDeadlineUTC,latestAddEntryUTC:utc(addCutoff),imageEmitted:state.imageEmitted===true,visualReviewCompleted:false,addAutomaticallyDispatched:false});return {outcome,storeKey:stateKey};};
 try {
  if(Date.now()>Date.parse(ad.startByUTC))return finish("NOT_DISPATCHED_ORIGINAL_START_BY_EXPIRED");
  state.observeDispatchAttempts=1;state.dispatchRequestedAtUTC=utc(Date.now());persist();
  const dispatchResponse=await tools.mcp__codex_apps__sentinelx_sentinel_exec({...bound.provider,command:bound.command});
  state.dispatchResponse=dispatchResponse;state.dispatchReturnedAtUTC=utc(Date.now());persist();
  const dispatch=p69ProviderEnvelope(dispatchResponse);
  state.dispatchRaw=dispatch.raw;
  if(dispatch.value.ok!==true||dispatch.value.status!=="running"||dispatch.value.host!==plan.hostID||typeof dispatch.value.job_id!=="string"||!dispatch.value.job_id)throw Error("Unqualified dispatch receipt; no retry");
  state.jobID=dispatch.value.job_id;persist();
  let accepted=null;
  for(let n=0;n<12;n++){
   const remaining=addCutoff-Date.now();
   if(remaining<=0)break;
   await new Promise(resolve=>setTimeout(resolve,Math.min(1000,remaining)));
   if(Date.now()>=addCutoff)break;
   const item={index:n+1,requestedAtUTC:utc(Date.now())};state.providerGets.push(item);persist();
   const response=await tools.mcp__codex_apps__sentinelx_notifications_get({link_id:plan.linkID,job_id:state.jobID});
   item.returnedAtUTC=utc(Date.now());item.response=response;persist();
   const got=p69ProviderEnvelope(response);item.raw=got.raw;item.sha256=hash256(got.raw);persist();
   const pv=got.value,job=pv.job;
   if(pv.ok!==true||!job||job.id!==state.jobID)throw Error("Unknown or mismatched exact-job response");
   if(job.status==="running"){
    if(job.exit_code!==null||job.finished_at!==null||job.error!==null)throw Error("Inconsistent running response");
    // This is only the explicit current response, never inferred from dispatch or an error.
    item.explicitRunning=true;persist();continue;
   }
   if(job.status!=="succeeded"||job.exit_code!==0||job.error!==null||job.output_truncated!==false)throw Error("No qualified successful observe provider");
   if(job.host!==plan.hostID||typeof job.output!=="string"||utf8Bytes(got.raw).length>65536||!Number.isFinite(Date.parse(job.finished_at))||Date.parse(job.finished_at)>Date.parse(ad.absoluteDeadlineUTC))throw Error("Observe provider identity/bounds");
   accepted=got;break;
  }
  if(!accepted)return finish("NO_TERMINAL_BEFORE_ADD_CUTOFF",{nativeScopeReturnQualified:false});
  const pv=accepted.value,job=pv.job;
  const lines=job.output.trimEnd().split("\n"),records=[];
  for(const line of lines){try{const r=JSON.parse(line);if(r&&typeof r==="object")records.push(r);}catch{}}
  const terminals=records.filter(r=>r.phase==="DIRECT_PROVIDER_TERMINAL");
  if(terminals.length!==1||JSON.stringify(JSON.parse(lines[lines.length-1]))!==JSON.stringify(terminals[0]))throw Error("Unique final observe terminal required");
  const t=terminals[0],boundRecords=records.filter(r=>r.phase==="P69_PRELOADED_SOURCE_BOUND");
  if(boundRecords.length!==1||boundRecords[0].actualSourceSHA256!==bound.executionSHA256||boundRecords[0].stageProviderSHA256!==hash256(stageProviderRaw)||boundRecords[0].payloadFileChanged!==false)throw Error("Executed source/preload mismatch");
  if(t.mode!=="observe"||t.status!=="PASS"||t.payloadOutcome!=="PREVIEW_READY_FOR_REVIEW"||t.resourceScopeClosed!==true||t.physicalPersistedOnMac!==true||t.operatorDispatched!==true)throw Error("Observe/physical return not qualified");
  if(t.operationDeadlineUTC!==ad.operationDeadlineUTC||t.absoluteDeadlineUTC!==ad.absoluteDeadlineUTC||t.evidenceRoot!==plan.evidenceRoot||t.noWorkflowRun!==true||t.NotesCalls!==0||t.NotebookActions!==0)throw Error("Original phase/clock/action mismatch");
  for(const k of ["physicalSHA256","macPhysicalSHA256","workerResultSHA256"])if(!/^[0-9a-f]{64}$/.test(t[k]))throw Error("Missing actual closure hash");
  const preview=t.preview;
  if(!preview||preview.name!==plan.name||preview.screenshot?.path!==plan.evidenceRoot+"/BEFORE-ADD.png"||!/^[0-9a-f]{64}$/.test(preview.screenshot.sha256)||!Number.isSafeInteger(preview.screenshot.bytes)||preview.screenshot.bytes<=0||preview.screenshot.bytes>plan.ownMaxNewDiskBytes||!/^[0-9a-f]{64}$/.test(preview.observationSHA256))throw Error("Exact persisted preview required");
  if(!preview.window||!Number.isInteger(preview.window.pid)||!Number.isInteger(preview.window.number)||!preview.window.bounds)throw Error("Actual preview window required");
  Object.assign(state,{observeProviderRaw:accepted.raw,observeProviderSHA256:hash256(accepted.raw),terminal:t,preview,nativeScopeReturnQualified:true,providerValidatedAtUTC:utc(Date.now())});persist();
  // No text/full-envelope emission or model turn between provider validation and this existing-image read.
  state.mediaRequestedAtUTC=utc(Date.now());persist();
  const media=await tools.mcp__codex_apps__sentinelx_sentinel_read_media({host_id:plan.hostID,link_id:plan.linkID,path:preview.screenshot.path});
  state.mediaResponse=media;state.mediaReturnedAtUTC=utc(Date.now());persist();
  const images=(media.content||[]).filter(b=>b.type==="image"),metadata=[];
  for(const b of media.content||[])if(b.type==="text"){try{metadata.push(JSON.parse(b.text));}catch{}}
  if(media.structuredContent!==undefined){
   const structured=media.structuredContent;
   if(!structured||typeof structured!=="object"||Array.isArray(structured)||structured.ok!==true||structured.kind!=="image")throw Error("Invalid structured media metadata");
   if(metadata.length>1||metadata.some(x=>JSON.stringify(canonical(x))!==JSON.stringify(canonical(structured))))throw Error("Media text/structured disagreement");
   metadata.splice(0,metadata.length,structured);
  }
  if(metadata.length!==1)throw Error("Unambiguous media metadata required");
  const m=metadata.filter(x=>x&&x.ok===true&&x.kind==="image");
  if(images.length!==1||m.length!==1||m[0].path!==preview.screenshot.path||m[0].host_id!==plan.hostID||m[0].sha256!==preview.screenshot.sha256||m[0].size!==preview.screenshot.bytes||m[0].mime_type!=="image/png"||images[0].mimeType!=="image/png")throw Error("Actual media path/hash/type mismatch");
  const bytes=p69DecodeImageBase64(images[0].data);
  if(bytes.length!==preview.screenshot.bytes||p69BytesSHA256(bytes)!==preview.screenshot.sha256)throw Error("Rendered image differs from exact persisted preview");
  state.reviewBase={visualReviewCompleted:false,reviewedBy:plan.owner,reviewedAtUTC:null,securityDialogObserved:null,
   observationSHA256:preview.observationSHA256,reviewedImageSHA256:preview.screenshot.sha256,window:preview.window,
   observeClosureSHA256:t.physicalSHA256,observeProviderSHA256:state.observeProviderSHA256,
   observeProviderRaw:accepted.raw,observeProviderJobID:job.id};
  state.outcome="IMAGE_EMITTED_FOR_ACTUAL_VISUAL_REVIEW";state.imageEmissionRecordedAtUTC=utc(Date.now());state.imageEmitted=true;state.remainingOperationMsAtImageEmission=Date.parse(ad.operationDeadlineUTC)-Date.now();persist();
  image(images[0]);
  text({exactName:preview.name,window:preview.window,imageSHA256:preview.screenshot.sha256,latestAddEntryUTC:utc(addCutoff),operationDeadlineUTC:ad.operationDeadlineUTC,remainingOperationMs:state.remainingOperationMsAtImageEmission,requiredAddRemainingMs:18000,visualReviewRequired:true,AddNotDispatched:true,storeKey:stateKey});
  // End this exec immediately. Only Apple can review the actual emitted image and invoke the original Add binder.
  return {outcome:"IMAGE_EMITTED_FOR_ACTUAL_VISUAL_REVIEW",storeKey:stateKey};
 } catch(error) {
  return finish("STOP_NO_ADD",{error:String(error),unknownDispatch:state.observeDispatchAttempts===1&&!state.jobID,nativeScopeReturnQualified:state.nativeScopeReturnQualified===true});
 }
}
