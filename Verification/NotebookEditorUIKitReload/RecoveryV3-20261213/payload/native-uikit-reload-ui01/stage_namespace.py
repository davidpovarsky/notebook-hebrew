#!/usr/bin/env python3
"""Stage the verified source/control packet into a previously absent owned namespace."""
from pathlib import Path
import argparse,hashlib,json,os,stat,tarfile,datetime
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c')
def sha_bytes(data):return hashlib.sha256(data).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--packet',required=True);p.add_argument('--sha256',required=True)
 args=p.parse_args();packet=Path(args.packet)
 assert os.getuid()==501 and not ROOT.exists()
 assert sha_bytes(packet.read_bytes())==args.sha256
 disk=os.statvfs('/System/Volumes/Data');free=disk.f_bavail*disk.f_frsize
 assert free>=5*1024**3,'Source stage plus4GiBOS margin does not fit'
 with tarfile.open(packet,'r:gz') as archive:
  members=archive.getmembers();names=[m.name for m in members]
  assert len(names)==len(set(names))
  manifest=json.loads(archive.extractfile('SOURCE-MANIFEST-RELOAD-XCUI01.json').read())
  control=json.loads(archive.extractfile('CONTROL-MANIFEST.json').read())
  expected={row['path']:row for row in manifest['files']}
  expected.update({row['path']:row for row in control['files']})
  assert set(names)==set(expected)|{'SOURCE-MANIFEST-RELOAD-XCUI01.json','CONTROL-MANIFEST.json'}
  for member in members:
   rel=Path(member.name);assert not rel.is_absolute() and '..' not in rel.parts and member.isfile()
   data=archive.extractfile(member).read()
   if member.name in expected:
    row=expected[member.name];assert len(data)==row['bytes'] and sha_bytes(data)==row['sha256']
    assert member.mode==int(row['gitMode'][-3:],8)
  ROOT.mkdir()
  for member in members:
   path=ROOT/member.name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as f:f.write(archive.extractfile(member).read())
   path.chmod(member.mode)
 (ROOT/'.storage-keep').write_text('Gilad/Ilan Notebook reloadXCUI3 V3: preserve all descendants, original source, products and evidence.\n')
 receipt={'schema':1,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'namespace':str(ROOT),'sourceSHA':manifest['notebookSHA'],'sourceFiles':len(manifest['files']),'packetSHA256':args.sha256,'freeBytesBefore':free,'sourceAndControlsVerified':True,'oldNamespaceModified':False,'compilerStarted':False}
 with (ROOT/'STAGE.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
 print(json.dumps(receipt))
if __name__=='__main__':main()
