// Pure source binding. No tool calls, no runtime clock mint, and no action dispatch.
function hash256(str) {
 const u=[];
 for(const ch of str){const c=ch.codePointAt(0);if(c<128)u.push(c);else if(c<2048)u.push(192|(c>>6),128|(c&63));else if(c<65536)u.push(224|(c>>12),128|((c>>6)&63),128|(c&63));else u.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}
 const n=u.length,bit=n*8;u.push(128);while(u.length%64!==56)u.push(0);for(let i=7;i>=0;i--)u.push(i<4?(bit>>>((i%4)*8))&255:0);
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],r=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let o=0;o<u.length;o+=64){const w=[];for(let i=0;i<16;i++)w[i]=((u[o+i*4]<<24)|(u[o+i*4+1]<<16)|(u[o+i*4+2]<<8)|u[o+i*4+3])>>>0;for(let i=16;i<64;i++){const s0=r(w[i-15],7)^r(w[i-15],18)^(w[i-15]>>>3),s1=r(w[i-2],17)^r(w[i-2],19)^(w[i-2]>>>10);w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const S1=r(e,6)^r(e,11)^r(e,25),ch=(e&f)^((~e)&g),t1=(h+S1+ch+K[i]+w[i])>>>0,S0=r(a,2)^r(a,13)^r(a,22),maj=(a&b)^(a&c)^(b&c),t2=(S0+maj)>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}[a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)>>>0);}
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
const fixed={
  "READ.template.py": "8d7d13c52e3b978c1579ecc752382376bd27c1c38d044b51cac9fded7ce6b835",
  "READONLY-AX.py": "6577d1109164052d1406f3eb7205361a1c129d4e3718a3e71dc134e0a35d2b5d",
  "PLAN.read.json": "d734cad37c210cd6143f82371ea3d69656c582ff496df14c6a4ea1b7861b2998"
};
const byteLength=s=>{let n=0;for(const c of s){const p=c.codePointAt(0);n+=p<128?1:p<2048?2:p<65536?3:4;}return n;};
const sorted=v=>Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
const shellQuote=s=>"'"+s.replace(/'/g,"'\"'\"'")+"'";

function bindExistingPreviewDiagnostic(files,admission){
 const require=(v,m)=>{if(!v)throw new Error(m);};
 require(Object.keys(files).sort().join("|")===Object.keys(fixed).sort().join("|"),"Exact three-file map required");
 for(const [name,digest] of Object.entries(fixed))require(typeof files[name]==="string"&&hash256(files[name])===digest,"Pinned file differs: "+name);
 const p=JSON.parse(files["PLAN.read.json"]);
 const expectedKeys=["absoluteDeadlineUTC","authorized","createdAtUTC","currentPeerCompatibility","noOtherP2MacPhase","operationDeadlineUTC","peerFutureNewDiskBytes","peerFutureRAMBytes","phase","planCanonicalSHA256","readOnlyExistingPreview","rootAuthority","schema","startByUTC"];
 require(Object.keys(admission).sort().join("|")===expectedKeys.join("|"),"Admission field set differs");
 require(admission.schema==="NotebookP69ExistingPreviewDiagnosticAdmission.v1"&&admission.phase===p.phase,"Admission identity differs");
 require(admission.authorized===true&&admission.readOnlyExistingPreview===true&&typeof admission.rootAuthority==="string"&&admission.rootAuthority.length>0,"Separate current read-only Root authority is absent");
 require(admission.planCanonicalSHA256===hash256(JSON.stringify(sorted(p))),"Plan binding differs");
 require(admission.noOtherP2MacPhase===true&&admission.currentPeerCompatibility&&typeof admission.currentPeerCompatibility==="object"&&!Array.isArray(admission.currentPeerCompatibility)&&Object.keys(admission.currentPeerCompatibility).length>0,"Current peer declaration missing");
 require(Number.isSafeInteger(admission.peerFutureRAMBytes)&&admission.peerFutureRAMBytes>=p.ordinaryRAMBytes&&Number.isSafeInteger(admission.peerFutureNewDiskBytes)&&admission.peerFutureNewDiskBytes>=p.ordinaryNEWBytes,"Peer/ordinary declaration missing");
 const created=Date.parse(admission.createdAtUTC),start=Date.parse(admission.startByUTC),active=Date.parse(admission.operationDeadlineUTC),whole=Date.parse(admission.absoluteDeadlineUTC);
 require([created,start,active,whole].every(Number.isFinite)&&start-created===10000&&active-created===40000&&whole-created===60000,"Fixed original60/40/20/10 clock differs");
 require(p.phase==="p69-existing-preview-diagnostic-02"&&p.targetPID===79088&&p.targetUID===501&&p.targetGID===20&&p.targetWindowNumber===6092&&JSON.stringify(p.targetBirth)==="[1796928405,190489]"&&JSON.stringify(sorted(p.targetBounds))==='{"Height":652,"Width":420,"X":750,"Y":113}'&&p.targetProvisionalObservationOnly===true,"Exact provisional observed address required; no carrier acceptance inferred");
 let source=files["READ.template.py"];
 const replace=(token,value)=>{require(source.split(token).length===2,"Unique binding missing: "+token);source=source.replace(token,JSON.stringify(JSON.stringify(value)));};
 replace("ROOT_FILL_PLAN",p);replace("ROOT_FILL_AD",admission);replace("ROOT_FILL_READONLY_AX",files["READONLY-AX.py"]);
 require(!source.includes("ROOT_FILL_"),"Unresolved binding");
 require(byteLength(source)<131072,"Source byte limit exceeded");
 const sourceSHA256=hash256(source);
 const bootstrap="import sys\nsys.dont_write_bytecode=True\nimport hashlib\ns="+JSON.stringify(source)+"\nassert hashlib.sha256(s.encode('utf-8')).hexdigest()=="+JSON.stringify(sourceSHA256)+"\nexec(compile(s,'READ.actual.py','exec'),{'ACTUAL_SOURCE':s,'__name__':'__main__'})\n";
 require(byteLength(bootstrap)<131072,"Python argument limit exceeded");
 const command="sudo -n /usr/bin/python3 -B -c "+shellQuote(bootstrap);
 require(byteLength(command)<131072,"Shell argument limit exceeded");
 return {provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:60,command},source,sourceSHA256,bootstrap,bootstrapSHA256:hash256(bootstrap),commandSHA256:hash256(command),admission:JSON.parse(JSON.stringify(admission)),argumentBytes:{source:byteLength(source),python:byteLength(bootstrap),shell:byteLength(command)},noToolCallMade:true};
}
