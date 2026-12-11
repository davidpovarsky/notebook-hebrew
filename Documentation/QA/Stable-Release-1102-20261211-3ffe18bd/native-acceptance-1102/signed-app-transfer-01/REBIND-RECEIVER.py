#!/usr/bin/env python3
"""GCP-only literal binding of the original c3f9 receiver after a real packet PASS."""
import argparse, ast, hashlib, json, pathlib
ap=argparse.ArgumentParser()
ap.add_argument('--packet-result',required=True)
ap.add_argument('--packet-result-sha256',required=True)
ap.add_argument('--admission',required=True)
ap.add_argument('--output',required=True)
a=ap.parse_args()
here=pathlib.Path(__file__).parent
original=(here/'ORIGINAL-GCP-CONTROLLER.py').read_text()
assert hashlib.sha256(original.encode()).hexdigest()=='c3f9c0097b92d1e6edd19abefecf88908fa11c9427b12c888cdc4dfc1b89af0d'
raw=pathlib.Path(a.packet_result).read_bytes()
assert hashlib.sha256(raw).hexdigest()==a.packet_result_sha256
packet=json.loads(raw)
assert packet['outcome']=='PASS' and packet['sourceSHA']=='57f8ff693807700e6dc9f177a845c5f1ebc38a91'
assert packet['signedResultSHA256']=='bb2d52d4bddebe72da4b1277ba0e6694423e33003f26ff233b5b0c0ee271b69d'
assert packet['signedFullSHA256']=='4d29a217e902502d9c0abfc4355313824bf0bba6ec47d09e03088ac7edea6adb'
assert packet['allSignedBytesSymlinksModesExact'] and packet['sourceInventoryBeforeAfterExact']
assert packet['signedMemberCount']==134 and packet['regularFileBytes']==79343500
assert packet['projectedMac1ReceivingNewBytes']<=134217728
ad=json.loads(pathlib.Path(a.admission).read_text())
assert ad['totalSeconds']==180 and ad['ownNewDiskBytes']==134217728 and ad['ownRAMBytes']==268435456
assert ad['osDiskBytes']>=4294967296 and ad['osRAMBytes']>=2147483648
assert ad['peerDiskBytes']>=0 and ad['peerRAMBytes']>=0
assert ad['packageSHA256']==packet['packetSHA256'] and ad['packageBytes']==packet['packetBytes']
root='/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01'
gcp='/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-signed-app-transfer-01'
packet_name='notebook-qa-2026121102-57f8ff69.tar.gz'
changes=[
('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02',root),
('/mnt/development/projects/evidence/notebook-sync-quality-d2f85ca0/qa-version-mac1-transfer-02',gcp),
('/mnt/development/projects/evidence/notebook-sync-quality-d2f85ca0/qa-version-mac2-02/transport-inbox',gcp+'/transport-inbox'),
('notebook-qa-version-2026121001-d2f85ca0.tar.gz',packet_name),
('966f687614f799b53f8df693f099282c2ee0cdbbb24c4dee045e946435704bba',packet['packetSHA256']),
('28583180',str(packet['packetBytes'])),
('len(members)==223','len(members)=='+str(packet['tarMemberCount'])),
('2026121001','2026121102'),
('5645533184',str(ad['osDiskBytes']+ad['peerDiskBytes']+ad['ownNewDiskBytes'])),
('5511315456',str(ad['osDiskBytes']+ad['peerDiskBytes'])),
('6199181312',str(ad['osRAMBytes']+ad['peerRAMBytes']+ad['ownRAMBytes'])),
('1216348160',str(ad['peerDiskBytes'])),
('3783262208',str(ad['peerRAMBytes'])),
('4294967296',str(ad['osDiskBytes'])),
('2147483648',str(ad['osRAMBytes']))]
out=original
counts=[]
for old,new in changes:
    count=out.count(old)
    assert count>0,('Original literal not found',old)
    counts.append({'old':old,'new':new,'occurrences':count})
    out=out.replace(old,new)
# Preserve the original receiver algorithm; record mode equality explicitly too.
for old,new in [
('tarfile,posixpath,plistlib,time','tarfile,posixpath,plistlib,time,stat'),
("'size':m.size,'sha256':hashlib.sha256(t.extractfile(m).read()).hexdigest()",
 "'size':m.size,'sha256':hashlib.sha256(t.extractfile(m).read()).hexdigest(),'mode':stat.S_IMODE(m.mode)"),
("'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()",
 "'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mode':stat.S_IMODE(p.stat().st_mode)")]:
    assert out.count(old)==1,old
    counts.append({'old':old,'new':new,'occurrences':1})
    out=out.replace(old,new)
ast.parse(out)
target=pathlib.Path(a.output)
assert not target.exists() and not target.is_symlink()
with target.open('x') as f:f.write(out)
receipt={'source':'original c3f9 receiver with exact admitted literals and file-mode equality',
'originalSHA256':hashlib.sha256(original.encode()).hexdigest(),
'boundSHA256':hashlib.sha256(out.encode()).hexdigest(),
'packetResultSHA256':a.packet_result_sha256,'changes':counts,
'transferExecuted':False,'original180Whole150Work128MiBQuarterGiBPreserved':True}
with target.with_suffix('.binding.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps({'controller':str(target),'sha256':receipt['boundSHA256'],'transferExecuted':False}))
