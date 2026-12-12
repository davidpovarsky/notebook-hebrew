function hash256(str) {
 const u=[];
 for(const ch of str){const c=ch.codePointAt(0);if(c<128)u.push(c);else if(c<2048)u.push(192|(c>>6),128|(c&63));else if(c<65536)u.push(224|(c>>12),128|((c>>6)&63),128|(c&63));else u.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}
 const n=u.length,bit=n*8;u.push(128);while(u.length%64!==56)u.push(0);for(let i=7;i>=0;i--)u.push(i<4?(bit>>>((i%4)*8))&255:0);
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],r=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let o=0;o<u.length;o+=64){const w=[];for(let i=0;i<16;i++)w[i]=((u[o+i*4]<<24)|(u[o+i*4+1]<<16)|(u[o+i*4+2]<<8)|u[o+i*4+3])>>>0;for(let i=16;i<64;i++){const s0=r(w[i-15],7)^r(w[i-15],18)^(w[i-15]>>>3),s1=r(w[i-2],17)^r(w[i-2],19)^(w[i-2]>>>10);w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const S1=r(e,6)^r(e,11)^r(e,25),ch=(e&f)^((~e)&g),t1=(h+S1+ch+K[i]+w[i])>>>0,S0=r(a,2)^r(a,13)^r(a,22),maj=(a&b)^(a&c)^(b&c),t2=(S0+maj)>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}[a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)>>>0);}
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
function asciiBase64(s) {
 const t="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 let out="";
 for(let i=0;i<s.length;i+=3){
  const a=s.charCodeAt(i),b=i+1<s.length?s.charCodeAt(i+1):0,c=i+2<s.length?s.charCodeAt(i+2):0;
  if(a>127||b>127||c>127)throw Error("Non-ASCII executable payload refused");
  const n=(a<<16)|(b<<8)|c;
  out+=t[(n>>>18)&63]+t[(n>>>12)&63]+(i+1<s.length?t[(n>>>6)&63]:"=")+(i+2<s.length?t[n&63]:"=");
 }
 return out;
}
function asciiJSON(value){return JSON.stringify(value).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));}
function bindP69Compile(files,ad){
 const fixed={
  "COMPILE.template.py": "afddf9becd58427a4dbeba71b23d4f7b3d0f4be667f5bcd844f345905795aee4",
  "PHYSICAL.template.py": "c7a1f7ce2e8eaf506b6341dff41f361630d578d90ff5bd4e0331bda6d919b020",
  "PLAN.compile.json": "18731d0aed20490d15762adae63638183d558fbb519dc0079bc1914aea0a8a89",
  "Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri": "790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a",
  "SOURCE-CONTRACT.json": "01ae47dfda6cce65655111452dc4517c63a1103278cef8b99f5fa3b9901519a2"
};
 for(const [name,h]of Object.entries(fixed))if(hash256(files[name])!==h)throw Error("Reviewed input mismatch "+name);
 const p=JSON.parse(files["PLAN.compile.json"]);
 if(ad.planSHA256!=="a2b09cc436d6282f3198b34b5109741b9678250ee6024aa53895b331b547bb14"||ad.compilerSourceSHA!==p.compilerSourceSHA||ad.compilerBinarySHA256!==p.compilerBinarySHA256)throw Error("Compiler and canonical plan binding");
 if(ad.rootAllocationConfirmed!==true||ad.phase!==p.phase||ad.owner!==p.owner)throw Error("Fresh separate compile authority required");
 for(const k of ["rootAdmissionReference","compilerOwnerAcceptanceReference","peerJoinReference"])if(typeof ad[k]!=="string"||!ad[k].trim())throw Error("Missing current authority "+k);
 for(const k of ["createdAtUTC","startByUTC","absoluteDeadlineUTC"])if(typeof ad[k]!=="string"||!ad[k].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[k])))throw Error("Explicit fresh UTC required");
 if(Date.parse(ad.startByUTC)-Date.parse(ad.createdAtUTC)!==30000||Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.createdAtUTC)!==60000)throw Error("Compile bounds");
 if(!Number.isSafeInteger(ad.peerAdditionalBudgetBytes)||ad.peerAdditionalBudgetBytes<0||!Number.isSafeInteger(ad.peerAdditionalRAMBytes)||ad.peerAdditionalRAMBytes<536870912||!Array.isArray(ad.peerScopes))throw Error("Actual peer join");
 const binds={"AD=ROOT_FILL_AD":"AD=json.loads("+asciiJSON(JSON.stringify(ad))+")","PLAN=ROOT_FILL_PLAN":"PLAN=json.loads("+asciiJSON(JSON.stringify(p))+")","SOURCE=ROOT_FILL_SOURCE":"SOURCE=json.loads("+asciiJSON(JSON.stringify(files[p.sourceFilename]))+")","CONTRACT=ROOT_FILL_CONTRACT":"CONTRACT=json.loads("+asciiJSON(JSON.stringify(files["SOURCE-CONTRACT.json"]))+")","PHYSICAL=ROOT_FILL_PHYSICAL":"PHYSICAL=json.loads("+asciiJSON(JSON.stringify(files["PHYSICAL.template.py"]))+")"};
 let source=files["COMPILE.template.py"];
 for(const [a,b]of Object.entries(binds)){if(source.split(a).length!==2)throw Error("Unique assignment");source=source.replace(a,b);}
 if(source.includes("ROOT_FILL_")||source.length>=131072)throw Error("Unbound or oversized source");
 const digest=hash256(source),encoded=asciiBase64(source);
 const bootstrap="import base64,hashlib\nb=base64.b64decode("+JSON.stringify(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook p69 compile>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const command="sudo -n -u sentinelx /usr/bin/python3 -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 if(command.length>=250000)throw Error("Bounded direct argv");
 return {command,executionSource:source,executionSHA256:digest,executionBytes:source.length,bootstrap,filesSHA256:fixed,admission:ad,provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:60}};
}
