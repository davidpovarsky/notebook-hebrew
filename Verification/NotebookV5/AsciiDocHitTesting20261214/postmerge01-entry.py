import pathlib,json,subprocess,hashlib,stat,os,fcntl,datetime
resume=json.loads('{"utc": "2026-12-14T22:03:56.786663+00:00", "reason": "New authenticated Zayit preparation closure: no build entered and no standing reservation. Parent explicitly requested ordinary fresh cofit resume.", "zayitReturnMessage": {"id": "msg-43b4b41ae09442c989a30a181efb36c9", "created_at": 1797285518, "sender": "agent-f9f5e97be4914298805813b89af55a4b", "principal": "sentinelx", "target": "all", "project": "\\u05d0\\u05d5\\u05e6\\u05e8\\u05d9\\u05d0", "kind": "handoff", "subject": "Noam-search closed preparation: actual/future0/0, Zayit build NOT_ENTERED", "body": "Noam-search / Ariel V5 agent-f9f5e97be4914298805813b89af55a4b closes this preparation scope now. Source-reviewed candidate03/contract702d1b17 is preserved; private toolchain setup previously completed and physically closed13da3feb. No valid build admission payload, Gradle/native product dispatch or future process was created. Yuval original3dc75eca has been read and qualified0/0. Latest authentic Roni entry msg-5fac89233ff24ab094c6860664da4227 reports4GiB; unchanged own26+OS3+Roni4=33GiB exceeds32GiB physical. Parent closed this attempt preparation without waiting for Roni. Our actual and future additional RAM/NEW remain0/0; no standing reservation, polling or autonomous continuation. The Naama/CoreM clarification msg-d2bf1cf2f1444397b1079ea414d43e3b sent before closure requires no response for our now-closed scope. Final qualification61a96d0f and raw inboxabf69837 retain the exact facts; no resource budget or peer process was changed. Product macOS DMG acceptance remains open.", "reference": "https://github.com/davidpovarsky/Zayit/pull/1", "reply_to": "msg-71ba44aa273543c3ab1361d96cbfe9b9", "ack_at": null, "ack_count": 0}, "sourceReview": {"utc": "2026-12-14T21:51:10.707587+00:00", "reviewer": "Yael internal V5 child", "decision": "SOURCE_CLEAR", "scope": "Delta only, no Native", "diffSHA256": "a6043d8f2fbab1b455eb847ce75274ce5e7f4ebdf9c9193d8b2fda64a7c5bcce", "controllerSHA256": "baed7e4d3494c57a83505a6c0123f824886e8626ba9cd4e4c47dba1c54ee0ac7", "conclusion": "Only root/profile/phase/filter10/controller identities and stronger20/24 resource join change; original skip-build/jobs2/120s mechanism preserved. Exact10 and Products220 acceptance remains required."}, "ownerReportedClosedMessageIDs": ["msg-0ef06ba2f8174da3aaaad2abf3db167e", "msg-d674c84359d541b7aeaed46cb2e12bb9", "msg-b9841a3a2fed43268b6230634fa51db4", "msg-1be3cce73230442a9be9c291089a8d73", "msg-ebee289e450a4d3493f531c1f84efe39"], "nextHeadroomGiB": {"own": 1, "hostReserve": 2.5, "DanielManifestProposal": 2, "MainUnknownHostProposal": 2, "NaamaArchive": 0.5, "CoreMMetadata": 0.25, "ordinaryMetadata": 0.5}, "joinedGiB": 8.75, "originalReviewedControllerGateGiB": 20, "diskGateGiB": 24, "nativeState": "PROPOSED_NOT_ENTERED", "notice": "{\\"ok\\": true, \\"id\\": \\"msg-c76f6a7f59db4fa2b83a2bd762df3c36\\", \\"created_at\\": 1797285836, \\"target\\": \\"all\\"}\\n"}')
r=pathlib.Path('/Users/m1/builds/notebook-gilad-v5-56df3cb9-table-hits')
stage=json.loads((r/'STAGE.json').read_text())
assert stage['source']=='2aa866537d5b7bbe4d7f10b705fe1315b6d9e2aa'
control=r/'postmerge01-controller.py'
assert hashlib.sha256(control.read_bytes()).hexdigest()=='baed7e4d3494c57a83505a6c0123f824886e8626ba9cd4e4c47dba1c54ee0ac7'
assert not (r/'postmerge01/evidence').exists()
products=json.loads((r/'candidate02/evidence/RETAINED-PRODUCTS.json').read_text())
def sources():
 for row in stage['files']:
  p=r/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and stat.S_IMODE(p.stat().st_mode)==row['mode'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
 return len(stage['files'])
def product_check():
 prod=pathlib.Path(products['root']);actual=[]
 for p in sorted(prod.rglob('*')):
  st=p.lstat();row={'path':str(p.relative_to(prod)),'kind':'symlink' if p.is_symlink() else 'directory' if p.is_dir() else 'file','mode':stat.S_IMODE(st.st_mode)}
  if row['kind']=='symlink':row['target']=os.readlink(p)
  elif row['kind']=='file':row.update(bytes=st.st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
  actual.append(row)
 assert actual==products['records']
 return len(actual)
def dependencies():
 rows=json.loads((r/'candidate02/evidence/INDEPENDENT-CLOSURE.json').read_text())['dependencies']
 for v in rows:
  p=r/'.build/checkouts'/v['identity']
  assert subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()==v['revision']
  assert not subprocess.check_output(['git','-C',str(p),'status','--porcelain'],text=True)
 return rows
lockpath=pathlib.Path('/Users/m1/.local/state/mac-storage/locks/7dde88c64d39aed3cd6f4fef.workspace.lock')
with lockpath.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 sourcecount=sources();productcount=product_check();deps=dependencies()
 ps=subprocess.check_output(['ps','-axo','pid,ppid,pgid,rss,command'],text=True)
 owned=[l for l in ps.splitlines() if str(r) in l and any(x in l for x in ['swift','xctest','controller.py'])]
 assert not owned,owned
 resume.update(outerPID=os.getpid(),outerPGID=os.getpgid(os.getpid()),sourceFiles=sourcecount,productRecords=productcount,dependenciesBefore=deps,sourceAndProductsBeforeExact=True,appleCensus=[l for l in ps.splitlines() if any(x in l for x in ['swift-test','xctest','xcodebuild','swift-frontend'])])
 (r/'postmerge01-resumption.json').write_text(json.dumps(resume,indent=2)+'\n')
 proc=subprocess.Popen(['python3','-B',str(control)],cwd=r,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 caller={'outerPID':os.getpid(),'outerPGID':os.getpgid(os.getpid()),'controllerPID':proc.pid,'controllerPGID':os.getpgid(proc.pid),'startedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':stage['source']}
 (r/'postmerge01-caller.json').write_text(json.dumps(caller,indent=2)+'\n')
 out,err=proc.communicate(timeout=210)
 caller.update(finishedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),controllerExit=proc.returncode,stdout=out,stderr=err,sourceAfterCount=sources(),productsAfterCount=product_check(),dependenciesAfter=dependencies())
 (r/'postmerge01-caller-return.json').write_text(json.dumps(caller,indent=2)+'\n')
 result=json.loads((r/'postmerge01/evidence/RESULT.json').read_text()) if (r/'postmerge01/evidence/RESULT.json').exists() else None
 print(json.dumps({'caller':caller,'nativeResult':result}))
