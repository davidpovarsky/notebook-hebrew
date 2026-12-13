import pathlib,sys,hashlib,json,time
p=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual177-materialized-01-preparation/MANUAL177-IMPORT.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5f5758d92a44a050feded95abef9df6f72f8efa8c32bdcb225c9db91758cd3a7'
__file__=str(p);sys.argv=[str(p),'add'];exec(p.read_text().split("try:\n if MODE=='observe':")[0])
MODE='observe-settled';counter=0;children=[]
assert (E/'OPEN-INTENT.json').exists() and (E/'OBSERVE-FAILURE.json').exists() and not (E/'ADD-INTENT.json').exists() and not (E/'IMPORT-OBSERVATION.json').exists()
assert native(NAME)==[] and left()>20
before=json.loads((E/'PRE-IMPORT.json').read_text());oldnums={x['number'] for x in before['CG']['windows']}
previous=None;w=None
for i in range(12):
 state=cg();candidates=[x for x in state['windows'] if x['owner']=='Shortcuts' and x['onScreen'] and x['layer']==0 and x['number'] not in oldnums]
 save('SETTLED-PREVIEW-CG-%02d.json'%i,{'atUTC':now(),'CG':state,'newWindows':candidates,'noNewOpenOrInput':True})
 assert len(candidates)<=1,candidates
 if len(candidates)==1 and candidates[0]==previous and state['frontmostPID']==candidates[0]['pid'] and state['qaAppCount']==0:
  w=candidates[0];break
 previous=candidates[0] if candidates else None
 time.sleep(min(.15,max(0,left()-2)))
assert w is not None,{'settledOwnedPreview':False}
process_identity(w['pid']);exact_window(w);local_end=time.monotonic()+8
with NativeAX(axleft) as ax:
 app,win=target(ax,w);rows,nodes=scan(ax,win);ts=texts(rows)
 adds=[r for r in rows if r['role']=='AXButton' and 'Add Shortcut' in [r.get('title'),r.get('description'),r.get('value')]]
 assert PREVIEW_NAME in ts and len(adds)==1 and not any('Replace Shortcut' in t for t in ts),ts
screenshot=shot('BEFORE-ADD.png',w)
finish('IMPORT-OBSERVATION.json',{'window':w,'AX':rows,'text':ts,'screenshot':screenshot,'nativeNameCountBefore':0,'signedSHA256':SIGNED,'maximumAddShortcut':1,'oneExistingOpenOnly':True,'initialImmediateCGFailurePreserved':True,'session':exact_session()})
