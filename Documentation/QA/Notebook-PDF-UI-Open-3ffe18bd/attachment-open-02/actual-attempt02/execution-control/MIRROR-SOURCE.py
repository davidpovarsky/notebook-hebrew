import base64,datetime,hashlib,json,os,shlex,shutil,signal,subprocess,zlib
from pathlib import Path
dest=Path("/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-pdf-open-02")
assert not dest.exists()
freeBefore=shutil.disk_usage(dest.parent).free
assert freeBefore>=98*1024*1024,freeBefore
remote="import base64,hashlib,json,os,socket,zlib\nfrom pathlib import Path\nassert socket.gethostname()==\"109bcd84-6a7a-475f-9c53-0cf427912d04\" and os.getuid()==501\nE=Path(\"/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02\")\nassert E.is_dir() and not E.is_symlink()\nfiles={};total=0\nfor p in sorted(E.iterdir()):\n s=p.lstat();assert p.is_file() and not p.is_symlink() and s.st_uid==501 and s.st_gid==20\n data=p.read_bytes();after=p.lstat()\n assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns)\n total+=len(data);assert total<=2097152 and len(files)<100\n files[p.name]={\"bytes\":len(data),\"sha256\":hashlib.sha256(data).hexdigest(),\"mode\":s.st_mode&511,\"uid\":s.st_uid,\"gid\":s.st_gid,\"base64\":base64.b64encode(data).decode()}\nout={\"source\":str(E),\"hostname\":socket.gethostname(),\"metadataPID\":os.getpid(),\"metadataPGID\":os.getpgrp(),\"totalBytes\":total,\"files\":files}\nos.write(1,zlib.compress(json.dumps(out,ensure_ascii=False).encode(),9))\n"
argv=["sudo","-n","-u","ubuntu","ssh","-oBatchMode=yes","-oStrictHostKeyChecking=yes","-oConnectTimeout=8","scaleway-mac","/usr/bin/python3 -c "+shlex.quote(remote)]
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:wire,err=p.communicate(timeout=25)
except subprocess.TimeoutExpired:
 os.killpg(p.pid,signal.SIGTERM)
 try:wire,err=p.communicate(timeout=1)
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);wire,err=p.communicate(timeout=1)
 raise
assert p.returncode==0,(p.returncode,err.decode(errors="replace")[:300])
assert len(wire)<=2097152
obj=json.loads(zlib.decompress(wire))
assert obj["hostname"]=="109bcd84-6a7a-475f-9c53-0cf427912d04"
critical={"PHASE-RESULT.json":"4c8a13a28f8ddf5930242673cc0cbcb64c69cb25175d6f49548de949d22e9d02","PHYSICAL-CLOSURE.json":"b969052e7a16ba8fd8a394ff915635b4255a35b808dd1e269faae3b9ede30d40","LOCKED-AFTER-PHYSICAL.json":"02fd46533c45c7e49a8728f703548c8d64b9a1197c8eb9680aeecd15cb9277dc"}
assert all(obj["files"][n]["sha256"]==h for n,h in critical.items())
assert obj["totalBytes"]<=2097152 and shutil.disk_usage(dest.parent).free>=96*1024*1024+obj["totalBytes"]+65536
decoded={}
for n,v in obj["files"].items():
 assert Path(n).name==n and n not in (".","..")
 data=base64.b64decode(v["base64"],validate=True)
 assert len(data)==v["bytes"] and hashlib.sha256(data).hexdigest()==v["sha256"]
 decoded[n]=data
assert sum(map(len,decoded.values()))==obj["totalBytes"]
dest.mkdir();os.chown(dest,999,1003);native=dest/"native";native.mkdir();os.chown(native,999,1003)
records={}
for n,data in decoded.items():
 path=native/n
 with path.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chown(path,999,1003);os.chmod(path,0o644)
 assert hashlib.sha256(path.read_bytes()).hexdigest()==obj["files"][n]["sha256"]
 records[n]={k:obj["files"][n][k]for k in ["bytes","sha256","mode","uid","gid"]}
custody={"schema":"Notebook1102PDFOpenRawMirror.v1","atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source":obj["source"],"sourceHost":obj["hostname"],"sourceReadPID":obj["metadataPID"],"sourceReadPGID":obj["metadataPGID"],"gcpSSHProcessPID":p.pid,"sshExitCode":p.returncode,"noResidentArchive":True,"fileCount":len(records),"totalBytes":obj["totalBytes"],"files":records,"freeBeforeBytes":freeBefore,"freeAfterBytes":shutil.disk_usage(dest).free,"critical":critical}
raw=(json.dumps(custody,ensure_ascii=False,indent=2)+"\n").encode()
with(dest/"CUSTODY.json").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chown(dest/"CUSTODY.json",999,1003)
print(json.dumps({"path":str(dest),"custodySHA256":hashlib.sha256(raw).hexdigest(),"fileCount":len(records),"totalBytes":obj["totalBytes"],"critical":critical,"sshPID":p.pid,"remoteMetadataPID":obj["metadataPID"],"remoteMetadataPGID":obj["metadataPGID"],"naturalSSHExit0":True,"freeBefore":freeBefore,"freeAfter":shutil.disk_usage(dest).free}))
