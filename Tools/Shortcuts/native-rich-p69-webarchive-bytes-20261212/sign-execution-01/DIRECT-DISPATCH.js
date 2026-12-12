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
function utf8ArgumentBytes(s){let n=0;for(const c of s){const p=c.codePointAt(0);n+=p<128?1:p<2048?2:p<65536?3:4;}return n;}
function bindP69Sign(files,ad,compiled){
 const fixed={
  "SIGN.template.py": "78c3225a4b945c99ae63b0a364963b9539e93251422668412470c11c38c042c2",
  "PHYSICAL.template.py": "aa4a9301bfbe0534a39dd308bb9d6b2c698c5b9bce64aeff7e54785017383f0c",
  "PLAN.sign.json": "58a3eb453f3a986b181b92d98b00d57375c7630a5512e56edbdce262b41b906f",
  "Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri": "790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a",
  "SOURCE-CONTRACT.json": "01ae47dfda6cce65655111452dc4517c63a1103278cef8b99f5fa3b9901519a2"
};
 for(const [name,h]of Object.entries(fixed))if(hash256(files[name])!==h)throw Error("Reviewed input mismatch "+name);
 const p=JSON.parse(files["PLAN.sign.json"]);
 if(ad.planSHA256!=="edf959f97a2801015322b3db178bd1e2f260c43cd3f921e389c571d86c9f2b32"||ad.compilerSourceSHA!==p.compilerSourceSHA||ad.compilerBinarySHA256!==p.compilerBinarySHA256)throw Error("Compiler and canonical plan binding");
 if(ad.rootAllocationConfirmed!==true||ad.phase!==p.phase||ad.owner!==p.owner)throw Error("Fresh separate sign-only authority required");
 for(const k of ["rootAdmissionReference","compilerOwnerAcceptanceReference","peerJoinReference"])if(typeof ad[k]!=="string"||!ad[k].trim())throw Error("Missing current authority "+k);
 for(const k of ["createdAtUTC","startByUTC","absoluteDeadlineUTC"])if(typeof ad[k]!=="string"||!ad[k].endsWith("+00:00")||!Number.isFinite(Date.parse(ad[k])))throw Error("Explicit fresh UTC required");
 if(Date.parse(ad.startByUTC)-Date.parse(ad.createdAtUTC)!==30000||Date.parse(ad.absoluteDeadlineUTC)-Date.parse(ad.createdAtUTC)!==60000)throw Error("Sign-only bounds");
 if(!Number.isSafeInteger(ad.peerAdditionalBudgetBytes)||ad.peerAdditionalBudgetBytes<0||!Number.isSafeInteger(ad.peerAdditionalRAMBytes)||ad.peerAdditionalRAMBytes<536870912||!Array.isArray(ad.peerScopes))throw Error("Actual peer join");
 if(!compiled||typeof compiled!=="object"||Array.isArray(compiled)||Object.keys(compiled).sort().join(",")!=="physicalRaw,physicalSHA256,providerRaw,providerSHA256,resultRaw,resultSHA256,sourcePath,unsignedPath")throw Error("Explicit completed compile custody required");
 for(const [kind,cap]of [["result",16384],["physical",32768],["provider",65536]]){
  const raw=compiled[kind+"Raw"],digest=compiled[kind+"SHA256"];
  if(typeof raw!=="string"||raw.length===0||raw.length>cap||typeof digest!=="string"||!/^[a-f0-9]{64}$/.test(digest)||hash256(raw)!==digest)throw Error("Complete compile proof "+kind);
  if(ad["compile"+kind[0].toUpperCase()+kind.slice(1)+"SHA256"]!==digest||p.actualCompileCustody[kind+"SHA256"]!==digest)throw Error("Grant and reviewed compile receipt binding "+kind);
 }
 const previous=JSON.parse(compiled.resultRaw),previousPhysical=JSON.parse(compiled.physicalRaw),previousProvider=JSON.parse(compiled.providerRaw);
 if(previous.outcome!=="COMPILE_GRAPH_VALIDATED"||previous.compileDispatched!==true||previous.compilerExitCode!==0||previous.sourceSHA256!==p.sourceSHA256||previous.compilerBinarySHA256!==p.compilerBinarySHA256||previous.graph?.wholeGraphEqual!==true||previous.graph?.actionCount!==41)throw Error("Actual qualified unsigned required");
 if(previousPhysical.outcome!=="FULL_RECORDED_CHILD_RETURN"||previousPhysical.withinWholeDeadline!==true||previousPhysical.independent?.outcome!=="FULL_COMPILER_GROUP_RETURN"||previousProvider.ok!==true||previousProvider.job?.status!=="succeeded"||previousProvider.job?.exit_code!==0||previousProvider.job?.output_truncated!==false||previousProvider.job?.error!==null)throw Error("Actual complete compile return required");
 if(compiled.sourcePath!==p.expectedCompileEvidenceRoot+"/"+p.sourceFilename||compiled.unsignedPath!==p.expectedCompileEvidenceRoot+"/"+p.unsignedFilename||previous.unsigned?.path!==compiled.unsignedPath||!Number.isSafeInteger(previous.unsigned?.bytes)||previous.unsigned.bytes<=0||previous.unsigned.bytes>p.unsignedMaximumBytes||!/^[a-f0-9]{64}$/.test(previous.unsigned.sha256))throw Error("Exact completed compile paths and size");
 if(compiled.sourcePath!==p.actualSourcePath||compiled.unsignedPath!==p.actualUnsigned.path||previous.unsigned.sha256!==p.actualUnsigned.sha256||previous.unsigned.bytes!==p.actualUnsigned.bytes)throw Error("Reviewed actual unsigned binding");
 // All raw JSON strings pass through unchanged; never reconstruct nanosecond identity from JavaScript numbers.
 const binds={"AD=ROOT_FILL_AD":"AD=json.loads("+asciiJSON(JSON.stringify(ad))+")","PLAN=ROOT_FILL_PLAN":"PLAN=json.loads("+asciiJSON(JSON.stringify(p))+")","CONTRACT=ROOT_FILL_CONTRACT":"CONTRACT=json.loads("+asciiJSON(JSON.stringify(files["SOURCE-CONTRACT.json"]))+")","PHYSICAL=ROOT_FILL_PHYSICAL":"PHYSICAL=json.loads("+asciiJSON(JSON.stringify(files["PHYSICAL.template.py"]))+")","COMPILE=ROOT_FILL_COMPILE":"COMPILE=json.loads("+asciiJSON(JSON.stringify(compiled))+")"};
 let source=files["SIGN.template.py"];
 for(const [a,b]of Object.entries(binds)){if(source.split(a).length!==2)throw Error("Unique assignment");source=source.replace(a,b);}
 if(source.includes("ROOT_FILL_")||utf8ArgumentBytes(source)>=131072)throw Error("Unbound or oversized source");
 const digest=hash256(source),encoded=asciiBase64(source);
 const bootstrap="import base64,hashlib\nb=base64.b64decode("+JSON.stringify(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook p69 exact-file sign>','exec'),{'__name__':'__main__','ACTUAL_SOURCE':b})\n";
 const rootTemplate="import os,sys,json,time,datetime,pathlib,stat,pwd,shutil\nP=json.loads(ROOT_PLAN_JSON)\nA=json.loads(ROOT_AD_JSON)\nassert os.geteuid()==0\ncreated=datetime.datetime.fromisoformat(A[\"createdAtUTC\"]).timestamp();end=datetime.datetime.fromisoformat(A[\"absoluteDeadlineUTC\"]).timestamp()\nassert end-created==60 and created<=time.time()<=datetime.datetime.fromisoformat(A[\"startByUTC\"]).timestamp() and end-20-time.time()>32\nassert A[\"rootAllocationConfirmed\"] is True and A[\"rootAdmissionReference\"] and A[\"owner\"]==\"/root/apple_notes_sync\"\nassert A[\"planSHA256\"]==ROOT_PLAN_SHA\nassert (pwd.getpwnam(\"sentinelx\").pw_uid,pwd.getpwnam(\"sentinelx\").pw_gid)==(999,991)\nparent=pathlib.Path(P[\"bootstrapParent\"]);expected=pathlib.Path(\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes\")\nassert parent.parent==expected and parent.name==\"p69-webarchive-sign-bootstrap-01\" and pathlib.Path(P[\"evidenceRoot\"])==parent/\"output\" and not os.path.lexists(parent)\nfor q in (expected,*expected.parents):assert q.is_dir() and not q.is_symlink()\ns=expected.lstat();assert (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode))==(0,1003,0o2755)\nassert shutil.disk_usage(expected).free>=P[\"operatingDiskReserveBytes\"]+P[\"aggregateNewBytes\"]+A[\"peerAdditionalBudgetBytes\"]\nmem=dict(line.split(\":\",1) for line in pathlib.Path(\"/proc/meminfo\").read_text().splitlines())\nassert int(mem[\"MemAvailable\"].split()[0])*1024>=P[\"operatingRAMReserveBytes\"]+P[\"ownRAMBytes\"]+A[\"peerAdditionalRAMBytes\"]\nassert time.time()<=datetime.datetime.fromisoformat(A[\"startByUTC\"]).timestamp() and end-20-time.time()>32\nparent.mkdir(mode=0o700);os.chown(parent,999,1003);os.chmod(parent,0o2700)\nt=parent.lstat();assert (t.st_uid,t.st_gid,stat.S_IMODE(t.st_mode))==(999,1003,0o2700) and t.st_blocks*512<P[\"aggregateNewBytes\"]\nprint(json.dumps({\"phase\":\"P69_EXCLUSIVE_BOOTSTRAP_PARENT\",\"at\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\"path\":str(parent),\"device\":t.st_dev,\"inode\":t.st_ino,\"uid\":t.st_uid,\"gid\":t.st_gid,\"mode\":oct(stat.S_IMODE(t.st_mode)),\"allocatedBytes\":t.st_blocks*512,\"existingDirectoriesChanged\":False}),flush=True)\nos.execv(\"/usr/bin/sudo\",[\"/usr/bin/sudo\",\"-n\",\"-u\",\"sentinelx\",\"/usr/bin/python3\",\"-c\",ROOT_WORKER_BOOTSTRAP])\n";
 const rootBootstrap=rootTemplate.replace("ROOT_PLAN_JSON",asciiJSON(JSON.stringify(p))).replace("ROOT_AD_JSON",asciiJSON(JSON.stringify(ad))).replace("ROOT_PLAN_SHA",asciiJSON(ad.planSHA256)).replace("ROOT_WORKER_BOOTSTRAP",asciiJSON(bootstrap));
 const command="sudo -n /usr/bin/python3 -c '"+rootBootstrap.replaceAll("'","'\"'\"'")+"'";
 const argumentStrings={workerPythonCode:bootstrap,rootPythonCode:rootBootstrap,shellCommand:command,pythonExecutable:"/usr/bin/python3",sudoExecutable:"/usr/bin/sudo",codeFlag:"-c",noninteractiveFlag:"-n",userFlag:"-u",workerUser:"sentinelx"};
 const argumentBytes={};
 for(const [name,value]of Object.entries(argumentStrings)){argumentBytes[name]=utf8ArgumentBytes(value);if(argumentBytes[name]>=131072)throw Error("Linux single-argument byte bound: "+name);}
 if(utf8ArgumentBytes(source)>=131072)throw Error("Worker source byte bound");
 return {command,executionSource:source,executionSHA256:digest,executionBytes:utf8ArgumentBytes(source),argumentBytes,bootstrap,rootBootstrap,rootBootstrapSHA256:hash256(rootBootstrap),filesSHA256:fixed,admission:ad,provider:{host_id:p.hostID,link_id:p.linkID,background:true,timeout:60}};
}
