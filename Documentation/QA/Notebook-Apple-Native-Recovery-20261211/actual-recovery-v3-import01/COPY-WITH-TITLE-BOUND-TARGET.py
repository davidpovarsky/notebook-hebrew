import pathlib,hashlib,sys,json
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-v3-import01')
wrapper_source=pathlib.Path(__file__).read_text()
p=E/'RECOVERY-CONTROL-IMPORT.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='1a822995718f27455566d1cad2c1c882ae37c3700a7a4911a86adc42c1b3a517'
__file__=str(p);sys.argv=[str(p),'copy','c2f5c897946c4fe94871aadd227338520dea249ab21a63eb95833be96a0f0d5d']
head,body=p.read_text().split("try:\n if MODE=='observe':",1);exec(head)
assert sha(E/'TARGET-TITLE-BOUND-READ.json')=='c4569b51467df1c0b40a8851969ca9dbea0d6005c2773be8abf8bfda2fd24c83'
identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
assert identity=={'id':'D7E24EFC-22FC-478B-A28D-DAE0F2238B66','name':'Notebook-QA-edd324e7-recover-session6D04-v3','actionCount':3}
assert not (E/'COPY-INTENT.json').exists()
def target(ax,w):
 app=ax.application(w['pid']);wins=[]
 for win in ax.array(app,'AXWindows'):
  try:
   if ax.geometry(win)==w['bounds'] and optional(ax,win,'AXTitle')==NAME and optional(ax,win,'AXRole')=='AXWindow':wins.append(win)
  except AssertionError:pass
 assert len(wins)==1,{'window':w,'matches':len(wins),'exactTitle':NAME}
 return app,wins[0]
q=E/'COPY-WITH-TITLE-BOUND-TARGET.py'
with q.open('x') as f:f.write(wrapper_source)
os.chown(q,501,20)
save('COPY-TARGET-CORRECTION.json',{'atUTC':now(),'sourceSHA256':sha(q),'originalOperatorSHA256':sha(p),'qualifiedTargetProofSHA256':sha(E/'TARGET-TITLE-BOUND-READ.json'),'change':'Strengthen existing geometry-only publicAX resolver with exact currentnativeAXTitle andAXWindow role; original Copy body, image review, no-repeat, graph and ledger guards unchanged. No second Add/Open/View/position.','nativeShortcut':identity,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp()})
exec(compile("try:\n if MODE=='observe':"+body,str(p)+' [original body with exact-title target]','exec'))
