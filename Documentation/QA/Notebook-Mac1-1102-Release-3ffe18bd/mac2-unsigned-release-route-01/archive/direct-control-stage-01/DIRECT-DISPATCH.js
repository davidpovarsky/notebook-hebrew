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
function bindDirectArchiveControlStage(files,freshAdmission) {
 const fixed={
  "DIRECT-SUPERVISOR.template.py": "afcaddca77073fce8856fc096b1a12f52aa5d928dda470cbbe140c1e9af1b332",
  "EXECUTION-BINDING.direct.json": "b5afd6be67d6439346b7d499fdd044150819589e1b7c64d1ec206e55d8f79de4",
  "PLAN.direct.json": "491a51f4b5e50c3f41fc798bb12a5d9c9532e164b50ea8a7c9ed851d507fb6ef",
  "FILE-STAGE-ENTRY.template.py": "6f60498566aa7cfe23912f76e0e0183da15e976e9eebe6e4f6abe5b92d40f58e",
  "PHYSICAL-ARCHIVE.template.py": "e38dd3cac443e46ffd1285285dd84cd2e441e5b066ef9c965f2c49d1785dc28a",
  "ADMISSION.archive.example.json": "381cee0352300550b7b913ee0cf5973959fb2f3fb91317793f2619947b6c83a9",
  "PLAN.archive.actual.json": "0e22846755e093d70cab33a8f075dd98031bc1c6eb5ed2e4cc6d43c5e66b72f7",
  "UNSIGNED-ARCHIVE.actual.json": "f7a71d481d3c671af5e8737040759f6415e5c13463b0e87911a5f16595408280",
  "archive_execution.py": "c2634d942e8b3c6d5c1dd86f79215e5ba4f499da782a3227da1eacc91fffe002",
  "archive_launcher.py": "6242f37497d4289b76433670c2260c7f7c399544b272e4606c6f17f24fc17e04",
  "finite_observer.py": "6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0"
};
 for(const [name,digest]of Object.entries(fixed))if(hash256(files[name])!==digest)throw Error("Reviewed source mismatch "+name);
 const plan=JSON.parse(files["PLAN.direct.json"]),cfg=JSON.parse(files["EXECUTION-BINDING.direct.json"]);
 if(freshAdmission.owner!==plan.owner||freshAdmission.sourceSHA!==plan.sourceSHA||freshAdmission.executionBindingSHA256!==fixed["EXECUTION-BINDING.direct.json"])throw Error("Original source/custody mismatch");
 if(freshAdmission.phase!=="archive-control-stage"||freshAdmission.directPhaseIdentity!==plan.phaseIdentity||freshAdmission.rootAllocationConfirmed!==true||freshAdmission.directProvider!==true||freshAdmission.GCPWrites!==false)throw Error("Separate direct admission required");
 for(const key of ["at","startByUTC","absoluteDeadlineUTC"])if(typeof freshAdmission[key]!=="string"||!freshAdmission[key].endsWith("+00:00")||!Number.isFinite(Date.parse(freshAdmission[key])))throw Error("Explicit UTC required");
 if(Date.parse(freshAdmission.absoluteDeadlineUTC)-Date.parse(freshAdmission.at)!==120000)throw Error("Original 120-second whole bound");
 if(Date.parse(freshAdmission.startByUTC)-Date.parse(freshAdmission.at)!==30000)throw Error("Fresh start-by bound");
 for(const key of ["peerAdditionalBudgetBytes","peerAdditionalRAMBytes"])if(!Number.isSafeInteger(freshAdmission[key])||freshAdmission[key]<536870912)throw Error("Ordinary plus actual peer budget required");
 for(const key of ["rootAdmissionReference","sourceReviewReference","MainWindowReference","peerJoinReference"])if(typeof freshAdmission[key]!=="string"||!freshAdmission[key].trim())throw Error("Missing current authority/compatibility "+key);
 if(!Array.isArray(freshAdmission.peerScopes))throw Error("Explicit actual peers required");
 const six={},templates={};
 for(const [name,row]of Object.entries(cfg.archiveFiles)){
  if(files[name].length!==row.bytes||fixed[name]!==row.sha256)throw Error("Original payload mismatch "+name);
  six[name]={bytes:row.bytes,base64:asciiBase64(files[name])};
 }
 if(Object.keys(six).length!==6||Object.values(six).reduce((n,x)=>n+x.bytes,0)!==51701)throw Error("Original six-file bounds");
 for(const name of Object.keys(plan.originalControls))templates[name]={bytes:files[name].length,base64:asciiBase64(files[name])};
 const replacements={
  "AD=ROOT_DIRECT_FILL_ADMISSION":"AD=json.loads("+JSON.stringify(JSON.stringify(freshAdmission))+")",
  "CFG_BYTES=ROOT_DIRECT_FILL_BINDING_BYTES":"CFG_BYTES=base64.b64decode("+JSON.stringify(asciiBase64(files["EXECUTION-BINDING.direct.json"]))+",validate=True)",
  "FILES=ROOT_DIRECT_FILL_SIX_FILES":"FILES=json.loads("+JSON.stringify(JSON.stringify(six))+")",
  "TEMPLATES=ROOT_DIRECT_FILL_ORIGINAL_CONTROLS":"TEMPLATES=json.loads("+JSON.stringify(JSON.stringify(templates))+")",
  "PLAN=ROOT_DIRECT_FILL_PLAN":"PLAN=json.loads("+JSON.stringify(JSON.stringify(plan))+")"
 };
 let source=files["DIRECT-SUPERVISOR.template.py"];
 for(const [from,to]of Object.entries(replacements)){if(source.split(from).length!==2)throw Error("Unique assignment boundary required");source=source.replace(from,to);}
 if(source.includes("ROOT_DIRECT_FILL_")||source.length>=180000)throw Error("Unbound or oversized direct provider");
 const digest=hash256(source),encoded=asciiBase64(source);
 const bootstrap="import base64,hashlib\nb=base64.b64decode("+JSON.stringify(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook direct Archive control stage>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const command="sudo -n /usr/bin/python3 -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 if(command.length>=250000)throw Error("Bounded direct argv");
 return {command,executionSource:source,executionSHA256:digest,executionBytes:source.length,bootstrap,filesSHA256:fixed,admission:freshAdmission,provider:{host_id:plan.hostID,link_id:plan.linkID,background:true,timeout:120}};
}
