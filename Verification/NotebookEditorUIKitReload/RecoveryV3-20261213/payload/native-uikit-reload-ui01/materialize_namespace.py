#!/usr/bin/env python3
"""Stage current source with the existing authenticated Git route, never an old Products restore."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,shutil,stat,subprocess
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c')
BRANCH='test/notebook-reload-xcui3-v3-20261213-ilan'
REPO='https://github.com/davidpovarsky/notebook-hebrew.git'
PAYLOAD='Verification/NotebookEditorUIKitReload/RecoveryV3-20261213/payload'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(argv,cwd=None,timeout=120):
 p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True,timeout=timeout)
 assert p.returncode==0,{'argv':argv,'code':p.returncode,'stderr':p.stderr[-3000:]}
 return p.stdout.strip()
def main():
 p=argparse.ArgumentParser();p.add_argument('--commit',required=True);p.add_argument('--owner-evidence',required=True)
 args=p.parse_args();assert re.fullmatch('[0-9a-f]{40}',args.commit) and args.owner_evidence.strip()
 assert os.getuid()==501 and not ROOT.exists()
 host=run(['/bin/hostname']);assert host=='109bcd84-6a7a-475f-9c53-0cf427912d04'
 assert run(['/usr/bin/xcodebuild','-version'])=='Xcode 27.0\nBuild version 27A266a'
 free=os.statvfs('/System/Volumes/Data').f_bavail*os.statvfs('/System/Volumes/Data').f_frsize
 pressure=run(['/usr/bin/memory_pressure','-Q'])
 available=int(run(['/usr/sbin/sysctl','-n','hw.memsize']))*int(re.search(r'System-wide memory free percentage:\s*(\d+)%',pressure).group(1))//100
 assert free>int(4.75*1024**3) and available>int(3.25*1024**3)
 ROOT.mkdir()
 source=ROOT/'source'
 run(['/usr/bin/git','clone','--filter=blob:none','--no-checkout','--depth','1','--single-branch','--branch',BRANCH,REPO,str(source)])
 assert run(['/usr/bin/git','rev-parse','HEAD'],source)==args.commit
 run(['/usr/bin/git','sparse-checkout','init','--cone'],source)
 run(['/usr/bin/git','sparse-checkout','set','Packages/NotebookKit','Packages/NotesSyncKit','Config',PAYLOAD],source)
 run(['/usr/bin/git','read-tree','-mu','HEAD'],source)
 assert not run(['/usr/bin/git','status','--porcelain'],source)
 payload=source/PAYLOAD
 manifest=json.loads((payload/'SOURCE-MANIFEST-RELOAD-XCUI01.json').read_text())
 assert manifest['notebookSHA']=='e19baef5cab62543cbc3f85a2faaaa0172adbcf4' and len(manifest['files'])==446
 for row in manifest['files']:
  rel=Path(row['path']);assert rel.parts[0]=='source' and '..' not in rel.parts
  path=ROOT/rel;data=path.read_bytes();mode=stat.S_IMODE(path.stat().st_mode)
  assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
  assert hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()==row['gitBlob']
  assert mode==int(row['gitMode'][-3:],8)
 controls=json.loads((payload/'CONTROL-MANIFEST.json').read_text())
 for row in controls['files']:
  path=payload/row['path'];assert sha(path)==row['sha256'] and path.stat().st_size==row['bytes']
 for path in sorted(payload.rglob('*')):
  if not path.is_file():continue
  target=ROOT/path.relative_to(payload);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(path.read_bytes())
  target.chmod(0o644)
 (ROOT/'.storage-keep').write_text('Gilad/Ilan Notebook PRO-01 reloadXCUI3: preserve all descendants including source, products and evidence.\n')
 old=['/Users/m1/caches/managed/derived/40468b72adab42877bc28607','/Users/m1/caches/managed/sources/40468b72adab42877bc28607','/Users/m1/caches/managed/packages/e4c21eb7ee12213e52f381db','/Users/m1/builds/notebook-editor-uikit-5d1c1ec6/historical-uikit4-d2-automation-native02/Products']
 result={'schema':1,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'namespace':str(ROOT),'hostname':host,'sourceSHA':manifest['notebookSHA'],'sourceFiles':len(manifest['files']),'sourceManifestSHA256':sha(ROOT/'SOURCE-MANIFEST-RELOAD-XCUI01.json'),'controlCommit':args.commit,'transferMethod':'Existing authenticated Git: shallow filtered private checkout plus exact446 input/hash/mode verification','sourcePacketTransferred':False,'ownerEvidence':args.owner_evidence,'availableMemoryBefore':available,'freeDiskBefore':free,'oldCustodyObservations':[{'path':x,'exists':Path(x).exists()} for x in old],'oldNamespaceModified':False,'compilerStarted':False,'status':'SOURCE_STAGE_PASS'}
 with (ROOT/'STAGE.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result))
if __name__=='__main__':main()
