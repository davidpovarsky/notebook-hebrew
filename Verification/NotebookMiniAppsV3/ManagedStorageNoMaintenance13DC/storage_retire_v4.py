"""Owner-released archive and merged-worktree retirement. Fail closed."""
import datetime, fcntl, hashlib, json, os, pathlib, re, shutil, signal, stat, subprocess, tempfile, time
import storage_pressure_v4 as p4
P=pathlib.Path
HEX=re.compile(r"[a-f0-9]{64}")
COMMIT=re.compile(r"[a-f0-9]{40}")
PART=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,100}")
CATS={"builds","archives","backups","IPA","evidence"}
DENY={".ssh",".config",".appstoreconnect","keychains","private_keys",".secrets","credentials","secrets","signing","provisioning"}
SUFFIXES=(".ipa",".zip",".tar.gz",".tar.zst",".tgz",".tar")
class Hold(Exception):pass
def require(value,reason):
 if not value:raise Hold(reason)
def setup(m):
 q=m.STATE/"retire-queue";q.mkdir(mode=0o700,exist_ok=True)
 r=m.STATE/"retire-receipts";r.mkdir(mode=0o700,exist_ok=True)
 return q,r
def owned_file(p):
 s=p.lstat()
 require(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_uid==os.getuid() and s.st_nlink==1,"not owned independent regular file")
 return s
def ident(p):
 s=owned_file(p)
 return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_uid,s.st_gid)
def path_scope(m,p,workspace=None):
 require(p4.canonical(p,m.ROOT),"path outside builds or symlink")
 if workspace is not None:require(p4.canonical(p,workspace),"artifact outside owner workspace")
 require(not any(x.lower() in DENY for x in p.parts),"credential or signing path")
 require(p.name.lower() not in p4.SECRET_NAMES and not p.name.lower().startswith(".env.") and not p.name.lower().endswith(p4.SECRET_SUFFIXES),"credential filename")
 return p
def ensure_idle(m,p,w):
 require(not m.pinned(p) and not m.pinned(w),"pinned")
 snap=m.snapshot()
 require(not m.busy(p,snap,str(w)) and not m.busy(w,snap),"active process, lease or open file")
def managed_lock(m,w):
 key=hashlib.sha256(str(w).encode()).hexdigest()[:24]+".workspace.lock"
 return p4.locked(m,[key])
def shell(args,deadline,env=None):
 rem=deadline-time.monotonic()
 require(rem>2,"budget exhausted")
 proc=subprocess.Popen(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True,env=env)
 try:
  out,err=proc.communicate(timeout=rem)
 except subprocess.TimeoutExpired:
  if proc.poll() is None:
   os.killpg(proc.pid,signal.SIGTERM)
   try:proc.communicate(timeout=5)
   except subprocess.TimeoutExpired:
    os.killpg(proc.pid,signal.SIGKILL);proc.communicate()
  raise Hold("bounded command timeout; original retained")
 require(proc.returncode==0,"command failed: "+P(args[0]).name)
 return out
def digest(p,deadline):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(8*1024**2),b""):
   require(time.monotonic()<deadline,"hash budget");h.update(b)
 return h.hexdigest()
def helper(m,args,deadline):
 out=shell([m.PY,str(m.HOME/".local/bin/archive-object.py"),*args],deadline)
 try:return json.loads(out.splitlines()[-1])
 except (IndexError,ValueError):raise Hold("archive helper returned no receipt")
def validate(m,j):
 require(isinstance(j,dict) and j.get("schema")==1,"manifest schema")
 require(j.get("owner_released") is True and j.get("retention_approved") is True,"owner/retention release missing")
 require(isinstance(j.get("owner"),str) and bool(j["owner"].strip()) and len(j["owner"])<=120,"owner missing")
 require(PART.fullmatch(j.get("project","")) and PART.fullmatch(j.get("run","")),"project/run invalid")
 w=path_scope(m,P(j["workspace"]));require(w.is_dir(),"workspace unavailable")
 require(j.get("kind") in ("archive-file","merged-worktree"),"unknown kind")
 p=path_scope(m,P(j["path"]),w if j["kind"]=="archive-file" else None)
 if j["kind"]=="archive-file":
  require(j.get("contains_no_credentials") is True and j.get("portable_container_verified") is True,"content and metadata-safe container attestation required")
  require(j.get("category") in CATS and HEX.fullmatch(j.get("sha256","")) and p.name.lower().endswith(SUFFIXES),"archive identity or extension")
  require(PART.fullmatch(p.name),"unsafe artifact name")
  require(isinstance(j.get("bytes"),int) and j["bytes"]>0,"exact size required")
 else:
  require(p==w and COMMIT.fullmatch(j.get("head","")),"exact worktree HEAD")
  require(j.get("retention_copies_verified") is True and j.get("no_unique_evidence") is True,"retention/evidence proof missing")
  require(j.get("merged_branch") in ("main","master"),"only explicitly merged default branch")
 return p,w
def archive(m,j,p,w,receipt,deadline,apply):
 s=owned_file(p);original=ident(p)
 require(s.st_size==j["bytes"],"size changed")
 require(time.time()-s.st_mtime>=60,"recent artifact")
 ensure_idle(m,p,w)
 require(digest(p,deadline)==j["sha256"] and ident(p)==original,"source hash or identity changed")
 remote="dev_archive_crypt:"+j["category"]+"/"+j["project"]+"/"+j["run"]+"/"+p.name
 if not apply:return {"action":"candidate-retire-archive","path":str(p),"bytes":s.st_size}
 # Stage 1 upload and authenticated readback; persist receipt, never overwrite archive.
 prev=m.load(receipt)
 if not prev:
  got=helper(m,["put","--category",j["category"],"--subpath",j["project"]+"/"+j["run"],"--source",str(p)],deadline)
  require(got.get("status")=="VERIFIED_OFFLOAD_OK" and got.get("remote")==remote and got.get("sha256")==j["sha256"] and got.get("bytes")==s.st_size,"upload readback mismatch")
  prev={"schema":1,"stage":"uploaded_verified","manifest":j,"remote":remote,"upload_receipt":got,"local_deleted":False}
  m.atomic(receipt,prev)
  if time.monotonic()>deadline-20:return {"action":"retire-archive-upload-verified","path":str(p),"remote":remote,"verified_uploaded_bytes":s.st_size,"sha256":j["sha256"],"local_deleted":False}
 require(prev.get("manifest")==j and prev.get("remote")==remote and prev.get("stage") in ("uploaded_verified","restore_verified"),"receipt mismatch")
 # Separate restore destination, exact checksum and capacity proof. No source deletion on timeout.
 require(m.free()>=s.st_size+2*m.GIB,"insufficient staging space for restore")
 with tempfile.TemporaryDirectory(prefix="retire-restore-",dir=str(m.STATE)) as t:
  d=P(t)/p.name
  got=helper(m,["get","--remote",remote,"--sha256",j["sha256"],"--dest",str(d)],deadline)
  require(got.get("status")=="VERIFIED_RESTORE_OK" and got.get("remote")==remote and got.get("sha256")==j["sha256"] and d.stat().st_size==s.st_size and digest(d,deadline)==j["sha256"],"restore mismatch")
  prev.update(stage="restore_verified",restore_receipt=got,restore_recipe={"helper":"archive-object.py get","remote":remote,"sha256":j["sha256"],"original_mode":stat.S_IMODE(s.st_mode),"original_mtime_ns":s.st_mtime_ns})
  m.atomic(receipt,prev)
 # Recheck both the original and live use immediately before unlink.
 require(ident(p)==original and digest(p,deadline)==j["sha256"] and ident(p)==original,"source changed after restore")
 ensure_idle(m,p,w);path_scope(m,p,w);require(ident(p)==original,"identity changed")
 before=m.free();p.unlink()
 prev.update(stage="retired",local_deleted=True,free_delta=m.free()-before,retired_at=m.utc())
 m.atomic(receipt,prev)
 return {"action":"pressure-remove-verified-archive-copy","path":str(p),"remote":remote,"sha256":j["sha256"],"verified_uploaded_bytes":s.st_size,"allocated_bytes":s.st_blocks*512,"free_delta":prev["free_delta"],"receipt":str(receipt)}
def git(m,w,args,deadline):
 env=os.environ.copy();env["GIT_TERMINAL_PROMPT"]="0";env["GIT_OPTIONAL_LOCKS"]="0"
 # No network fetch, branch deletion, or force removal.
 return shell(["/usr/bin/git","-C",str(w),*args],deadline,env).strip()
def worktree_checks(m,j,p,w,deadline,remote=True):
 require((w/".git").is_file() and not (w/".git").is_symlink(),"only linked worktrees")
 require(git(m,w,["rev-parse","--show-toplevel"],deadline)==str(w),"not exact worktree")
 require(git(m,w,["rev-parse","HEAD"],deadline)==j["head"],"HEAD changed")
 require(not git(m,w,["status","--porcelain=v1","--untracked-files=all","--ignored=matching"],deadline),"dirty, untracked or ignored files")
 require(not git(m,w,["ls-files","-u"],deadline),"unmerged files")
 common=P(git(m,w,["rev-parse","--path-format=absolute","--git-common-dir"],deadline)).resolve()
 require(common.is_dir() and not m.within(common,w) and m.within(common,m.HOME),"common Git directory must survive")
 require(not git(m,w,["submodule","status","--recursive"],deadline),"submodule worktree requires manual retirement")
 require(not git(m,w,["ls-files","--others","--ignored","--exclude-standard"],deadline),"ignored unique files")
 if not remote:return common
 url=git(m,w,["remote","get-url","origin"],deadline)
 require(bool(re.fullmatch(r"(?:https://github\.com/|git@github\.com:)[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?",url)),"unverified non-GitHub remote")
 ref="refs/heads/"+j["merged_branch"]
 out=git(m,w,["ls-remote","--exit-code","--heads","origin",ref],deadline)
 parts=out.split()
 require(len(parts)==2 and COMMIT.fullmatch(parts[0]) and parts[1]==ref,"remote branch unavailable")
 # Must have the verified remote commit locally to prove actual ancestry without modifying the shared repo.
 git(m,w,["cat-file","-e",parts[0]+"^{commit}"],deadline)
 git(m,w,["merge-base","--is-ancestor",j["head"],parts[0]],deadline)
 return common,parts[0]
def worktree(m,j,p,w,receipt,deadline,apply):
 ensure_idle(m,p,w);common,remote_sha=worktree_checks(m,j,p,w,deadline)
 inv=p4.inventory(w,deadline)
 if not apply:return {"action":"candidate-retire-merged-worktree","path":str(w),"allocated_bytes":inv[0],"head":j["head"]}
 require(worktree_checks(m,j,p,w,deadline,False)==common and p4.inventory(w,deadline)==inv,"worktree changed")
 ensure_idle(m,p,w);path_scope(m,w)
 # Git itself refuses dirty/locked worktrees. Never use --force; retain shared Git objects/refs.
 prev={"schema":1,"stage":"verified_merged","manifest":j,"remote_head":remote_sha,"git_common_dir":str(common),"local_deleted":False}
 m.atomic(receipt,prev)
 before=m.free();git(m,common,["worktree","remove",str(w)],deadline)
 require(not w.exists() and common.is_dir(),"worktree removal not verified")
 prev.update(stage="retired",local_deleted=True,free_delta=m.free()-before,retired_at=m.utc());m.atomic(receipt,prev)
 return {"action":"pressure-remove-merged-worktree","path":str(w),"head":j["head"],"remote_head":remote_sha,"allocated_bytes":inv[0],"free_delta":prev["free_delta"],"receipt":str(receipt)}
def queue_status(m):
 q,r=setup(m);pending=[]
 for f in sorted(q.glob("*.json")):
  try:
   j=m.load(f);rec=m.load(r/f.name)
   if rec and rec.get("local_deleted"):continue
   pending.append({"id":f.stem,"kind":j.get("kind"),"project":j.get("project"),"stage":rec.get("stage","pending") if rec else "pending"})
  except Exception:pending.append({"id":f.stem,"stage":"invalid"})
 return {"pending":len(pending),"items":pending[:100]}
def process(m,deadline,apply,events):
 q,r=setup(m);skips={};done=0
 for f in sorted(q.glob("*.json")):
  if time.monotonic()>deadline-6 or (apply and m.free()>=m.WARN):break
  try:
   s=owned_file(f);require(stat.S_IMODE(s.st_mode)&0o077==0,"manifest must be private")
   j=m.load(f);receipt=r/f.name;previous=m.load(receipt)
   if previous and previous.get("local_deleted"):continue
   p,w=validate(m,j)
   with managed_lock(m,w):
    require(m.load(f)==j,"manifest changed")
    row=archive(m,j,p,w,receipt,deadline,apply) if j["kind"]=="archive-file" else worktree(m,j,p,w,receipt,deadline,apply)
   events.append(row)
   if apply:m.log(row)
   done+=1
  except (Hold,p4.Refuse,KeyError,TypeError,ValueError,OSError,RuntimeError,subprocess.TimeoutExpired) as e:
   # Report bounded reasons without subprocess output, which could include private URLs.
   reason=str(e)[:160] if isinstance(e,(Hold,p4.Refuse)) else type(e).__name__
   skips[f.stem]=reason
   if apply:m.log({"action":"pressure-retirement-deferred","manifest":f.stem,"reason":reason})
 return {"processed":done,"skips":skips,**queue_status(m)}
def self_test(m):
 q,r=setup(m)
 with tempfile.TemporaryDirectory(prefix="storage-queue-test-",dir=str(m.ROOT)) as t:
  w=P(t);p=w/"fixture.tar.gz";p.write_bytes(b"fixture")
  j={"schema":1,"kind":"archive-file","workspace":str(w),"path":str(p),"owner":"test","project":"storage-supervisor","run":"fixture","owner_released":True,"retention_approved":True,"contains_no_credentials":True,"portable_container_verified":True,"category":"evidence","sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size}
  assert validate(m,j)==(p,w)
  for bad in ({**j,"owner_released":False},{**j,"contains_no_credentials":False},{**j,"path":"/Users/m1/.ssh/id_rsa"},{**j,"path":str(w/"file.p8")},{**j,"sha256":"bad"}):
   try:validate(m,bad);raise AssertionError("invalid manifest accepted")
   except Hold:pass
  try:
   validate(m,{**j,"kind":"merged-worktree","path":str(w),"head":"a"*40,"merged_branch":"main","retention_copies_verified":False,"no_unique_evidence":True})
   raise AssertionError("missing retention accepted")
  except Hold:pass
  assert ident(p)[2]==7
 return {"pass":True,"tests":["exact artifact scope","owner release","credential attestation","credential path rejection","invalid hash rejection","worktree retention gate"]}
