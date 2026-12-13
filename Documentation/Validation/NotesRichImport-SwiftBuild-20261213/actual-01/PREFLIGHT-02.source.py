import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,resource,subprocess,signal,stat,hashlib,shutil,socket,grp
from pathlib import Path
START=time.time(); END=START+40
LIMITS={k:list(resource.getrlimit(getattr(resource,k))) for k in ['RLIMIT_NPROC','RLIMIT_NOFILE','RLIMIT_AS','RLIMIT_STACK']}
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
WORK=Path('/mnt/development/projects/notebook-rich-import-layout-fidelity-20261213-3ffe18bd')
OLD=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-compile43-3ffe18bd')
ROOT=Path('/mnt/development/projects/evidence/notebook-rich-import-linux-tests43-3ffe18bd-01')
RT=Path('/mnt/development/projects/otz-maya-v2-6302672b/swift633-runtime02')
BIN=RT/'expanded/swift-6.3.3-RELEASE-ubuntu24.04/usr/bin'
UNIT='notebook-richimport-tests43-3ffe18bd-01.service'
ROWS=[{"blob":"cd88cd42228da7104a0acbbc924088b1a59ad2e8","bytes":930,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1-sources.json","relative":"Evidence/sdk-stress-10000-r1-sources.json","sha256":"c2b6436feaa6d2e8e12ab3ef79c06b57c0faadb5af1633a0f61838a8f2a20014"},{"blob":"004525cc9d0e189b06e7204e224ac63f1989343a","bytes":1029,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1-timeout.json","relative":"Evidence/sdk-stress-10000-r1-timeout.json","sha256":"5a83637c3aba8536a12ff5c65a1a05a1b7e21a13eefa1bde65aafff0e536457e"},{"blob":"a09fd8ad47268facfe50ea952d980dc5627594a2","bytes":3,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1.exit","relative":"Evidence/sdk-stress-10000-r1.exit","sha256":"6affdae3b3c1aa6aa7689e9b6a7b3225a636aa1ac0025f490cca1285ceaf1487"},{"blob":"aa9415f2ecfbd63286f129f100897c0788c49336","bytes":284,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-r1.log","relative":"Evidence/sdk-stress-10000-r1.log","sha256":"0ed23c1682de64f0f37a74fae0f5e7f37242e1794d317dfa5235100da8637ed5"},{"blob":"281857e2c4edea05169946a21a3b6fc1fdf03f89","bytes":746,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1-metrics.json","relative":"Evidence/sdk-stress-10000-verification-r1-metrics.json","sha256":"cceb6bce6ef56d59f8995997b17daf3db3944b331cfcffaa08fc5dc69ac96af2"},{"blob":"d62d797d2254cb00df615305192cc545215738fc","bytes":1977,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1-receipt.json","relative":"Evidence/sdk-stress-10000-verification-r1-receipt.json","sha256":"0b8d123e539b35c9b8b62a73a04db64d05f3a5c3b43320312eec7d4f73caf6ec"},{"blob":"c227083464fb9af8955c90d2924774ee50abb547","bytes":1,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1.exit","relative":"Evidence/sdk-stress-10000-verification-r1.exit","sha256":"5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9"},{"blob":"89d0eb9dbfad484821c0e504266f73c6594c9b8a","bytes":2019,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-stress-10000-verification-r1.log","relative":"Evidence/sdk-stress-10000-verification-r1.log","sha256":"35f67f5715ec0ad44f127d8fbe8e00e3baa0b21d7114cf2a1275b25e8b00bab9"},{"blob":"f5550d8c34280ae9f63450eb707f3b8470cc06e7","bytes":5150,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-tests-r1.log","relative":"Evidence/sdk-tests-r1.log","sha256":"70f866c7918f4915fd2712b53184116e90718a9d066cb79d7087e4f6d12354ac"},{"blob":"2ff33649024a25621656d0211eb5241a6cf3dd78","bytes":6096,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-tests-r2.log","relative":"Evidence/sdk-tests-r2.log","sha256":"c00eb631dbcc1945ccb4418a0fd6a713f29a47d223d75d235b15fbc8c39ac526"},{"blob":"b46f2bddd2af0f4b2868a552bcdc628cc115a958","bytes":1504,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-tests-r3-receipt.json","relative":"Evidence/sdk-tests-r3-receipt.json","sha256":"6168fe38b84423b3bf2fdddc99ecf0e738bb46a1736aa5b7710603c36fe38511"},{"blob":"6d61149bdd96eab4820a878e733de97b0d30544f","bytes":6499,"mode":"100644","path":"Packages/NotesSyncKit/Evidence/sdk-tests-r3.log","relative":"Evidence/sdk-tests-r3.log","sha256":"94f67f8319bdf5f4cb2c94024ff1172e728b9e9d6677658eaa685bc3622b6477"},{"blob":"f288702d2fa16d3cdf0035b15a9fcbc552cd88e7","bytes":35149,"mode":"100644","path":"Packages/NotesSyncKit/LICENSE","relative":"LICENSE","sha256":"3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"},{"blob":"8fccbee7f0374577f764c8e7682c76a0a3a43bbc","bytes":1717,"mode":"100644","path":"Packages/NotesSyncKit/NOTICE","relative":"NOTICE","sha256":"09ef6347dff4fc657738e2ee08e24543a398ad64b06c1c9e8ef65db1c3bd1506"},{"blob":"e2c583a0bca964ef26a95ae8af445e13d6494c0d","bytes":387,"mode":"100644","path":"Packages/NotesSyncKit/Package.resolved","relative":"Package.resolved","sha256":"521ee438e82c44c1862f5be51d3b106c0188478dfb7ef235e6843abfb57a1e77"},{"blob":"aec65feb2c750999919962eecd6b2d220ba9f6cd","bytes":940,"mode":"100644","path":"Packages/NotesSyncKit/Package.swift","relative":"Package.swift","sha256":"3b07255faf3ba5d34ac3ff10b7997a085e69513388ab4e8b4cdd76095b2a6483"},{"blob":"d71e6e0eb9a101961504b4128f8b878b0836d248","bytes":9133,"mode":"100644","path":"Packages/NotesSyncKit/README.md","relative":"README.md","sha256":"254568ebfde59cdc7cc3953819b6733b3421076e207c41f7a21b028d71f11273"},{"blob":"9827b61d9be797786a014a62824b658dd480448d","bytes":35938,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesRichImport/NotesRichArchive.swift","relative":"Sources/NotesRichImport/NotesRichArchive.swift","sha256":"12b5915436f6a6215d718373ed1f3d426cd7b1564d0b311912b311a91d718854"},{"blob":"883b8447c48cee18d12d9b33d9d7ccff4d4e2d47","bytes":6794,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesRichImport/RichMarkdownStyle.swift","relative":"Sources/NotesRichImport/RichMarkdownStyle.swift","sha256":"18b661afa3f924aecb640c55c677004cbec3f922b3b8b0cbbd9f854a2024d114"},{"blob":"12510bb3be580ee62874a3cd5e318343bf6f0c36","bytes":30583,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncBatches.swift","relative":"Sources/NotesSyncKit/NotesSyncBatches.swift","sha256":"e537b2979c5bab22dcff069fddb27ccc0f4f13d2c304d2d9a32dd2a74911d970"},{"blob":"420b82be32e4417adcd0211063c037fabf583bf4","bytes":38182,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift","relative":"Sources/NotesSyncKit/NotesSyncEngine.swift","sha256":"352de45ef28ba1add98841fddc96bacd6575caf8baf0a9493324963eed659086"},{"blob":"4fc2cb9bf14440144041823b4a9497dd7b95e351","bytes":12102,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncModels.swift","relative":"Sources/NotesSyncKit/NotesSyncModels.swift","sha256":"4d3da63ff45374dcd2715b5f6f5bc45d83850d524b451205897868d9a95b18e5"},{"blob":"f4eea3e573b9abefd5a7538b0f26442972e85509","bytes":1200,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncStorage.swift","relative":"Sources/NotesSyncKit/NotesSyncStorage.swift","sha256":"ad2d741ba9e7e3bd0d70f18071f85e4292cfbc322479c85d1c2c35c0ff05c6fa"},{"blob":"33c46550bc9b0de8af45cda69d87cde70011af58","bytes":1719,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncTimestamp.swift","relative":"Sources/NotesSyncKit/NotesSyncTimestamp.swift","sha256":"120b0e7ba232bf29deaac45745fbcaaefb10d4271afefb6ab8f03625bc7369d2"},{"blob":"fefbd2095053cf7b0a48196bea11cd867fc7a30c","bytes":6135,"mode":"100644","path":"Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncWebArchive.swift","relative":"Sources/NotesSyncKit/NotesSyncWebArchive.swift","sha256":"781d6e6e309f9837beecb426e52a192623ed9e5cf54531436211277b72f6ac5e"},{"blob":"dceb0a080278ab8904910db9792837c67c9ff3c4","bytes":5201,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift","relative":"Tests/NotesRichImportTests/NotesRichArchiveTableTests.swift","sha256":"e5c608e11a5d3442d7c1dfc46cd91ad9aed2fb5867df45ccfa6cf4760e9bc509"},{"blob":"47b9ea4ac870495db12cc8e96a72b63e1c531298","bytes":9718,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesRichImportTests/NotesRichArchiveTests.swift","relative":"Tests/NotesRichImportTests/NotesRichArchiveTests.swift","sha256":"3bede553db69d95b2bc73907ae5adc97e76793a93219c93e38f9ef6f472fc18b"},{"blob":"f74d190be36e0af845b50f8d7969b43c9c78f72d","bytes":6517,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/Fixtures/Captured-Exact-PDF-Note.webarchive","relative":"Tests/NotesSyncKitTests/Fixtures/Captured-Exact-PDF-Note.webarchive","sha256":"d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58"},{"blob":"876a4f9f9b024431ad0b8e0e369e53e4a21de6ec","bytes":27903,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncBatchTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncBatchTests.swift","sha256":"ae148a38f072403ed99ba68e8e4b849176835221ef9a3fe6289aebfea0b186f1"},{"blob":"cb3f7905811a9b48281fb90e361bc9a5d49d3a17","bytes":15586,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncCancellationTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncCancellationTests.swift","sha256":"66682c41a69f6c7409b739d8cd084debf975b78b94a795cd24cafbd479f52e15"},{"blob":"99a26ece147ba1caea3e23b985a4cf05736dbdc0","bytes":5783,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncControlTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncControlTests.swift","sha256":"aff93cb55643ff6e64c61e50e0a471944ae12c5cfb1e92759dea6a41f260d42b"},{"blob":"38fdddacc469033c783deb0572f746a3df3dbc64","bytes":6712,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncEntryWindowTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncEntryWindowTests.swift","sha256":"cc2d091e7889e867fb4b0686fb101fa9de892163ffa6cb2d49664bbef7990169"},{"blob":"5413606a6d9cb0a5072cbf94732a0c12b06cd2fe","bytes":6356,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncLargeInventoryTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncLargeInventoryTests.swift","sha256":"959c2a4ca44d7f0dec129d7657e01dad74806521bf6b55e568185e8df8563036"},{"blob":"1ebacb292f346c15b4638a4daaf20a03beb444a9","bytes":5415,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncStressVerificationTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncStressVerificationTests.swift","sha256":"e787bc3ebc610f5a861ed0844648af924c0c59cd26a696a6511b4d4f873199e7"},{"blob":"e3d6d721e40d5d30c6a3d90ac2409f77b59008a8","bytes":7131,"mode":"100644","path":"Packages/NotesSyncKit/Tests/NotesSyncKitTests/NotesSyncWebArchiveTests.swift","relative":"Tests/NotesSyncKitTests/NotesSyncWebArchiveTests.swift","sha256":"63c4728b9216f88affb885428e78905557b7a8355bfa4f26ed70feacd970fef9"}]
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def pinfo(pid):
 p=Path('/proc')/str(pid);t=(p/'stat').read_text().rsplit(')',1)[1].split()
 return dict(pid=pid,ppid=int(t[1]),pgid=int(t[2]),birthTicks=int(t[19]),state=t[0])
print(json.dumps(dict(event='ENTRY',process=pinfo(os.getpid()),at=utc(),wholeSeconds=40,mode='READ_ONLY_NO_SERVICE')),flush=True)
commands=[]
def run(name,args,accept=(0,)):
 assert time.time()<END-2
 p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,cwd=WORK,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
 try:r=pinfo(p.pid)
 except FileNotFoundError:r=dict(pid=p.pid,pgid=p.pid,birthUnknown=True)
 print(json.dumps(dict(event='CHILD_ENTRY',name=name,identity=r)),flush=True)
 natural=False
 try:
  a,b=p.communicate(timeout=min(6,END-time.time()-1));natural=True
 finally:
  if p.poll() is None:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=.5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=.5)
 assert len(a)+len(b)<65536
 row=dict(name=name,argv=args,identity=r,exitCode=p.returncode,natural=natural,stdout=a.decode(),stderr=b.decode(),stdoutSHA256=hashlib.sha256(a).hexdigest(),stderrSHA256=hashlib.sha256(b).hexdigest(),endedAt=utc())
 commands.append(row);print(json.dumps(dict(event='CHILD_RETURN',name=name,exit=p.returncode,natural=natural)),flush=True)
 assert p.returncode in accept, row
 return a.decode()
def leaf(p,sha=None,size=None):
 s=os.lstat(p);assert stat.S_ISREG(s.st_mode)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_uid,x.st_gid,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 try:
  assert key(s)==key(os.fstat(fd))
  while True:
   assert time.time()<END-1
   b=os.read(fd,65536)
   if not b:break
   h.update(b)
  assert key(s)==key(os.fstat(fd))==key(os.lstat(p))
 finally:os.close(fd)
 row=dict(path=str(p),bytes=s.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,device=s.st_dev,inode=s.st_ino)
 assert sha is None or row['sha256']==sha
 assert size is None or row['bytes']==size
 return row
result=dict(startedAt=utc(),epoch=time.time(),host=socket.gethostname(),uid=os.getuid(),gid=os.getgid(),parentLimits=LIMITS,children=commands,filesWritten=0,serviceStarted=False,compilerStarted=False,tests='NOT_RUN')
try:
 assert result['host']=='development-server' and result['uid']==999
 result['callerGroups']=os.getgroups(); result['serviceGroup']=dict(id=grp.getgrgid(1003).gr_gid,name=grp.getgrgid(1003).gr_name)
 assert 1003 in result['callerGroups'] or result['gid']==1003,'Existing group1003 membership absent'
 assert ROOT.parent.is_dir() and not ROOT.parent.is_symlink() and os.access(ROOT.parent,os.W_OK|os.X_OK),'Owned evidence parent inaccessible'
 assert not os.path.lexists(ROOT),'Exclusive new namespace already exists'
 fresh=dict(Path('/proc/meminfo').read_text().split(':',1) for _ in []) if False else dict(x.split(':',1) for x in Path('/proc/meminfo').read_text().splitlines())
 result['capacity']=dict(memAvailable=int(fresh['MemAvailable'].split()[0])*1024,freeDisk=shutil.disk_usage(WORK).free,requiredRAM=7113539584,requiredDisk=7734296576)
 assert result['capacity']['memAvailable']>=7113539584 and result['capacity']['freeDisk']>=7734296576,'Fresh resource fit refused'
 meCg=Path('/proc/self/cgroup').read_text().strip();assert meCg.startswith('0::/')
 cg=Path('/sys/fs/cgroup'+meCg.split('::',1)[1]);cgrows=[]
 while True:
  row=dict(path=str(cg))
  for name in ['pids.max','pids.current','memory.max','memory.current','cgroup.type']:
   q=cg/name
   if q.exists():row[name]=q.read_text().strip()
  cgrows.append(row)
  if str(cg)=='/sys/fs/cgroup':break
  cg=cg.parent
 result['parentCgroups']=cgrows
 counts=dict(uidTasks=0,hostTasks=0,processes=0,races=0);errors=[]
 for n in os.listdir('/proc'):
  if not n.isdigit():continue
  try:
   f=dict(x.split(':',1) for x in Path('/proc',n,'status').read_text().splitlines() if ':' in x)
   threads=int(f['Threads']);counts['hostTasks']+=threads;counts['processes']+=1
   if int(f['Uid'].split()[0])==999:counts['uidTasks']+=threads
  except (FileNotFoundError,ProcessLookupError):counts['races']+=1
  except BaseException as e:errors.append(dict(pid=n,error=type(e).__name__))
 counts['threadsMax']=int(Path('/proc/sys/kernel/threads-max').read_text());counts['pidMax']=int(Path('/proc/sys/kernel/pid_max').read_text())
 result['taskCapacity']=dict(counts=counts,errors=errors,requestedServiceTasks=256,outsideTaskReserve=16)
 assert not errors
 assert LIMITS['RLIMIT_NPROC'][0]==-1 or counts['uidTasks']+272<=LIMITS['RLIMIT_NPROC'][0],'Inherited UID task limit does not fit'
 assert counts['hostTasks']+272<counts['threadsMax'] and counts['hostTasks']+272<counts['pidMax'],'Kernel task capacity does not fit'
 for r in cgrows:
  assert r.get('pids.max','max')=='max' or int(r['pids.current'])+272<=int(r['pids.max']),'Inherited cgroup task capacity does not fit'
  assert r.get('memory.max','max')=='max' or int(r['memory.current'])+2415919104<=int(r['memory.max']),'Inherited cgroup memory ceiling does not fit'
 assert LIMITS['RLIMIT_AS'][0]==-1 or LIMITS['RLIMIT_AS'][0]>=2147483648,'Existing per-process address-space limit does not fit'
 assert LIMITS['RLIMIT_NOFILE'][0]>=256,'Existing file descriptor limit does not fit'
 result['taskCapacityPass']=True
 g=['git','--no-optional-locks','-c','gc.auto=0','-c','core.preloadIndex=false','-C',str(WORK)]
 assert run('source-head',g+['rev-parse','HEAD']).strip()=='43d15a35ad0ccd773c73b8f75cd3dba18da3c852'
 assert run('source-clean',g+['status','--porcelain=v1','--untracked-files=all'])==''
 result['sourceFiles']=[leaf(WORK/r['path'],r['sha256'],r['bytes']) for r in ROWS]
 result['runtime']=[leaf(RT/'RESULT.json','4fdd1329c224b4c340d0b67d7d88a3365a05447a216b540badaf2bfe7edb7f3b',9581),leaf(RT/'ROOT-CLOSURE.json','9b130cb6af48736da0db67b15e06c96b16c3589a12cca7c13e14e9c553b41a06',861),leaf(BIN/'swift-driver','4cf63a7ca8a5ea0ffe881db4735f517eb1e11de6d420bb2e17d50a48318e2bea',36934880),leaf(BIN/'swift-package','1383375aab25d305f0a0f4caba4a1d9437fa4afe7b9d8c55ac5b0d5c6ceeeabc',261872752)]
 olddep=OLD/'build/checkouts/SwiftSoup';g=['git','--no-optional-locks','-c','gc.auto=0','-c','core.preloadIndex=false','-C',str(olddep)]
 assert run('dependency-head',g+['rev-parse','HEAD']).strip()=='8397a860c6955924b584c50c5265c6aac0970015'
 assert run('dependency-clean',g+['status','--porcelain=v1','--untracked-files=all'])==''
 result['dependencyManifest']=leaf(olddep/'Package.swift','4490fa0b80195045fbea15b1d903b37deb622e179a3b0025fb04e6c99b7cff29',761)
 repos=OLD/'spm-cache/repositories';entries=list(repos.iterdir())
 assert len(entries)==1 and entries[0].name.lower().startswith('swiftsoup-') and entries[0].is_dir() and not entries[0].is_symlink()
 result['retainedRepository']=dict(path=str(entries[0]),inode=os.stat(entries[0]).st_ino,uid=os.stat(entries[0]).st_uid)
 result['systemdVersion']=run('systemd-version',['/usr/bin/systemctl','--version'])
 result['systemdRunHelp']=run('systemd-run-help',['/usr/bin/systemd-run','--help'])
 result['managerProperties']=run('systemd-manager',['sudo','-n','/usr/bin/systemctl','show','--property=Version','--property=DefaultTasksMax','--property=DefaultLimitNPROC','--property=DefaultLimitNOFILE','--property=ControlGroup'])
 unit=run('unique-unit',['sudo','-n','/usr/bin/systemctl','show',UNIT,'--no-pager','--property=LoadState','--property=ActiveState','--property=ControlGroup'],(0,1))
 assert 'LoadState=not-found' in unit
 result['uniqueUnit']=unit
 result['outcome']='READ_ONLY_PREFLIGHT_PASS'
except BaseException as e:
 result.update(outcome='REFUSED',error=type(e).__name__+': '+str(e)[:4000])
finally:
 result.update(endedAt=utc(),durationSeconds=time.time()-START,children=commands,ownMaxRSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
 print(json.dumps(result,sort_keys=True),flush=True)
sys.exit(0 if result['outcome']=='READ_ONLY_PREFLIGHT_PASS' else 1)
