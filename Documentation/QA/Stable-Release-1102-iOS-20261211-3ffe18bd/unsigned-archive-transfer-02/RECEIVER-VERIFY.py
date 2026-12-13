import os,json,pathlib,subprocess,datetime,shutil,socket,hashlib,tarfile,posixpath,plistlib,time,stat,re
root=pathlib.Path("/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/unsigned-archive-mac2-transfer-02")
packet=root/'received/notebook-unsigned-2026121102-57f8ff69.tar.gz'
out=root/'restored';app=out/'NotebookUnsigned.xcarchive';records=[]
SOURCE='57f8ff693807700e6dc9f177a845c5f1ebc38a91'
ARCHIVE_SOURCE_PATH="/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/archives/57f8ff693807/NotebookUnsigned.xcarchive"
SHIPPING_PRODUCTS=[{"bundleID":"com.davidpovarsky.NotebookHebrew","path":"Products/Applications/Notebook.app","target":"Notebook"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Widgets","path":"Products/Applications/Notebook.app/PlugIns/NotebookWidgets.appex","target":"NotebookWidgets"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Share","path":"Products/Applications/Notebook.app/PlugIns/NotebookShare.appex","target":"NotebookShare"},{"bundleID":"com.davidpovarsky.NotebookHebrew.QuickLook","path":"Products/Applications/Notebook.app/PlugIns/NotebookQuickLook.appex","target":"NotebookQuickLook"},{"bundleID":"com.davidpovarsky.NotebookHebrew.Thumbnail","path":"Products/Applications/Notebook.app/PlugIns/NotebookThumbnail.appex","target":"NotebookThumbnail"}]
start=time.monotonic()
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==501
assert B['sourceSHA']==SOURCE and B['archiveSourcePath']==ARCHIVE_SOURCE_PATH
assert type(B['packetBytes']) is int and 0<B['packetBytes']<=134217728
assert type(B['archiveRootMode']) is int and 0<=B['archiveRootMode']<=0o7777
assert B['receiverBudgetBytes']==268435456
assert B['projectedMac1ReceivingNewBytes']<=B['receiverBudgetBytes']
assert set(B['proofHashes'])=={'ARCHIVE-RESULT.json','ARCHIVE-PHYSICAL-CLOSURE.json','ARCHIVE-FILES.json','ACTUAL-FIVE-PRODUCTS.json'}
assert all(re.fullmatch('[0-9a-f]{64}',v) for v in B['proofHashes'].values())
assert packet.is_file() and not packet.is_symlink() and packet.stat().st_size==B['packetBytes']
assert not os.path.lexists(out)
def remaining(cap,margin=0):
 n=min(cap,75-(time.monotonic()-start)-margin)
 if n<=0:raise TimeoutError('Original75-second verification budget exhausted')
 return n
def digest(path):
 h=hashlib.sha256()
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:
  assert stat.S_ISREG(os.fstat(f.fileno()).st_mode)
  while True:
   remaining(1)
   b=f.read(1048576)
   if not b:break
   h.update(b)
 return h.hexdigest()
def run(c,t=12):
 assert time.monotonic()-start<75
 p=subprocess.Popen(c,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);records.append({'pid':p.pid,'pgid':p.pid,'tool':c[0]})
 try:o,e=p.communicate(timeout=t)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,15)
  try:o,e=p.communicate(timeout=2)
  except subprocess.TimeoutExpired:os.killpg(p.pid,9);o,e=p.communicate(timeout=2)
  raise RuntimeError('bounded verification timed out')
 assert p.returncode==0,(c[0],p.returncode,e)
 return o,e

def inventory(app):
    result, directories = {}, {}
    entries = [app] + sorted(app.rglob('*'))
    for path in entries:
        remaining(1, 0)
        info = path.lstat()
        assert info.st_uid == 501 and info.st_gid == 20, ('Owner', str(path))
        rel = '.' if path == app else path.relative_to(app).as_posix()
        if stat.S_ISLNK(info.st_mode):
            link = os.readlink(path)
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), link))
            assert not link.startswith('/') and resolved != '..' and not resolved.startswith('../')
            result[rel] = {'link': link, 'mode': stat.S_IMODE(info.st_mode)}
        elif stat.S_ISREG(info.st_mode):
            result[rel] = {'sha256': digest(path), 'bytes': info.st_size,
                           'mode': stat.S_IMODE(info.st_mode)}
        else:
            assert stat.S_ISDIR(info.st_mode), ('Unsupported source member', rel)
            directories[rel] = stat.S_IMODE(info.st_mode)
    return result, directories


def archive_views(manifest, root_mode):
    assert manifest['sourceSHA'] == SOURCE
    assert manifest['archive'] == ARCHIVE_SOURCE_PATH
    rows = manifest['entries']
    assert isinstance(rows, list) and rows
    members, dirs, kinds = {}, {'.': root_mode}, {}
    for x in rows:
        rel = x['path']
        assert isinstance(rel, str) and rel not in ('', '.') and not rel.startswith('/')
        assert posixpath.normpath(rel) == rel and '..' not in rel.split('/')
        assert rel not in kinds and type(x['mode']) is int and 0 <= x['mode'] <= 0o7777
        kinds[rel] = x['kind']
        if x['kind'] == 'file':
            assert set(x) == {'path', 'mode', 'kind', 'bytes', 'sha256'}
            assert type(x['bytes']) is int and x['bytes'] >= 0
            assert re.fullmatch('[0-9a-f]{64}', x['sha256'])
            members[rel] = {k: x[k] for k in ('sha256', 'bytes', 'mode')}
        elif x['kind'] == 'directory':
            assert set(x) == {'path', 'mode', 'kind'}
            dirs[rel] = x['mode']
        else:
            assert x['kind'] == 'symlink' and set(x) == {'path', 'mode', 'kind', 'target'}
            link = x['target']
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), link))
            assert isinstance(link, str) and not link.startswith('/')
            assert resolved != '..' and not resolved.startswith('../')
            members[rel] = {'link': link, 'mode': x['mode']}
    for rel in kinds:
        parent = posixpath.dirname(rel)
        while parent:
            assert kinds.get(parent) == 'directory', ('Non-directory archive ancestor', rel)
            parent = posixpath.dirname(parent)
    assert kinds.get('Info.plist') == 'file'
    return members, dirs

def check_archive_provenance(ar, closed, manifest, products, hashes):
    assert ar['outcome'] == 'PASS_UNSIGNED_ARCHIVE_CUSTODY'
    assert ar['sourceSHA'] == SOURCE and ar['archivePath'] == ARCHIVE_SOURCE_PATH
    assert ar['actualShippingProducts'] == 5 and ar['archiveDispatched'] is True
    assert all(ar[k] is False for k in ('signed', 'exported', 'uploaded'))
    assert ar['archiveFilesSHA256'] == hashes['ARCHIVE-FILES.json']
    assert ar['productReceiptSHA256'] == hashes['ACTUAL-FIVE-PRODUCTS.json']
    assert closed['schema'] == 'NotebookUnsignedArchiveExternalPhysicalClosure.v1'
    assert closed['scopePhysicallyClosed'] is True
    assert closed['resultSHA256'] == hashes['ARCHIVE-RESULT.json']
    assert closed['retainedArchivePath'] == ARCHIVE_SOURCE_PATH
    assert closed['providerTerminalExitCode'] == 0
    assert closed['originalUnsignedArchivePreserved'] is True
    assert all(closed[k] is False for k in ('signed', 'exported', 'uploaded'))
    assert len(closed['samples']) == 2
    for sample in closed['samples']:
        assert sample['closed'] and sample['workspaceLockFree']
        assert sample['managedLease']['state'] == 'finished' and sample['managedLease']['exit_code'] == 0
        assert all(x['absent'] for k in ('pids', 'groups') for x in sample[k])
    assert len(products) == 5
    assert [{k: p[k] for k in ('bundleID', 'path', 'target')} for p in products] == SHIPPING_PRODUCTS
    for p in products:
        assert p['version'] == '1.5.2' and p['build'] == '2026121102'
        assert p['platform'] == 'iPhoneOS' and 'arm64' in p['architectures'].split()
        assert re.fullmatch('[0-9a-f]{64}', p['infoSHA256'])
        assert re.fullmatch('[0-9a-f]{64}', p['executableSHA256'])
    assert manifest['sourceSHA'] == SOURCE and manifest['archive'] == ARCHIVE_SOURCE_PATH

assert digest(packet)==B['packetSHA256']
assert run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'])[0].strip()=='1'
assert shutil.disk_usage(root).free>=(AD['osDiskBytes']+AD['peerDiskBytes'])
expected={};expected_dirs={};proof_raw={};seen=set()
with tarfile.open(packet,'r:gz') as t:
 members=t.getmembers()
 assert len(members)==B['tarMemberCount']
 for m in members:
  remaining(1)
  n=posixpath.normpath(m.name)
  assert n not in seen and not n.startswith('/') and '..' not in n.split('/')
  seen.add(n)
  if n in B['proofHashes']:
   assert m.isfile() and not m.islnk() and m.size<=2097152 and m.mode==0o600
   raw=t.extractfile(m).read(2097153)
   assert len(raw)==m.size and hashlib.sha256(raw).hexdigest()==B['proofHashes'][n]
   proof_raw[n]=raw
   continue
  assert n==app.name or n.startswith(app.name+'/')
  rel='.' if n==app.name else n[len(app.name)+1:]
  if m.issym():
   target=posixpath.normpath(posixpath.join(posixpath.dirname(rel),m.linkname))
   assert not m.linkname.startswith('/') and target!='..' and not target.startswith('../')
   expected[rel]={'link':m.linkname,'mode':stat.S_IMODE(m.mode)}
  elif m.isfile():
   h=hashlib.sha256();f=t.extractfile(m)
   while True:
    remaining(1)
    b=f.read(1048576)
    if not b:break
    h.update(b)
   expected[rel]={'bytes':m.size,'sha256':h.hexdigest(),'mode':stat.S_IMODE(m.mode)}
  else:
   assert m.isdir(),'Unsupported archive entry, including hardlinks'
   expected_dirs[rel]=stat.S_IMODE(m.mode)
assert set(proof_raw)==set(B['proofHashes']) and sum(map(len,proof_raw.values()))<=2097152
proofs={n:json.loads(raw) for n,raw in proof_raw.items()}
check_archive_provenance(proofs['ARCHIVE-RESULT.json'],proofs['ARCHIVE-PHYSICAL-CLOSURE.json'],
                        proofs['ARCHIVE-FILES.json'],proofs['ACTUAL-FIVE-PRODUCTS.json'],B['proofHashes'])
manifest=proofs['ARCHIVE-FILES.json']
assert len(manifest['entries'])==B['archiveEntryCount'] and len(expected)==B['archiveMemberCount']
assert (expected,expected_dirs)==archive_views(manifest,B['archiveRootMode'])
out.mkdir(mode=0o700)
run(['/usr/bin/tar','-xpf',str(packet),'-C',str(out)],20)
assert inventory(app)==(expected,expected_dirs)
for name,raw in proof_raw.items():
 p=out/name;s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_uid==501 and s.st_gid==20 and stat.S_IMODE(s.st_mode)==0o600
 assert p.read_bytes()==raw
identities=[]
for item in proofs['ACTUAL-FIVE-PRODUCTS.json']:
 product=app/item['path'];ip=product/'Info.plist'
 assert digest(ip)==item['infoSHA256']
 info=plistlib.loads(ip.read_bytes())
 assert info['CFBundleIdentifier']==item['bundleID']
 assert info['CFBundleVersion']=='2026121102' and info['CFBundleShortVersionString']=='1.5.2'
 assert info['CFBundleSupportedPlatforms']==['iPhoneOS']
 assert digest(product/info['CFBundleExecutable'])==item['executableSHA256']
 identities.append({k:item[k] for k in ('path','bundleID','version','build','platform','infoSHA256','executableSHA256')})
allocated=sum(p.lstat().st_blocks*512 for p in root.rglob('*'))
assert allocated<=B['receiverBudgetBytes'] and time.monotonic()-start<75
result={'status':'TRANSFER_VERIFIED','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'controllerPID':os.getpid(),'commands':records,'elapsedSeconds':time.monotonic()-start,
 'packageSHA256':B['packetSHA256'],'packageBytes':B['packetBytes'],'archivePath':str(app),
 'archiveSourcePath':ARCHIVE_SOURCE_PATH,'archiveMembers':len(expected),'archiveEntries':len(manifest['entries']),
 'allArchiveBytesSymlinksDirectoryModesExact':True,'sourceSHA':SOURCE,'identities':identities,
 'archiveResultSHA256':B['proofHashes']['ARCHIVE-RESULT.json'],
 'archiveFilesSHA256':B['proofHashes']['ARCHIVE-FILES.json'],
 'archiveFullSHA256':B['proofHashes']['ARCHIVE-PHYSICAL-CLOSURE.json'],
 'productReceiptSHA256':B['proofHashes']['ACTUAL-FIVE-PRODUCTS.json'],
 'archiveManifestPath':str(out/'ARCHIVE-FILES.json'),'version':'1.5.2/2026121102',
 'allocatedBytes':allocated,'receiverBudgetBytes':B['receiverBudgetBytes'],'freeBytesAfter':shutil.disk_usage(root).free,
 'appLaunched':False,'appRegistered':False,'signed':False,'exported':False,'uploaded':False,
 'signingOrProfilesChanged':False,'originalCopiesChanged':False,'automaticSuccessor':False}
(root/'TRANSFER-RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
