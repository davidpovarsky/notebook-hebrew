import sys
sys.dont_write_bytecode=True
import os,json,time,hashlib,resource,stat,subprocess,signal,shutil,difflib,re,traceback
from pathlib import Path
START=time.time();END=START+120
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
WT=Path('/mnt/development/projects/notebook-rich-import-layout-fidelity-20261213-3ffe18bd')
EP=Path('/mnt/development/projects/evidence/notebook-pr16-integration-3ffe18bd-01')
HEAD='43d15a35ad0ccd773c73b8f75cd3dba18da3c852';BASE='09441331ffd8646eeb5bfd529df4ff3856a00210';ANCESTOR='57f8ff693807700e6dc9f177a845c5f1ebc38a91'
BRANCH='fix/notebook-rich-import-layout-fidelity-20261213-3ffe18bd';BASEBRANCH='release/notebook-sync-recovery-20261211-3ffe18bd'
CAP=134217728
PATHS=['Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTests.swift','Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift']
BLOBS=[
['77906deb66609e5544b174ce7a4e110e6abf40a2','e70e76c78b897bd58af4a0c455d67b68dddd6faf','9827b61d9be797786a014a62824b658dd480448d'],
['0e161ecb2900a347ea935ddf2b61bd95c4c167a0','cff351c91310a65ec3e03cee1ee5f6eeb40aaf99','47b9ea4ac870495db12cc8e96a72b63e1c531298'],
['aa4a5f0f3ba87f8102eaad25513ad23ae96ff7b5','4079994ac72b7f97d7062e7f69d4c7e218faebbc','dceb0a080278ab8904910db9792837c67c9ff3c4']]
OLD_FILES=json.loads("[{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1-sources.json\",\"blob\":\"cd88cd42228da7104a0acbbc924088b1a59ad2e8\",\"sha256\":\"c2b6436feaa6d2e8e12ab3ef79c06b57c0faadb5af1633a0f61838a8f2a20014\",\"bytes\":930,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1-timeout.json\",\"blob\":\"004525cc9d0e189b06e7204e224ac63f1989343a\",\"sha256\":\"5a83637c3aba8536a12ff5c65a1a05a1b7e21a13eefa1bde65aafff0e536457e\",\"bytes\":1029,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1.exit\",\"blob\":\"a09fd8ad47268facfe50ea952d980dc5627594a2\",\"sha256\":\"6affdae3b3c1aa6aa7689e9b6a7b3225a636aa1ac0025f490cca1285ceaf1487\",\"bytes\":3,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1.log\",\"blob\":\"aa9415f2ecfbd63286f129f100897c0788c49336\",\"sha256\":\"0ed23c1682de64f0f37a74fae0f5e7f37242e1794d317dfa5235100da8637ed5\",\"bytes\":284,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1-metrics.json\",\"blob\":\"281857e2c4edea05169946a21a3b6fc1fdf03f89\",\"sha256\":\"cceb6bce6ef56d59f8995997b17daf3db3944b331cfcffaa08fc5dc69ac96af2\",\"bytes\":746,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1-receipt.json\",\"blob\":\"d62d797d2254cb00df615305192cc545215738fc\",\"sha256\":\"0b8d123e539b35c9b8b62a73a04db64d05f3a5c3b43320312eec7d4f73caf6ec\",\"bytes\":1977,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1.exit\",\"blob\":\"c227083464fb9af8955c90d2924774ee50abb547\",\"sha256\":\"5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9\",\"bytes\":1,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1.log\",\"blob\":\"89d0eb9dbfad484821c0e504266f73c6594c9b8a\",\"sha256\":\"35f67f5715ec0ad44f127d8fbe8e00e3baa0b21d7114cf2a1275b25e8b00bab9\",\"bytes\":2019,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-tests-r1.log\",\"blob\":\"f5550d8c34280ae9f63450eb707f3b8470cc06e7\",\"sha256\":\"70f866c7918f4915fd2712b53184116e90718a9d066cb79d7087e4f6d12354ac\",\"bytes\":5150,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-tests-r2.log\",\"blob\":\"2ff33649024a25621656d0211eb5241a6cf3dd78\",\"sha256\":\"c00eb631dbcc1945ccb4418a0fd6a713f29a47d223d75d235b15fbc8c39ac526\",\"bytes\":6096,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-tests-r3-receipt.json\",\"blob\":\"b46f2bddd2af0f4b2868a552bcdc628cc115a958\",\"sha256\":\"6168fe38b84423b3bf2fdddc99ecf0e738bb46a1736aa5b7710603c36fe38511\",\"bytes\":1504,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Evidence/sdk-tests-r3.log\",\"blob\":\"6d61149bdd96eab4820a878e733de97b0d30544f\",\"sha256\":\"94f67f8319bdf5f4cb2c94024ff1172e728b9e9d6677658eaa685bc3622b6477\",\"bytes\":6499,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/LICENSE\",\"blob\":\"f288702d2fa16d3cdf0035b15a9fcbc552cd88e7\",\"sha256\":\"3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986\",\"bytes\":35149,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/NOTICE\",\"blob\":\"8fccbee7f0374577f764c8e7682c76a0a3a43bbc\",\"sha256\":\"09ef6347dff4fc657738e2ee08e24543a398ad64b06c1c9e8ef65db1c3bd1506\",\"bytes\":1717,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Package.resolved\",\"blob\":\"e2c583a0bca964ef26a95ae8af445e13d6494c0d\",\"sha256\":\"521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77\",\"bytes\":387,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Package.swift\",\"blob\":\"aec65feb2c750999919962eecd6b2d220ba9f6cd\",\"sha256\":\"3b07255faf3ba5d34ac3ff10b7997a085e69513388ab4e8b4cdd76095b2a6483\",\"bytes\":940,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/README.md\",\"blob\":\"d71e6e0eb9a101961504b4128f8b878b0836d248\",\"sha256\":\"254568ebfde59cdc7cc3953819b6733b3421076e207c41f7a21b028d71f11273\",\"bytes\":9133,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift\",\"blob\":\"9827b61d9be797786a014a62824b658dd480448d\",\"sha256\":\"12b5915436f6a6215d718373ed1f3d426cd7b1564d0b311912b311a91d718854\",\"bytes\":35938,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesRichImport/RichMarkdownStyle.swift\",\"blob\":\"883b8447c48cee18d12d9b33d9d7ccff4d4e2d47\",\"sha256\":\"18b661afa3f924aecb640c55c677004cbec3f922b3b8b0cbbd9f854a2024d114\",\"bytes\":6794,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncBatches.swift\",\"blob\":\"12510bb3be580ee62874a3cd5e318343bf6f0c36\",\"sha256\":\"e537b2979c5bab22dcff069fddb27ccc0f4f13d2c304d2d9a32dd2a74911d970\",\"bytes\":30583,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift\",\"blob\":\"420b82be32e4417adcd0211063c037fabf583bf4\",\"sha256\":\"352de45ef28ba1add98841fddc96bacd6575caf8baf0a9493324963eed659086\",\"bytes\":38182,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncModels.swift\",\"blob\":\"4fc2cb9bf14440144041823b4a9497dd7b95e351\",\"sha256\":\"4d3da63ff45374dcd2715b5f6f5bc45d83850d524b451205897868d9a95b18e5\",\"bytes\":12102,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncStorage.swift\",\"blob\":\"f4eea3e573b9abefd5a7538b0f26442972e85509\",\"sha256\":\"ad2d741ba9e7e3bd0d70f18071f85e4292cfbc322479c85d1c2c35c0ff05c6fa\",\"bytes\":1200,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncTimestamp.swift\",\"blob\":\"33c46550bc9b0de8af45cda69d87cde70011af58\",\"sha256\":\"120b0e7ba232bf29deaac45745fbcaaefb10d4271afefb6ab8f03625bc7369d2\",\"bytes\":1719,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncWebArchive.swift\",\"blob\":\"fefbd2095053cf7b0a48196bea11cd867fc7a30c\",\"sha256\":\"781d6e6e309f9837beecb426e52a192623ed9e5cf54531436211277b72f6ac5e\",\"bytes\":6135,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift\",\"blob\":\"dceb0a080278ab8904910db9792837c67c9ff3c4\",\"sha256\":\"e5c608e11a5d3442d7c1dfc46cd91ad9aed2fb5867df45ccfa6cf4760e9bc509\",\"bytes\":5201,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTests.swift\",\"blob\":\"47b9ea4ac870495db12cc8e96a72b63e1c531298\",\"sha256\":\"3bede553db69d95b2bc73907ae5adc97e76793a93219c93e38f9ef6f472fc18b\",\"bytes\":9718,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/Fixtures/Captured-Exact-PDF-Note.webarchive\",\"blob\":\"f74d190be36e0af845b50f8d7969b43c9c78f72d\",\"sha256\":\"d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58\",\"bytes\":6517,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncBatchTests.swift\",\"blob\":\"876a4f9f9b024431ad0b8e0e369e53e4a21de6ec\",\"sha256\":\"ae148a38f072403ed99ba68e8e4b849176835221ef9a3fe6289aebfea0b186f1\",\"bytes\":27903,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncCancellationTests.swift\",\"blob\":\"cb3f7905811a9b48281fb90e361bc9a5d49d3a17\",\"sha256\":\"66682c41a69f6c7409b739d8cd084debf975b78b94a795cd24cafbd479f52e15\",\"bytes\":15586,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncControlTests.swift\",\"blob\":\"99a26ece147ba1caea3e23b985a4cf05736dbdc0\",\"sha256\":\"aff93cb55643ff6e64c61e50e0a471944ae12c5cfb1e92759dea6a41f260d42b\",\"bytes\":5783,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncEntryWindowTests.swift\",\"blob\":\"38fdddacc469033c783deb0572f746a3df3dbc64\",\"sha256\":\"cc2d091e7889e867fb4b0686fb101fa9de892163ffa6cb2d49664bbef7990169\",\"bytes\":6712,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncLargeInventoryTests.swift\",\"blob\":\"5413606a6d9cb0a5072cbf94732a0c12b06cd2fe\",\"sha256\":\"959c2a4ca44d7f0dec129d7657e01dad74806521bf6b55e568185e8df8563036\",\"bytes\":6356,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncStressVerificationTests.swift\",\"blob\":\"1ebacb292f346c15b4638a4daaf20a03beb444a9\",\"sha256\":\"e787bc3ebc610f5a861ed0844648af924c0c59cd26a696a6511b4d4f873199e7\",\"bytes\":5415,\"mode\":\"100644\"},{\"path\":\"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncWebArchiveTests.swift\",\"blob\":\"e3d6d721e40d5d30c6a3d90ac2409f77b59008a8\",\"sha256\":\"63c4728b9216f88affb885428e78905557b7a8355bfa4f26ed70feacd970fef9\",\"bytes\":7131,\"mode\":\"100644\"}]")
BASE_METHODS=['testFontShorthandMatchesLonghandsAndRetainsSource','testFontShorthandResetsInheritedTraitsAndHonorsDeclarationOrder','testConcatenatedFontTokenPreservesPriorLonghands','testFontLineHeightMustBeValidBeforeTraitsReset','testRowStylesReachCellsWithOverridesAndRetainedAssets']
PR_METHODS=['testStyledEmptyParagraphRetainsOneMarkerWithoutPlaceholderText','testEachStyledEmptyParagraphSurvivesIncludingUnrepresentedMinimumHeight','testUnstyledEmptyParagraphsKeepTheirExistingBehavior','testLayoutLossReportUsesFixedCodesAndRetainsOriginalArchiveAndResource','testUnusedAndDefaultLayoutRulesDoNotProduceLimitations','testTableLayoutDiagnosticsUseMatchedLonghandsAndKeepEveryCell']
commands=[];mutated=False;pushed=False
def ident(pid):
 t=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
 return dict(pid=pid,pgid=int(t[2]),birthTicks=int(t[19]))
def emit(x):print(json.dumps(x,sort_keys=True),flush=True)
def write(p,b):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:
  v=memoryview(b)
  while v:n=os.write(fd,v);v=v[n:]
  os.fsync(fd)
 finally:os.close(fd)
def save(n,v):write(EP/n,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def footprint(root):
 n=0
 for d,dirs,files in os.walk(root,followlinks=False,onerror=lambda e:(_ for _ in ()).throw(e)):
  n+=os.lstat(d).st_blocks*512
  for name in files:n+=os.lstat(Path(d)/name).st_blocks*512
 return n
def run(name,args,accept=(0,),seconds=8):
 assert time.time()<END-2
 argv=['sudo','-H','-n','-u','sentinelx','git','--no-optional-locks','-c','gc.auto=0','-c','core.preloadIndex=false','-c','pack.threads=1','-C',str(WT)]+args
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 try:i=ident(p.pid)
 except FileNotFoundError:i=dict(pid=p.pid,birthUnknown=True)
 emit(dict(event='CHILD_ENTRY',name=name,identity=i))
 natural=False;a=b=b''
 try:a,b=p.communicate(timeout=max(.1,min(seconds,END-time.time()-1)));natural=True
 finally:
  if p.poll() is None:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=.5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=.5)
 row=dict(name=name,argv=argv,identity=i,exit=p.returncode,natural=natural,stdoutSHA256=hashlib.sha256(a).hexdigest(),stdoutBytes=len(a),stderrSHA256=hashlib.sha256(b).hexdigest(),stderrBytes=len(b))
 commands.append(row)
 if EP.exists():write(EP/(name+'.stdout'),a);write(EP/(name+'.stderr'),b);save(name+'.json',row)
 emit(dict(event='CHILD_RETURN',name=name,exit=p.returncode,natural=natural))
 assert p.returncode in accept,dict(row,stderr=b.decode(errors='replace'))
 return a
def remote_check():
 a=run('remote-'+str(len(commands)),['ls-remote','--heads','origin','refs/heads/'+BRANCH,'refs/heads/'+BASEBRANCH],seconds=15).decode()
 got=dict((row.split()[1],row.split()[0])for row in a.splitlines())
 assert got=={'refs/heads/'+BRANCH:HEAD,'refs/heads/'+BASEBRANCH:BASE},got
 return got
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert os.getuid()==999 and 1003 in os.getgroups()
emit(dict(event='PR16_INTEGRATION_ENTRY',identity=ident(os.getpid()),bounds=dict(seconds=120,RAMBytes=268435456,newBytes=CAP),compiler=False,tests=False))
mem=int(dict(x.split(':',1)for x in Path('/proc/meminfo').read_text().splitlines())['MemAvailable'].split()[0])*1024
disk=shutil.disk_usage(WT).free
# Current known/future peer maxima, own source phase, OS and ordinary floors.
assert mem>=5637144576 and disk>=7012876288,dict(memoryAvailable=mem,diskFree=disk)
assert run('head',['rev-parse','HEAD']).decode().strip()==HEAD
assert run('branch',['branch','--show-current']).decode().strip()==BRANCH
assert not run('clean',['status','--porcelain=v1','--untracked-files=all'])
remote_before=remote_check()
assert run('merge-base',['merge-base',HEAD,BASE]).decode().strip()==ANCESTOR
assert not run('hooks-path',['config','--path','--get','core.hooksPath'],(0,1)).strip()
for name in ['pre-merge-commit','post-merge','pre-commit','prepare-commit-msg','commit-msg','post-commit','pre-push']:
 p=Path('/mnt/development/projects/notebook-stale-trigger-20261207/.git/hooks')/name
 assert not p.exists()or not os.access(p,os.X_OK),str(p)
assert not os.path.lexists(EP) and EP.parent.is_dir() and not EP.parent.is_symlink()
EP.mkdir(mode=0o755)
write(EP/'EXECUTED-SOURCE.py',Path(__file__).read_bytes())
before_bytes=footprint(WT)
save('ENTRY.json',dict(identity=ident(os.getpid()),at=time.time(),head=HEAD,base=BASE,ancestor=ANCESTOR,remoteRefs=remote_before,sourceAllocatedBefore=before_bytes,memoryAvailable=mem,diskFree=disk,compiler=False,tests=False))
try:
 originals={};expected={};proof={}
 for i,path in enumerate(PATHS):
  parts=[]
  for j,ref in enumerate([ANCESTOR,BASE,HEAD]):
   raw=run('source-'+str(i)+'-'+str(j),['show',ref+':'+path])
   assert blob(raw)==BLOBS[i][j],(path,ref)
   parts.append(raw)
  originals[path]=parts
  anc,base,head=parts
  if i:
   k=anc.rfind(b'\n}')+1;assert k>0 and anc[k:]==b'}\n'
   prefix=anc[:k];suffix=anc[k:]
   assert base.startswith(prefix)and head.startswith(prefix)and base.endswith(suffix)and head.endswith(suffix)
   badd=base[len(prefix):-len(suffix)];hadd=head[len(prefix):-len(suffix)]
   assert badd and hadd
   merged=prefix+badd+hadd+suffix
   names=lambda raw:re.findall(rb'^    func (test\w+)\(',raw,re.M)
   n=names(merged);assert len(n)==len(set(n))
   assert set(n)==set(names(base))|set(names(head))
   expected[path]=merged
   proof[path]=dict(prefixByteExact=True,baseAppendSHA256=hashlib.sha256(badd).hexdigest(),headAppendSHA256=hashlib.sha256(hadd).hexdigest(),baseAppendBytes=len(badd),headAppendBytes=len(hadd),methodNames=[x.decode()for x in n],singleClosingBrace=True)
  else:
   a=anc.splitlines(keepends=True);edits=[]
   for origin,raw in [('base',base),('head',head)]:
    lines=raw.splitlines(keepends=True)
    for tag,x,y,u,v in difflib.SequenceMatcher(a=a,b=lines,autojunk=False).get_opcodes():
     if tag!='equal':edits.append((x,y,lines[u:v],origin))
   edits.sort(key=lambda e:(e[0],e[1]))
   cursor=0;output=[]
   for x,y,rep,origin in edits:
    assert x>=cursor,(x,y,origin,cursor)
    output.extend(a[cursor:x]);output.extend(rep);cursor=y
   output.extend(a[cursor:]);expected[path]=b''.join(output)
   proof[path]=dict(ancestorEditSetsDisjoint=True,edits=[dict(start=x,end=y,origin=o,replacementLines=len(rep))for x,y,rep,o in edits])
 package_pins={}
 for name in ['Package.swift','Package.resolved']:
  raw=run('package-baseline-'+name.replace('.','-'),['show',BASE+':Packages/NotesSyncKit/'+name])
  package_pins[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 save('SOURCE-COMPOSITION.json',dict(proof=proof,packagePins=package_pins))
 merge=run('merge-base-into-pr',['merge','--no-ff','--no-commit','--no-edit','--no-autostash',BASE],(0,1),seconds=25)
 mutated=True
 conflicts=run('conflicts',['diff','--name-only','--diff-filter=U']).decode().splitlines()
 assert sorted(conflicts)==sorted(PATHS[1:]),conflicts
 assert (WT/PATHS[0]).read_bytes()==expected[PATHS[0]],'Unexpected converter merge'
 for path in PATHS[1:]:
  s=os.lstat(WT/path);assert stat.S_ISREG(s.st_mode)and s.st_uid==999
  with open(WT/path,'wb')as f:f.write(expected[path]);f.flush();os.fsync(f.fileno())
 run('stage-resolved-tests',['add','--']+PATHS[1:])
 assert not run('no-conflicts',['ls-files','-u'])
 changed=run('only-pr-delta',['diff','--cached','--name-only',BASE]).decode().splitlines()
 assert sorted(changed)==sorted(PATHS),changed
 run('authored-diff-check',['diff','--cached','--check',BASE,'--']+PATHS)
 patch=run('integrated-diff',['diff','--cached','--binary',BASE,'--']+PATHS)
 for path in PATHS:
  assert run('staged-'+str(PATHS.index(path)),['show',':'+path])==expected[path]
 all_names=[n for p in PATHS[1:]for n in proof[p]['methodNames']]
 assert all(all_names.count(n)==1 for n in BASE_METHODS+PR_METHODS)
 used=max(0,footprint(WT)-before_bytes)+footprint(EP)
 assert used<CAP,dict(incrementalAllocated=used,cap=CAP)
 remote_check()
 write(EP/'COMMIT-MESSAGE.txt',b'Merge current recovery base into PR16\n\nPreserve both converter feature sets and all eleven new regression methods.\nResolve only concurrent insertions at the two existing test-class tails.\nOriginal source43 six-test receipts remain unchanged; integrated tests are pending.\n')
 run('commit-integration',['commit','-F',str(EP/'COMMIT-MESSAGE.txt')],seconds=20)
 commit=run('integrated-head',['rev-parse','HEAD']).decode().strip()
 parents=run('integrated-parents',['show','-s','--format=%P','HEAD']).decode().strip().split()
 assert parents==[HEAD,BASE],parents
 tree=run('integrated-tree',['rev-parse','HEAD^{tree}']).decode().strip()
 assert not run('integrated-clean',['status','--porcelain=v1','--untracked-files=all'])
 package_rows={}
 raw=run('integrated-package-tree',['ls-tree','-r','-l','-z','HEAD','--','Packages/NotesSyncKit'])
 for entry in raw.split(b'\0'):
  if not entry:continue
  meta,path=entry.split(b'\t',1);mode,typ,oid,size=meta.split()
  package_rows[path.decode()]=dict(mode=mode.decode(),type=typ.decode(),blob=oid.decode(),bytes=int(size)if size!=b'-'else 0)
 old={x['path']:x for x in OLD_FILES}
 package_changes=[dict(path=p,oldBlob=old[p]['blob']if p in old else None,newBlob=r['blob'],bytes=r['bytes'])for p,r in package_rows.items()if p not in old or r['blob']!=old[p]['blob']or r['mode']!=old[p]['mode']]
 package_removed=[p for p in old if p not in package_rows]
 files={}
 for p in PATHS:
  b=(WT/p).read_bytes();files[p]=dict(bytes=len(b),blob=blob(b),sha256=hashlib.sha256(b).hexdigest())
 save('READY-TO-PUSH.json',dict(commit=commit,parents=parents,tree=tree,files=files,proof=proof,baseMethods=BASE_METHODS,prMethods=PR_METHODS,packagePins=package_pins,packageChanges=package_changes,packageRemoved=package_removed,combinedTestsExecuted=False))
 remote_check()
 run('push-pr-branch',['push','origin','HEAD:refs/heads/'+BRANCH],seconds=20);pushed=True
 after=run('remote-after',['ls-remote','--heads','origin','refs/heads/'+BRANCH,'refs/heads/'+BASEBRANCH],seconds=15).decode()
 remote_after=dict((row.split()[1],row.split()[0])for row in after.splitlines())
 assert remote_after=={'refs/heads/'+BRANCH:commit,'refs/heads/'+BASEBRANCH:BASE},remote_after
 assert not run('final-clean',['status','--porcelain=v1','--untracked-files=all'])
 used=max(0,footprint(WT)-before_bytes)+footprint(EP)
 assert used<CAP
 result=dict(outcome='PR16_INTEGRATION_COMMITTED_AND_PUSHED',commit=commit,tree=tree,parents=parents,branch=BRANCH,base=BASE,remoteRefs=remote_after,files=files,proof=proof,baseMethods=BASE_METHODS,prMethods=PR_METHODS,packagePins=package_pins,packageChanges=package_changes,packageRemoved=package_removed,packageFileCount=len(package_rows),diffSHA256=hashlib.sha256(patch).hexdigest(),diffBytes=len(patch),sourceWorktree=str(WT),evidenceRoot=str(EP),sourceAllocatedBefore=before_bytes,incrementalAllocated=used,ownMaxRSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,childMaxRSS=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024,commands=commands,duration=time.time()-START,sourceClean=True,combinedTestsExecuted=False,compiler=False,priorReceiptsModified=False)
 save('RESULT.json',result);emit(result)
except BaseException as e:
 failure=dict(outcome='FAILED_SOURCE_INTEGRATION',error=type(e).__name__+': '+str(e),traceback=traceback.format_exc(),mutated=mutated,pushed=pushed,commands=commands,duration=time.time()-START,compiler=False)
 save('FAILURE.json',failure);emit(failure);raise
