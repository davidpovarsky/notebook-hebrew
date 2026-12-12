import os,stat,json,hashlib,time,pathlib,urllib.request,datetime,sys
EXPECTED_PLAN="{\n  \"schema\": \"NotebookExactGCPEncryptedPackRetirement.v1\",\n  \"status\": \"SOURCE_ONLY_NO_EXECUTION_AUTHORITY\",\n  \"owner\": \"/root/native_quality\",\n  \"repository\": \"davidpovarsky/notebook-hebrew\",\n  \"gitBranch\": \"qa/notebook-gcp-pack-retirement-20261212-3ffe18bd\",\n  \"evidenceRoot\": \"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd\",\n  \"mechanism\": {\n    \"sourceCommit\": \"925c1c9a34db4705d36c97faaba5013bbfa6c28d\",\n    \"sourcePath\": \"Documentation/QA/GCP-Duplicate-Retirement-20261212-3ffe18bd/EXECUTED-SOURCE.py\",\n    \"sourceSHA256\": \"e782dfcce4f5b15610b196a63de175d7b9a27c8871c5b097c9bc4cedcd194ed8\",\n    \"originalPlanCommit\": \"7f047aa641342049dbb505e0fd4ff16005257d07\",\n    \"originalActualCommit\": \"e83c54731c712cc33e559d6f4067239e089433f8\",\n    \"wholeSeconds\": 40,\n    \"publicPlanReadbackTimeoutSeconds\": 8,\n    \"helperBodiesPreserved\": [\n      \"bounded\",\n      \"diskfree\",\n      \"ident\",\n      \"check\",\n      \"parentfd\",\n      \"fresh\",\n      \"census\"\n    ],\n    \"publicPlanReadLimitBytes\": 65537\n  },\n  \"executionAuthorization\": null,\n  \"archiveAcceptance\": null,\n  \"archiveProofs\": {\n    \"workerResult\": null,\n    \"macPhysical\": null,\n    \"aggregateClosure\": null,\n    \"providerTerminal\": null\n  },\n  \"futureProofRecordContract\": {\n    \"rawJSON\": \"Exact complete original UTF-8 receipt bytes as a string; no reconstructed or summarized substitute.\",\n    \"sha256\": \"SHA256 of the original rawJSON UTF-8 bytes.\",\n    \"bytes\": \"Exact original byte count.\",\n    \"gitBlob\": \"Original Git blob SHA1 of those complete bytes.\",\n    \"githubURL\": \"Immutable raw.githubusercontent.com/davidpovarsky/notebook-hebrew/<40-hex-commit>/<path> read back by Root or the archive owner before execution authorization.\",\n    \"readbackHTTPStatus\": 200,\n    \"readbackSHA256\": \"Must equal sha256.\",\n    \"readbackBytes\": \"Must equal bytes.\"\n  },\n  \"scope\": {\n    \"exactFileCount\": 2,\n    \"directoriesRemoved\": 0,\n    \"macCalls\": 0,\n    \"remoteArchiveOperations\": 0,\n    \"reconstructContainers\": false,\n    \"automaticRetry\": false,\n    \"automaticSuccessor\": false,\n    \"allOtherPathsPreserved\": true,\n    \"preserve\": [\n      \"all idx and rev files\",\n      \"all validation metadata\",\n      \"all Git objects and worktrees\",\n      \"all private source and evidence outside the two exact transport containers\",\n      \"all result, admission, provider and archive receipts\",\n      \"the original Mac counterparts and both fresh Mac restores\",\n      \"all encrypted remote objects\"\n    ],\n    \"deletionScope\": \"Only the two literal complete GCP transport-container leaf paths after future authority and every inline guard.\"\n  },\n  \"files\": [\n    {\n      \"path\": \"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/release-candidate-2026121101/CANDIDATE-MISSING-OBJECTS.pack\",\n      \"sha256\": \"cb0baecb569241bff1c42b32f9bce697f115b717f950e57af9c6ba1ea8ecdbbc\",\n      \"bytes\": 15446336,\n      \"device\": 2049,\n      \"inode\": 9439368,\n      \"uid\": 999,\n      \"gid\": 1003,\n      \"mode\": \"0o644\",\n      \"nlink\": 1,\n      \"mtimeNS\": \"1796966339953434268\",\n      \"allocatedBytes\": 15454208,\n      \"observedAtUTC\": \"2026-12-12T12:36:39.919901Z\",\n      \"relativePath\": \"release-candidate-2026121101/CANDIDATE-MISSING-OBJECTS.pack\",\n      \"metadataProvenance\": {\n        \"kind\": \"RETAINED_OBSERVATION_REPORTED_BY_ORIGINAL_OWNER\",\n        \"owner\": \"/root/asana_quality_storage\",\n        \"canonicalQualificationFile\": null,\n        \"freshness\": \"Historical only; the unchanged fresh() and check() predicates must pass again immediately before any future unlink.\"\n      }\n    },\n    {\n      \"path\": \"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-full-object-repair-01/CANONICAL-LOCAL338.pack\",\n      \"sha256\": \"3f2ed758d99788b52f6031cb9a12662e9b0c1b119ca47e9eeb639a7cd0409e49\",\n      \"bytes\": 9695631,\n      \"device\": 2049,\n      \"inode\": 8763540,\n      \"uid\": 999,\n      \"gid\": 1003,\n      \"mode\": \"0o644\",\n      \"nlink\": 1,\n      \"mtimeNS\": \"1797011036875266448\",\n      \"allocatedBytes\": 9703424,\n      \"observedAtUTC\": \"2026-12-12T12:42:00.146082Z\",\n      \"relativePath\": \"stable-release-1102-full-object-repair-01/CANONICAL-LOCAL338.pack\",\n      \"metadataProvenance\": {\n        \"kind\": \"RETAINED_OBSERVATION_REPORTED_BY_ORIGINAL_OWNER\",\n        \"owner\": \"/root/asana_quality_storage\",\n        \"canonicalQualificationFile\": null,\n        \"freshness\": \"Historical only; the unchanged fresh() and check() predicates must pass again immediately before any future unlink.\"\n      }\n    }\n  ],\n  \"historicalLogicalBytes\": 25141967,\n  \"historicalAllocatedMetadataBytes\": 25157632,\n  \"currentEligibility\": false,\n  \"measuredReclaimBytes\": null,\n  \"executionOutcome\": null,\n  \"preservationContract\": {\n    \"workerStatus\": \"VERIFIED_TWO_ORIGINAL_CONTAINERS_AND_FRESH_RESTORES\",\n    \"sourcesUnchanged\": true,\n    \"expectedArchiveObjectCount\": 2,\n    \"requiredPutStatus\": \"VERIFIED_OFFLOAD_OK\",\n    \"requiredGetStatus\": \"VERIFIED_RESTORE_OK\",\n    \"localDeleted\": false,\n    \"freshDistinctRestores\": true,\n    \"independentPhysicalOutcome\": \"FULL_RECORDED_WORKER_RETURN\",\n    \"aggregateOutcome\": \"FULL_RECORDED_CHILD_RETURN_PENDING_PROVIDER\",\n    \"genuineProviderNaturalExit\": 0,\n    \"allFourCompleteReceiptsRequireDurableGitHubReadback\": true\n  },\n  \"executionRules\": [\n    \"The prepared plan deliberately blocks execution. Root must separately grant these exact two paths only after accepting both complete original Mac counterparts, verified encrypted PUT and fresh GET, exact SHA/length and all genuine physical/provider closures.\",\n    \"Bind exact original receipt bytes and their immutable GitHub readbacks; no planned Mac path or source-only status constitutes an actual.\",\n    \"Read back the committed fully bound plan under the original 65537-byte fixed-read/8-second limits; retain the original total40-second stop. No cap or stage-floor relaxation.\",\n    \"Keep every parent and file no-follow check; require the exact historical metadata, full FD hash, nlink1, and stable before/after identity.\",\n    \"Retain complete process-FD, mappings and exact-path command-reference censuses; any unknown, held, changed, missing or aliased target refuses.\",\n    \"Unlink only the exact leaf through its verified parent descriptor, fsync that parent, observe absence and post-censuses, and report actual free space without exclusive reclaim attribution.\",\n    \"Publish the actual complete provider response and terminal result durably before claiming completion; no automatic successor or retry.\"\n  ],\n  \"originalStageFloorsUnchanged\": true,\n  \"archiveSourceProvenance\": {\n    \"outputSchemaReadFromCommit\": \"ced41bada5b1bcdf1dba9b18d586433ec4950d5d\",\n    \"path\": \"Documentation/QA/GCP-Cold-Packs-Offload-20261212-3ffe18bd\",\n    \"status\": \"SOURCE_SCHEMA_ONLY_NO_ACTUAL\",\n    \"futureExecutedSourceCommit\": null,\n    \"qualification\": \"These are source schema references only. The actual executed archive source, counterpart identities and all payload/provider/physical evidence must be bound by Root from completed original receipts.\",\n    \"finalOperationalCommitReportedByOwner\": \"33f034bb633de542fd8501464c1692bb6718dde2\",\n    \"schemaEquivalenceReportedBy\": \"/root/asana_quality_storage: output schemas unchanged; only supervisor persistence catches and binder pin changed.\"\n  }\n}\n"
PLAN_URL="https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/c1634dd8022c15e64930110be6f2ab547a2a0c4e/Documentation/QA/GCP-Exact-Two-Pack-Retirement-20261212-3ffe18bd/PLAN.prepared.json"
EXPECTED_BLOB="c25eb06538e1f9fdabfedd147c237495f55a5dd4"
START=time.monotonic();STOP=START+40
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
result={'schema':'NotebookExactGCPEncryptedPackRetirementActual.v1','owner':'/root/native_quality','startedAtUTC':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'childrenCreated':0,'outcome':'REFUSED','files':[],'macCalls':0,'directoriesRemoved':0,'automaticRetry':False,'automaticSuccessor':False,'planCommit':"c1634dd8022c15e64930110be6f2ab547a2a0c4e",'planURL':PLAN_URL,'planBlob':EXPECTED_BLOB,'durableFollowupRequired':True}
ROOT='/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd'
def bounded():
 if time.monotonic()>=STOP:raise TimeoutError('Bounded exact-file retirement deadline')
def diskfree():
 s=os.statvfs(ROOT);return s.f_bavail*s.f_frsize
def ident(s):return {'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'allocatedBytes':s.st_blocks*512,'nlink':s.st_nlink,'uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode)),'mtimeNS':str(s.st_mtime_ns),'ctimeNS':str(s.st_ctime_ns),'regular':stat.S_ISREG(s.st_mode)}
def check(s,row):
 v=ident(s);assert v['regular'],'Not a regular file'
 for k in ('device','inode','bytes','allocatedBytes','nlink','uid','gid','mode','mtimeNS'):assert v[k]==row[k],('Changed target metadata',row['path'],k,v[k],row[k])
 assert v['nlink']==1
 return v
def parentfd(path):
 q=pathlib.PurePosixPath(path);assert q.is_absolute() and '..' not in q.parts
 fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  for part in q.parts[1:-1]:
   nf=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=nf
  return fd,q.name
 except BaseException:os.close(fd);raise
def fresh(row,pfd,name):
 bounded();leaf=os.stat(name,dir_fd=pfd,follow_symlinks=False);check(leaf,row)
 fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=pfd)
 try:
  before=os.fstat(fd);check(before,row);assert ident(before)==ident(leaf)
  h=hashlib.sha256();n=0
  while True:
   b=os.read(fd,65536)
   if not b:break
   n+=len(b);assert n<=row['bytes'];h.update(b);bounded()
  after=os.fstat(fd);assert ident(after)==ident(before);assert n==row['bytes'] and h.hexdigest()==row['sha256'],'Content changed'
 finally:os.close(fd)
 current=os.stat(name,dir_fd=pfd,follow_symlinks=False);assert ident(current)==ident(before)
 return ident(current)
def census(rows):
 bounded();t={(r['device'],r['inode']):r['path'] for r in rows};pats=[r['path'].encode() for r in rows];matches=[];errors=[];counts={'pids':0,'fds':0,'mappings':0};gone=0;cs=time.monotonic()
 for pd in os.scandir('/proc'):
  if not pd.name.isdigit():continue
  bounded();counts['pids']+=1;assert counts['pids']<=20000 and time.monotonic()-cs<6
  try:
   for fe in os.scandir(pd.path+'/fd'):
    counts['fds']+=1;assert counts['fds']<=250000
    try:
     s=os.stat(fe.path)
     if (s.st_dev,s.st_ino) in t:matches.append({'pid':int(pd.name),'kind':'fd','target':t[(s.st_dev,s.st_ino)]})
    except (FileNotFoundError,ProcessLookupError):gone+=1
    except Exception as ex:errors.append({'pid':int(pd.name),'kind':'fd','error':type(ex).__name__})
   with open(pd.path+'/maps','rb') as f:b=f.read(2097153)
   assert len(b)<=2097152
   for line in b.splitlines():
    v=line.split(None,5)
    if len(v)<5:continue
    d=v[3].split(b':');key=(os.makedev(int(d[0],16),int(d[1],16)),int(v[4]));counts['mappings']+=1
    if key in t:matches.append({'pid':int(pd.name),'kind':'mapping','target':t[key]})
   with open(pd.path+'/cmdline','rb') as f:b=f.read(65537)
   assert len(b)<=65536
   for path in pats:
    if path in b:matches.append({'pid':int(pd.name),'kind':'exactPathCommandReference','target':path.decode()})
  except (FileNotFoundError,ProcessLookupError):gone+=1
  except Exception as ex:errors.append({'pid':int(pd.name),'kind':'process','error':type(ex).__name__+': '+str(ex)[:120]})
 return {'atUTC':now(),'counts':counts,'goneDuringScan':gone,'matches':matches,'errors':errors,'complete':not errors,'seconds':time.monotonic()-cs}
EXACT_TARGETS=[["/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/release-candidate-2026121101/CANDIDATE-MISSING-OBJECTS.pack","cb0baecb569241bff1c42b32f9bce697f115b717f950e57af9c6ba1ea8ecdbbc",15446336],["/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-full-object-repair-01/CANONICAL-LOCAL338.pack","3f2ed758d99788b52f6031cb9a12662e9b0c1b119ca47e9eeb639a7cd0409e49",9695631]]
def archive_check(plan,rows):
 a=plan['executionAuthorization'];assert isinstance(a,dict),'No Root execution authority'
 assert a['authority']=='/root' and a['granted'] is True and a['afterCompleteArchiveAcceptance'] is True
 assert isinstance(a['reference'],str) and a['reference'] and a['exactPaths']==[r['path'] for r in rows]
 assert a['noCurrentOrPlannedExactPathConsumer'] is True
 accept=plan['archiveAcceptance'];assert isinstance(accept,dict) and accept['acceptedBy']=='/root' and accept['completeOriginalContainersAndAllClosuresAccepted'] is True
 assert isinstance(accept['reference'],str) and accept['reference']
 proofs=plan['archiveProofs'];roles=('workerResult','macPhysical','aggregateClosure','providerTerminal');assert set(proofs)==set(roles)
 docs={}
 for role in roles:
  bounded();p=proofs[role];assert isinstance(p,dict),'Unbound original archive receipt: '+role
  raw=p['rawJSON'].encode('utf-8');assert len(raw)==p['bytes'] and hashlib.sha256(raw).hexdigest()==p['sha256']
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==p['gitBlob']
  parts=p['githubURL'].split('/');assert parts[:5]==['https:','','raw.githubusercontent.com','davidpovarsky','notebook-hebrew'] and len(parts)>6
  assert len(parts[5])==40 and all(c in '0123456789abcdef' for c in parts[5]) and all(x not in ('','..','.') for x in parts[6:])
  assert p['readbackHTTPStatus']==200 and p['readbackSHA256']==p['sha256'] and p['readbackBytes']==p['bytes']
  docs[role]=json.loads(raw)
 w=docs['workerResult'];p=docs['macPhysical'];c=docs['aggregateClosure'];v=docs['providerTerminal']
 assert w['status']=='VERIFIED_TWO_ORIGINAL_CONTAINERS_AND_FRESH_RESTORES' and w['sourcesUnchanged'] is True and w['withinOriginalWork'] is True
 assert w['sourceObjectsDeleted'] is False and w['GCPSourceDeleted'] is False and w['operationLockReleased'] is True and 'error' not in w and 'sourceAfterError' not in w
 objects=w['archiveObjects'];assert len(objects)==2 and len({(x['source']['sha256'],x['source']['bytes']) for x in objects})==2
 assert w['sourceAfter']==[x['source'] for x in objects]
 accepted={}
 for row in rows:
  matches=[x for x in objects if x['source']['sha256']==row['sha256'] and x['source']['bytes']==row['bytes']];assert len(matches)==1
  x=matches[0];s=x['source'];put=x['put'];get=x['get'];restored=x['restored']
  assert x['freshDistinctRestoreVerified'] is True and s['nlink']==restored['nlink']==1
  assert s['path']!=restored['path'] and (s['device'],s['inode'])!=(restored['device'],restored['inode'])
  assert put['status']=='VERIFIED_OFFLOAD_OK' and put['source']==s['path'] and put['local_deleted'] is False
  assert isinstance(put['remote'],str) and put['remote'].startswith('dev_archive_crypt:evidence/')
  assert get['status']=='VERIFIED_RESTORE_OK' and get['remote']==put['remote'] and get['destination']==restored['path']
  assert all(z['sha256']==row['sha256'] and z['bytes']==row['bytes'] for z in (put,get,restored))
  accepted[row['path']]={'encryptedObject':put['remote'],'qualifiedMacCounterpart':s,'verifiedFreshRestore':restored}
 assert p['outcome']=='FULL_RECORDED_WORKER_RETURN' and p['payloadAcceptance'] is True and p['operationLockFree'] is True and p['withinOriginalWholeDeadline'] is True and 'error' not in p
 assert p['workerResultSHA256']==proofs['workerResult']['sha256'] and p['sourceObservations']==w['sourceAfter'] and p['restores']==[x['restored'] for x in objects]
 assert p['phaseIntents']==['archive-status','put-1','get-1','put-2','get-2']
 assert len(p['observations'])==2 and all(x['remainingRecordedOwnedRows']==[] for x in p['observations'])
 assert c['outcome']=='FULL_RECORDED_CHILD_RETURN_PENDING_PROVIDER' and c['workerNaturalExit']==0 and c['independentPhysicalNaturalExit']==0
 assert c['macPhysicalSHA256']==proofs['macPhysical']['sha256'] and c['withinOriginalWholeDeadline'] is True and c['error'] is None and c['providerNaturalTerminalRequired'] is True
 assert len(c['independentAndWorkerObservations'])==2 and all(x['remainingOwnedRows']==[] for x in c['independentAndWorkerObservations'])
 assert v['ok'] is True and isinstance(v['job'],dict),'Missing original direct-provider job envelope'
 job=v['job']
 assert job['status']=='succeeded' and job['exit_code']==0 and job['error'] is None and job['output_truncated'] is False,'Original archive provider did not return naturally0 with complete output'
 assert all(isinstance(job[k],str) and job[k] for k in ('id','started_at','finished_at')),'Incomplete original provider terminal identity'
 terminal=[]
 for line in job['output'].splitlines():
  try:z=json.loads(line)
  except json.JSONDecodeError:continue
  if isinstance(z,dict) and z.get('phase')=='DIRECT_PROVIDER_TERMINAL':terminal.append(z)
 assert len(terminal)==1 and terminal[0]['status']=='PASS' and terminal[0]['physical']==c and terminal[0]['physicalSHA256']==proofs['aggregateClosure']['sha256']
 return accepted

try:
 raw=EXPECTED_PLAN.encode();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==EXPECTED_BLOB
 req=urllib.request.Request(PLAN_URL,headers={'Accept-Encoding':'identity','User-Agent':'Notebook-exact-duplicate-retirement'})
 with urllib.request.urlopen(req,timeout=8) as f:
  assert f.status==200;readback=f.read(65537)
 assert readback==raw,'Durable public plan readback failed'
 plan=json.loads(raw);rows=plan['files'];assert len(rows)==2 and len({r['path'] for r in rows})==2
 assert [[r['path'],r['sha256'],r['bytes']] for r in rows]==EXACT_TARGETS
 assert plan['mechanism']['sourceCommit']=='925c1c9a34db4705d36c97faaba5013bbfa6c28d'
 assert plan['owner']==result['owner'] and plan['status']=='AUTHORIZED_NOT_EXECUTED'
 for row in rows:assert row['path']==ROOT+'/'+row['relativePath'] and row['nlink']==1
 preserved=archive_check(plan,rows)
 result['archiveCustodyVerifiedFromRootBoundCompleteReceipts']=True
 result['archiveProofSHA256']={k:v['sha256'] for k,v in plan['archiveProofs'].items()}
 result.update(planSHA256=hashlib.sha256(raw).hexdigest(),planReadbackVerified=True,freeBeforeBytes=diskfree(),filesystemDevice=os.stat(ROOT).st_dev)
 print(json.dumps({'phase':'EXACT2_PACK_RETIREMENT_ENTRY','atUTC':now(),'pid':os.getpid(),'pgid':os.getpgrp(),'planSHA256':result['planSHA256'],'freeBeforeBytes':result['freeBeforeBytes']}),flush=True)
 qualified=[]
 for row in rows:
  rec={'path':row['path'],'sha256':row['sha256'],'bytes':row['bytes'],'archiveCustody':preserved[row['path']],'outcome':'REFUSED','unlinkDispatched':False};result['files'].append(rec);fd=None
  try:
   fd,name=parentfd(row['path']);rec['freshBefore']=fresh(row,fd,name);rec['outcome']='QUALIFIED_BEFORE_HANDLES';qualified.append((row,rec))
  except Exception as ex:rec['reason']=type(ex).__name__+': '+str(ex)[:1000]
  finally:
   if fd is not None:os.close(fd)
 ss=[census([r for r,_ in qualified])];time.sleep(.5);ss.append(census([r for r,_ in qualified]));result['preDeletionSamples']=ss
 for row,rec in qualified:
  fd=None
  try:
   assert all(s['complete'] for s in ss),'Incomplete initial handle inventory'
   assert not any(m['target']==row['path'] for s in ss for m in s['matches']),'Target held or referenced'
   bounded();fd,name=parentfd(row['path']);rec['freshImmediatelyBefore']=fresh(row,fd,name)
   h=census([row]);rec['immediateHandleCheck']=h
   assert h['complete'] and not h['matches'],'Held/mapped/referenced or unknown target'
   s=os.stat(name,dir_fd=fd,follow_symlinks=False);assert ident(s)==rec['freshImmediatelyBefore'],'Changed after handle check'
   bounded();rec['unlinkDispatched']=True;rec['unlinkAtUTC']=now();os.unlink(name,dir_fd=fd);rec['unlinkReturned']=True;rec['outcome']='REMOVED'
   os.fsync(fd);rec['parentDirectoryFsyncReturned']=True
   try:os.stat(name,dir_fd=fd,follow_symlinks=False)
   except FileNotFoundError:rec['absentAfter']=True
   else:raise RuntimeError('Target path exists after unlink')
   print(json.dumps({'phase':'EXACT_FILE_REMOVED','path':row['path'],'sha256':row['sha256'],'atUTC':now()}),flush=True)
  except Exception as ex:
   rec['outcome']='REMOVED_WITH_DURABILITY_OR_RECONCILIATION_ERROR' if rec.get('unlinkReturned') else 'REFUSED'
   rec['reason']=type(ex).__name__+': '+str(ex)[:1000]
  finally:
   if fd is not None:os.close(fd)
 result['postDeletionSamples']=[census(rows)];time.sleep(.5);result['postDeletionSamples'].append(census(rows))
 removed=[r for r in result['files'] if r.get('unlinkReturned')];result['removedCount']=len(removed);result['refusedCount']=sum(not r.get('unlinkReturned',False) for r in result['files']);result['removedAllocatedMetadataBytes']=sum(r['freshImmediatelyBefore']['allocatedBytes'] for r in removed)
 result['outcome']='COMPLETE_EXACT2_PACK_RETIREMENT' if len(removed)==2 and all(r['outcome']=='REMOVED' and r.get('absentAfter') and r.get('parentDirectoryFsyncReturned') for r in removed) and all(s['complete'] and not s['matches'] for s in result['postDeletionSamples']) else ('PARTIAL_OR_REFUSED' if removed else 'REFUSED')
except BaseException as ex:result['error']=type(ex).__name__+': '+str(ex)[:1500]
finally:
 try:result['freeAfterBytes']=diskfree()
 except Exception as ex:result['freeAfterObservationError']=type(ex).__name__
 result.update(endedAtUTC=now(),elapsedSeconds=time.monotonic()-START,allOpenedFileAndDirectoryFDsClosed=True,volumeChangeIsNotExclusiveReclaim=True,noSourceOrDirectoryMutation=True,providerNaturalTerminalStillRequired=True)
 if 'freeBeforeBytes' in result and 'freeAfterBytes' in result:result['observedFreeDeltaBytes']=result['freeAfterBytes']-result['freeBeforeBytes']
 print(json.dumps({'phase':'EXACT2_PACK_RETIREMENT_TERMINAL','result':result},sort_keys=True,separators=(',',':')),flush=True)
