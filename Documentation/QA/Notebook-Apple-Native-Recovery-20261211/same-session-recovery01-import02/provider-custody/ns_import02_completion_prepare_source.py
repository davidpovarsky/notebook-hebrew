import pathlib,json,hashlib,os,difflib,datetime
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/same-session-recovery01-preparation')
D=P/'import02-completion01';assert not D.exists();D.mkdir();os.chown(D,999,999)
old=(P/'import-attempt02/RECOVERY-CONTROL-IMPORT.py').read_text()
assert hashlib.sha256(old.encode()).hexdigest()=='40328de4d76f111f4dc99150e00094fbce78e7012baa997f888747eccb7fba05'
new=old.replace('qa-session6d04-recovery-control-import-02','qa-session6d04-recovery-control-import02-complete01')
new=new.replace("PHASE='qa-session6d04-recovery-control-import02-complete01'","PHASE='qa-session6d04-recovery-control-import02-complete01'\nPREVIEW_NAME='Notebook-QA-edd324e7-recover-session6D04-v1'\nPRIOR=B/'notes-evidence/qa-session6d04-recovery-control-import-02'\nPRIOR_WINDOW={'number':5410,'pid':79088,'owner':'Shortcuts','name':'','layer':0,'bounds':{'X':750,'Height':652,'Y':113,'Width':420},'onScreen':True}")
new=new.replace("MODE=sys.argv[1];assert MODE in ('observe','add','copy')","MODE=sys.argv[1];assert MODE in ('observe','add','copy')\nif MODE=='copy':NAME=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']['name']\nassert NAME in ('Notebook QA edd324e7 recover session6D04 v1',PREVIEW_NAME)")
new=new.replace("assert auth['signedSHA256']==SIGNED and auth['maximumAddShortcut']==1 and auth['maximumCopy']==1","assert auth['signedSHA256']==SIGNED and auth['maximumAddShortcut']==1 and auth['maximumCopy']==1\nassert auth['maximumOpen']==0 and auth['reuseExistingPreview'] is True\nassert sha(PRIOR/'PHYSICAL-CLOSURE.json')=='701f34153b857a62a9eff3115a62cb9c854ddf2ae2264b4c8f76af2a3ef86133'\nassert sha(PRIOR/'OBSERVE-FAILURE.json')=='9fe0f59db1347bda3cfada11c5ca9ed77329d81ed5c3e1bfaf27b8d14fafb77f'\nassert sha(PRIOR/'ACTUAL-IMPORT-OVERLAY-OBSERVATION.json')=='fe81f8789eb58e1e61570f87271deabc27d061564ef92c9aab620072956e0508'\nassert (PRIOR/'OPEN-INTENT.json').is_file() and not (PRIOR/'ADD-INTENT.json').exists() and not (PRIOR/'COPY-INTENT.json').exists()")
needle=" assert not [v for v in state['windows'] if v['onScreen'] and v['name']=='Force Quit Applications']"
rep=""" def intersects(a,b):
  return max(a['X'],b['X'])<min(a['X']+a['Width'],b['X']+b['Width']) and max(a['Y'],b['Y'])<min(a['Y']+a['Height'],b['Y']+b['Height'])
 blockers=[v for v in state['windows'] if v['onScreen'] and v['name']=='Force Quit Applications' and intersects(v['bounds'],w['bounds'])]
 assert not blockers,{'actualTargetOverlap':blockers}"""
assert new.count(needle)==1;new=new.replace(needle,rep)
new=new.replace("assert native()==[],'Exact new name already exists; do not overwrite or import again'","assert native(NAME)+native(PREVIEW_NAME)==[],'Either exact artifact name already exists; do not overwrite or import again'")
start=new.index("  oldnums={w['number'] for w in state['windows']}")
end=new.index("  w=candidates[0];process_identity",start)
new=new[:start]+"""  save('REUSE-PREVIEW-INTENT.json',{'atUTC':now(),'priorOpenIntentSHA256':sha(PRIOR/'OPEN-INTENT.json'),'priorClosureSHA256':sha(PRIOR/'PHYSICAL-CLOSURE.json'),'priorWindow':PRIOR_WINDOW,'maximumOpen':0,'noNewImportOpen':True})
  candidates=[w for w in state['windows'] if w==PRIOR_WINDOW]
  assert len(candidates)==1,{'exactAlreadyOpenedPreviewMatches':candidates}
"""+new[end:]
new=new.replace("assert NAME in ts and len(adds)==1","assert PREVIEW_NAME in ts and len(adds)==1")
new=new.replace("assert not (E/'ADD-INTENT.json').exists() and native()==[] and left()>=18","assert not (E/'ADD-INTENT.json').exists() and native(NAME)+native(PREVIEW_NAME)==[] and left()>=18")
new=new.replace("assert NAME in ts and ts==obs['text']","assert PREVIEW_NAME in ts and ts==obs['text']")
new=new.replace("   found=native()","   found=native(NAME)+native(PREVIEW_NAME)")
new=new.replace("  identity=found[0];save('NATIVE-IMPORTED-IDENTITY.json'","  identity=found[0];NAME=identity['name'];save('NATIVE-IMPORTED-IDENTITY.json'")
new=new.replace("assert native()==[identity]","assert native(NAME)==[identity]")
compile(new,'RECOVERY-CONTROL-IMPORT.py','exec')
def put(n,b):
 if not isinstance(b,str):b=json.dumps(b,indent=2,ensure_ascii=False)+'\n'
 b=b.encode();p=D/n
 with p.open('xb') as f:f.write(b)
 os.chown(p,999,999);return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
op=put('RECOVERY-CONTROL-IMPORT.py',new)
diff=put('EXISTING-PREVIEW-COMPLETION.diff',''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='actual-import02-40328.py',tofile='same-open-preview-completion.py')))
plan=json.loads((P/'import-attempt02/IMPORT-PLAN.json').read_text())
plan.update({'phase':'qa-session6d04-recovery-control-import02-complete01','status':'SOURCE_PREPARED_NOT_RUN','operatorSHA256':op['sha256'],'maximumOpen':0,'reuseExistingPreview':True,'exactPreviewName':'Notebook-QA-edd324e7-recover-session6D04-v1','permittedAssignedNativeNames':['Notebook QA edd324e7 recover session6D04 v1','Notebook-QA-edd324e7-recover-session6D04-v1'],'exactOldWindow':{'number':5410,'pid':79088,'bounds':{'X':750,'Height':652,'Y':113,'Width':420}},'priorActualFailureSHA256':'9fe0f59db1347bda3cfada11c5ca9ed77329d81ed5c3e1bfaf27b8d14fafb77f','priorActualClosureSHA256':'701f34153b857a62a9eff3115a62cb9c854ddf2ae2264b4c8f76af2a3ef86133','priorOverlayObservationSHA256':'fe81f8789eb58e1e61570f87271deabc27d061564ef92c9aab620072956e0508','onlyChanges':'Fresh separately authorized60s completion of already-open exact preview; no open. Reject actual window overlap, retain exact frontmost/CG/AX process. Bind observed filename preview separately from authored WFWorkflowName; assigned name must be one of these exact artifact labels and UUID/count3/current graph must qualify.'})
plan['protocol'][0]='observe: verify fresh root admission/resources and unchanged session; both exact artifact names absent; reuse exact window5410/PID79088/bounds from prior one-open custody without open; capture fullAX/image and unique Add button'
pr=put('IMPORT-PLAN.json',plan)
lr=(P/'import-attempt02/IMPORT-LAUNCHER.py').read_text().replace('qa-session6d04-recovery-control-import-02','qa-session6d04-recovery-control-import02-complete01').replace('40328de4d76f111f4dc99150e00094fbce78e7012baa997f888747eccb7fba05',op['sha256']).replace('aaedd064741938f70b972dfb866b3fb0cbc4b154b695ed9487d74af670771095',pr['sha256'])
launch=put('IMPORT-LAUNCHER.py',lr)
print(json.dumps({'operator':op,'plan':pr,'launcher':launch,'diff':diff,'sourceDiff':(D/'EXISTING-PREVIEW-COMPLETION.diff').read_text()},ensure_ascii=False))
