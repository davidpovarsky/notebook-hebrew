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
function pythonActiveDeadline(absolute) {
 const m=/^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,6}))?\+00:00$/.exec(absolute);
 if(!m)throw Error("Explicit original UTC deadline format");
 const seconds=new Date(Date.parse(m[1]+"+00:00")-20000).toISOString().slice(0,19);
 const fraction=(m[2]||"").padEnd(6,"0");
 return seconds+(fraction==="000000"?"":"."+fraction)+"+00:00";
}
function bindDirectFRichNote(files,freshAdmission) {
 const fixed={
  "create_f_rich_entry.py": "9e94f50a51850fc77463148de9e58508d289b0275e14a5977e25ed104f778290",
  "CREATE-F-RICH-PHYSICAL.template.py": "dceb528290e3a9ce4ccea2461b6dc7297a049486bc563e06790c071efb8029d9",
  "FOLDER-CREATION-PROVIDER.raw.json": "2d77a2a1f8476fe3919aac440a48226cd1aabdf6c17a26cbe3ea4df6ab4095ab",
  "CORRECTION-PLAN.prepared.json": "31147d0f7eb82f70268a1b402e61411487f6e83b6a685cb75655fdd54bd328f8",
  "DIRECT-SUPERVISOR.template.py": "0e85fc581f4754f76407df0dcda32c81fdb5f0487844f97a6cb9ed44b2eec06b",
  "PLAN.f-rich-create-note.json": "aa9b364ee93d69fbeac3ea107e3a6d1e7ad9c2ead331a8933ca228d158795d12"
};
 for(const [name,want] of Object.entries(fixed))if(hash256(files[name])!==want)throw Error("Reviewed corrective source mismatch "+name);
 const plan=JSON.parse(files["PLAN.f-rich-create-note.json"]);
 if(plan.runtimeAdmission!==false||plan.runtimeAuthority!==null)throw Error("Source-only plan required");
 freshAdmission=JSON.parse(JSON.stringify(freshAdmission));
 if(freshAdmission.rootAllocationConfirmed!==true||freshAdmission.owner!==plan.owner||freshAdmission.mode!=="create-note"||freshAdmission.fixtureID!=="F-RICH"||freshAdmission.automaticRetry!==false||freshAdmission.automaticSuccessor!==false)throw Error("Fresh separate one-F-RICH-note authority required");
 if(freshAdmission.phase!=="rich-notes-create-note-f-rich"||freshAdmission.transportPhase!=="create-note-f-rich-direct-execution-01"||freshAdmission.directProvider!==true||freshAdmission.GCPWrites!==false)throw Error("Direct F-RICH-note-only scope");
 if(freshAdmission.nativePermissionCallAttemptsMax!==1||freshAdmission.nativeCallsMax!==3||freshAdmission.notesWritesMax!==1)throw Error("Original one-write/three-call bound");
 if(freshAdmission.canonicalJournal!==plan.canonicalJournal||freshAdmission.explicitAccountID!==plan.explicitAccountID||freshAdmission.accountResultSHA256!==plan.accountReceipts.result.sha256||freshAdmission.reconciliationResultSHA256!==plan.reconciliationReceipts.result.sha256||freshAdmission.folderID!==plan.folderID||freshAdmission.folderCreationResultSHA256!==plan.folderCreationReceipts.result.sha256)throw Error("Exact journal/account/actual absence");
 if(JSON.stringify(canonical(freshAdmission.expectedTarget))!==JSON.stringify(canonical(plan.expectedTarget)))throw Error("Exact existing target identity required");
 if(freshAdmission.planCanonicalSHA256!==hash256(JSON.stringify(canonical(plan)))||JSON.stringify(canonical(freshAdmission.callerContract))!==JSON.stringify(canonical(plan.callerContract)))throw Error("Exact plan/caller contract");
 for(const key of ["rootAdmissionReference","sourceReviewReference","peerJoinReference"])if(typeof freshAdmission[key]!=="string"||!freshAdmission[key].trim())throw Error("Missing current "+key);
 if(!Array.isArray(freshAdmission.peerScopes))throw Error("Actual peer declaration required");
 for(const key of ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes"])if(!Number.isSafeInteger(freshAdmission[key])||freshAdmission[key]<536870912)throw Error("Original ordinary plus actual peer budgets required");
 for(const key of ["at","startByUTC","absoluteDeadlineUTC"])if(typeof freshAdmission[key]!=="string"||!freshAdmission[key].endsWith("+00:00")||!Number.isFinite(Date.parse(freshAdmission[key])))throw Error("Explicit UTC required");
 if(Date.parse(freshAdmission.absoluteDeadlineUTC)-Date.parse(freshAdmission.at)!==120000||Date.parse(freshAdmission.startByUTC)-Date.parse(freshAdmission.at)!==30000)throw Error("Original finite whole/start-by bounds");
 const correction=JSON.parse(files["CORRECTION-PLAN.prepared.json"]);
 if(correction.runtimeAdmission!==false||correction.rootAuthority!==null||Object.values(correction.operation).some(v=>v!==null))throw Error("Immutable prepared correction plan");
 if(correction.producerSHA256!==plan.correctiveProducerSHA256||correction.canonicalJournal!==plan.canonicalJournal||correction.explicitAccountID!==plan.explicitAccountID||correction.attemptKey!==plan.correctiveAttemptKey||correction.reconciliationKey!==plan.reconciliationLinkName)throw Error("Corrective plan scope");
 correction.runtimeAdmission=true;correction.rootAuthority=freshAdmission.rootAdmissionReference;
 correction.operation={mode:"create-note",fixture:"F-RICH",asset:null,deadlineUTC:pythonActiveDeadline(freshAdmission.absoluteDeadlineUTC)};
 const correctionRaw=JSON.stringify(correction,null,2)+"\n",correctionSHA=hash256(correctionRaw);
 if(freshAdmission.correctionPlanSHA256!==null&&freshAdmission.correctionPlanSHA256!==correctionSHA)throw Error("Actual correction plan SHA differs");
 freshAdmission.correctionPlanSHA256=correctionSHA;
 const payload={};
 for(const name of plan.transportPayloads)payload[name]={bytes:utf8Bytes(files[name]).length,base64:utf8Base64(files[name])};
 const replacements={
  "PLAN=ROOT_FILL_F_RICH_PLAN":"PLAN=json.loads("+JSON.stringify(JSON.stringify(plan))+")",
  "AD=ROOT_FILL_F_RICH_ADMISSION":"AD=json.loads("+JSON.stringify(JSON.stringify(freshAdmission))+")",
  "PAYLOAD=ROOT_FILL_F_RICH_CONTROL_PAYLOADS":"PAYLOAD=json.loads("+JSON.stringify(JSON.stringify(payload))+")"
 };
 let source=files["DIRECT-SUPERVISOR.template.py"];
 for(const [from,to] of Object.entries(replacements)){
  if(source.split("\n").filter(line=>line===from).length!==1)throw Error("Unique full-line binding required");
  source=source.replace("\n"+from+"\n","\n"+to+"\n");
 }
 const bytes=utf8Bytes(source).length;
 if(source.split("\n").some(line=>/^(PLAN|AD|PAYLOAD)=ROOT_FILL_/.test(line))||bytes>=131072)throw Error("Unbound or oversized source");
 const digest=hash256(source),encoded=utf8Base64(source);
 const bootstrap="import base64,hashlib\nb=base64.b64decode("+JSON.stringify(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook F-RICH note direct provider>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const command="sudo -n /usr/bin/python3 -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 if(utf8Bytes(command).length>=250000)throw Error("Original bounded direct command");
 return {command,executionSource:source,executionSHA256:digest,executionBytes:bytes,bootstrap,filesSHA256:fixed,admission:freshAdmission,correctionPlanRaw:correctionRaw,correctionPlanSHA256:correctionSHA,provider:{host_id:plan.hostID,link_id:plan.linkID,background:true,timeout:120},GCPFilesystemWrites:false,automaticRetry:false,automaticSuccessor:false};
}
