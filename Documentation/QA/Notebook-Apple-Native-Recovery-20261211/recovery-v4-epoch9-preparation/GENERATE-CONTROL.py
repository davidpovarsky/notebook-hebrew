import pathlib,json,plistlib,uuid,copy,hashlib,subprocess,os,datetime,time,signal
BASE=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes')
D=BASE/'same-session-recovery04-preparation'
assert not D.exists();D.mkdir();os.chown(D,999,999)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v):
 p=D/n
 b=v if isinstance(v,bytes) else (v if isinstance(v,str) else json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 with p.open('xb') as f:f.write(b)
 os.chown(p,999,999);return {'path':str(p),'sha256':h(p),'bytes':len(b)}
put('GENERATE-CONTROL.py',pathlib.Path(__file__).read_bytes())
M=BASE/'manual175-nextbatch02'
assert h(M/'MANUAL-175.unsigned.shortcut')=='e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410'
assert h(M/'POST-BATCH-session-v2.json')=='2a7d8846d5789ca97febfce2a08d2a49b23249e8b2db2d32de4fc41fcf3d2406'
assert h(M/'PHYSICAL-CLOSURE.json')=='c7d690350ec810d12187ca7aa9ac4dd3fd2d8dc47280a4b9738596f23a619f1a'
assert h(M/'LOCKED-DURABLE-RECONCILIATION.json')=='714925e17c43ebbda0867898378c1ddd6c72e385196bcd396a04bdc4a1919698'
assert h(M/'OWNED-NATIVE-LIFECYCLE-SELECTION.json')=='08b073946ae9779a78244c6d7bff9613f8f27ecf7c40862781dc874c1dc9264a'
original=plistlib.loads((M/'MANUAL-175.unsigned.shortcut').read_bytes())
session=json.loads((M/'POST-BATCH-session-v2.json').read_text())
assert len(session['committed'])==len(set(session['committed']))==len(session['receipts'])==2
assert session['lastReceiptID']=='5F0CDA06-19AE-4DCD-982E-28183647877F'
assert len(json.loads((M/'LOCKED-DURABLE-RECONCILIATION.json').read_text())['reads'][-1]['destinationInventory'])==5
sid='6D04AF39-6A25-4729-A2F5-E22210403E3D';bid='8D7F6EF1-0DFC-44FD-ABA3-F3330F44AD43'
assert session['sessionID']==sid and session['leaseEpoch']==9 and session['claim']['batchID']==bid
name='Notebook QA edd324e7 recover session6D04 v4'
namespace=uuid.UUID('edd324e7-2d29-453a-8f02-740d0aff92e7')
def uid(label):return str(uuid.uuid5(namespace,'same-session-recovery04:'+label)).upper()
payload={'sessionID':sid,'leaseEpoch':9,'confirmedPreviousRunEnded':True}
payload_text=json.dumps(payload,sort_keys=True,separators=(',',':'))
header={k:copy.deepcopy(v) for k,v in original.items() if k!='WFWorkflowActions'}
header['WFWorkflowName']=name
assert header['WFWorkflowHasShortcutInputVariables'] is False and header['WFWorkflowInputContentItemClasses']==[]
canonical=BASE/'webarchive-bytes-v1/canonical-actions.unsigned.shortcut'
assert h(canonical)=='874cc2153ff3e8afd5d534283de65b86c0f11456416c5896cb6102f7c023288b'
nothing=copy.deepcopy(plistlib.loads(canonical.read_bytes())['WFWorkflowActions'][2])
assert nothing['WFWorkflowActionIdentifier']=='is.workflow.actions.nothing'
nothing['WFWorkflowActionParameters']={'UUID':uid('clear-input')}
resume=copy.deepcopy(original['WFWorkflowActions'][51])
assert resume['WFWorkflowActionParameters']['action']=='prepareSync'
rp=resume['WFWorkflowActionParameters']
rp['UUID']=uid('recover-original-session');rp['action']='resumeSync'
rp['payload']={'Value':{'string':payload_text,'attachmentsByRange':{}},'WFSerializationType':'WFTextTokenString'}
assert resume['WFWorkflowActionIdentifier']=='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0.AppleNotesSyncIntent'
assert rp['AppIntentDescriptor']['BundleIdentifier']=='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
ret={'WFWorkflowActionIdentifier':'is.workflow.actions.output','WFWorkflowActionParameters':{'UUID':uid('return-progress'),'WFOutput':{'Value':{'Type':'ActionOutput','OutputUUID':rp['UUID'],'OutputName':'Recovered original QA session'},'WFSerializationType':'WFTextTokenAttachment'}}}
actions=[nothing,resume,ret]
expected={**header,'WFWorkflowActions':actions}
def native_plist(v):return 'native.plist('+json.dumps(plistlib.dumps(v,fmt=plistlib.FMT_XML,sort_keys=True).decode(),ensure_ascii=False)+')'
source='native.workflow('+native_plist(header)+', exact: true)\n'
for a in actions:source+='native.action('+json.dumps(a['WFWorkflowActionIdentifier'])+', parameters: '+native_plist(a['WFWorkflowActionParameters'])+')\n'
source_info=put('Notebook-QA-edd324e7-recover-session6D04-v4.cherri',source)
put('EXPECTED-GRAPH.json',expected);put('EXACT-CONTROL-PAYLOAD.json',payload)
compiler=pathlib.Path('/mnt/development/projects/evidence/notebook-live-controls-d2f85ca0/tooling-174bd/cherri')
receipt=compiler.parent/'COMPILER-BUILD.json'
assert h(compiler)=='a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7'
assert h(receipt)=='89330a8e39181aa0c7905a66187873facb20fd371a66d85b2712a3b68f90dcdf'
src=D/'Notebook-QA-edd324e7-recover-session6D04-v4.cherri'
out=D/'Notebook-QA-edd324e7-recover-session6D04-v4.unsigned.shortcut'
argv=['sudo','-n','-u','sentinelx',str(compiler),'compile',str(src),'--skip-sign','--output='+str(out),'--no-ansi']
start=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=20)
put('COMPILE.stdout',r.stdout);put('COMPILE.stderr',r.stderr)
assert r.returncode==0,{'exit':r.returncode,'error':r.stderr.decode()[:1024]}
compiled=plistlib.loads(out.read_bytes());assert compiled==expected,'Compiled graph differs from authored exact native graph'
validation=put('COMPILED-GRAPH-VALIDATION.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':argv,'exitCode':r.returncode,'elapsedSeconds':time.monotonic()-start,'compilerSource':'174bddee87313445c3ce16e2e27af696bbe118f5','compilerBinarySHA256':h(compiler),'approvalReceiptSHA256':h(receipt),'compilerRebuilt':False,'source':source_info,'unsignedSHA256':h(out),'unsignedBytes':out.stat().st_size,'actionCount':3,'wholeGraphEqualsAuthored':True,'originalQAActionTemplateFromManual175Index':51,'onlyProductAction':'resumeSync','payload':payload,'externalWorkflowInputClearedByOriginalNothingAction':True,'noNotesOrFileExportOrNestedWorkflowActions':True,'nativeExecution':'NOT_RUN'})
signed=D/'Notebook-QA-edd324e7-recover-session6D04-v4.shortcut';manifest=D/'EXACT-FILE-SIGNING.json'
argv2=['sudo','-n','-u','sentinelx',str(compiler),'sign',str(out),'--output='+str(signed),'--source-file='+str(src),'--compiler-sha=174bddee87313445c3ce16e2e27af696bbe118f5','--manifest-out='+str(manifest),'--hubsign','--share=anyone','--no-ansi']
start=time.monotonic();p=subprocess.Popen(argv2,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed=False
try:so,se=p.communicate(timeout=30)
except subprocess.TimeoutExpired:
 timed=True
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 try:so,se=p.communicate(timeout=.5)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  so,se=p.communicate(timeout=.5)
put('SIGN.stdout',so);put('SIGN.stderr',se)
sign_result={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':argv2,'pid':p.pid,'pgid':p.pid,'exitCode':p.returncode,'timedOut':timed,'elapsedSeconds':time.monotonic()-start,'existingApprovedRoute':'HUBSIGN_REMOTE_SERVICE via exact previously accepted Notebook compiler; synthetic QA control only','sourceSHA256':h(src),'unsignedSHA256':h(out),'signedSHA256':h(signed) if signed.exists() else None,'signedBytes':signed.stat().st_size if signed.exists() else None,'signatureManifestSHA256':h(manifest) if manifest.exists() else None,'verificationQualification':'Header/signing receipt only; native import remains a separate gate','nativeRun':False}
sign_receipt=put('SIGNING-RUN.json',sign_result)
assert p.returncode==0 and not timed,sign_result
assert signed.read_bytes()[:4]==b'AEA1'
plan={'phase':'qa-session6d04-recovery-control-04','status':'SOURCE_COMPILED_SIGNED_NOT_IMPORTED_NOT_RUN','name':name,'nativeUUID':None,'actionCount':3,'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','appSourceSHA':'f0b1de974750e5430bdfc747a3568e60aaba4f57','qaBundleID':'com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','configurationID':'edd324e7-2d29-453a-8f02-740d0aff92e7','controlPayload':payload,'sourceSHA256':h(src),'unsignedSHA256':h(out),'signedSHA256':h(signed),'signatureManifestSHA256':h(manifest),'before':{'sessionFileSHA256':h(M/'POST-BATCH-session-v2.json'),'sessionID':sid,'claimBatchID':bid,'leaseEpoch':9,'batchNumber':6,'status':'exporting','committed':session['committed'],'receipts':session['receipts'],'manifestRevision':session['manifestRevision'],'managedDestinationName':'Apple Notes','direction':'importOnly','batchSize':1,'automatically':False},'requiredBeforeInvocation':['Fresh root resource and foreground admission','Current signed QA app source and current native3-action name/UUID/critical route+payload binding','Prior workflow native completion, physical closure and no live old writer','Existing-lock stable exact epoch9 claim bytes, two committed receipts/state and five previously imported files','Original app config still same managed destination/importOnly/batch1/automaticfalse','No previous invocation intent/output/result for this recovery namespace'],'expectedAfter':{'sessionID':sid,'leaseEpoch':10,'status':'waitingNext','claimAbsent':True,'batchNumber':6,'committed':session['committed'],'receipts':session['receipts'],'manifestAndRevisionExactlyUnchanged':True,'destinationConfigurationExactlyUnchanged':True,'priorFiveFilesAndStateExactlyUnchanged':True,'noNewImportedFilesAndNoNewACKExpected':True,'returnedProgressCanResume':True},'originalSDKRoute':'AppleNotesSyncBridge.perform(.resumeSync) -> AppleNotesSyncService.resumeBatchSyncJSON -> recoverInterruptedBatch -> NotesSyncEngine.recoverInterruptedBatch under original existing lock','controlIsFencedRecoveryNotImport':True,'proposedBounds':{'nativeSeconds':60,'activeSeconds':80,'closureReserveSeconds':40,'wholeSeconds':120,'maxNewDiskBytes':128*1024*1024,'maxRSSBytes':1024*1024*1024,'maxOutputBytes':512*1024},'onTimeout':'Never replay. Physically close and read existing locked session. Epoch10/claim absent can prove applied recovery even if output lost; epoch9/originalclaim proves unapplied. Any other state needs diagnosis. No manual ledger write.','afterReconciliation':'Only a separately admitted one manual175 batch may create the next fenced claim within this same session. No automatic successor.','immutableArtifacts':['shipping Sync172','shipping Resume4','manual175 installed F604','Append67 successful source note','uncertain production outbox17F'],'notes':'Original Resume4 is the production iTorah notification dispatcher; it is not invoked for this QA control.'}
plan_receipt=put('RECOVERY-CONTROL-PLAN.json',plan)
print(json.dumps({'directory':str(D),'source':source_info,'compiledValidation':validation,'signing':sign_receipt,'plan':plan_receipt,'unsignedSHA256':h(out),'signedSHA256':h(signed),'signatureManifestSHA256':h(manifest),'controlPayload':payload,'nativeRun':False},ensure_ascii=False))
