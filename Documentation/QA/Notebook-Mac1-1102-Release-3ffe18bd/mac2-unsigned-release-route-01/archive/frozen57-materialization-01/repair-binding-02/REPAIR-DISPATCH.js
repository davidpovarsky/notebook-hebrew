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


function qualifyFrozen57Diagnostic(files, expected) {
 const raw={};
 for (const [name,row] of Object.entries(expected.receipts)) {
  if(typeof files[name]!=="string"||utf8Bytes(files[name]).length!==row.bytes||hash256(files[name])!==row.sha256)throw Error("Exact actual diagnostic bytes required "+name);
  raw[name]=files[name];
 }
 const r=JSON.parse(raw["DIAGNOSTIC-RESULT.raw.json"]),p=JSON.parse(raw["DIAGNOSTIC-PHYSICAL.raw.json"]),a=JSON.parse(raw["DIAGNOSTIC-DIRECT.raw.json"]),provider=JSON.parse(raw["DIAGNOSTIC-PROVIDER.raw.json"]);
 const plan=JSON.parse(files["PLAN.prepared.json"]),manifest=JSON.parse(files["SOURCE-57f8ff69.json"]);
 if(hash256(files["SOURCE-57f8ff69.json"])!==plan.manifest.sha256||utf8Bytes(files["SOURCE-57f8ff69.json"]).length!==235475||manifest.sourceSHA!==plan.sourceSHA||manifest.files.length!==710)throw Error("Exact frozen710 manifest required");
 const check=(ok,message)=>{if(!ok)throw Error(message);};
 check(r.schema==="NotebookFrozen57MaterializationResult.v1"&&r.sourceSHA===plan.sourceSHA&&r.sourceManifestSHA256===plan.manifest.sha256&&r.mode==="diagnose"&&r.outcome==="DIAGNOSTIC_COMPLETED"&&r.diagnosticComplete===true&&r.sourceWrites===0,"Actual completed read-only diagnostic required");
 check(r.materializationPass===false&&r.before?.allMatch===false&&r.before.complete===true&&r.before.files===710&&r.before.rows.length===710,"No absent-state assumption from a partial diagnostic");
 check(r.originalFailureUnchanged===true&&r.manifestUnchanged===true&&r.existingGitControlsUnchanged===true&&r.buildInvoked===false&&r.ArchiveInvoked===false&&r.GitIndexConfigSparseRefWrites===false&&r.sourceDeletion===false,"Original failure/source guards");
 check(JSON.stringify(canonical(r.gitControlsBefore))===JSON.stringify(canonical(r.gitControlsAfter))&&JSON.stringify(canonical(r.leaseBefore))===JSON.stringify(canonical(r.leaseAfter)),"Actual Git and lease before/after preservation");
 const mf=new Map(manifest.files.map(x=>[x.path,x])),seen=new Set(),missing=[];
 for(const row of r.before.rows) {
  const entry=mf.get(row.path);check(!!entry&&!seen.has(row.path),"Complete unique710 path map");seen.add(row.path);
  for(const k of ["bytes","sha256","gitBlob","mode"])check(row.expected?.[k]===entry[k],"Exact expected manifest item");
  check(row.status==="MATCH"||row.status==="MISSING","Existing source conflict blocks missing-only repair");
  if(row.status==="MISSING"){check(row.repairEligible===true,"Missing leaf must have safe existing parents");missing.push(row.path);}
  else {check(row.actualSHA256===entry.sha256&&row.actualGitBlob===entry.gitBlob&&Object.values(row.checks||{}).length===4&&Object.values(row.checks).every(x=>x===true),"Existing matching bytes must be exact");}
 }
 check(missing.length>0&&r.before.conflicts.length===0&&r.before.missingParentPaths.length===0&&JSON.stringify(missing)===JSON.stringify(r.before.missingPaths)&&JSON.stringify(missing)===JSON.stringify(expected.missingPaths),"Exact observed missing list required");
 check(r.children.length>0&&r.children.every(x=>x.naturalTerminalObserved===true&&x.exitCode===0),"Actual diagnostic children returned naturally");
 check(r.locksReleased.length===4&&r.locksReleased.every(x=>x.released===true)&&JSON.stringify(r.locksReleased.map(x=>x.path).sort())===JSON.stringify([...plan.locks].sort()),"Actual four-lock release required");
 check(p.schema==="NotebookFrozen57MaterializationIndependentReturn.v1"&&p.outcome==="FULL_KNOWN_OPERATION_RETURN"&&p.resultSHA256===expected.receipts["DIAGNOSTIC-RESULT.raw.json"].sha256&&p.workerReturncode===0&&p.completeRecordedInventory===true&&p.diagnosticComplete===true&&p.sourceWrites===0&&p.sourceQualified===false,"Actual independent return linkage");
 check(p.observations.length===2&&p.observations.every(o=>o.complete===true&&o.emptyAndFree===true&&o.pids.every(x=>x.absent===true)&&o.groups.every(x=>x.empty===true)&&o.locks.length===4&&o.locks.every(x=>x.free===true)),"Two complete actual independent observations");
 check(a.schema==="NotebookFrozen57MaterializationDirectClosure.v1"&&a.outcome==="FULL"&&a.workerReturncode===0&&a.physicalReturncode===0&&a.physicalSHA256===expected.receipts["DIAGNOSTIC-PHYSICAL.raw.json"].sha256&&a.workerTerminal?.result?.sha256===expected.receipts["DIAGNOSTIC-RESULT.raw.json"].sha256,"Direct diagnostic/physical linkage");
 check(a.diagnosticComplete===true&&a.sourceQualified===false&&a.withinWholeDeadline===true&&a.failures.length===0&&!a.error&&a.observations.length===2&&a.observations.every(o=>o.directChildrenReaped===true&&o.groups.every(x=>x.empty===true)),"Actual finite direct return required");
 const job=provider.job;
 check(provider.ok===true&&job&&job.id===expected.providerJobID&&job.status==="succeeded"&&job.exit_code===0&&job.error===null&&job.output_truncated===false&&typeof job.output==="string","Genuine complete successful provider required");
 const terms=job.output.split("\n").filter(Boolean).map(line=>{try{return JSON.parse(line)}catch{return null}}).filter(x=>x&&x.phase==="DIRECT_MATERIALIZATION_TERMINAL");
 check(terms.length===1&&terms[0].outcome==="FULL"&&terms[0].rawAggregateBase64===utf8Base64(raw["DIAGNOSTIC-DIRECT.raw.json"])&&terms[0].receipt?.sha256===expected.receipts["DIAGNOSTIC-DIRECT.raw.json"].sha256,"Provider exact raw aggregate custody");
 check(Number.isFinite(Date.parse(job.finished_at))&&Date.parse(job.finished_at)<=Date.parse(a.wholeDeadlineUTC),"Original diagnostic finite terminal");
 return {missingPaths:missing,missingBytes:missing.reduce((n,path)=>n+mf.get(path).bytes,0),diagnosticPath:plan.evidencePaths.diagnose+"/RESULT.json",diagnosticSHA256:expected.receipts["DIAGNOSTIC-RESULT.raw.json"].sha256};
}

function bindFrozen57MissingRepair(files,admission) {
 const PINS={"MATERIALIZE.template.py":"38d5a8b013be8bfa92a5c9815e693bbd5be98f4bef4fea9fc5de044bc5e8e6fa","PHYSICAL.template.py":"cbd5cb53bb18606ef879836c9a8b57f1cf8b3b0c2b8c89768f0bcadefc4405ac","DIRECT-SUPERVISOR.template.py":"5cbef767843d489d8aca83af8fa636d8188b578246661099517e2295e5646bdd","PLAN.prepared.json":"17b9c640eb27c5261b4595ff4fe020055c8549bbaad03db76796ded5b377064d","ADMISSION.repair.example.json":"48c8fa90157afbf75691e734259756aac05a9654569dc3f3e56a86c01821c27c","REPAIR-PREDECESSOR.json":"845f10d58d14305e187efb0a3f024e140defab48ac16d3d4743eec57544c78ee"};
 for(const [n,h] of Object.entries(PINS))if(typeof files[n]!=="string"||hash256(files[n])!==h)throw Error("Exact materialization input required: "+n);
 const plan=JSON.parse(files["PLAN.prepared.json"]),base=JSON.parse(files["ADMISSION.repair.example.json"]),ad=JSON.parse(JSON.stringify(admission));
 if(ad.authorized!==true||ad.mode!=="repair"||typeof ad.rootAuthority!=="string"||!ad.rootAuthority.trim()||ad.rootAuthority!=="ROOT-MAC2-FROZEN57-MISSING-REPAIR-02")throw Error("A separate explicit Root missing-only repair authority is required");
 const predecessor=JSON.parse(files["REPAIR-PREDECESSOR.json"]);
 if(!predecessor.diagnosticCommit||!Array.isArray(predecessor.missingPaths)||predecessor.missingPaths.length===0)throw Error("Actual complete diagnostic is still unbound");
 const accepted=qualifyFrozen57Diagnostic(files,predecessor);
 if(typeof ad.diagnosticAcceptanceReference!=="string"||!ad.diagnosticAcceptanceReference.trim()||ad.repairDiagnostic?.path!==accepted.diagnosticPath||ad.repairDiagnostic?.sha256!==accepted.diagnosticSHA256||JSON.stringify(ad.missingPaths)!==JSON.stringify(accepted.missingPaths))throw Error("Actual immutable diagnostic linkage and exact missing paths required");
 for(const k of Object.keys(ad))if(!(k in base))throw Error("Unexpected admission field "+k);
 for(const k of ["schema","mode","owner","sourceSHA","repairDiagnostic","missingPaths"])if(JSON.stringify(ad[k])!==JSON.stringify(base[k]))throw Error("Fixed diagnostic binding changed "+k);
 for(const k of ["sourceReviewReference","MainWindowReference","peerJoinReference"])if(typeof ad[k]!=="string"||!ad[k].trim())throw Error("Missing actual "+k);
 for(const k of ["createdAtUTC","absoluteDeadlineUTC"])if(typeof ad[k]!=="string"||!ad[k].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[k])))throw Error("Explicit actual UTC required");
 if(Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.createdAtUTC)!==120000||Date.parse(ad.absoluteDeadlineUTC)>Date.parse(plan.bounds.maximumDiagnosticDeadlineUTC))throw Error("One fresh120-second repair within NEW Root fixed23:05:00 bound; prior unentered window preserved");
 for(const k of ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes"])if(!Number.isSafeInteger(ad[k])||ad[k]<536870912)throw Error("Original ordinary plus actual peers required");
 if(!Array.isArray(ad.peerScopes))throw Error("Actual peer scopes required");
 const scope=ad.priorKnownScopeReturn;
 if(!scope||typeof scope.acceptedByRootReference!=="string"||!scope.acceptedByRootReference.trim()||!["resultSHA256","providerSHA256"].every(k=>typeof scope[k]==="string"&&/^[0-9a-f]{64}$/.test(scope[k])))throw Error("Genuine accepted prior known-scope return required");
 for(const k of ["recordedPIDs","recordedPGIDs"])if(JSON.stringify(scope[k])!==JSON.stringify(base.priorKnownScopeReturn[k]))throw Error("Exact625e scope changed");
 const canonicalPlan=JSON.stringify(canonical(plan));
 if(ad.planSHA256!==hash256(canonicalPlan))throw Error("Exact canonical plan hash required");
 const payload={};
 for(const n of ["MATERIALIZE.template.py","PHYSICAL.template.py"])payload[n]={bytes:utf8Bytes(files[n]).length,sha256:hash256(files[n]),base64:utf8Base64(files[n])};
 let source=files["DIRECT-SUPERVISOR.template.py"];
 for(const [name,label,val] of [["PLAN","PLAN",plan],["AD","ADMISSION",ad],["FILES","FILES",payload]]) {
  const needle=name+"=ROOT_FILL_MATERIALIZATION_"+label;
  if(source.split("\n").filter(l=>l===needle).length!==1)throw Error("Unique source binding "+name);
  source=source.replace(needle,name+"=json.loads("+JSON.stringify(JSON.stringify(val))+")");
 }
 const h=hash256(source),b64=utf8Base64(source);
 const bootstrap="import sys;sys.dont_write_bytecode=True\nimport base64,hashlib\nb=base64.b64decode("+JSON.stringify(b64)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(h)+"\nexec(compile(b,'<Notebook frozen57 materialization direct>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const command="sudo -n /usr/bin/python3 -B -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 const sizes={source:utf8Bytes(source).length,bootstrap:utf8Bytes(bootstrap).length,command:utf8Bytes(command).length};
 if(Object.values(sizes).some(n=>n>=131072))throw Error("Complete individual argument cap");
 return {command,executionSource:source,executionSHA256:h,sizes,actualAdmission:ad,canonicalPlanSHA256:hash256(canonicalPlan),provider:{host_id:"host_a7a5c99a2800101b",link_id:"link_6b11909bc164819188351f827bd80d81",background:true,timeout:120},sourceWritesAllowed:true,repairAuthorized:true,automaticRetry:false,automaticArchive:false,GCPFilesystemWrites:false};
}
