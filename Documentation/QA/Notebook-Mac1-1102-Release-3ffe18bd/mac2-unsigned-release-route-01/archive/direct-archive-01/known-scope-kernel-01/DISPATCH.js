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
function bindMac2ArchiveKnownScopeObserver(files,request) {
 const fixed={"OBSERVE.template.py":"b67f457ce0857ed22e9b4868e356de42bb098d0f53c10366dadbb37a9122a23c","REQUEST.prepared.json":"1ab8e783acb0f391be166534fe7d5650d4719b835ebb21528f358bfb6bb2e420"};
 for(const [n,h] of Object.entries(fixed))if(typeof files[n]!=="string"||hash256(files[n])!==h)throw Error("Exact reviewed file required "+n);
 const baseline=JSON.parse(files["REQUEST.prepared.json"]),actual=JSON.parse(JSON.stringify(request));
 if(baseline.authorized!==false||actual.authorized!==true||typeof actual.rootAuthority!=="string"||!actual.rootAuthority.trim())throw Error("Fresh separate Root observation authority required");
 const allowed=["authorized","rootAuthority","createdAtUTC","absoluteDeadlineUTC"];
 for(const k of Object.keys(actual))if(!Object.prototype.hasOwnProperty.call(baseline,k))throw Error("Unexpected request field "+k);
 for(const k of Object.keys(baseline))if(!allowed.includes(k)&&JSON.stringify(canonical(actual[k]))!==JSON.stringify(canonical(baseline[k])))throw Error("Fixed observed-scope profile changed "+k);
 for(const k of ["createdAtUTC","absoluteDeadlineUTC"])if(typeof actual[k]!=="string"||!actual[k].endsWith("+00:00")||!Number.isFinite(Date.parse(actual[k])))throw Error("Explicit UTC required");
 if(Date.parse(actual.absoluteDeadlineUTC)-Date.parse(actual.createdAtUTC)!==60000)throw Error("Fixed60-second whole transport");
 let source=files["OBSERVE.template.py"],needle="REQUEST=ROOT_FILL_MAC2_ARCHIVE_SCOPE_REQUEST";
 if(source.split("\n").filter(l=>l===needle).length!==1)throw Error("Unique request slot");
 source=source.replace("\n"+needle+"\n","\nREQUEST=json.loads("+JSON.stringify(JSON.stringify(actual))+")\n");
 const digest=hash256(source),encoded=utf8Base64(source),bytes=utf8Bytes(source).length;
 const bootstrap="import base64,hashlib\nb=base64.b64decode("+JSON.stringify(encoded)+",validate=True)\nassert hashlib.sha256(b).hexdigest()=="+JSON.stringify(digest)+"\nexec(compile(b,'<Notebook Mac2 Archive recorded-scope observer>','exec'),{'__name__':'__main__'})\n";
 const command="sudo -n /usr/bin/python3 -c '"+bootstrap.replaceAll("'","'\"'\"'")+"'";
 if(bytes>=131072||utf8Bytes(bootstrap).length>=131072||utf8Bytes(command).length>=131072)throw Error("Original complete argument cap");
 return {command,executionSource:source,executionSHA256:digest,executionBytes:bytes,bootstrap,request:actual,provider:{host_id:"host_a7a5c99a2800101b",link_id:"link_6b11909bc164819188351f827bd80d81",background:true,timeout:60},MacFilesystemWrites:false,GCPFilesystemWrites:false,automaticRetry:false,automaticSuccessor:false};
}
