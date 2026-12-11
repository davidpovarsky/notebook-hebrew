from pathlib import Path
import os,sys,subprocess,json,hashlib,time,datetime,stat,socket,shutil,difflib
end=datetime.datetime.fromisoformat("2026-12-11T09:06:21.005035+00:00").timestamp()
def remaining(cap):
 n=min(cap,end-time.time()-8)
 assert n>0,"Preparation deadline exhausted"
 return n
base=Path("/Users/m1/builds/notebook-release-2026121101-6f7646b1-3ffe18bd");src=base/"source";ev=base/"publication-mac2-transfer-01"
assert os.getuid()==501 and socket.gethostname()=="b9c3396a-d75c-4700-870e-9cb7387c97ae"
members=json.loads("[\"builds/notebook-release-2026121101-6f7646b1-3ffe18bd/source/.git\",\"builds/notebook-connection-icloud-20261206/release-candidate-1207/asc-tools-venv\",\"builds/notebook-hebrew-release-20261127/export/6f7646b1b3cd/Notebook.ipa\",\"builds/notebook-hebrew-release-20261127/audit_app_bundle.py\",\"builds/notebook-hebrew-release-20261127/validation/6f7646b1b3cd/ipa-verification.json\",\"builds/notebook-hebrew-release-20261127/validation/6f7646b1b3cd/archive-unsigned-1101-registered-actions.json\",\"builds/notebook-hebrew-release-20261127/validation/6f7646b1b3cd/export-ipa-1101-registered-actions.json\",\"builds/notebook-release-2026121101-6f7646b1-3ffe18bd/sign-export-01/RESULT.json\",\"builds/notebook-release-2026121101-6f7646b1-3ffe18bd/sign-export-01/PHYSICAL-CLOSURE.json\",\"builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-native-01/RESULT.json\",\"builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-native-01/PHYSICAL-CLOSURE.json\",\"builds/notebook-release-2026121101-6f7646b1-3ffe18bd/publication-source-01\"]")
assert all(not os.path.lexists(Path("/Users/m1")/r) for r in members),"A transfer member already exists"
assert not os.path.lexists(ev) and not os.path.lexists(base/"publication-01")
assert shutil.disk_usage(base).free>int(4.625*1024**3)
ev.mkdir(mode=0o700)
intent={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"members":members,"hardStopUTC":"2026-12-11T09:06:21.005035+00:00","newDiskCapBytes":536870912,"RAMForecastBytes":536870912,"publicationInvoked":False}
(ev/"INTENT.json").write_text(json.dumps(intent,indent=2)+"\n")
p=subprocess.run(["/usr/bin/tar","-xpf","-","-C","/Users/m1"],stdin=sys.stdin.buffer,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=remaining(110))
assert p.returncode==0,p.stderr.decode()
def sha(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
manifest=base/"inputs/SOURCE-6f7646b1.json";assert sha(manifest)=="767ffeb40fd8e19f0f7faa5dcb60d22b0bbe80c92bb36ba99ebd6c7493a14f56"
rows=json.loads(manifest.read_text())["files"];assert len(rows)==710
bad=[]
for row in rows:
 remaining(1);q=src/row["path"]
 if not q.is_file() or q.stat().st_size!=row["bytes"] or sha(q)!=row["sha256"] or stat.S_IMODE(q.stat().st_mode)!=(int(row["mode"],8)&0o777):bad.append(row["path"])
assert not bad,bad
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",GIT_OPTIONAL_LOCKS="0",GIT_TERMINAL_PROMPT="0")
def run(args,cap=15):
 q=subprocess.run(args,capture_output=True,text=True,timeout=remaining(cap),env=env);assert q.returncode==0,q.stderr;return q.stdout.strip()
head=run(["/usr/bin/git","-C",str(src),"rev-parse","HEAD"]);dirty=run(["/usr/bin/git","-C",str(src),"status","--porcelain"])
assert head=="6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9" and dirty==""
assert not os.path.lexists(src/".git/objects/info/alternates")
ipa=Path("/Users/m1/builds/notebook-hebrew-release-20261127/export/6f7646b1b3cd/Notebook.ipa")
assert ipa.stat().st_size==38558004 and sha(ipa)=="e5bbf058427080f2a2d3dc261e082b36f22ebf879ca79169381c779c96a3d616"
venv="/Users/m1/builds/notebook-connection-icloud-20261206/release-candidate-1207/asc-tools-venv/bin/python"
py=json.loads(run([venv,"-c","import sys,jwt,cryptography,json;print(json.dumps({'python':sys.version.split()[0],'jwt':jwt.__version__,'cryptography':cryptography.__version__}))"]))
stage=base/"publication-source-01";original=stage/"PLAN.publication.execution.json"
assert sha(original)=="8692cfda0dc18933b7cc631896a40718accb753d10b5b231276a3396358b6e2e"
assert sha(stage/"publication_execution.py")=="75974ba0672fe75d3dac613f613896cde8018e2966500182c36a05d8fddcea41"
assert sha(stage/"PLAN.publication.original.prepared.json")=="d91b428efeebc8ca86af1992384d1cc738b787aeb7f607dfa9409887a42fee11"
plan=json.loads(original.read_text())
for row in plan["acceptedEvidence"]:assert sha(row["path"])==row["sha256"]
assert sha("/Users/m1/builds/notebook-hebrew-release-20261127/audit_app_bundle.py")=="587b6c8c56a1d65d0ed857c1fe55b639aa7cf06810081aeb521ca85b249fc48f"
plan["hostname"]="b9c3396a-d75c-4700-870e-9cb7387c97ae"
mapped=stage/"PLAN.publication.mac2.execution.json"
mapped.write_text(json.dumps(plan,indent=2,sort_keys=True)+"\n")
delta="".join(difflib.unified_diff(original.read_text().splitlines(True),mapped.read_text().splitlines(True),fromfile="Mac1-plan",tofile="Mac2-plan"))
(stage/"MAC2-HOST-ONLY.diff").write_text(delta)
allocated=0
for r in members:
 q=Path("/Users/m1")/r
 value=run(["/usr/bin/du","-sk",str(q)],10);allocated+=int(value.split()[0])*1024
assert allocated<=536870912
result={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pid":os.getpid(),"pgid":os.getpgrp(),"outcome":"PASS_SOURCE_IPA_TOOLING_STAGED_NO_PUBLICATION","host":socket.gethostname(),"sourceSHA":head,"trackedClean":True,"inputCount":710,"sourceManifestSHA256":sha(manifest),"independentGitNoAlternates":True,"ipaSHA256":sha(ipa),"ipaBytes":ipa.stat().st_size,"python":py,"originalControllerSHA256":sha(stage/"publication_execution.py"),"originalCommandPlanSHA256":sha(stage/"PLAN.publication.original.prepared.json"),"mappedPlanSHA256":sha(mapped),"mappedPlanPath":str(mapped),"minimalDiff":delta,"allocatedCopiedBytes":allocated,"freeBytesAfter":shutil.disk_usage(base).free,"authFilesCopied":False,"publicationInvoked":False,"builds":0,"dependenciesDownloaded":0}
b=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode();(ev/"RESULT.json").write_bytes(b)
print(json.dumps({"result":result,"resultSHA256":hashlib.sha256(b).hexdigest()}))
