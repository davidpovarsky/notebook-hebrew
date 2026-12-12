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

function bindFrozen57Diagnostic(files,admission) {
 const PINS={"MATERIALIZE.template.py":"38d5a8b013be8bfa92a5c9815e693bbd5be98f4bef4fea9fc5de044bc5e8e6fa","PHYSICAL.template.py":"cbd5cb53bb18606ef879836c9a8b57f1cf8b3b0c2b8c89768f0bcadefc4405ac","DIRECT-SUPERVISOR.template.py":"5cbef767843d489d8aca83af8fa636d8188b578246661099517e2295e5646bdd","PLAN.prepared.json":"9f9ccf8da7336d643656cb1b74307ad341a52291160bfbe8531b7afa139d954d","ADMISSION.diagnose.example.json":"db791132b987f57d1ede08fff33b6ac3d70019b5625b874643e632e33327eedf"};
 for(const [n,h] of Object.entries(PINS))if(typeof files[n]!=="string"||hash256(files[n])!==h)throw Error("Exact materialization input required: "+n);
 const plan=JSON.parse(files["PLAN.prepared.json"]),base=JSON.parse(files["ADMISSION.diagnose.example.json"]),ad=JSON.parse(JSON.stringify(admission));
 if(ad.authorized!==true||ad.mode!=="diagnose"||ad.rootAuthority!==plan.rootDiagnosticAuthority||ad.repairDiagnostic!==null||ad.missingPaths!==null)throw Error("Only the one Root diagnose-only authority can bind this dispatcher; repair requires a separate actual disposition");
 for(const k of Object.keys(ad))if(!(k in base))throw Error("Unexpected admission field "+k);
 for(const k of ["schema","mode","owner","sourceSHA","repairDiagnostic","missingPaths"])if(JSON.stringify(ad[k])!==JSON.stringify(base[k]))throw Error("Fixed diagnostic binding changed "+k);
 for(const k of ["sourceReviewReference","MainWindowReference","peerJoinReference"])if(typeof ad[k]!=="string"||!ad[k].trim())throw Error("Missing actual "+k);
 for(const k of ["createdAtUTC","absoluteDeadlineUTC"])if(typeof ad[k]!=="string"||!ad[k].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[k])))throw Error("Explicit actual UTC required");
 if(Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.createdAtUTC)!==120000||Date.parse(ad.absoluteDeadlineUTC)>Date.parse(plan.bounds.maximumDiagnosticDeadlineUTC))throw Error("Original120-second whole inside retained625e deadline");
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
 return {command,executionSource:source,executionSHA256:h,sizes,actualAdmission:ad,canonicalPlanSHA256:hash256(canonicalPlan),provider:{host_id:"host_a7a5c99a2800101b",link_id:"link_6b11909bc164819188351f827bd80d81",background:true,timeout:120},sourceWritesAllowed:false,repairAuthorized:false,automaticRetry:false,automaticArchive:false,GCPFilesystemWrites:false};
}
