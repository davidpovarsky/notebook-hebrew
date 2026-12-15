#!/usr/bin/env python3
"""Private original Git-object recovery; never an installation or Native claim."""
from pathlib import Path
import datetime,hashlib,json,os,re,resource,shutil,signal,stat,subprocess,tarfile,time
ROOT=Path('/mnt/development/projects/notebook-native-ud73ff-daniel-3ebed39c-recovery02')
DONOR=Path('/mnt/development/projects/notebook-native-ud73ff-daniel-3ebed39c')
EV=ROOT/'source-assembly01'
GIB=1024**3
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def save(n,v):
 with (EV/n).open('x') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def inventory(root):
 out={}
 for base,dirs,files in os.walk(root,followlinks=False):
  for name in sorted(dirs+files):
   p=Path(base)/name;s=p.lstat();key=str(p.relative_to(root))
   row={'mode':stat.S_IMODE(s.st_mode),'kind':'symlink' if p.is_symlink() else 'directory' if p.is_dir() else 'file'}
   if p.is_symlink():row['target']=os.readlink(p)
   elif p.is_file():row.update(bytes=s.st_size,sha256=sha(p))
   out[key]=row
 return out
def git(p,*args):
 env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1')
 return subprocess.run(['git',*args],cwd=p,env=env,capture_output=True,text=True,check=True,timeout=20).stdout.strip()
def main():
 assert os.getuid()==999
 resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2));signal.alarm(225)
 assert ROOT.is_dir() and not (ROOT/'source').exists() and not EV.exists()
 assert not (DONOR/'source/Dependencies/Hanlin/.hanlin-sdk/pinkha-application-source.json').exists()
 m=dict(x.split(':',1) for x in Path('/proc/meminfo').read_text().splitlines()); available=int(m['MemAvailable'].split()[0])*1024;free=shutil.disk_usage(ROOT).free
 assert available>=8*GIB and free>=16*GIB,(available,free)
 archive=ROOT/'git-objects-transfer02/original-sdk73ff-git-objects.tar'
 assert archive.stat().st_size==348313600 and sha(archive)=='1628a29ce2fe749bf2c9736ebe3a39dfeb545611a9782e9c5b61749ab7d25b67'
 before={name:inventory(DONOR/name) for name in ('source','native-cache')}
 source_bytes=sum(v.get('bytes',0) for rows in before.values() for v in rows.values())
 assert source_bytes+343251554+16*1024**2<=2*GIB,source_bytes
 EV.mkdir();start=time.time()
 save('ENTRY.json',{'utc':now(),'pid':os.getpid(),'pgid':os.getpgrp(),'sourceBytes':source_bytes,'forecastRAMBytes':GIB//2,'forecastNewBytes':2*GIB,'wholeSeconds':240,'memAvailableBytes':available,'diskFreeBytes':free,'nativeOrBuild':False})
 save('DONOR-BEFORE.json',before)
 heads={'anytype':git(DONOR/'source','rev-parse','HEAD'),'sdk':git(DONOR/'source/Dependencies/Hanlin','rev-parse','HEAD')}
 assert heads=={'anytype':'e16c4ddffa7b6e594e50a2296b36556398c902c3','sdk':'73ff7415a09fa4884ac7dc7447e9a76a6b5c8548'}
 for name in ('source','native-cache'):
  shutil.copytree(DONOR/name,ROOT/name,symlinks=True,copy_function=shutil.copy2)
  assert inventory(ROOT/name)==before[name],name
 save('COPY-VERIFIED.json',{'utc':now(),'heads':heads,'allCopiedContentAndModesEqual':True,'sourceBytes':source_bytes})
 obj=ROOT/'source/Dependencies/Hanlin/.git/objects'; rows=[];skipped=[];imported=0
 assert not (obj/'info/alternates').exists()
 with tarfile.open(archive,'r:') as t:
  for member in t:
   if member.isdir():continue
   assert member.isfile(),member.name
   p=Path(member.name);assert p.parts[0]=='objects' and '..' not in p.parts,member.name
   rel=Path(*p.parts[1:]);name=rel.as_posix()
   if name.startswith('info/commit-graphs/'):
    skipped.append({'name':name,'bytes':member.size,'reason':'non-content-addressed optional commit-graph cache'});continue
   assert re.fullmatch(r'[0-9a-f]{2}/[0-9a-f]{38}|pack/pack-[0-9a-f]{40}\.(pack|idx|rev|bitmap|promisor|keep)',name),name
   dest=obj/rel;stream=t.extractfile(member);h=hashlib.sha256();count=0;existed=dest.exists()
   if existed:
    while b:=stream.read(1024*1024):h.update(b);count+=len(b)
    assert dest.is_file() and not dest.is_symlink() and sha(dest)==h.hexdigest() and dest.stat().st_size==count,name
   else:
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:
     while b:=stream.read(1024*1024):h.update(b);f.write(b);count+=len(b)
    os.chmod(dest,member.mode);imported+=count
   assert count==member.size,name
   rows.append({'name':name,'bytes':count,'sha256':h.hexdigest(),'alreadyPresent':existed})
 save('GIT-OBJECT-IMPORT.json',{'utc':now(),'archiveSHA256':sha(archive),'members':rows,'skippedMetadata':skipped,'importedBytes':imported,'noAlternates':not (obj/'info/alternates').exists()})
 after={name:inventory(DONOR/name) for name in ('source','native-cache')}
 assert before==after
 save('DONOR-AFTER.json',after)
 for n in ('install-original73ff.py','native_artifacts.py','HanlinSDK.lock.json'):shutil.copy2(DONOR/n,ROOT/n)
 owner=json.loads((DONOR/'SOURCE-OWNER.json').read_text())
 owner.update(phase='RECOVERED_SOURCE_NOT_INSTALLED',recoveredUTC=now(),recoveryOriginalRoot=str(DONOR),recoveryGitObjectsArchiveSHA256=sha(archive),futureInstallEntered=False)
 (ROOT/'SOURCE-OWNER.json').write_text(json.dumps(owner,indent=2)+'\n')
 outcome={'status':'ORIGINAL_SOURCE_OBJECTS_RECOVERED','utc':now(),'elapsedSeconds':time.time()-start,'sourceBytes':source_bytes,'newGitObjectBytes':imported,'heads':heads,'donorContentAndModesUnchanged':True,'nativeOrBuild':False,'installationAccepted':False,'sdkHasAlternates':False,'peakRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024}
 save('RESULT.json',outcome);print(json.dumps(outcome))
if __name__=='__main__':main()
