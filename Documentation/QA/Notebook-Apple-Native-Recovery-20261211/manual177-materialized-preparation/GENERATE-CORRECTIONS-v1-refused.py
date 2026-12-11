import pathlib,json,plistlib,hashlib,copy,uuid,difflib,os,datetime
B=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes')
M=B/'manual175-nextbatch03'
A=B/'manual177-materialized-preparation';R=B/'same-session-recovery05-preparation'
assert not A.exists() and not R.exists(),'New correction namespace already exists; inspect instead of overwrite'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert h(M/'MANUAL-175.unsigned.shortcut')=='e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410'
assert h(M/'MANUAL-175.cherri')=='9f9095cc1aa9782b7d6be5f233be1013969030b1d53a938f500382673aa2c829'
assert h(M/'POST-BATCH-session-v2.json')=='3a215e53707865353061631706abb1e9583c6223e0af0cf40ac59925e0bc00e3'
assert h(M/'POST-BATCH-state.json')=='52d04e9631ea4263df4f0a3c0649c85bab4cf8c69dd32c6da0bcce7edbbcdc0f'
carrier=B/'webarchive-bytes-v1/Notebook QA edd324e7 WebArchive bytes v1.unsigned.shortcut'
assert h(carrier)=='f87aff1a8752c914770a940024ebd7f4dc0f0b64ef2b1ca530fa61a6dad78d44'
oldcontrol=B/'same-session-recovery04-preparation/EXPECTED-GRAPH.json'
assert h(B/'same-session-recovery04-preparation/Notebook-QA-edd324e7-recover-session6D04-v4.unsigned.shortcut')=='f0b7c6bb11e94783e7ef1240330a037c93babdb1dd14b6bf0900cd2706392471'
proposal=pathlib.Path('/mnt/development/projects/notebook-ios-qa-recovery-3ffe18bd/Documentation/QA/Notebook-Recovery-CLI-Output-20261211-3ffe18bd/WFOUTPUT-PROPOSAL.json')
assert h(proposal)=='d7d1cdd74e61ef3cf86e64061458f9eddc077184e6afc837a0afdaedf25bb21d'
old=plistlib.loads((M/'MANUAL-175.unsigned.shortcut').read_bytes())
base64action=plistlib.loads(carrier.read_bytes())['WFWorkflowActions'][46]
v4=json.loads(oldcontrol.read_text());fix=json.loads(proposal.read_text())
session=json.loads((M/'POST-BATCH-session-v2.json').read_text())
assert session['sessionID']=='6D04AF39-6A25-4729-A2F5-E22210403E3D' and session['leaseEpoch']==11
assert session['batchNumber']==7 and session['status']=='exporting' and session['claim']['batchID']=='26851D89-4545-4F3F-8E02-5D2C96444787'
assert len(session['committed'])==2 and len(session['receipts'])==2
for d in [A,R]:d.mkdir();os.chown(d,999,999)
def put(d,n,v):
 b=v if isinstance(v,bytes) else (v.encode() if isinstance(v,str) else (json.dumps(v,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode())
 p=d/n
 with p.open('xb') as f:f.write(b)
 os.chown(p,999,999);return {'name':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def native_source(g):
 head={k:v for k,v in g.items() if k!='WFWorkflowActions'}
 def expr(x):return 'native.plist('+json.dumps(plistlib.dumps(x,fmt=plistlib.FMT_XML,sort_keys=True).decode(),ensure_ascii=False)+')'
 s='native.workflow('+expr(head)+', exact: true)\n'
 for a in g['WFWorkflowActions']:s+='native.action('+json.dumps(a['WFWorkflowActionIdentifier'])+', parameters: '+expr(a['WFWorkflowActionParameters'])+')\n'
 return s
def diff(a,b,label1,label2):
 return ''.join(difflib.unified_diff((json.dumps(a,indent=2,ensure_ascii=False,sort_keys=True)+'\n').splitlines(True),(json.dumps(b,indent=2,ensure_ascii=False,sort_keys=True)+'\n').splitlines(True),fromfile=label1,tofile=label2))
def ref(uid,name):return {'Value':{'Type':'ActionOutput','OutputUUID':uid,'OutputName':name},'WFSerializationType':'WFTextTokenAttachment'}
g=copy.deepcopy(old);oldactions=old['WFWorkflowActions'];assert len(oldactions)==175
g['WFWorkflowName']='Notebook-QA-edd324e7-scoped-materialized-v3'
encid=str(uuid.uuid5(uuid.NAMESPACE_URL,'notebook:3ffe18bd:manual177:encode-webarchive-v1')).upper()
decid=str(uuid.uuid5(uuid.NAMESPACE_URL,'notebook:3ffe18bd:manual177:decode-webarchive-v1')).upper()
enc=copy.deepcopy(base64action);enc['WFWorkflowActionParameters']['UUID']=encid
enc['WFWorkflowActionParameters']['WFInput']=copy.deepcopy(oldactions[163]['WFWorkflowActionParameters']['WFInput'])
assert enc['WFWorkflowActionParameters']['WFEncodeMode']=='Encode' and enc['WFWorkflowActionParameters']['WFBase64LineBreakMode']=='None' and enc['WFWorkflowActionParameters']['input']=='Encode'
dec={'WFWorkflowActionIdentifier':'is.workflow.actions.base64encode','WFWorkflowActionParameters':{'UUID':decid,'WFEncodeMode':'Decode','WFInput':ref(encid,'Encoded original rich archive')}}
assert oldactions[161]['WFWorkflowActionIdentifier']=='is.workflow.actions.gettypeaction'
assert oldactions[161]['WFWorkflowActionParameters']['WFFileType']=='com.apple.webarchive'
assert enc['WFWorkflowActionParameters']['WFInput']['Value']['OutputUUID']==oldactions[161]['WFWorkflowActionParameters']['UUID']
g['WFWorkflowActions'][162:162]=[enc,dec]
g['WFWorkflowActions'][165]['WFWorkflowActionParameters']['WFInput']=ref(decid,'Materialized original rich archive')
newactions=g['WFWorkflowActions'];assert len(newactions)==177
uids=[x['WFWorkflowActionParameters'].get('UUID') for x in newactions]
assert len(uids)==len(set(uids))
retained=[a for i,a in enumerate(newactions) if i not in [162,163]]
assert [a['WFWorkflowActionParameters']['UUID'] for a in retained]==[a['WFWorkflowActionParameters']['UUID'] for a in oldactions]
for i,(a,b) in enumerate(zip(oldactions,retained)):
 if i==163:
  aa=copy.deepcopy(a);bb=copy.deepcopy(b);aa['WFWorkflowActionParameters'].pop('WFInput');bb['WFWorkflowActionParameters'].pop('WFInput');assert aa==bb
 else:assert a==b,('unexpectedOriginalActionDelta',i)
inv=copy.deepcopy(g);inv['WFWorkflowName']=old['WFWorkflowName'];del inv['WFWorkflowActions'][162:164];inv['WFWorkflowActions'][163]['WFWorkflowActionParameters']['WFInput']=copy.deepcopy(oldactions[163]['WFWorkflowActionParameters']['WFInput']);assert inv==old
nameA='Notebook-QA-edd324e7-scoped-materialized-v3'
ai=put(A,nameA+'.cherri',native_source(g));ag=put(A,'EXPECTED-GRAPH.json',g);ad=put(A,'ORIGINAL175-TO177.diff',diff(old,g,'original175-e02ab295','materialized177'))
ainv=put(A,'STRICT-INVERSE.json',{'originalUnsignedSHA256':h(M/'MANUAL-175.unsigned.shortcut'),'restoredGraphExactlyEqual':True,'originalActionUUIDCount':175,'allOriginalActionUUIDsPreserved':True,'insertionsAtNewZeroBasedIndices':[162,163],'originalAction163OnlyChangedField':'WFInput','workflowHeaderOnlyChangedField':'WFWorkflowName','removedNewUUIDs':[encid,decid],'original11QAActionDictionariesUnchanged':all(a==b for a,b in zip(oldactions,retained) if a['WFWorkflowActionIdentifier'].startswith('com.davidpovarsky.')),'originalCreateAppendAndHardStopUnchanged':True})
r=copy.deepcopy(v4);r['WFWorkflowName']='Notebook-QA-edd324e7-recover-session6D04-v5'
par=r['WFWorkflowActions'][1]['WFWorkflowActionParameters'];pl=json.loads(par['payload']['Value']['string']);assert pl=={'confirmedPreviousRunEnded':True,'leaseEpoch':9,'sessionID':'6D04AF39-6A25-4729-A2F5-E22210403E3D'}
pl['leaseEpoch']=11;par['payload']['Value']['string']=json.dumps(pl,sort_keys=True,separators=(',',':'))
out=r['WFWorkflowActions'][2]['WFWorkflowActionParameters'];assert out['WFOutput']==fix['before'];out['WFOutput']=copy.deepcopy(fix['proposed'])
assert out['WFOutput']['Value']['attachmentsByRange']['{0, 1}']['OutputUUID']==par['UUID']
ri=copy.deepcopy(r);ri['WFWorkflowName']=v4['WFWorkflowName'];ri['WFWorkflowActions'][1]['WFWorkflowActionParameters']['payload']=copy.deepcopy(v4['WFWorkflowActions'][1]['WFWorkflowActionParameters']['payload']);ri['WFWorkflowActions'][2]['WFWorkflowActionParameters']['WFOutput']=copy.deepcopy(fix['before']);assert ri==v4
nameR='Notebook-QA-edd324e7-recover-session6D04-v5'
rs=put(R,nameR+'.cherri',native_source(r));rg=put(R,'EXPECTED-GRAPH.json',r);rd=put(R,'V4-TO-V5.diff',diff(v4,r,'original-v4-epoch9','v5-epoch11-canonical-output'))
rinv=put(R,'STRICT-INVERSE.json',{'restoredGraphExactlyEqual':True,'original3ActionUUIDsPreserved':True,'changedFields':['WFWorkflowName','WFWorkflowActions[1].WFWorkflowActionParameters.payload.Value.string leaseEpoch9→11','WFWorkflowActions[2].WFWorkflowActionParameters.WFOutput approvedTextTokenStringCarrier'],'approvedOutputProposalSHA256':h(proposal),'beforeSessionSHA256':h(M/'POST-BATCH-session-v2.json'),'noNewSDKRoute':True,'noSourceInputOrExport':True})
put(R,'EXACT-CONTROL-PAYLOAD.json',pl)
common={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','appSourceSHA':'f0b1de974750e5430bdfc747a3568e60aaba4f57','qaBundleID':'com.davidpovarsky.NotebookHebrew.QA.d2f85ca0','sourceApproval':'Root delegated narrow correction after actual HE03 ENOENT before commit169; no native PASS inferred','compilerSource':'174bddee87313445c3ce16e2e27af696bbe118f5','compilerBinarySHA256':'a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7','compilerApprovalSHA256':'89330a8e39181aa0c7905a66187873facb20fd371a66d85b2712a3b68f90dcdf','maxCompilePerCopy':1,'maxSigningPerCopy':1,'import':'NOT_ADMITTED','nativeExecution':'NOT_ADMITTED','noAutomaticSuccessor':True}
ap=put(A,'SOURCE-CORRECTION-PLAN.json',{**common,'source':ai,'expectedGraph':ag,'delta':ad,'inverse':ainv,'originalUnsignedSHA256':h(M/'MANUAL-175.unsigned.shortcut'),'nativeActionCount':177,'newActionUUIDs':[encid,decid],'canonicalEncodeCarrierSHA256':h(carrier),'change':'Actual WebArchive bytes → canonical native Encode None → Decode → original reserved filename → original Batch files → original commit. No Save picker or array schema change.','nativeMaterializationQualification':'NOT_PROVEN: native actual file/IntentFile handoff and exact original bytes still require separately admitted acceptance.','requiredExecutionPredecessor':'Original SDK fenced recovery of current epoch11 claim26851, then locked qualification of actual epoch12 waitingNext/no claim before any177 batch.','preserve':['Original175/F604','Sync172','Resume4','Append67','uncertain17F','two current receipts/state/five files']})
rp=put(R,'RECOVERY-CONTROL-PLAN.json',{**common,'source':rs,'expectedGraph':rg,'delta':rd,'inverse':rinv,'nativeActionCount':3,'payload':pl,'before':{'sessionSHA256':h(M/'POST-BATCH-session-v2.json'),'stateSHA256':h(M/'POST-BATCH-state.json'),'physicalSHA256':h(M/'PHYSICAL-CLOSURE.json'),'lockedSHA256':h(M/'LOCKED-DURABLE-RECONCILIATION.json'),'sessionID':session['sessionID'],'leaseEpoch':11,'batchNumber':7,'claimID':session['claim']['batchID'],'status':session['status'],'committed':session['committed'],'receipts':session['receipts']},'expectedAfter':{'sameSession':True,'leaseEpoch':12,'batchNumber':7,'status':'waitingNext','claimAbsent':True,'twoCommittedAndTwoReceiptsExactlyPreserved':True,'stateAndFiveFilesExactlyPreserved':True,'manifestAndConfigExactlyPreserved':True,'newImportOrACK':False},'nativeBounds':{'nativeSeconds':60,'activeSeconds':80,'closureSeconds':40,'wholeSeconds':120,'ownNewDiskBytes':134217728,'ownRSSBytes':1073741824},'timeoutRule':'No replay. Resolve actual locked epoch/claim/receipts and files after physical closure. Never edit ledger.','expectedOutput':'Original AppIntent JSON text via approved canonical WFOutput TextTokenString; source correction is not yet actual CLI transport acceptance.'})
print(json.dumps({'manual177':{'directory':str(A),'source':ai,'graph':ag,'diff':ad,'inverse':ainv,'plan':ap,'newUUIDs':[encid,decid]},'recoveryV5':{'directory':str(R),'source':rs,'graph':rg,'diff':rd,'inverse':rinv,'plan':rp},'compileSignOrMacAction':False}))
