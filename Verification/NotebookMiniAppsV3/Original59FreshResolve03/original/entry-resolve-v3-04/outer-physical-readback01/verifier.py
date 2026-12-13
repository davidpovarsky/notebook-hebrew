from pathlib import Path
import json,os,sys,hashlib,datetime,subprocess,time,importlib.util
sys.dont_write_bytecode=True
H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6')
E=H/'entry-resolve-v3-04';EV=H/'original59-resolve-03';C=H/'control/run_union10_native_host.no-maintenance-v3.py'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
assert sha(C)=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026'
assert sha(E/'ENTRY-CONTROLLER.py')=='f3cd3ea33f1419a4a15dd0a51b9a27fa6e6c693d09c593ff53ed2700b45f9097'
assert sha(EV/'RESULT.json')=='e67c688314f5614e291eb762bb443abaa714966d089557350e4befdb9cdf40cc'
assert sha(EV/'PHYSICAL-CLOSURE.json')=='50fd63812218526cd6065673c54344756f84d1212fa9227c6cc5f7852c10021c'
result=json.loads((EV/'RESULT.json').read_text());closed=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text());outer=json.loads((E/'ENTRY-RESULT.json').read_text())
assert result['state']=='RESOLVED' and result['resolvedDependencies']==20 and result.get('error') is None
assert closed['state']=='PHYSICALLY_CLOSED' and closed['nextPhaseEligible'] is True and closed['originalWholeSatisfied'] is True
assert closed['sourceAndProductsReverified'] is True and closed['normalOwnLocksFree'] is True and closed['allOriginalRecordedChildrenClosed'] is True
assert closed['resultSHA256']==sha(EV/'RESULT.json')
assert outer['state']=='COMPLETE' and outer['nextPhaseEligible'] is True and outer['originalResultSHA256']==sha(EV/'RESULT.json')
assert len(outer['commands'])==2 and all(c['exitCode']==0 and c['closure']['childReaped'] and c['closure']['ownedGroupClosed'] for c in outer['commands'])
provided=json.loads("{\"ok\":true,\"job\":{\"id\":\"job_f862201c80b4\",\"type\":\"job_result\",\"source\":\"script_run@host_a7a5c99a2800101b\",\"severity\":\"info\",\"tool\":\"script_run\",\"host\":\"host_a7a5c99a2800101b\",\"status\":\"succeeded\",\"exit_code\":0,\"created_at\":1797202353.513152,\"started_at\":\"2026-12-13T22:52:33.563349+00:00\",\"finished_at\":\"2026-12-13T22:55:24.756086+00:00\",\"duration_s\":171.19,\"error\":null,\"output_truncated\":false,\"timeout_s\":420,\"read\":false,\"notified\":{\"telegram\":null,\"resend\":null},\"notify_spec\":{},\"output\":\"{\\\"at\\\": \\\"2026-12-13T22:52:34.149677+00:00\\\", \\\"state\\\": \\\"EXACT_ORIGINAL_ENTRY_EXEC_INTENT\\\", \\\"pid\\\": 87236, \\\"pgid\\\": 87236, \\\"precheckPath\\\": \\\"/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6/entry-resolve-v3-04-preflight01\\\", \\\"precheckSHA256\\\": \\\"05ebf4d3c5503b51ad2158ee8b33e3e493e5f5b790317d663d88ae3cb3cb4868\\\", \\\"entrySHA256\\\": \\\"f3cd3ea33f1419a4a15dd0a51b9a27fa6e6c693d09c593ff53ed2700b45f9097\\\", \\\"resourceMinimum\\\": {\\\"RAMGiB\\\": 6.5, \\\"NEWGiB\\\": 11.5, \\\"ownRAMGiB\\\": 1, \\\"ownNEWGiB\\\": 4, \\\"OS_RAM_GiB\\\": 2.5, \\\"OS_NEW_GiB\\\": 4, \\\"ordinaryRAMGiB\\\": 0.5, \\\"ordinaryNEWGiB\\\": 0.5, \\\"heldSQC_RAM_GiB\\\": 2.5, \\\"heldSQC_NEW_GiB\\\": 3}, \\\"native\\\": \\\"NOT_RUN\\\", \\\"actualResolveEntry\\\": \\\"Original controller ENTRY receipt still required\\\"}\\n{\\\"state\\\": \\\"COMPLETE\\\", \\\"at\\\": \\\"2026-12-13T22:52:34.336399+00:00\\\", \\\"phase\\\": \\\"resolve\\\", \\\"native\\\": false, \\\"build\\\": false, \\\"ownRAMGiB\\\": 1, \\\"ownNEWGiB\\\": 4, \\\"commands\\\": [{\\\"phase\\\": \\\"original-submit-gui\\\", \\\"exitCode\\\": 0, \\\"closure\\\": {\\\"at\\\": \\\"2026-12-13T22:52:34.402546+00:00\\\", \\\"phase\\\": \\\"original-submit-gui\\\", \\\"identity\\\": {\\\"pid\\\": 87261, \\\"ppid\\\": 87236, \\\"pgid\\\": 87261, \\\"birth\\\": [1797202354, 336730]}, \\\"pid\\\": 87261, \\\"returncode\\\": 0, \\\"timedOut\\\": false, \\\"childReaped\\\": true, \\\"cleanupActions\\\": [], \\\"seconds\\\": 0.06601837498601526, \\\"globalPhysicalClosure\\\": \\\"NOT_CLAIMED; root verifies the host\\\", \\\"ownedGroupStillExists\\\": false, \\\"leaderIdentityAfter\\\": null, \\\"ownedGroupClosed\\\": true, \\\"logSHA256\\\": \\\"70889d2530969f76566eae0993d1d359155e25ac5a1d50f7d192d12715d39887\\\"}}, {\\\"phase\\\": \\\"original-independent-close\\\", \\\"exitCode\\\": 0, \\\"closure\\\": {\\\"at\\\": \\\"2026-12-13T22:55:24.731433+00:00\\\", \\\"phase\\\": \\\"original-independent-close\\\", \\\"identity\\\": {\\\"pid\\\": 88472, \\\"ppid\\\": 87236, \\\"pgid\\\": 88472, \\\"birth\\\": [1797202521, 628031]}, \\\"pid\\\": 88472, \\\"returncode\\\": 0, \\\"timedOut\\\": false, \\\"childReaped\\\": true, \\\"cleanupActions\\\": [], \\\"seconds\\\": 3.1042982499930076, \\\"globalPhysicalClosure\\\": \\\"NOT_CLAIMED; root verifies the host\\\", \\\"ownedGroupStillExists\\\": false, \\\"leaderIdentityAfter\\\": null, \\\"ownedGroupClosed\\\": true, \\\"logSHA256\\\": \\\"5906b4abd834fc302f3b53a1596cbcf1d9da0ee34e61827e2fba4e111850c771\\\"}}], \\\"guiLabel\\\": \\\"com.notebook.qa.1e6.original13dc-resolve-v3-04\\\", \\\"admissionSHA256\\\": \\\"0f8363de2b7a960475eb4f136c237515a36cc5fe47fa32c22b361bfb5dec9d3c\\\", \\\"wholeDeadlineSeconds\\\": 360, \\\"originalResult\\\": \\\"RESOLVED\\\", \\\"originalError\\\": null, \\\"originalResultSHA256\\\": \\\"e67c688314f5614e291eb762bb443abaa714966d089557350e4befdb9cdf40cc\\\", \\\"physicalState\\\": \\\"PHYSICALLY_CLOSED\\\", \\\"physicalSHA256\\\": \\\"50fd63812218526cd6065673c54344756f84d1212fa9227c6cc5f7852c10021c\\\", \\\"nextPhaseEligible\\\": true, \\\"resolvedDependencies\\\": 20, \\\"finishedAt\\\": \\\"2026-12-13T22:55:24.737778+00:00\\\", \\\"elapsedSeconds\\\": 170.40234199998667}\"}}")
job=provided['job'];assert job['id']=='job_f862201c80b4' and job['status']=='succeeded' and job['exit_code']==0
assert job['finished_at']>outer['finishedAt']
O=E/'OUTER-PHYSICAL-READBACK.json';assert not O.exists()
D=E/'outer-physical-readback01';assert not D.exists();D.mkdir(mode=0o700)
(D/'verifier.py').write_bytes(Path(__file__).read_bytes())
(D/'PROVIDER-RESULT.original.json').write_text(json.dumps(provided,ensure_ascii=False,indent=2)+'\n')
sp=importlib.util.spec_from_file_location('original_custody_outer_verify03',C);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
records={}
for parent in [E,EV]:
 for p in [parent/'CONTROLLER-IDENTITY.json',*sorted(parent.glob('PROCESS-*.json'))]:
  if not p.is_file():continue
  value=json.loads(p.read_text());ident=value.get('identity',value)
  assert all(k in ident for k in ['pid','pgid','birth'])
  key=(ident['pid'],ident['pgid'],tuple(ident['birth']))
  if key not in records:records[key]={'identity':ident,'path':str(p),'sha256':sha(p)}
known=list(records.values());assert any(v['identity']['pid']==87236 for v in known) and any(v['identity']['pid']==87263 for v in known)
groups=sorted(set(v['identity']['pgid'] for v in known))
samples=[]
for number in range(2):
 rows=[{'expected':v['identity'],'actual':m.process_identity(v['identity']['pid'])} for v in known]
 gs={}
 for pg in groups:
  q=subprocess.run(['/bin/ps','-g',str(pg),'-o','pid=,ppid=,pgid=,uid=,comm='],text=True,capture_output=True,timeout=5)
  assert q.returncode in [0,1] and not q.stderr
  gs[str(pg)]={'exit':q.returncode,'raw':q.stdout}
 sample={'at':now(),'sample':number+1,'identities':rows,'groups':gs}
 samples.append(sample)
 (D/('OBSERVATION-%d.json'%(number+1))).write_text(json.dumps(sample,ensure_ascii=False,indent=2)+'\n')
 assert all(row['actual'] is None for row in rows) and all(not g['raw'].strip() for g in gs.values()),'Original owned scope not fully absent; no signals or return claim'
 if number==0:time.sleep(.2)
pins=H/'original59-resolve-03-custody-markers/PINS.json';pinv=json.loads(pins.read_text())
assert sha(pins)=='86163e17c1ee3b11db01077fdc44582044a7dea24b3e6a9e430e51d4f0240766'
assert pinv['originalProcessRecord']['identity']['pid']==pinv['actualLease']['pid']==87292
assert pinv['originalProcessRecord']['command'][2]==str(H/'control/managed-storage-no-maintenance13dc/mac_storage_no_maintenance.py')
assert all(sha(r['path'])==r['sha256'] for r in pinv['markers'])
out={'schema':1,'at':now(),'state':'PHYSICALLY_CLOSED','scope':'Original fresh Native59 resolve03 outer, worker and all recorded phase children; no global host closure claim','naturalExitCode':job['exit_code'],'providerJob':job['id'],'providerFinished':job['finished_at'],'sourceEntrySHA256':sha(E/'ENTRY-CONTROLLER.py'),'controllerSHA256':sha(C),'sourceResultSHA256':sha(EV/'RESULT.json'),'sourceClosureSHA256':sha(EV/'PHYSICAL-CLOSURE.json'),'outerResultSHA256':sha(E/'ENTRY-RESULT.json'),'originalWholeSatisfied':closed['originalWholeSatisfied'],'nextPhaseEligible':closed['nextPhaseEligible'],'knownControllersAndChildrenAbsentTwice':True,'recordedIdentities':known,'observations':[{'at':s['at'],'sample':s['sample'],'identityCount':len(s['identities']),'groupCount':len(s['groups']),'presentIdentities':[],'presentGroups':[]} for s in samples],'actualRawObservationFiles':[{'path':str(D/('OBSERVATION-%d.json'%n)),'sha256':sha(D/('OBSERVATION-%d.json'%n))} for n in [1,2]],'ownFutureRAMGiB':0,'ownFutureNewGiB':0,'signalsSent':[],'ownLocksFreeVerifiedByOriginalCloser':True,'cachePins':pinv['markers'],'cachePinReceiptSHA256':sha(pins),'sourceAndProductsReverifiedByOriginalCloser':True,'resolvedDependencies':20,'retainedCacheOrSourceDeleted':False,'buildOrNativeAcceptance':'NOT_RUN','verifierPID':os.getpid(),'verifierSourceSHA256':sha(D/'verifier.py')}
b=(json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode();O.write_bytes(b)
print(json.dumps({'at':out['at'],'state':out['state'],'path':str(O),'sha256':sha(O),'bytes':len(b),'knownIdentities':len(known),'groups':len(groups),'observations':out['observations'],'ownFutureRAMGiB':0,'ownFutureNewGiB':0,'sourceResultSHA256':out['sourceResultSHA256'],'sourceClosureSHA256':out['sourceClosureSHA256'],'originalResolve':next((p for p in result.get('phases',[]) if p.get('phase')=='resolve'),None),'resolvedLockSHA256':result.get('resolvedLockSHA256'),'workspaceStateSHA256':result.get('workspaceStateSHA256'),'sourceAndProductsReverified':closed['sourceAndProductsReverified'],'originalWholeSatisfied':closed['originalWholeSatisfied'],'nextPhaseEligible':closed['nextPhaseEligible']},ensure_ascii=False))
