import pathlib,json,hashlib,datetime,plistlib,base64,re,os,struct
from html.parser import HTMLParser
D=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/manual177-hebrew-batch01')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(n):return json.loads((D/n).read_text())
def put(n,v,raw=False):
 p=D/n;b=v if raw else (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chown(p,999,999);return {'path':str(p),'bytes':len(b),'sha256':sha(p)}
for x in get('MIRROR-MANIFEST.json')['files']:assert sha(D/x['name'])==x['sha256'] and (D/x['name']).stat().st_size==x['bytes'],x['name']
plan=get('PLAN-02.json');fresh=get('FRESH-ADMISSION-SCOPE.json');old=fresh['sealedPriorState'];before=old['session'];oldstate=old['state']
locked=get('LOCKED-DURABLE-RECONCILIATION.json');last=locked['samples'][-1]
cur=get('POST-BATCH-session-v2.json');state=get('POST-BATCH-state.json');run=get('RUN-RESULT.json');physical=get('PHYSICAL-CLOSURE.json');driver=get('CONSENT-DRIVER-RESULT-01.json')
cli=(D/'CLI-OUTPUT-RETAINED.txt').read_bytes();ack=json.loads(cli);batch=ack['batchID'];receipt=cur['receipts'][batch]
def api_dates(v):
 if isinstance(v,list):return [api_dates(x)for x in v]
 if isinstance(v,dict):return {k:(datetime.datetime.fromtimestamp(x+978307200,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')if k in ('completedAt','updatedAt')and type(x)in(int,float)else api_dates(x))for k,x in v.items()}
 return v
sourceID=old['nextSourceID'];entry=state['entries'][sourceID];M=D/'managed-files';md=M/entry['path'];text=md.read_text()
actual={x['name']:x for x in last['managedFiles']};oldfiles=old['preservedFiles'];newnames=sorted(set(actual)-{x['name']for x in oldfiles})
archives=[M/x for x in newnames if x.endswith('-source.webarchive')];pngs=[M/x for x in newnames if x.endswith('.png')]
assert len(archives)==len(pngs)==1 and len(newnames)==3
archive=archives[0];png=pngs[0];raw=archive.read_bytes();web=plistlib.loads(raw);main=web['WebMainResource']['WebResourceData'];html=main.decode('utf-8')
class SourceHTML(HTMLParser):
 def __init__(self):super().__init__();self.paragraphs=[];self.current=None;self.inbody=False
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='body':self.inbody=True
  if self.inbody and t=='p':self.current={'attributes':d,'text':'','images':[]};self.paragraphs.append(self.current)
  if self.current is not None and t=='img':self.current['images'].append(d)
 def handle_data(self,d):
  if self.current is not None:self.current['text']+=d
 def handle_endtag(self,t):
  if t=='p':self.current=None
  if t=='body':self.inbody=False
s=SourceHTML();s.feed(html)
class MDSpans(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.runs=[];self.tokens=[];self.text=''
 def handle_starttag(self,t,a):
  d=dict(a);sty={}
  if t=='span'and 'data-nb-style'in d:
   token=d['data-nb-style'];sty=json.loads(base64.urlsafe_b64decode(token+'='*((-len(token))%4)));self.tokens.append(sty)
  self.stack.append((t,sty))
 def handle_endtag(self,t):
  assert self.stack and self.stack[-1][0]==t
  self.stack.pop()
 def handle_data(self,d):
  # The source contract escapes Markdown underscores; only those exact escapes occur in this fixture.
  plain=d.replace('\\_','_');self.text+=plain;style={}
  for _,q in self.stack:style.update(q)
  self.runs.append({'text':plain,'style':style})
paras=[]
for p in text.split('\n\n'):
 x=MDSpans();x.feed(p);assert not x.stack;paras.append({'text':x.text,'runs':x.runs,'styles':x.tokens})
sourceComp=pathlib.Path('/mnt/development/projects/notebook-ios-qa-recovery-3ffe18bd/Documentation/QA/Notebook-Hebrew-Image-Comparison-20261211-3ffe18bd/SOURCE-COMPARISON.json')
comp=json.loads(sourceComp.read_text());assert sha(sourceComp)=='34c993cffb1be55eae65d6b10200c608c0cbdc3c8e1cbc2edd56d02a2d9df084'
links=re.findall(r'!\[([^\]]*)\]\(([^)]+)\)',text);imageRel=comp['sourceMapping']['imageStoredRelativePath']
config=last['configuration'];pref=fresh['configuration']
changedSession=[k for k in sorted(set(before)|set(cur))if before.get(k)!=cur.get(k)]
changedConfig=[k for k in sorted(set(pref['configuration'])|set(config['configuration']))if pref['configuration'].get(k)!=config['configuration'].get(k)]
checks={
 'nativeSingleExitZero':run['dispatchCount']==1 and run['exitCode']==0 and run['reason']is None and run['error']is None,
 'fullReturnedACKEqualsStoredEnvelope':ack==api_dates(receipt['envelope']) and len(cli)==1026 and sha(D/'CLI-OUTPUT-RETAINED.txt')==run['custody']['sha256']==run['custody']['retainedSHA256']=='0a4e9c615a22a6ae65ed08ef32327167370a588e10a9303f96c5b0f1be5756e5',
 'sameSessionAndManifest':cur['sessionID']==before['sessionID']==ack['sessionID'] and cur['manifest']==before['manifest'] and cur['manifestRevision']==before['manifestRevision']==ack['manifestRevision'],
 'onlyOneNewEpochAndBatch':before['leaseEpoch']==12 and cur['leaseEpoch']==ack['leaseEpoch']==13 and before['batchNumber']==7 and cur['batchNumber']==8,
 'terminalCompletedFinish':cur['status']==ack['status']==ack['progress']['status']=='completed' and ack['nextAction']=='finish' and ack['progress']['canResume']is False and ack['checkpoint']['cursor']==ack['progress']['committedCount']==ack['progress']['totalCount']==3,
 'noClaimPendingOrEntryWindow':'claim'not in cur and all(last['absence'].values()),
 'exactHEManifestIdentity':sourceID==plan['nextSourceID']==comp['note']['sourceIdentity'] and receipt['items']==[old['nextManifestItem']] and receipt['selection']==[{'index':2,'exportBasename':old['nextExportBasename']}] and entry['sourceTitle']==old['nextManifestItem']['title'] and entry['sourceFolder']==old['nextManifestItem']['folder'] and entry['legacyCreatedAt']==old['nextManifestItem']['createdAt'],
 'exactThreeCommittedIdentities':len(cur['committed'])==len(set(cur['committed']))==3 and set(cur['committed'])==set(before['committed'])|{sourceID},
 'priorTwoReceiptObjectsPreserved':len(cur['receipts'])==3 and {k:v for k,v in cur['receipts'].items()if k!=batch}==before['receipts'],
 'currentReceiptAndHashMatchState':cur['lastReceiptID']==batch==ack['checkpoint']['receiptID']==ack['receipt']['runID'] and state['completedRuns'][batch]==receipt['contentHash'] and state['completedReceipts'][batch]==receipt['envelope']['receipt'],
 'newReceiptIsOneCreateNoReplay':ack['receipt']==dict(completedAt=ack['receipt']['completedAt'],conflicts=0,created=1,missingFromSource=0,missingLocally=0,renamed=0,replayed=False,runID=batch,unchanged=0,updated=0),
 'oldStateEntriesPreserved':{k:v for k,v in state['entries'].items()if k!=sourceID}==oldstate['entries'],
 'oldCompletedMapsPreserved':{k:v for k,v in state['completedRuns'].items()if k!=batch}==oldstate['completedRuns'] and {k:v for k,v in state['completedReceipts'].items()if k!=batch}==oldstate['completedReceipts'],
 'stateOtherFieldsExact':{k:v for k,v in state.items()if k not in ('entries','completedRuns','completedReceipts')}=={k:v for k,v in oldstate.items()if k not in ('entries','completedRuns','completedReceipts')} and state['outbox']==[],
 'onlyExpectedSessionFieldsChanged':set(changedSession)<=set(['batchNumber','leaseEpoch','committed','receipts','lastReceiptID','status','updatedAt']),
 'priorFiveManagedFilesPreserved':all(actual[x['name']]==x and sha(M/x['name'])==x['sha256']for x in oldfiles) and len(oldfiles)==5,
 'exactEightManagedFiles':len(actual)==8 and all(sha(M/x['name'])==x['sha256']and(M/x['name']).stat().st_size==x['bytes']for x in last['managedFiles']),
 'HEImportedHashMatchesActualMD':sha(md)==entry['importedHash']=='374e7dd426bbb6a893d5debd5e5b5a92b8927e930336f30f30e7504d54f788c1',
 'managedConfigurationOnlyLastSync':changedConfig==['lastSync'] and {k:v for k,v in config.items()if k!='configuration'}=={k:v for k,v in pref.items()if k!='configuration'} and config['configuration']['lastSync']>pref['configuration']['lastSync'],
 'sourceMetadataUnchanged':run['sourceIDsTitlesFolderUnchanged'] is True,
 'HETextOrderExactFromActualWebArchive':len(s.paragraphs)==len(paras)==8 and [x['text']for x in paras[:6]]==[x['text']for x in s.paragraphs[:6]],
 'fiveExplicitRTLParagraphTokens':sum(p['attributes'].get('dir')=='rtl'for p in s.paragraphs)==5 and [i for i,p in enumerate(paras)if any(t.get('paragraph')is True and t.get('direction')=='rtl'for t in p['styles'])]==[1,2,3,4,5],
 'HebrewBoldAndMixedLatinPreserved':''.join(r['text']for r in paras[3]['runs']if r['style'].get('bold'))==comp['seed']['boldText'] and paras[3]['text']==comp['seed']['text'][2] and all(r['style'].get('direction')=='rtl'for r in paras[3]['runs']),
 'heading24PointBoldPreserved':all(r['style'].get('fontSize')==24 and r['style'].get('bold')is True for r in paras[1]['runs']if r['text']),
 'actualTwoImagePlacementsOneAsset':links==[('fixture.png',imageRel)]*2 and [img['src']for p in s.paragraphs for img in p['images']]==['file:///fixture.png']*2 and (md.parent/imageRel)==png,
 'PNGResourceBytesPreserved':len(web['WebSubresources'])==1 and web['WebSubresources'][0]['WebResourceData']==png.read_bytes() and png.stat().st_size==81 and sha(png)==comp['seed']['image']['sha256'],
 'PNGDimensionsPreserved':png.read_bytes()[:8]==bytes([137,80,78,71,13,10,26,10]) and struct.unpack('>II',png.read_bytes()[16:24])==(3,2),
 'originalSourceArchiveRetained':archive.name==sha(archive)[:16]+'-source.webarchive' and len(raw)==2883 and web['WebMainResource']['WebResourceMIMEType']=='text/html',
 'noImportLimitationsArtifact':not any('import-limitations' in n for n in actual),
 'actualShortcutsOutputAndNormalClosure':run['appClosure']['appAbsent'] is True and not run['remainingNativeRunProcesses'] and run['elapsedWholeSeconds']<=120 and driver['allowCount']==9 and driver['remainingNativeSeconds']>0,
 'physicalAndStableLockedReadback':physical['physicallyClosed'] is True and len(physical['recordedPIDs'])==61 and len(physical['recordedPGIDs'])==60 and locked['stableAcrossTwoExistingLockReads'] is True and sha(D/'POST-BATCH-session-v2.json')==last['sessionSHA256'] and sha(D/'POST-BATCH-state.json')==last['stateSHA256']
}
assert all(checks.values()),{k:v for k,v in checks.items()if not v}
mainRef=put('ACTUAL-HE-MAIN.html',main,True)
htmlInspection=put('ACTUAL-HE-FIDELITY.json',{'actualWebArchive':{'path':str(archive),'bytes':len(raw),'sha256':sha(archive)},'actualHTML':mainRef,'sourceParagraphs':s.paragraphs,'markdownParagraphs':paras,'imageLinks':links,'imageBytes':{'path':str(png),'bytes':81,'sha256':sha(png)},'sourceComparison':{'path':str(sourceComp),'sha256':sha(sourceComp)},'storedRawSourceBinding':'Actual native SDK import retained this archive at the source.webarchive asset path. No separate pre-AppIntent temporary-file hash was captured; no independent pre-bridge byte equality is claimed.','noProductParserWasExecutedByReadback':True})
q={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_ACTUAL_QA177_HE_IMPORT_DURABLE_ACK_AND_RETURNED_CLI','checks':checks,'checkCount':len(checks),'batchID':batch,'sessionID':cur['sessionID'],'epoch':13,'cursor':3,'batchNumber':8,'statusAfter':'completed','nextAction':'finish','canResume':False,'sourceIdentity':sourceID,'sourceSelection':receipt['selection'],'sourceItem':receipt['items'][0],'currentSessionSHA256':sha(D/'POST-BATCH-session-v2.json'),'currentStateSHA256':sha(D/'POST-BATCH-state.json'),'runResultSHA256':sha(D/'RUN-RESULT.json'),'physicalSHA256':sha(D/'PHYSICAL-CLOSURE.json'),'lockedReadbackSHA256':sha(D/'LOCKED-DURABLE-RECONCILIATION.json'),'returnedACK':ack,'returnedBytes':len(cli),'returnedSHA256':sha(D/'CLI-OUTPUT-RETAINED.txt'),'preservedPriorFiles':oldfiles,'actualFiles':last['managedFiles'],'changedSessionFields':changedSession,'changedConfigurationFields':changedConfig,'fidelity':htmlInspection,'applicationUIAcceptance':'NOT_RUN: no Notebook rendering/sidebar/cold-reopen acceptance is inferred from native import or stored Markdown.','shippingShortcutAcceptance':'NOT_RUN: original Sync172 and Resume4 unchanged;177 is a synthetic three-source QA copy.','originalSourcePreservationQualification':'Stored raw WebArchive and embedded/managed PNG bytes are directly inspected; no separate pre-AppIntent temporary-file hash is available.','noNotesWrite':True,'noAutomaticSuccessor':True,'historicalPDFCLITransportGapPreserved':True}
ref=put('ACK-AND-CONTENT-ACCEPTANCE.json',q)
print(json.dumps({'acceptance':ref,'status':q['status'],'checks':len(checks),'allChecks':True,'fidelity':htmlInspection,'sessionSHA256':q['currentSessionSHA256'],'stateSHA256':q['currentStateSHA256'],'batchID':batch,'physicalSHA256':q['physicalSHA256'],'changedSession':changedSession,'newFiles':[actual[n]for n in newnames],'allThreeDurable':True,'visibleUIStillOpen':True},ensure_ascii=False))
