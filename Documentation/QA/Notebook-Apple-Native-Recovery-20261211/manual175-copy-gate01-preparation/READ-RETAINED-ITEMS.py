import pathlib,json,hashlib,datetime,time,os,subprocess,signal,base64,plistlib,resource
OLD=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-copy-gate01')
E=OLD.parent/'qa-manual175-copy-items01'
TYPE='com.apple.shortcuts.action'
COUNT=12
FIRST='5047fbd6eaa9b0a909be0ec0b48970112f3a5d4f81d43a9cea007d8e787cd648'
BINDING='829801ad314cb8d3edbb14f96d68cb0f61738e65c02c2624c0fccafa7addb382'
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
start=time.monotonic();end=start+30
assert not os.path.lexists(E)
for p in E.parents:assert not p.is_symlink()
E.mkdir(mode=0o755);os.chown(E,501,20)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def left():return end-time.monotonic()
def save(n,data):
 p=E/n
 with p.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def limits():
 size=sum(p.stat().st_size for p in E.rglob('*') if p.is_file() and not p.is_symlink())
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert size<=2*1024*1024 and rss<=256*1024*1024 and left()>0,{'bytes':size,'rss':rss,'remainingSeconds':left()}
 return {'newEvidenceBytes':size,'peakSelfPlusMaxChildRSSBytes':rss,'remainingSeconds':left()}
assert sha(OLD/'copy-CHILD-8.json')==BINDING and sha(OLD/'CURRENT-NATIVE-ACTIONS.bin')==FIRST
binding=json.loads((OLD/'copy-CHILD-8.json').read_text())
assert 'if(count!==12||JSON' in binding['argv'][-1]
assert json.loads((OLD/'COPY-INTENT.json').read_text())['beforePasteboardChangeCount']==11
entry=save('ENTRY.json',{'atUTC':now(),'wholeSeconds':30,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'sourceCopyPhase':str(OLD),'originalCopyInvocations':1,'newCopyInvocations':0,'boundChangeCount':COUNT,'boundCountSourceSHA256':BINDING,'boundFirstRepresentationSHA256':FIRST,'maximumNewBytes':2097152,'maximumOwnRSSBytes':268435456,'rootAuthorizedReadOnlyRetainedPasteboardItems':True,'noGUIInput':True,'noAppOrWorkflowInvocation':True})
children=[]
def read(code,label):
 timeout=min(8,left()-1);assert timeout>0
 p=subprocess.Popen(PRE+['/usr/bin/osascript','-l','JavaScript','-e',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 children.append({'pid':p.pid,'pgid':p.pid,'label':label})
 save(label+'-PROCESS.json',{'atUTC':now(),'pid':p.pid,'pgid':p.pid,'timeout':timeout,'publicPasteboardReadOnly':True})
 try:o,e=p.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise RuntimeError({'ownHelperPID':p.pid,'timeout':timeout})
 assert p.returncode==0,{'exitCode':p.returncode,'stderr':e}
 limits();return json.loads(o)
prefix="ObjC.import('AppKit');var p=$.NSPasteboard.generalPasteboard;var c=Number(p.changeCount);var t=ObjC.deepUnwrap(p.types);var items=p.pasteboardItems;var n=Number(items.count);var exact=function(a){return JSON.stringify(a)==='[\"com.apple.shortcuts.action\"]';};"
try:
 meta=read(prefix+"var m={changeCount:c,types:t,itemCount:n,eligible:false};if(c===12&&exact(t)&&n===175){m.itemTypes=[];var valid=true;for(var i=0;i<n;i++){var ts=ObjC.deepUnwrap(items.objectAtIndex(i).types);m.itemTypes.push(ts);if(!exact(ts))valid=false;}if(valid){var first=p.dataForType('com.apple.shortcuts.action');if(Number(first.length)<=524288){m.firstBytes=Number(first.length);m.firstBase64=ObjC.unwrap(first.base64EncodedStringWithOptions(0));m.eligible=true;}}}m.changeCountAfter=Number(p.changeCount);JSON.stringify(m);",'METADATA-FIRST')
 first=base64.b64decode(meta.pop('firstBase64',''),validate=True)
 meta['firstRepresentationSHA256']=hashlib.sha256(first).hexdigest() if first else None
 save('METADATA-FIRST.json',meta)
 assert meta['eligible'] and meta['changeCount']==COUNT and meta['changeCountAfter']==COUNT and meta['types']==[TYPE] and meta['itemCount']==175 and meta['firstRepresentationSHA256']==FIRST,{'ownershipOrMetadataMismatch':meta}
 assert first==(OLD/'CURRENT-NATIVE-ACTIONS.bin').read_bytes()
 expected=base64.b64encode(first).decode()
 full=read(prefix+"if(c!==12||!exact(t)||n!==175)throw Error('Retained ownership/count changed');for(var i=0;i<n;i++){if(!exact(ObjC.deepUnwrap(items.objectAtIndex(i).types)))throw Error('Item type changed');}var f=p.dataForType('com.apple.shortcuts.action');if(ObjC.unwrap(f.base64EncodedStringWithOptions(0))!=="+json.dumps(expected)+")throw Error('First own representation changed');var total=0;var rows=[];for(var i=0;i<n;i++){var d=items.objectAtIndex(i).dataForType('com.apple.shortcuts.action');var size=Number(d.length);total+=size;if(size<1||total>524288)throw Error('Owned total bytes exceed512KiB');rows.push({index:i,bytes:size,base64:ObjC.unwrap(d.base64EncodedStringWithOptions(0))});}if(Number(p.changeCount)!==12)throw Error('Pasteboard changed during read');JSON.stringify({changeCountBefore:c,changeCountAfter:Number(p.changeCount),itemCount:n,totalBytes:total,items:rows});",'ALL-OWNED-ITEMS')
 assert full['changeCountBefore']==COUNT==full['changeCountAfter'] and full['itemCount']==175 and len(full['items'])==175
 rows=[];actions=[];total=0
 D=E/'items';D.mkdir(mode=0o755);os.chown(D,501,20)
 for i,row in enumerate(full['items']):
  assert row['index']==i
  raw=base64.b64decode(row['base64'],validate=True);assert len(raw)==row['bytes'];total+=len(raw);assert total<=524288
  a=plistlib.loads(raw);assert isinstance(a,dict) and 'WFWorkflowActionIdentifier' in a and 'WFWorkflowActionParameters' in a
  p=D/('%03d.bin'%i)
  with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
  os.chown(p,501,20);actions.append(a);rows.append({'index':i,'name':'items/'+p.name,'bytes':len(raw),'sha256':sha(p)})
 assert total==full['totalBytes'] and rows[0]['sha256']==FIRST
 authored=plistlib.loads((OLD/'MANUAL-175.unsigned.shortcut').read_bytes())['WFWorkflowActions']
 assert sha(OLD/'MANUAL-175.unsigned.shortcut')=='e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410' and len(authored)==175
 graph=save('CURRENT-NATIVE-GRAPH.json',{'nativeUUID':'F6041994-99B3-4FC9-BFDA-F5500C6CB23A','originalOneCopyChangeCount':COUNT,'actionCount':175,'actions':actions})
 differences=[]
 for i,(a,n) in enumerate(zip(authored,actions)):
  if a!=n:differences.append({'index':i,'authored':a,'native':n,'parametersExactlyEqual':a.get('WFWorkflowActionParameters')==n.get('WFWorkflowActionParameters'),'differentTopLevelKeys':[k for k in sorted(set(a)|set(n)) if a.get(k)!=n.get(k)]})
 compare=save('GRAPH-COMPARISON.json',{'authoredSHA256':sha(OLD/'MANUAL-175.unsigned.shortcut'),'nativeGraphSHA256':graph['sha256'],'actionCount':175,'exactEqual':not differences,'differentActionCount':len(differences),'differences':differences,'criticalIndicesZeroBased':[43,51,60,62,63,65,106,122,139,161,162,163,169,171,174]})
 manifest=save('ITEM-MANIFEST.json',{'itemCount':175,'totalBytes':total,'items':rows,'sourceCopyChangeCount':COUNT,'ownershipFirstSHA256':FIRST})
 routes=[{'index':i,'outer':x['WFWorkflowActionIdentifier'],'descriptor':x['WFWorkflowActionParameters'].get('AppIntentDescriptor'),'action':x['WFWorkflowActionParameters'].get('action')} for i,x in enumerate(actions) if 'AppleNotesSyncIntent' in x['WFWorkflowActionIdentifier']]
 result=save('RESULT.json',{'atUTC':now(),'classification':'RETAINED_ONE_COPY_HAS_175_PUBLIC_PASTEBOARD_ITEMS','graph':graph,'comparison':compare,'itemManifest':manifest,'itemCount':175,'totalBytes':total,'differentActionCount':len(differences),'parametersExactlyEqualForAll175':all(a.get('WFWorkflowActionParameters')==n.get('WFWorkflowActionParameters') for a,n in zip(authored,actions)),'routes':routes,'originalAggregateReaderFailureRetained':True,'newCopyInvocations':0,'noGUIInput':True,'noAppIntentOrWorkflow':True,'noAutomaticNextPhase':True,'resources':limits(),'ownChildProcesses':children})
 print(json.dumps({'result':result,'classification':'RETAINED_ONE_COPY_HAS_175_PUBLIC_PASTEBOARD_ITEMS','graphSHA256':graph['sha256'],'comparisonSHA256':compare['sha256'],'itemCount':175,'totalBytes':total,'differentActionCount':len(differences),'routes':routes,'resources':limits()},ensure_ascii=False))
except BaseException as e:
 receipt=save('FAILURE.json',{'atUTC':now(),'type':type(e).__name__,'message':str(e),'remainingSeconds':left(),'ownChildProcesses':children,'newCopyInvocations':0,'noGUIInput':True,'noAppIntentOrWorkflow':True,'noRetryOrExportAutocontinuation':True})
 print(json.dumps({'failure':receipt,'type':type(e).__name__,'message':str(e)},ensure_ascii=False));raise
