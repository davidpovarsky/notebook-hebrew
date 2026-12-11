import pathlib,sys,json,hashlib,ctypes as C
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v3-import01')
wrapper_source=pathlib.Path(__file__).read_text()
p=E/'RECOVERY-CONTROL-IMPORT.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='1a822995718f27455566d1cad2c1c882ae37c3700a7a4911a86adc42c1b3a517'
__file__=str(p);sys.argv=[str(p),'copy'];exec(p.read_text().split("try:\n if MODE=='observe':")[0])
MODE='settled';counter=0;children=[]
assert not (E/'COPY-INTENT.json').exists() and not (E/'EDITOR-OBSERVATION.json').exists() and left()>20
identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
assert identity['name']=='Notebook-QA-edd324e7-recover-session6D04-v3' and identity['actionCount']==3 and native(NAME)==[identity]
assert json.loads((E/'OWNED-EDITOR-POSITION-RESULT.json').read_text())['AXError']==0
state=cg();current=[w for w in state['windows'] if w['number']==5518 and w['pid']==79088 and w['name']==NAME and w['onScreen']]
assert len(current)==1 and state['frontmostPID']==79088 and state['qaAppCount']==0
w=current[0];exact_window(w);process_identity(w['pid']);local_end=time.monotonic()+8
with NativeAX(axleft) as ax:
 app=ax.application(w['pid']);matches=[];observed=[]
 for win in ax.array(app,'AXWindows'):
  row={'role':optional(ax,win,'AXRole'),'title':optional(ax,win,'AXTitle')}
  try:row['bounds']=ax.geometry(win)
  except AssertionError:row['bounds']=None
  observed.append(row)
  if row['bounds']==w['bounds'] and row['title']==NAME and row['role']=='AXWindow':matches.append(win)
 assert len(matches)==1,{'current':w,'actualAXWindows':observed}
 win=matches[0];rows,nodes=scan(ax,win);choices=[]
 for row in rows:
  if row['role']=='AXStaticText' and 'Nothing' in [row.get('title'),row.get('description'),row.get('value')] and row.get('bounds'):
   b=row['bounds'];point=(b['X']+b['Width']/2,b['Y']+b['Height']/2)
   try:roles=safe_point(ax,app,w,point);choices.append((point,roles))
   except AssertionError:pass
 assert choices,rows
 point,roles=choices[0]
proof=save('TARGET-TITLE-BOUND-READ.json',{'atUTC':now(),'window':w,'actualAXWindows':observed,'nativeShortcut':identity,'exactTitleAndGeometryMatch':True,'oldGeometryOnlyRefusalRetained':True,'noInput':True,'sourceSHA256':hashlib.sha256(wrapper_source.encode()).hexdigest()})
q=E/'TARGET-TITLE-BOUND-READ.py'
with q.open('x') as f:f.write(wrapper_source)
os.chown(q,501,20)
screenshot=shot('BEFORE-COPY.png',w)
finish('EDITOR-OBSERVATION.json',{'nativeShortcut':identity,'window':w,'AX':rows,'screenshot':screenshot,'proposedCardPoint':point,'pointRoles':roles,'noCopyYet':True,'titleBoundTargetProof':proof,'priorAddAndGeometryFailurePreserved':True})
