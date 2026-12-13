#!/usr/bin/env python3
"""Copy the retained original complete-rich simulator artifact; no producer or test."""
from pathlib import Path,PurePosixPath
import datetime,hashlib,json,os,re,resource,shutil,signal,stat,subprocess,time,zipfile
ROOT=Path('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c')
SOURCE=ROOT/'source-e16-02';EV=ROOT/'native-artifact03'
DEST=SOURCE/'Dependencies/ManagedCompleteMiddleware/Lib.xcframework'
EXPECTED=[{"path":"Info.plist","bytes":778,"sha256":"310051c8158c6bc506a727bb2ed0985357447e8210b53284ba340d2883b27bfc"},{"path":"ios-arm64-simulator/Lib.framework/Headers/Core.objc.h","bytes":43201,"sha256":"5e6932c77f8ce26fc71d3d2379680492e7eeffb44b63a26a49cdc71302cde5ed"},{"path":"ios-arm64-simulator/Lib.framework/Headers/Lib.h","bytes":428,"sha256":"601a094ad5767c6e27e61e07594d42da72831a222ce8d5e2359f53a2870d538d"},{"path":"ios-arm64-simulator/Lib.framework/Headers/Mobile.objc.h","bytes":6510,"sha256":"e073d5b539fbba7ffe56c7878f0dc420e5db8eeb8bdbc71cef5997c5209effd4"},{"path":"ios-arm64-simulator/Lib.framework/Headers/Service.objc.h","bytes":152895,"sha256":"c26fcf9a7e866352ac950934f32c0a9669dea9d69072a135f1b5e2e1aaa80bc6"},{"path":"ios-arm64-simulator/Lib.framework/Headers/Universe.objc.h","bytes":563,"sha256":"61b1a0cd75801d2d8d1d82ef2accda4477966c691795473d696e45de05fcbc7b"},{"path":"ios-arm64-simulator/Lib.framework/Headers/ref.h","bytes":1163,"sha256":"d76b969941e61d61551ae1e6b7ddc674ac898d422f28cb5dbf8d640ba2ae8df6"},{"path":"ios-arm64-simulator/Lib.framework/Info.plist","bytes":547,"sha256":"e981be307ae013fb0f22ae44aec5d8b11376c63f76be0e0ad866bd36c7ffb549"},{"path":"ios-arm64-simulator/Lib.framework/Lib","bytes":362441448,"sha256":"a0b9689630767a423397ad89115d95882223e62a6e77c25f8485ebf6457ef883"},{"path":"ios-arm64-simulator/Lib.framework/Modules/module.modulemap","bytes":184,"sha256":"f63a9350d2bf3b099f4fa9369059edd50eb27418a0f483416eb87c5738a60b3d"}]
GIB=1024**3
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(n,v):
 with (EV/n).open('x') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def main():
 assert os.getuid()==501 and not EV.exists() and not DEST.exists()
 assert sha(ROOT/'mac-install-attempt02/CLOSURE.json')=='0d8432e60354be7f2bee8fdfdec11ec5f06391dcfef2f2fcc90a3703d4d0ef91'
 assert sha(Path('/Users/m1/.local/state/mac-storage/leases/f2fd275075ae854207fff4c7.json'))=='073a86d47b82dabdf377c78ee5677404817ad2c8a41526daf57404b89c097e82'
 assert subprocess.run(['git','-C',str(SOURCE),'check-ignore','--quiet','--','Dependencies/ManagedCompleteMiddleware/'],capture_output=True).returncode==0
 vm=subprocess.run(['vm_stat'],capture_output=True,text=True,check=True,timeout=5).stdout
 page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
 available=sum(int(re.search(re.escape(k)+r':\s*(\d+)',vm).group(1)) for k in ('Pages free','Pages inactive','Pages speculative'))*page
 free=shutil.disk_usage(ROOT).free
 # SDK producer02 has a recorded independent return; no source producer overlaps this copy.
 assert available>=2*GIB+5*GIB//4+GIB//4,available
 assert free>=27*GIB//4+2*GIB+3*GIB//5,free
 url=os.environ.pop('NOTEBOOK_NATIVE_ARCHIVE_URL');assert url.startswith('https://')
 EV.mkdir();start=time.monotonic();signal.alarm(165)
 save('ENTRY.json',{'utc':now(),'pid':os.getpid(),'pgid':os.getpgrp(),'forecastRAMBytes':GIB//4,'forecastNewBytes':3*GIB//5,'wholeSeconds':180,'sdkProducerRAMBytes':0,'sdkProducerNewBytes':0,'sdkProducer02ClosureSHA256':'0d8432e60354be7f2bee8fdfdec11ec5f06391dcfef2f2fcc90a3703d4d0ef91','otherPeerRAMBytes':5*GIB//4,'otherPeerNewBytes':27*GIB//4,'osRAMBytes':2*GIB,'osNewBytes':2*GIB,'availableEstimateBytes':available,'diskFreeBytes':free,'nativeOrBuild':False})
 archive=EV/'Lib.xcframework.zip'
 argv=['/usr/bin/curl','--config','-','--request','POST','--fail-with-body','--silent','--show-error','--max-time','90','--max-filesize','101907288','--output',str(archive),'--write-out','%{http_code}']
 p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 save('command-01-entry.json',{'utc':now(),'pid':p.pid,'pgid':p.pid,'argv':argv,'transport':'official curl POST; signed URL only via stdin'})
 try:o,e=p.communicate(input=('url = '+json.dumps(url)+'\n').encode(),timeout=95)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:o,e=p.communicate(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);o,e=p.communicate(timeout=5)
 save('command-01-result.json',{'utc':now(),'exit':p.returncode,'httpStatus':o.decode().strip(),'stderr':e.decode('utf-8','replace')})
 assert p.returncode==0 and o.decode().strip()=='200'
 assert archive.stat().st_size==101907288 and sha(archive)=='ee7d4d9942dbd336d64fdab7056b0170297ad6a36b62895acc1219322dfdd76f'
 DEST.mkdir(parents=True);expected={x['path']:x for x in EXPECTED};seen=set();rows=[]
 with zipfile.ZipFile(archive) as z:
  for member in z.infolist():
   name=member.filename
   if name=='Lib.xcframework/':continue
   if name.startswith('Lib.xcframework/'):name=name[len('Lib.xcframework/'):]
   path=PurePosixPath(name)
   assert not path.is_absolute() and '..' not in path.parts and '\\' not in name
   if member.is_dir():continue
   assert name in expected and name not in seen,name;seen.add(name)
   mode=(member.external_attr>>16);assert stat.S_IFMT(mode) in (0,stat.S_IFREG),name
   target=DEST.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();count=0
   with z.open(member) as incoming,target.open('xb') as f:
    while b:=incoming.read(1024*1024):f.write(b);h.update(b);count+=len(b)
   exp=expected[name];assert count==exp['bytes'] and h.hexdigest()==exp['sha256'],name
   if stat.S_IMODE(mode):os.chmod(target,stat.S_IMODE(mode))
   rows.append({'path':name,'bytes':count,'sha256':h.hexdigest()})
 assert seen==set(expected)
 result={'utc':now(),'status':'ORIGINAL_NATIVE_ARTIFACT_TRANSPORT_AND_MEMBERS_VERIFIED','archiveBytes':archive.stat().st_size,'archiveSHA256':sha(archive),'originalAggregateGitCommit':'7fa218901fd30d56931903bb315c35dce34517b5','profile':'verified-unified-managed-complete-rich-v1','manifestSHA256':'1c6acffd0185350a20be86e2d1c0991fc976336b70ec074899fd47623e40e1d7','members':rows,'destination':str(DEST),'elapsedSeconds':time.monotonic()-start,'peakRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'nativeOrBuild':False,'runtimeAcceptance':'NOT_RUN'}
 save('RESULT.json',result);print(json.dumps(result))
if __name__=='__main__':
 try:main()
 except Exception as e:
  if EV.exists():save('FAILURE.json',{'utc':now(),'type':type(e).__name__,'message':str(e),'nativeOrBuild':False})
  raise
