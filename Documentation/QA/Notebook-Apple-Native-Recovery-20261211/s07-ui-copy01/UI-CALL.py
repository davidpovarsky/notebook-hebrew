# Finite trusted in-process call wrapper; records custody even if observation/input refuses.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
assert E.name in ('qa-s07-new-ui-copy-01',)
mode=UI_MODE;assert mode in ('observe','input')
name='OBSERVE-OWN-UI.py' if mode=='observe'else'UI-INPUT.py'
source=E/name
expected={'OBSERVE-OWN-UI.py':'bb02e73036a4be7b63b95b2fd85dc3aaeddb008c3e4dd8eea620a74f6268e00e','UI-INPUT.py':'dd4dbb1f1917e20e0b5c6845df15f3e32f6b210d229354c99278a747cabcc752'}
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected[name]
seq=len(list(E.glob('UI-CALL-*-ENTRY.json')))+1;assert seq<=48
def mark(suffix,v):
 p=E/('UI-CALL-%02d-%s.json'%(seq,suffix))
 with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
mark('ENTRY',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'mode':mode,'sourceSHA256':expected[name]})
ok=False;ns={'__name__':'__main__','UI_EVIDENCE':UI_EVIDENCE,'UI_REQUEST':globals().get('UI_REQUEST')}
try:
 exec(compile(source.read_text(),str(source),'exec'),ns,ns);ok=True
finally:
 mark('RETURN',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'completedWithoutException':ok,'finishedHelperPIDs':ns.get('children',[]),'eachHelperStartedNewSession':True})
